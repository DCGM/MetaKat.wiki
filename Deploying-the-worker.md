The MetaKat worker, `metakat/worker/docapi/metakat_worker.py`, is a long-running process that takes jobs from DocAPI
one at a time: it leases a job, downloads its images, ALTO and metadata file, downloads the job's engine package if it
does not have it yet, runs the pipeline and uploads the result. Then it asks for the next job. It needs a `worker` key
(see [[DocAPI administration]]) and, for the models, a CUDA GPU.

Several workers can serve one DocAPI, on one machine or many. Each processes one job at a time, so the number of
workers is the number of batches processed in parallel. Workers make only outgoing HTTPS requests to DocAPI.

## Docker

The worker image is `ghcr.io/dcgm/metakat-worker`, built from this repository's `worker` package extra.
It contains Python 3.12, PyTorch 2.13 with CUDA 12.9, the inference libraries and the pinned DocAPI and
text-geometry-aligner submodules. Engine ZIPs are downloaded from DocAPI when needed. The image does not
contain engines, job data or credentials. Worker releases and engine versions are independent; see
[[Worker releases]]. Releases are public and can be pulled without logging in.

Each release comes as two images ([Worker releases](Worker-releases#two-images)):

| Image | Runs |
|---|---|
| `ghcr.io/dcgm/metakat-worker:vX.Y.Z` | Every engine without a local VLM: the YOLO engines and `monograph.openai.*` and `periodical.openai.*`, whose VLM is behind an API. |
| `ghcr.io/dcgm/metakat-worker:vX.Y.Z-vllm` | The same, plus the engines with a local Qwen model: the four `.vlm` engines and `chapter.openai.*` and `article.openai.*`. |

Both exist from `v1.1.0` on; `v1.0.0` has only the first.

### Host requirements

Use a Linux x86-64 host with Docker Engine 28.3 or newer, current Docker Compose, an NVIDIA GPU and a compatible NVIDIA driver.
Install and configure the [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html)
for Docker with [CDI device support](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/cdi-support.html).
Run `nvidia-ctk cdi list` and check that `nvidia.com/gpu=0` (or your selected GPU) appears.
The Compose example requests that device directly; it does not need a separately registered `nvidia` Docker runtime.
The CUDA runtime and the compiler toolchain needed by ModernBERT's TorchInductor/Triton path are inside the
image; a host CUDA toolkit, compiler and Python installation are unnecessary.
Neither image contains the optional FlashAttention; the context model uses its SDPA path.
Ultralytics dependency auto-installation is disabled; runtime dependencies must be supplied by the image.
The `-vllm` image runs vLLM with its own PyTorch and CUDA 13.0, so its host driver must support CUDA 13.0. vLLM
cannot be added from the host: a host executable is not reachable from the container.

### Prepare the deployment

Copy `metakat/worker/docapi/docker/compose.worker.yml` and `metakat/worker/docapi/docker/worker.env.example` from the worker release into a deployment
directory. Rename the example to `worker.env` and edit it. Use a full release tag, or preferably an image digest,
for `WORKER_IMAGE`; avoid `latest` in production. Set `API_URL` to the DocAPI URL reachable from the container.
`127.0.0.1` refers to the container itself, not the host API.

For local testing on Linux, when DocAPI is published only on the host's loopback interface, set
`API_URL=http://127.0.0.1:9999` and add a local Compose override, `compose.local-api.yml`:

```yaml
services:
  worker:
    network_mode: host
```

Include it in each Compose command with `-f compose.worker.yml -f compose.local-api.yml`. This lets the
worker reach the loopback API without publishing that API on other host interfaces. The regular deployment
uses the remotely reachable API URL and the standard Compose network.


Set `WORKER_DATA_DIR` to an absolute host directory with enough room for inputs, results and model packages
(several GB per current engine). Its layout is:

```text
worker-1/
  jobs/          downloaded input, result files and per-job logs
  engines/       cached, unpacked engine packages
  logs/          worker.log
  huggingface/   model/tokenizer download cache
```

The image runs as UID/GID `10001:10001` by default. To run as your own account, set `WORKER_UID` and
`WORKER_GID` to the output of `id -u` and `id -g`. The account must own the data directory and be able to
read the worker key file. Create that file outside the checkout with mode `600`; it holds the DocAPI
**worker** key. Put its absolute host path into `WORKER_KEY_PATH`. Compose mounts it read-only and sets
`WORKER_KEY_FILE` inside the container; do not set `WORKER_KEY` as well.

The uncommented entries in `worker.env.example` are required: `WORKER_IMAGE`, `API_URL`,
`WORKER_DATA_DIR` and `WORKER_KEY_PATH`. Fill these first. All optional settings are commented and show
their defaults: uncomment and edit the ones you want. The template includes the worker's polling, API timeouts,
input preferences, cleanup, processing, logging, email, ALIVE/outage reports and custom error messages, as well
as container GPU, UID/GID, restart, shutdown, shared memory and Docker log rotation settings.

For OpenRouter engines, create `WORKER_DATA_DIR/secrets/openrouter.key` on the host with mode `600`,
readable by the worker UID, and uncomment `OPENROUTER_API_KEY_FILE=/data/secrets/openrouter.key`.
The entrypoint reads it at runtime. Engines without OpenRouter need no such file or setting; no Compose edits
are needed. Engine/job credentials still take their existing priority. Other providers can use the variable
named by the engine's `api_key_env`. Inline provider keys and `MAIL_PASSWORD` are also supported in the env
file; protect `worker.env` with mode `600` if using them and never commit it. Single-quote literal values
containing `$` or `#` to prevent Compose interpolation or comment parsing.

Paths in worker settings (`JOBS_DIR`, `ENGINES_DIR`, `LOGGING_DIR`, `JOB_HISTORY_PATH`, `MAIL_CA_FILE`,
inference key files, etc.) refer to the **container**. Keep persistent files under `/data`, which maps to the host
`WORKER_DATA_DIR`; arbitrary host paths are not visible in the container. A custom mail CA certificate can,
for example, live at `/data/certs/mail.pem`. Mail is disabled until configured; enabling it also requires
`MAIL_SENDER_MAIL` and `MAIL_RECEIVER_MAILS`.

```bash
mkdir -p /srv/metakat/worker-1
# Choose a directory your account owns, or have the administrator provision it.
# Set WORKER_UID/WORKER_GID and the paths in worker.env before starting.
docker compose --env-file worker.env -f compose.worker.yml config --quiet
docker compose --env-file worker.env -f compose.worker.yml pull
docker compose --env-file worker.env -f compose.worker.yml run --rm --no-deps worker --version
docker compose --env-file worker.env -f compose.worker.yml run --rm --no-deps worker \
  python -c 'import torch; assert torch.cuda.is_available(); print(torch.cuda.get_device_name(0))'
docker compose --env-file worker.env -f compose.worker.yml up -d
docker compose --env-file worker.env -f compose.worker.yml logs --tail 100 -f worker
```

The worker makes outgoing connections only and exposes no port. A running container is not proof of API
connectivity: check the log for successful queue polling, then submit a small batch using an engine you intend
to serve. Compose loads `worker.env` directly into the container, so optional settings take effect just by
uncommenting them. Without overrides, the worker uses its normal defaults, including startup ALIVE mail
when mail is configured. Keep `worker.env` beside `compose.worker.yml`. If renaming it, also set
`WORKER_ENV_FILE` to its path; `--env-file` alone only changes Compose's substitution input. After changing
settings, run `docker compose --env-file worker.env -f compose.worker.yml up -d` to recreate the worker.

For more workers, use separate deployment directories, data directories, identities and Compose project names
(`docker compose -p worker-2 ...`), and select each GPU with `GPU_ID`. Do not share writable job or engine caches
between worker processes. Each worker accepts one job at a time.

### Updating, stopping and rollback

First let the current job finish and pause new submissions during the switch. Stop the old host worker before
starting its Docker replacement. Keep the same API permissions and engine selection; moving to Docker alone
does not change engine versions. Keep the old deployment settings for rollback.

For later image updates, record the old image digest, pull the new image, and check its version and GPU access
before replacing the worker. After the worker is idle, run:

```bash
docker compose --env-file worker.env -f compose.worker.yml stop worker
# Set WORKER_IMAGE in worker.env to the new release tag or digest.
docker compose --env-file worker.env -f compose.worker.yml pull
docker compose --env-file worker.env -f compose.worker.yml up -d
docker compose --env-file worker.env -f compose.worker.yml logs --tail 100 worker
```

The image's stop signal is SIGINT, which the worker handles as KeyboardInterrupt. Stopping during a job can
interrupt processing; it is not a request to drain the queue. The two-minute Compose grace period is a bound
on shutdown, not a job timeout. An abandoned lease is recovered by DocAPI according to its timeout policy.

To roll back, stop the idle container, restore the previous image digest in `worker.env` and run `up -d` again.
Keep the data directory. Engine rollback is separate and is managed in DocAPI. Do not start the host worker and
the container against the same working directories at the same time.

### Building locally

From a recursive checkout at the intended release commit:

```bash
docker build --target worker -f metakat/worker/docapi/docker/Dockerfile -t metakat-worker:local \
  --build-arg COMMIT_SHA="$(git rev-parse HEAD)" \
  --build-arg DOCAPI_COMMIT="$(git rev-parse HEAD:libs/DocAPI)" .
```

A local build reports the version `local` in its outputs; only the release workflow builds an image with a release
version.

`--target worker --build-arg APP_BASE=base-vllm` builds the image with vLLM instead. Set `WORKER_IMAGE=metakat-worker:local` and omit `pull`
when using this local build. Model files and credentials
are excluded from the build context. Never add keys through build arguments, Dockerfile instructions or layers.

## Installing on the host

Install MetaKat with the `worker` extra into a Python 3.12 environment, as described in
[Installing MetaKat](Installing-MetaKat#the-worker). The extra contains every engine a job may select; with a smaller
installation the worker would accept jobs it cannot process.

## Running

The worker image, with `compose.worker.yml`, is the supported way to run a worker; it keeps the key in a secret file.
Outside the image, put the worker key in a file readable only by you, and start the worker in the environment
MetaKat is installed in:

```bash
printf '%s' 'metakat.<kid>.<secret>' > .docapi_worker_key
chmod 600 .docapi_worker_key
WORKER_KEY_FILE=.docapi_worker_key API_URL=https://metakat.example.org BASE_DIR=/data/metakat_worker \
    python -m metakat.worker.docapi.metakat_worker
```

The worker runs until it is stopped. To keep it running across logouts and reboots, start it from a service manager,
e.g. a systemd unit with `Restart=always`. When several workers share a GPU, each runs its stages one after another
and frees the GPU memory between them, but two workers still need room for two models at once.

## Settings

Each setting is read from an environment variable and can also be given as a command-line option, which wins. The
worker reads DocAPI's worker settings, documented in DocAPI's
[`doc_worker/.env_example`](https://github.com/DCGM/DocAPI/blob/main/doc_worker/.env_example), and adds MetaKat's own.
DocAPI's include the worker's mail: `MAIL_*`, the daily `ALIVE_MAIL_*` report and the `OUTAGE_*` mail when DocAPI cannot
be reached, and `WORKER_IDENTITY`, the name in the mail subjects. An invalid value, or mail that is only half set up,
stops the worker at startup. The worker's own settings:

| Variable | Option | Default | Meaning |
|---|---|---|---|
| `API_URL` | `--api-url` | `https://metakat.smart.lib.cas.cz` | The DocAPI server. |
| `WORKER_KEY_FILE` | | none | A file holding the `worker` key; preferred, as the key stays out of the environment. |
| `WORKER_KEY` | `--api-key` | none | The `worker` key itself, instead of `WORKER_KEY_FILE`. |
| `BASE_DIR` | `--base-dir` | `./metakat_worker_data` | Parent of the three directories below. |
| `JOBS_DIR` | `--jobs-dir` | `$BASE_DIR/jobs` | One working directory per job. |
| `ENGINES_DIR` | `--engines-dir` | `$BASE_DIR/engines` | Unpacked engine packages. |
| `LOGGING_DIR` | `--logging-dir` | `$BASE_DIR/logs` | `worker.log`, rotated at midnight UTC. |
| `POLLING_INTERVAL` | `--polling-interval` | `5` | Seconds between requests while the queue is empty. |
| `CLEANUP_JOB_DIR` | `--cleanup-job-dir` | `false` | Delete a job's directory once its result is uploaded. |
| `CLEANUP_OLD_ENGINES` | `--cleanup-old-engines` | `false` | Delete the previous package of an engine when a new one is downloaded. |
| `STORE_METAKAT_PDF` | `--store-metakat-pdf` | `false` | Also write the interactive PDF, `result.pdf`, into the job directory. |
| `STORE_MODS_OVERVIEW` | `--store-mods-overview` | `false` | Also write `metakat.mods.txt`, all MODS records of the batch in one file, into the job directory. |
| `ALLOWED_IMAGE_EXTENSIONS` | `--allowed-image-extensions` | `.jpg,.jpeg,.png,.tif,.tiff` | Image types a job may contain. |
| `METAKAT_DEVICE` | `--device` | `auto` | Execution device for in-process engines (`auto`, `cpu`, `cuda`, `cuda:<index>`). |
| `LOGGING_CONSOLE_LEVEL` | `--log-level` | `INFO` | Console log level. |
| `LOGGING_FILE_LEVEL` | `--log-file-level` | `INFO` | `worker.log` level. |

The boolean options also have a `--no-` form, e.g. `--no-store-metakat-pdf`, to switch off what the environment switched
on. At startup the worker creates the three directories when they are missing, and stops with a usage error when neither
`BASE_DIR` nor both `JOBS_DIR` and `ENGINES_DIR` are set. Put `JOBS_DIR` on a disk with room for the batches;
`ENGINES_DIR` needs several GB per current engine version.

The PDF and the MODS overview are inspection aids for the operators of the worker and stay on the worker; clients
receive only `result.zip`. With `CLEANUP_JOB_DIR` they are deleted together with the job directory, and the worker warns
about that combination at startup.

## Device selection

Execution devices belong to the worker (or standalone `process_batch` process) rather than to engine archives, so the
same engine packages can run on CPU-only or multi-GPU hosts. The devices of each group of engines are set by:

| Engine group | Runtime control | Optional per-engine config key |
|---|---|---|
| **Shared OCR** (`ocr`) | `METAKAT_DEVICE` / `--device` (default `auto`) | `device` (omit in portable archives) |
| **YOLO** (page-number, biblio, TOC) | `METAKAT_DEVICE` / `--device` (default `auto`) | `device` (legacy `yolo_device` also accepted; omit in portable archives) |
| **Page-type** (`context`, `vit`) | `METAKAT_DEVICE` / `--device` (default `auto`) | `device` (omit in portable archives) |
| **Local vLLM** (including fine-tuned VLMs) | `VLLM_CUDA_VISIBLE_DEVICES` (or inherited `CUDA_VISIBLE_DEVICES`) | *(none — host environment only)* |

Supported values for `METAKAT_DEVICE` and `--device`:

- `auto` (default): selects the first visible CUDA GPU (`cuda:0`) when CUDA is available to the process, otherwise `cpu`.
- `cpu`: forces CPU execution.
- `cuda`: requires at least one visible CUDA GPU and selects `cuda:0`.
- `cuda:<index>`: requires a visible CUDA GPU at zero-based `<index>`, indexed within the GPUs exposed to the process
  via `CUDA_VISIBLE_DEVICES` (or `GPU_ID` in Docker).

An explicit `cuda` or `cuda:<index>` request fails immediately if CUDA is unavailable or `<index>` is out of range.
For shared OCR, MetaKat picks the CUDA checkpoint or the `.cpu` variant at load time based on the resolved device and
reports the selected device and expected file if that variant is missing.

Standard engine archives omit `device` so `METAKAT_DEVICE` / `--device` governs every in-process model uniformly. An
explicit `device` key in an engine config is only needed for tailored per-model overrides. Local vLLM engines
(including fine-tuned VLM models configured under `vlm.vllm_server`) run in a separate `vllm serve` subprocess and
never set a device in their configs; control their GPUs via `VLLM_CUDA_VISIBLE_DEVICES` (or inherited
`CUDA_VISIBLE_DEVICES`).

## What a job leaves behind

Each job gets a directory `JOBS_DIR/<start time>.<attempt>.<job id>/`:

| Path | Content |
|---|---|
| `images/`, `alto/`, `meta.json` | The job's input as downloaded from DocAPI. |
| `result/` | `metakat.json` and `mods/`, the files packed into `result.zip`. |
| `result.zip` | The uploaded result. |
| `worker.log` | The log of this job alone. |
| `result.pdf`, `metakat.mods.txt` | With `STORE_METAKAT_PDF` and `STORE_MODS_OVERVIEW`. |

A job without ALTO files, or with an image whose type is not in `ALLOWED_IMAGE_EXTENSIONS`, fails before processing.
When a job fails, its client sees only a short message; the cause is in the job's `worker.log` and in the worker's
`LOGGING_DIR/worker.log`.

A batch that takes longer than DocAPI's `JOB_TIMEOUT_SECONDS` may be given to a second worker while the first is still
working on it, because the worker does not extend its lease. Set the timeout on the server above your longest batch,
see [Deploying DocAPI](Deploying-DocAPI#job-timeout).

## Vision-language models

An engine that reads pages with a vision-language model (see
[Engines and models](Engines-and-models#vision-language-models)) needs a little more from the worker:

- **API keys.** An engine names the environment variable holding its key with `api_key_env`, so the key is set on the
  worker and never travels with the engine or the job. The worker image reads `OPENROUTER_API_KEY` from the file
  `OPENROUTER_API_KEY_FILE` names, see [Prepare the deployment](#prepare-the-deployment).
- **Local models.** vLLM is installed in an environment of its own, since it pins its own torch; in the `-vllm` image
  that is `/opt/vllm`, and the image sets `VLLM_EXECUTABLE` to it. These variables tell the worker how to run it:

| Variable | Default | Meaning |
|---|---|---|
| `VLLM_EXECUTABLE` | `vllm` (`/opt/vllm/bin/vllm` in the `-vllm` image) | The `vllm` command of that environment. |
| `VLLM_GPU_MEMORY_UTILIZATION` | `0.85` | The share of the GPU memory vLLM may take. |
| `VLLM_STARTUP_TIMEOUT` | `900` | Seconds to wait for the model server to start. |
| `VLLM_CUDA_VISIBLE_DEVICES` | not set | The GPUs vLLM runs on. |
| `VLLM_PORT` | `18100` | The port of 127.0.0.1 vLLM listens on; two workers on one host network need two ports. |
| `VLLM_GPU_WAIT_TIMEOUT` | `600` | Seconds to wait for the GPU to have vLLM's share free before starting it; `0` does not wait. |

The worker starts the model server only while the stage that uses it runs, and stops it afterwards. Before starting
it, the worker waits until the GPU has vLLM's share free. vLLM sizes its cache from how much GPU memory became used
while it loaded the model, so another process that takes or releases GPU memory meanwhile spoils the start; the
worker then tries again after 15 s and 30 s, up to three times in all. On a GPU shared with a desktop or other work,
keep `VLLM_GPU_MEMORY_UTILIZATION` low: the share is of the whole GPU and is held while the stage runs. MetaKat's
2B models need about 6 GB, so 0.3 of a 24 GB GPU is enough. vLLM's output goes to the worker's log and to the job's
`worker.log`. The `-vllm` image sets `VLLM_USE_FLASHINFER_SAMPLER=0`, because FlashInfer's sampler would compile a
CUDA kernel with a toolkit the image does not have; vLLM's PyTorch sampler makes no measurable difference for
MetaKat's requests.

A job's
`engine_config_override` may switch to another API model, but not set up a local one: such a job fails before
processing, since it would start a process on the worker.
