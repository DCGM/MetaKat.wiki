How to run your own MetaKat service. Clients talk only to the MetaKat API, a deployment of
[DocAPI](https://github.com/DCGM/DocAPI), which keeps the jobs in PostgreSQL and their files on a data volume and checks
the API key of every request. Workers on GPU machines take the jobs one at a time, download the job's engine, a
versioned pipeline configuration with its models, run MetaKat and upload the result. Workers ask DocAPI for jobs rather than
DocAPI sending them, so a worker machine only needs to reach the DocAPI URL over HTTPS. It needs no public address or
open port and can sit on an internal network. Any number of workers can serve one DocAPI:

![Deployment of the MetaKat service](images/deployment.svg)

The four steps below set up a working service with Docker: DocAPI on one machine, a worker on a machine with an NVIDIA
GPU, and the engines that need nothing beyond the worker. They keep the defaults; the pages listed at the end describe the other choices.
The examples use `https://metakat.example.org` for the address of the service.

## Starting DocAPI

On the DocAPI machine, create a directory with this `compose.yml`, which runs DocAPI and its database and keeps their
data under `/srv/docapi`:

```yaml
services:
  doc-api:
    image: ghcr.io/dcgm/doc-api:v1.6.0
    ports: ["9999:9999"]
    volumes: ["/srv/docapi/data:/app/doc_api_data"]
    env_file: .env
    environment:
      DATABASE_URL: postgresql+asyncpg://postgres:${POSTGRES_PASSWORD}@db:5432/doc_api
    restart: unless-stopped
    depends_on:
      db: {condition: service_healthy}
  db:
    image: postgres:16
    volumes: ["/srv/docapi/db:/var/lib/postgresql/data"]
    environment:
      POSTGRES_DB: doc_api
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d doc_api"]
      interval: 5s
      retries: 20
    shm_size: 1g
    restart: unless-stopped
```

Beside it, write the settings into `.env`, with a new administrator key and secrets, and start the service:

```bash
cat > .env <<EOF
POSTGRES_PASSWORD=$(openssl rand -hex 16)
KEY_PREFIX=metakat
ADMIN_KEY=metakat.$(openssl rand -hex 4).$(openssl rand -hex 20)
HMAC_SECRET=$(openssl rand -hex 32)
APP_BASE_URL=https://metakat.example.org
EOF
chmod 600 .env
docker compose up -d
```

DocAPI serves plain HTTP on port 9999; put it behind your HTTPS reverse proxy at `APP_BASE_URL`, since every request
carries a key. The service then answers to the administrator key:

```bash
API=https://metakat.example.org
ADMIN_KEY=$(sed -n 's/^ADMIN_KEY=//p' .env)
curl -H "X-API-Key: $ADMIN_KEY" "$API/v1/me"
```

## Registering the engines

The engines are built from the engine registry in the MetaKat repository, which downloads their models from Hugging
Face and uploads each engine to DocAPI. Run it on any machine with Python 3.12 that reaches the service, from the
release your workers will run. The examples use `v1.2.0`; take the newest release from [[Worker releases]] and the
same one for the worker image below:

```bash
git clone --branch v1.2.0 https://github.com/DCGM/MetaKat.git && cd MetaKat
python3 -m venv .venv && . .venv/bin/activate && pip install -e ".[registry]"
DOCAPI_API_KEY=$ADMIN_KEY python -m metakat.engine_registry build --upload --activate --cleanup \
    --output-dir /tmp/metakat-engines --docapi-url "$API" \
    monograph chapter periodical pero-ocr-eu-cz-print-newspapers
```

This registers the latest versions of `monograph`, `chapter` and `periodical`, which find the fields with YOLO
detectors, and of the shared OCR, all active. A job that names no engine runs the default one, so make one engine the
default:

```bash
curl -X PATCH "$API/v1/admin/engines/chapter/v1.9.0" -H "X-API-Key: $ADMIN_KEY" \
     -H "Content-Type: application/json" -d '{"default": true}'
```

The other engines need more and can be added later with the same command and their names, or with `--all` in place of
the names for every engine:

- the `.vlm` engines carry Qwen models, so their packages are much larger: the build needs more disk space, the upload
  takes longer and can run into the timeouts and upload limits of your reverse proxy, and the worker needs the `-vllm`
  image;
- the engines whose name contains `openai` call GPT-6 Luna through OpenRouter, so every worker needs an OpenRouter key,
  see [Prepare the deployment](Deploying-the-worker#prepare-the-deployment).

## Starting a worker

The worker machine needs Linux, an NVIDIA GPU and Docker with the NVIDIA Container Toolkit set up for CDI devices:
`nvidia-ctk cdi list` must show `nvidia.com/gpu=0`, see [Host requirements](Deploying-the-worker#host-requirements).
Each worker has a `worker` key of its own:

```bash
curl -s -X POST "$API/v1/admin/keys" -H "X-API-Key: $ADMIN_KEY" -H "Content-Type: application/json" \
     -d '{"label": "worker-1", "role": "worker"}' | jq -r .data.secret > worker.key
chmod 600 worker.key
```

On the worker machine, put the key, `compose.worker.yml` of the release and a `worker.env` into one directory, and
start the worker:

```bash
RELEASE=https://raw.githubusercontent.com/DCGM/MetaKat/v1.2.0
curl -fLO $RELEASE/metakat/worker/docapi/docker/compose.worker.yml
mkdir -p data
cat > worker.env <<EOF
WORKER_IMAGE=ghcr.io/dcgm/metakat-worker:v1.2.0
API_URL=https://metakat.example.org
WORKER_DATA_DIR=$PWD/data
WORKER_KEY_PATH=$PWD/worker.key
WORKER_UID=$(id -u)
WORKER_GID=$(id -g)
EOF
docker compose --env-file worker.env -f compose.worker.yml up -d
docker compose --env-file worker.env -f compose.worker.yml logs -f worker
```

The worker keeps its jobs, engine packages and logs in `data/` on the host, where you can watch them. The plain image runs the engines registered above; for the `.vlm` engines use the `-vllm` image, `v1.2.0-vllm`,
which is about 9 GB larger. More workers are more such directories, each with a key of its own.

## Trying it out

Clients get `user` keys, made the same way:

```bash
curl -s -X POST "$API/v1/admin/keys" -H "X-API-Key: $ADMIN_KEY" -H "Content-Type: application/json" \
     -d '{"label": "test-client", "role": "user"}' | jq -r .data.secret
```

With such a key, send a small batch as [[Running jobs through DocAPI]] describes. The worker's log shows it being
processed, and the job ends `done` with its result ready to download.

## Pages of this guide

- [[Deploying DocAPI]]: all settings of the service, HTTPS, the job timeout, upgrades and the texts of its `/docs` page.
- [[DocAPI administration]]: managing keys, engines and jobs through the API.
- [[Engines and models]]: the engine registry, the released engines and the models they run.
- [[Deploying the worker]]: host requirements, worker settings, vision-language models, updates and rollback.
- [[Worker releases]]: the two worker images and how a release is made.
- [[Installing MetaKat]]: the Python installation, also for running MetaKat without DocAPI and for development.
- [[Configuration reference]]: the pipeline configuration an engine consists of.
