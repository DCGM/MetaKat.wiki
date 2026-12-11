How to run your own MetaKat service. Clients talk only to the MetaKat API, a deployment of
[DocAPI](https://github.com/DCGM/DocAPI), which keeps the jobs in PostgreSQL and their files on a data volume and checks
the API key of every request. Workers on GPU machines take the jobs one at a time, download the job's engine, a
versioned pipeline configuration, and its models, run MetaKat and upload the result. Workers ask DocAPI for jobs rather than
DocAPI sending them, so a worker machine only needs to reach the DocAPI URL over HTTPS, and Hugging Face for the
models of the released engines.
<!-- pdf:only
It needs no public address or open port and can sit on an internal network. Any number of workers can serve one
DocAPI, as the figure in the [Introduction](Home#how-metakat-is-used) shows.
-->
<!-- pdf:skip -->
It needs no public address or open port and can sit on an internal network. Any number of workers can serve one
DocAPI:

![Deployment of the MetaKat service](images/deployment.svg)
<!-- /pdf:skip -->
<!-- pdf:only

The [Deployment guide on the MetaKat wiki](https://github.com/DCGM/MetaKat/wiki/Deployment-guide) is its maintained
version, kept up to date with every release. How the worker images are built and released is in the
[worker image README](https://github.com/DCGM/MetaKat/blob/main/metakat/worker/docapi/docker/README.md), and DocAPI's
own options in the [DocAPI repository](https://github.com/DCGM/DocAPI).
-->

The four steps below set up a working service with Docker: DocAPI on one machine, a worker on a machine with an NVIDIA
GPU, and the engines that need nothing beyond the worker. They keep the defaults; the pages listed at the end describe the other choices.
The examples use `https://metakat.example.org` for the address of the service.

## Starting DocAPI

On the DocAPI machine, create a directory with this `compose.yml`, which runs DocAPI and its database and keeps their
data under `/srv/docapi`, which Docker creates as root when it is missing; any other directory will do:

```yaml
services:
  doc-api:
    image: ghcr.io/dcgm/doc-api:v1.7.0
    ports: ["127.0.0.1:9999:9999"]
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

DocAPI serves plain HTTP on port 9999 of the machine's loopback; put it behind your HTTPS reverse proxy at
`APP_BASE_URL`, since every request carries a key. To only try the service out on one machine, leave the proxy out
and use `http://127.0.0.1:9999` for `APP_BASE_URL`, `API` and the worker's `API_URL`, with the worker on the host's
network as [Reaching DocAPI](Deploying-the-worker#reaching-docapi) describes. The service then answers to the
administrator key:

```bash
API=https://metakat.example.org
ADMIN_KEY=$(sed -n 's/^ADMIN_KEY=//p' .env)
curl -H "X-API-Key: $ADMIN_KEY" "$API/v1/me"
```

## Registering the engines

The engines come from the engine registry in the MetaKat repository, which registers each engine in DocAPI with
references to its models on Hugging Face; the workers download the models themselves. Run it on any machine with Python 3.12 or newer that
reaches the service, from the release your workers will run. The examples use `v1.4.1`; take the newest of the
[releases](https://github.com/DCGM/MetaKat/tags) and the same one for the worker image below:

```bash
git clone --branch v1.4.1 https://github.com/DCGM/MetaKat.git && cd MetaKat
python3 -m venv .venv && . .venv/bin/activate && pip install -e ".[registry]"
DOCAPI_API_KEY=$ADMIN_KEY python -m metakat.engine_registry build --upload --activate --cleanup \
    --output-dir /tmp/metakat-engines --docapi-url "$API" \
    monograph chapter periodical pero-ocr-eu-cz-print-newspapers
```

This registers the latest versions of `monograph`, `chapter` and `periodical`, which find the fields with YOLO
detectors, and of the shared OCR, all active. A job that names no engine runs the default one, so make one engine the
default, with the version just registered, which `GET $API/v1/engines` lists:

```bash
curl -X PATCH "$API/v1/admin/engines/chapter/v1.12.0" -H "X-API-Key: $ADMIN_KEY" \
     -H "Content-Type: application/json" -d '{"default": true}'
```

The other engines need more and can be added later with the same command and their names, or with `--all` in place of
the names for every engine:

- the `.vlm` engines run Qwen models, so the worker needs the `-vllm` image and downloads several GB of models on the
  first job of each;
- the engines whose name contains `openai` call GPT-6 Luna through OpenRouter, so every worker needs an OpenRouter key,
  see [API keys](Deploying-the-worker#api-keys).

## Starting a worker

The worker machine needs Linux, an NVIDIA GPU and Docker with the NVIDIA Container Toolkit set up for CDI devices:
`nvidia-ctk cdi list` must show `nvidia.com/gpu=0`, see [Images](Deploying-the-worker#images).
Each worker has a `worker` key of its own:

```bash
curl -s -X POST "$API/v1/admin/keys" -H "X-API-Key: $ADMIN_KEY" -H "Content-Type: application/json" \
     -d '{"label": "worker-1", "role": "worker"}' | jq -r .data.secret > worker.key
chmod 600 worker.key
```

On the worker machine, put the key, the release's `compose.worker.yml` saved as `compose.yml` and a `.env` with the
settings into one directory, and start the worker. Compose reads `.env` both for its own settings and to pass the
worker's into the container:

```bash
RELEASE=https://raw.githubusercontent.com/DCGM/MetaKat/v1.4.1
curl -fL -o compose.yml $RELEASE/metakat/worker/docapi/docker/compose.worker.yml
mkdir -p data
cat > .env <<EOF
WORKER_IMAGE=ghcr.io/dcgm/metakat-worker:v1.4.1
API_URL=https://metakat.example.org
WORKER_DATA_DIR=$PWD/data
WORKER_KEY_PATH=$PWD/worker.key
WORKER_UID=$(id -u)
WORKER_GID=$(id -g)
EOF
docker compose up -d
docker compose logs -f worker
```

The worker keeps its jobs, the models it downloads and its logs in `data/` on the host, where you can watch them. Its
log warns about unauthenticated requests to Hugging Face, which is harmless for the public models of the released
engines; an `HF_TOKEN` in `.env` silences it and raises Hugging Face's rate limits. The plain image runs the engines
registered above; for the `.vlm` engines use the `-vllm` image, `v1.4.1-vllm`, which takes 28 GB on disk against
14 GB. More workers are more such directories, each with a key of its own.

## Trying it out

Clients get `user` keys, made the same way:

```bash
curl -s -X POST "$API/v1/admin/keys" -H "X-API-Key: $ADMIN_KEY" -H "Content-Type: application/json" \
     -d '{"label": "test-client", "role": "user"}' | jq -r .data.secret > client.key
chmod 600 client.key
```

With such a key, send a small batch as [[Running jobs through DocAPI]] describes, for example with its
[ready-made client](Running-jobs-through-DocAPI#ready-made-clients) and `--api-key-file client.key`. The worker's log shows it being
processed, and the job ends `done` with its result ready to download.

[[Deploying DocAPI]] and [[Deploying the worker]] describe what comes after: keys, engines, the job timeout, updates,
more workers and the files a job leaves behind. Every engine with its models is listed in [[Engines and models]], and
every setting in [[Settings reference]].
