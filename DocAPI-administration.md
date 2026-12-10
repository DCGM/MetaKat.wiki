The DocAPI endpoints for administrators and workers. Clients use neither group; their endpoints are in the
[[User guide]]. Every request carries a key in the `X-API-Key` header. The endpoints below need the `admin` key from
[[Deploying DocAPI]] unless said otherwise. The full request and response schemas are on the service's `/docs` page when
`SHOW_SECTIONS` includes `Admin` and `Worker`.

The examples use:

```bash
API=https://metakat.example.org
ADMIN_KEY=...   # the ADMIN_KEY from .env
```

## Keys

Keys are created and managed with these endpoints:

| Endpoint | Does |
|---|---|
| `POST /v1/admin/keys` | Create a key with a `label` and a `role`: `user`, `worker`, `readonly` or `admin`, and optionally an `email` for job reports. |
| `GET /v1/admin/keys` | List all keys, with their role, whether they are active and when they were last used. |
| `PATCH /v1/admin/keys/{label}` | Change a key's `label`, `role`, `email` or `email_notifications`, or deactivate it with `"active": false`. |
| `POST /v1/admin/keys/{label}/secret` | Issue a new secret for a key; the old one stops working at once. |

Each key is identified by its label, which must be unique. Give every client and every group of workers its own key, so
that a key can be deactivated or replaced without touching the others:

```bash
curl -X POST "$API/v1/admin/keys" -H "X-API-Key: $ADMIN_KEY" \
     -H "Content-Type: application/json" \
     -d '{"label": "worker-gpu-01", "role": "worker"}'
```

The response carries the complete key in `data.secret`, e.g. `metakat.Ab3dE7fG.…`. It is shown only this once; DocAPI
stores only a hash of it. A lost key cannot be recovered, only replaced with a new secret.

A client sees only the jobs created with its own key, and a worker only the jobs leased to it.

A user key can receive a report by e-mail when each of its jobs finishes. Set the key's `email` and
`"email_notifications": true`, when creating it or later:

```bash
curl -X PATCH "$API/v1/admin/keys/archive-client" -H "X-API-Key: $ADMIN_KEY" \
  -H "Content-Type: application/json" -d '{"email": "cataloguing@example.org", "email_notifications": true}'
```

The reports are sent only when the service has an outgoing mail server, `EXTERNAL_MAIL_*` in
[Deploying DocAPI](Deploying-DocAPI#other-settings).

## Engines

An engine is a `name` and a `version`, a pipeline configuration in `definition`, and a ZIP package of the model files the
configuration points to. How to put the configuration and the package together is in [[Engines and models]]. Engines are managed with these endpoints:

| Endpoint | Does |
|---|---|
| `POST /v1/admin/engines` | Register an engine: `name`, `version`, `description`, `definition`, `default`, `active`. |
| `PUT /v1/admin/engines/{name}/{version}/files` | Upload the engine package (`multipart/form-data`, field `file`), or replace it. |
| `PATCH /v1/admin/engines/{name}/{version}` | Change any of the fields above. |
| `GET /v1/engines?show_definition=true` | With the admin key: all engines, including inactive ones, with their definitions. |

```bash
curl -X POST "$API/v1/admin/engines" -H "X-API-Key: $ADMIN_KEY" \
     -H "Content-Type: application/json" \
     -d "{\"name\": \"monograph\", \"version\": \"v1.7.0\",
          \"description\": \"Page numbers, page types, bibliographic metadata and chapters\",
          \"definition\": $(cat engine_config.json),
          \"default\": true}"

curl -X PUT "$API/v1/admin/engines/monograph/v1.7.0/files" -H "X-API-Key: $ADMIN_KEY" \
     -F "file=@monograph-v1.7.0.zip"
```

A job that names no engine runs the **default** one, provided it is active. Only one engine is the default: making an
engine the default removes the mark from the previous one. A client selects another engine by `engine_name` when it
creates the job, and gets an active engine of that name. Clients cannot ask for a version, so keep **one active version
per name**; with several, which of them a job gets is not defined.

An engine with `"active": false` is no longer given to client jobs. The admin key can still name it: a job created
with the admin key may give `engine_name` and `engine_version` and runs exactly that version, active or not. This is the
way to try a new version on a few batches before making it active.

Register a changed configuration as a new version rather than editing an existing one, and deactivate the old one, so
that a result can always be traced to the configuration that produced it: each job records the engine name and version
it ran, and MetaKat writes them into the `engine` field of its MetaKat JSON.

Uploading a package again for the same version replaces it. Workers notice the new upload time and download the package
again before their next job with that engine.

## Jobs

An administrator can reach every job, whoever created it, with these endpoints:

| Endpoint | Does |
|---|---|
| `PATCH /v1/admin/jobs/{job_id}` | Force a job's `state`, `progress`, `previous_attempts` and other fields, e.g. to send a `failed` job back to `queued`. Only for repairs: it bypasses the normal state rules. |
| `GET /v1/admin/jobs/{job_id}/artifacts` | Download the artifacts ZIP a worker uploaded beside the result. The MetaKat worker uploads none. |
| `PUT /debug/jobs/{job_id}/start` | Queue a job in `new` state by hand. Jobs are queued automatically once their files are uploaded, so this is rarely needed. Not listed on `/docs`. |

## Worker endpoints

Workers use these through the [DocAPI worker library](https://github.com/DCGM/DocAPI/tree/main/doc_worker), which the
MetaKat worker is built on; they matter only if you write a worker of your own. All need a `worker` key, and all but the
first only for a job currently leased to that key. They are:

| Endpoint | Does |
|---|---|
| `POST /v1/jobs/lease` | Take the next queued job. Answers with the job ID and the lease expiry, or with an empty-queue response. |
| `PATCH /v1/jobs/{job_id}/lease` | Extend the lease by `JOB_TIMEOUT_SECONDS`. |
| `DELETE /v1/jobs/{job_id}/lease` | Give the job back to the queue. |
| `GET /v1/jobs/{job_id}` | The job, with its images, engine and engine definition. |
| `GET /v1/engines/{engine_id}/files` | Download the engine package. |
| `GET /v1/jobs/{job_id}/images/{image_id}/files/image`, `.../files/alto`, `.../files/page` | Download a page's image, ALTO or PAGE XML. |
| `GET /v1/jobs/{job_id}/files/metadata` | Download the job's metadata file. |
| `PATCH /v1/jobs/{job_id}` | Report progress and logs (this also extends the lease), or finish the job as `done` or `error`. |
| `POST /v1/jobs/{job_id}/result`, `POST /v1/jobs/{job_id}/artifacts` | Upload the result ZIP and an optional artifacts ZIP. |
