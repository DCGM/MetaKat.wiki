The settings of DocAPI and of the worker that a MetaKat service may set. Every setting has a default, so a service sets
only the few in the [quick start](Deployment-guide) and changes the others when it needs to. The settings left out
here, such as connection pools, mail rate limits and subject templates, secret masking and the texts of error
messages, are listed with their defaults and descriptions in DocAPI's
[`.env_example`](https://github.com/DCGM/DocAPI/blob/v1.6.0/doc_api/.env_example) and the worker's
[`worker.env.example`](https://github.com/DCGM/MetaKat/blob/v1.2.0/metakat/worker/docapi/docker/worker.env.example).

## DocAPI

DocAPI reads its settings from the `.env` beside `compose.yml`. A changed setting takes effect after
`docker compose up -d`, and an invalid one stops DocAPI with an error in `docker compose logs doc-api`. The service
and its keys are set by:

<!-- pdf:caption DocAPI: the service and its keys -->
| Setting | Default | Meaning |
|---|---|---|
| `POSTGRES_PASSWORD` | none | The database password; Compose builds `DATABASE_URL` from it. |
| `KEY_PREFIX` | `doc-api` | The first part of every API key, which has the form `KEY_PREFIX.kid.secret`. |
| `ADMIN_KEY` | a test key | The administrator key, `<KEY_PREFIX>.<kid>.<secret>`, with letters, digits, `-` and `_` in `kid` and `secret`. Changing it and restarting replaces the stored one. |
| `HMAC_SECRET` | a test secret | A long random string keys are hashed with. Changing it invalidates every issued key. |
| `APP_BASE_URL` | `http://0.0.0.0:9999` | The public address of the service, used in the links of `/docs`. |
| `APP_URL_ROOT` | empty | `/subpath` when the service is served under a subpath of that address. |
| `SERVER_NAME` | `DocAPI` | The service's name, shown on `/docs`, in rejections of keys and in e-mails to clients. |
| `CONTACT_TO_GET_NEW_KEY` | an example | Who gives out keys: an e-mail, a URL or text, returned to clients whose key is rejected. |
| `ADMIN_SERVER_NAME` | `pc-doc-api-01` | The name of the machine in e-mails to administrators. |

Jobs are handled by:

<!-- pdf:caption DocAPI: jobs -->
| Setting | Default | Meaning |
|---|---|---|
| `JOB_TIMEOUT_SECONDS` | `0` | How long a worker holds a job before DocAPI gives it to another; `0` never. See [Job timeout](Deploying-DocAPI#job-timeout). |
| `JOB_TIMEOUT_GRACE_SECONDS` | `10` | Added to the timeout before the job is taken back. |
| `JOB_MAX_ATTEMPTS` | `3` | How often a job is tried before it ends `failed`. |
| `ALLOWED_IMAGE_EXTENSIONS` | empty, any | The image extensions DocAPI accepts. MetaKat reads `.jpg,.jpeg,.png,.tif,.tiff`. |
| `DELETE_JOB_INPUTS_ON_COMPLETION` | `false` | Delete the images, ALTO and metadata file of a finished job. |
| `INPUT_RETENTION_SECONDS` | `0` | How long after the job finished they are kept. |
| `DELETE_JOB_OUTPUTS` | `false` | Delete the result of a finished job. |
| `OUTPUT_RETENTION_SECONDS` | `604800` | How long after the job finished it is kept, 7 days by default. |

DocAPI sends two kinds of e-mail, each only when its mail server is set: `INTERNAL_MAIL_*` sends server errors and
reports of every finished job to the administrators, and `EXTERNAL_MAIL_*` sends each client a report of its finished
jobs, when its key has an `email` and `email_notifications` (see [Keys](Deploying-DocAPI#keys)). Both groups have the
same settings, except the receivers:

<!-- pdf:caption DocAPI: e-mail -->
| Setting | Default | Meaning |
|---|---|---|
| `*_MAIL_SERVER` | none | The SMTP server; without it, nothing is sent. |
| `*_MAIL_PORT` | `25` | Its port. |
| `*_MAIL_SECURITY` | `auto` | `ssl`, `starttls` or `none`; `auto` is `ssl` with a password, `none` without. |
| `*_MAIL_SENDER_MAIL` | none | The sender's address; required with a server. |
| `*_MAIL_USERNAME`, `*_MAIL_PASSWORD` | the sender, none | The login, if the server needs one. |
| `INTERNAL_MAIL_RECEIVER_MAILS` | empty | The administrators' addresses, separated by commas. |

The rest of the settings a service may change:

<!-- pdf:caption DocAPI: other settings -->
| Setting | Default | Meaning |
|---|---|---|
| `LOGGING_FILE_LEVEL`, `LOGGING_CONSOLE_LEVEL` | `INFO` | The detail of `logs/server.log` in the data directory and of `docker compose logs`. |
| `SHOW_SECTIONS` | `User, Worker, Admin, Monitor` | The endpoint groups `/docs` lists. A public service may show only `User`; the others still work. |
| `SHOW_PUT_PAGE` | `true` | Whether `/docs` lists the upload of PAGE XML, which MetaKat does not use. |
| `DATABASE_REQUIRE_MATCHING_SCHEMA`, `DATABASE_ALLOW_SCHEMA_UPDATE` | `true`, `false` | Switched for one start to migrate the database, see [Upgrading](Deploying-DocAPI#upgrading). |

## Worker

The worker reads its settings from `worker.env`, which Compose passes into the container. A changed setting takes
effect after `docker compose --env-file worker.env -f compose.worker.yml up -d`. Paths in the settings are paths inside
the container, where the data directory is `/data`. The deployment is set by:

<!-- pdf:caption Worker: the deployment -->
| Setting | Default | Meaning |
|---|---|---|
| `WORKER_IMAGE` | none | The worker image: `ghcr.io/dcgm/metakat-worker:<release>`, or `<release>-vllm` for the engines with a local Qwen model. |
| `API_URL` | `https://metakat.smart.lib.cas.cz` | The address of DocAPI, as the container reaches it. |
| `WORKER_DATA_DIR` | none | The data directory on the host. |
| `WORKER_KEY_PATH` | none | The file with the `worker` key on the host, mode `600`. |
| `WORKER_UID`, `WORKER_GID` | `10001` | The account the worker runs as, which must own the data directory and read the key. |
| `GPU_ID` | `0` | The GPU the worker gets: its index, its UUID or `all`. |
| `OPENROUTER_API_KEY_FILE` | none | The file with the OpenRouter key, for the `openai` engines, e.g. `/data/secrets/openrouter.key`. |

The work is set by:

<!-- pdf:caption Worker: the work -->
| Setting | Default | Meaning |
|---|---|---|
| `WORKER_IDENTITY` | the key's label | The worker's name in its e-mails and in DocAPI's logs. |
| `POLLING_INTERVAL` | `5` | Seconds between requests for a job while the queue is empty. |
| `CLEANUP_JOB_DIR` | `false` | Delete a job's directory once its result is uploaded; failed jobs are kept. |
| `CLEANUP_OLD_ENGINES` | `false` | Delete the previous package of an engine when a changed one is downloaded. |
| `STORE_METAKAT_PDF` | `false` | Also write the interactive PDF of the result, `result.pdf`, into the job's directory. |
| `STORE_MODS_OVERVIEW` | `false` | Also write all MODS records of the batch into one file, `metakat.mods.txt`. |
| `METAKAT_DEVICE` | `auto` | Where the detectors, the page-type model and the OCR run: `auto`, `cpu`, `cuda` or `cuda:<index>`. |
| `LOGGING_CONSOLE_LEVEL`, `LOGGING_FILE_LEVEL` | `INFO` | The detail of `docker compose logs` and of `logs/worker.log`. |
| `JOB_HISTORY_PATH` | none | A file in which the worker records every job it ran, for the statistics in its ALIVE e-mails. |

The local Qwen models of the `-vllm` image are run by:

<!-- pdf:caption Worker: local Qwen models -->
| Setting | Default | Meaning |
|---|---|---|
| `VLLM_GPU_MEMORY_UTILIZATION` | `0.85` | The share of the whole GPU vLLM takes while a stage runs. MetaKat's Qwen models need about 6 GB, so 0.3 of a 24 GB GPU is enough on a shared GPU. |
| `VLLM_GPU_WAIT_TIMEOUT` | `600` | Seconds to wait for that share to be free before the job fails. |
| `VLLM_STARTUP_TIMEOUT` | `900` | Seconds to wait for the model to load. |
| `VLLM_PORT` | `18100` | The local port of vLLM; two workers on the host network need two. |

The worker sends its own e-mails, only when `MAIL_SERVER` is set: FAILURE when it fails, DISCONNECTED and RECONNECTED
when it loses DocAPI, and a daily ALIVE report. They are set by:

<!-- pdf:caption Worker: e-mail -->
| Setting | Default | Meaning |
|---|---|---|
| `MAIL_SERVER`, `MAIL_PORT`, `MAIL_SECURITY` | none, `25`, `auto` | The SMTP server, as for DocAPI. |
| `MAIL_SENDER_MAIL`, `MAIL_RECEIVER_MAILS` | none | The sender and the receivers, separated by commas; required with a server. |
| `MAIL_USERNAME`, `MAIL_PASSWORD` | the sender, none | The login, if the server needs one. |
| `ALIVE_MAIL_INTERVAL_SECONDS` | `86400` | Seconds between the ALIVE reports; `0` sends none. |
