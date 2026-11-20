The MetaKat worker, `metakat/worker/docapi/metakat_worker.py`, is a long-running process that takes jobs from DocAPI
one at a time: it leases a job, downloads its images, ALTO and metadata file, downloads the job's engine package if it
does not have it yet, runs the pipeline and uploads the result. Then it asks for the next job. It needs a `worker` key
(see [[DocAPI administration]]) and, for the models, a CUDA GPU.

Several workers can serve one DocAPI, on one machine or many. Each processes one job at a time, so the number of
workers is the number of batches processed in parallel. Workers make only outgoing HTTPS requests to DocAPI.

## Docker

- [ ] **TODO:** the worker Docker image does not exist yet. Until it does, install the worker on the host as described
  below. This section will describe the image, its GPU requirements and the volumes for jobs, engines and logs.

## Installing on the host

Install MetaKat with the `worker` extra into a Python 3.12 environment, as described in
[Installing MetaKat](Installing-MetaKat#the-worker). The extra contains every engine a job may select; with a smaller
installation the worker would accept jobs it cannot process.

## Running

`metakat/worker/docapi/run_worker.sh` is the reference start script. It reads the worker key from
`.docapi_worker_key` beside it, so the key never appears in a tracked file:

```bash
cd metakat/worker/docapi
printf '%s' 'metakat.<kid>.<secret>' > .docapi_worker_key
chmod 600 .docapi_worker_key
```

A missing or unreadable key file stops the script before the worker starts. The script sets no `PYTHONPATH`: MetaKat
and its two submodules must be installed into the environment it activates.

The rest of the script exports the settings of one particular machine. Copy it and set your own directories and the
Python environment to activate, then start it:

```bash
./run_worker.sh
```

The same without the script:

```bash
source /path/to/venv/bin/activate
WORKER_KEY_FILE=.docapi_worker_key API_URL=https://metakat.example.org BASE_DIR=/data/metakat_worker \
    python -m metakat.worker.docapi.metakat_worker
```

The worker runs until it is stopped. To keep it running across logouts and reboots, start it from a service manager,
e.g. a systemd unit running `run_worker.sh` with `Restart=always`. When several workers share a GPU, each runs its
stages one after another and frees the GPU memory between them, but two workers still need room for two models at once.

## Settings

Each setting is read from an environment variable and can also be given as a command-line option, which wins. The
worker reads DocAPI's worker settings, documented in DocAPI's
[`doc_worker/.env_example`](https://github.com/DCGM/DocAPI/blob/main/doc_worker/.env_example), and adds MetaKat's own.
DocAPI's include the worker's mail: `MAIL_*`, the daily `ALIVE_MAIL_*` report and the `OUTAGE_*` mail when DocAPI cannot
be reached, and `WORKER_IDENTITY`, the name in the mail subjects. An invalid value, or mail that is only half set up,
stops the worker at startup.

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
| `LOGGING_CONSOLE_LEVEL` | `--log-level` | `INFO` | Console log level. |
| `LOGGING_FILE_LEVEL` | `--log-file-level` | `INFO` | `worker.log` level. |

The boolean options also have a `--no-` form, e.g. `--no-store-metakat-pdf`, to switch off what the environment switched
on. At startup the worker creates the three directories when they are missing, and stops with a usage error when neither
`BASE_DIR` nor both `JOBS_DIR` and `ENGINES_DIR` are set. Put `JOBS_DIR` on a disk with room for the batches;
`ENGINES_DIR` needs a few hundred MB per engine version.

The PDF and the MODS overview are inspection aids for the operators of the worker and stay on the worker; clients
receive only `result.zip`. With `CLEANUP_JOB_DIR` they are deleted together with the job directory, and the worker warns
about that combination at startup.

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
  worker and never travels with the engine or the job. `run_worker.sh` exports `OPENROUTER_API_KEY` from
  `.openrouter_api_key` beside it when that file exists.
- **Local models.** vLLM is installed in an environment of its own, since it pins its own torch. These variables tell
  the worker how to run it:

| Variable | Default | Meaning |
|---|---|---|
| `VLLM_EXECUTABLE` | `vllm` | The `vllm` command of that environment. |
| `VLLM_GPU_MEMORY_UTILIZATION` | `0.85` | The share of the GPU memory vLLM may take. |
| `VLLM_STARTUP_TIMEOUT` | `900` | Seconds to wait for the model server to start. |
| `VLLM_CUDA_VISIBLE_DEVICES` | not set | The GPUs vLLM runs on. |

The worker starts the model server only while the stage that uses it runs, and stops it afterwards. A job's
`engine_config_override` may switch to another API model, but not set up a local one: such a job fails before
processing, since it would start a process on the worker.
