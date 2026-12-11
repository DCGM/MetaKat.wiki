A worker takes one job at a time from DocAPI, downloads the job's engine and its models when it does not have them yet, runs MetaKat
and uploads the result. The [quick start](Deployment-guide#starting-a-worker) starts one with Docker; this page covers
the choices around it. Its settings are listed in [Settings reference](Settings-reference#worker).

## Images

Every MetaKat release publishes two worker images, `ghcr.io/dcgm/metakat-worker`, which anyone can pull:

| Image | Runs |
|---|---|
| `vX.Y.Z` | The engines without a local Qwen model: `monograph`, `chapter`, `periodical`, and `monograph.openai.*` and `periodical.openai.*`, whose model is behind an API. |
| `vX.Y.Z-vllm` | All engines, also those with a local Qwen model, which it serves with vLLM. It is about 9 GB larger. |

The host needs Linux on x86-64, Docker Engine 28.3 or newer with Compose, an NVIDIA GPU, and the
[NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html)
with [CDI support](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/cdi-support.html), so that
`nvidia-ctk cdi list` shows the GPU. CUDA and everything else are inside the image. The `-vllm` image needs a driver
that supports CUDA 13.0.

Besides the full release, such as `v1.3.1`, each image is also tagged `v1.3`, `v1` and `latest`, which move to the
newest release; pin the full release, so that a worker changes only when you update it.

## API keys

The engines whose name contains `openai` call GPT-6 Luna through OpenRouter, with the OpenRouter key of the worker.
Put the key into `secrets/openrouter.key` in the worker's data directory, readable only by the worker's account, and
add to `worker.env`:

```bash
OPENROUTER_API_KEY_FILE=/data/secrets/openrouter.key
```

The key stays on the worker; it never travels with the engine or the job.

## Reaching DocAPI

`API_URL` is the address of DocAPI as seen from inside the container, where `localhost` is the container itself. When
DocAPI runs on the same machine and listens only on its loopback, as when you try the service out, set
`API_URL=http://127.0.0.1:9999` and let the worker use the host's network with a second Compose file,
`compose.local-api.yml`:

```yaml
services:
  worker:
    network_mode: host
```

Add `-f compose.local-api.yml` after `-f compose.worker.yml` to every `docker compose` command.

## More workers

Each worker processes one batch at a time, so more workers process more batches at once. Each gets a directory of its
own with its `worker.env`, a data directory and a key, and a Compose project name of its own, `docker compose -p
worker-2 ...`, when several run on one machine. `GPU_ID` gives each its GPU. Two workers can share a GPU when it holds
both of their models; with the `-vllm` image, lower `VLLM_GPU_MEMORY_UTILIZATION` from its default, which takes 85 %
of the GPU.

## Updating

Wait until the worker is idle, since stopping it interrupts its job. Then set `WORKER_IMAGE` in `worker.env` to the
new release and run:

```bash
docker compose --env-file worker.env -f compose.worker.yml pull
docker compose --env-file worker.env -f compose.worker.yml up -d
```

Going back is the same with the previous release. The data directory stays as it is, and the engines are updated in
DocAPI, independently of the worker.

## What a job leaves behind

The worker keeps each job in a directory of its own in `jobs/` of its data directory, named
`<start time>.<attempt>.<job id>`:

| Path | Content |
|---|---|
| `images/`, `alto/`, `meta.json` | The job's input, as downloaded. |
| `result/`, `result.zip` | `metakat.json` and `mods/`, and the archive uploaded to DocAPI. |
| `worker.log` | The log of the job. |

When a job fails, its client sees only a short message; the cause is in the job's `worker.log` and in `logs/worker.log`
of the data directory. Beside `jobs/`, `huggingface/` holds the models downloaded from Hugging Face, each once
however many engines use it, and `engines/` the engines that come from DocAPI with their files; a Qwen model takes
several GB. With `CLEANUP_JOB_DIR=true` the worker deletes the directory of each job
it finished.
