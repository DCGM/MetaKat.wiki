DocAPI keeps the jobs, the keys and the engines. The [quick start](Deployment-guide#starting-docapi) runs it with its
database in Docker; this page covers what an administrator does with it afterwards. Its settings are listed in
[Settings reference](Settings-reference#docapi), and the image, `ghcr.io/dcgm/doc-api`, and the reference Compose
setup are in the [DocAPI repository](https://github.com/DCGM/DocAPI/tree/main/doc_api).

## Data and backups

DocAPI keeps everything it receives and sends in its data directory, `/srv/docapi/data` in the quick start: the
uploaded images, ALTO and metadata files, the results, the files of engines that have them, and its log, `logs/server.log`. Size it for
the batches you expect, or let DocAPI delete the files of finished jobs after a time with `DELETE_JOB_INPUTS_ON_COMPLETION`
and `DELETE_JOB_OUTPUTS`. The database in `/srv/docapi/db` holds the jobs and the keys; back it up, for example with the
`db-backup` service of the reference
[`compose.yml`](https://github.com/DCGM/DocAPI/blob/main/doc_api/compose.yml), which keeps daily dumps.

DocAPI serves plain HTTP. Put it behind a reverse proxy with HTTPS, since every request carries a key, and set
`APP_BASE_URL` to the address clients use.

## Keys

Every request carries a key in the `X-API-Key` header, and the key's role decides what it may do:

<!-- pdf:caption Key roles -->
| Role | May |
|---|---|
| `user` | Create jobs and read its own. Give one to every client. |
| `worker` | Take jobs and upload their results. Give one to every worker. |
| `readonly` | Read jobs and the monitor page, without creating any. |
| `manager` | Manage keys, engines and every job, within the normal job rules. |
| `admin` | Everything, including forcing a job's state. The `ADMIN_KEY` from `.env` is one. |

The administrator manages keys with these endpoints, where a key is named by its unique label:

<!-- pdf:caption Key management -->
| Endpoint | Does |
|---|---|
| `POST /v1/admin/keys` | Create a key with a `label`, a `role` and optionally an `email`. The answer carries the key, which is not shown again. |
| `GET /v1/admin/keys` | List the keys, with their role and when they were last used. |
| `PATCH /v1/admin/keys/{label}` | Change a key's `role`, `email` or `email_notifications`, or turn it off with `"active": false`. |
| `POST /v1/admin/keys/{label}/secret` | Replace a lost or leaked key with a new one; the old one stops working at once. |

A user key with an `email` and `"email_notifications": true` gets a report of each finished job by e-mail, when
`EXTERNAL_MAIL_*` is set up.

## Engines

The engine registry registers MetaKat's engines, as in the [quick start](Deployment-guide#registering-the-engines);
[[Engines and models]] lists them. A job runs the engine it names, or the default engine when it names none. The
administrator decides which engines clients get, with `PATCH /v1/admin/engines/{name}/{version}`:

- `"active": false` withdraws a version; only active versions run client jobs. Keep one active version of each name,
  since a client asks for the name only. The registry's `--activate` activates a new version and withdraws the others.
- `"default": true` makes a version the default, in place of the previous default.
- `"public": false` hides an engine from clients; workers still run it.

A new version is tried before clients get it: a job created with the administrator key may name an inactive version
with `engine_name` and `engine_version`. `GET /v1/engines` with that key lists every engine, active or not.

## Job timeout

By default a job stays with the worker that took it until the worker reports it done or failed, even if the worker
stops. With `JOB_TIMEOUT_SECONDS`, DocAPI takes a job back after that time and queues it again, up to
`JOB_MAX_ATTEMPTS` times. The MetaKat worker does not report while it processes a batch, so set the timeout above the
time your longest batch takes. Otherwise a long batch goes to a second worker while the first is still on it.

A job that ended `failed` can be queued again by hand with `PATCH /v1/jobs/{job_id}` and `{"state": "queued"}`, using
the administrator key.

## Updating

Read the release notes of every DocAPI version between yours and the new one: they list the settings to rename and say
whether the database changes. Then set the new image tag in `compose.yml` and run:

```bash
docker compose pull
docker compose up -d
```

A version that changes the database refuses to start until it is migrated: back the database up and start once with `DATABASE_REQUIRE_MATCHING_SCHEMA=false` and
`DATABASE_ALLOW_SCHEMA_UPDATE=true`, then remove the two settings again. DocAPI cannot go back to an older schema.
