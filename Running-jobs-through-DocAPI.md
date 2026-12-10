How to run a job against the MetaKat API, request by request. The complete API reference, with every parameter and
response, is the interactive documentation at <https://metakat.smart.lib.cas.cz/docs>; this page shows the path you
will normally take and the states and responses you will normally meet. For what to put in the files, see
[[Preparing input]].

## Requests step by step

The examples use `curl` and two shell variables:

```bash
API=https://metakat.smart.lib.cas.cz
KEY=<your API key>
```

Every response is a JSON envelope: `status` (the HTTP status), `code` (a machine-readable result such as
`JOB_CREATED`), `detail` (a human-readable message) and, where there is something to return, `data`. Only the result
download returns a ZIP file instead.

**1. Check the key** (optional). Returns the key's label and role.

```bash
curl -H "X-API-Key: $KEY" "$API/v1/me"
```

**2. Choose an engine** (optional). Without one, the job runs on the default engine.

```bash
curl -H "X-API-Key: $KEY" "$API/v1/engines"
```

**3. Create the job.** List every image with a unique `name` and its position in the batch, `order`. Set
`alto_required` to `true`: MetaKat needs ALTO for every page. Set `meta_json_required` to `true` only if you will upload
a metadata file; a metadata file is refused by a job created without it. `engine_name`, and optionally
`engine_version`, select the engine.

```bash
curl -X POST "$API/v1/jobs" -H "X-API-Key: $KEY" -H "Content-Type: application/json" -d '{
  "images": [
    {"name": "0001.jpg", "order": 0},
    {"name": "0002.jpg", "order": 1},
    {"name": "0003.jpg", "order": 2}
  ],
  "alto_required": true,
  "meta_json_required": true,
  "engine_name": "chapter"
}'
```

The new job's ID is `data.id` in the response; the job is in state `new`.

```bash
JOB=<data.id from the response>
```

**4. Upload the files.** Each image and its ALTO file are uploaded under the image's name, as a multipart form field
`file`. The [metadata file](#the-metadata-file) is sent as the JSON body.

```bash
curl -X PUT "$API/v1/jobs/$JOB/images/0001.jpg/files/image" -H "X-API-Key: $KEY" -F "file=@batch/0001.jpg"
curl -X PUT "$API/v1/jobs/$JOB/images/0001.jpg/files/alto"  -H "X-API-Key: $KEY" -F "file=@batch/0001.xml"
# ... the same for every image ...

curl -X PUT "$API/v1/jobs/$JOB/files/metadata" -H "X-API-Key: $KEY" -H "Content-Type: application/json" \
     --data-binary @meta.json
```

Uploading a file again replaces it, as long as the job is still `new`. When the last required file has arrived, the
job moves to `queued` by itself.

**5. Wait for the result.** Poll the job every few seconds or minutes, depending on the batch size:

```bash
curl -H "X-API-Key: $KEY" "$API/v1/jobs/$JOB"
```

`data.state` is the [job state](#job-states). MetaKat does not report intermediate progress: `data.progress` is 0
until the job is finished and 1 afterwards. When a job fails, `data.log_user` carries a short message.

**6. Download the result** once the state is `done`:

```bash
curl -H "X-API-Key: $KEY" -o result.zip "$API/v1/jobs/$JOB/result"
```

The archive is described in [[Output formats]].

**Cancelling.** A job that is not finished yet (`new`, `queued`, `processing` or `error`) can be cancelled:

```bash
curl -X PATCH "$API/v1/jobs/$JOB" -H "X-API-Key: $KEY" -H "Content-Type: application/json" -d '{"state": "cancelled"}'
```

`GET /v1/jobs` lists your jobs and can filter them by state, engine and date.

## The metadata file

A job takes one metadata file, built from what the [batch directory](Preparing-input#the-batch-directory) holds beside
its pages. It is a JSON object with up to three keys, each optional:

| Key | Content |
|---|---|
| `proarc_json` | The batch's `packageInfo.json`, its [ProArc record](Preparing-input#proarc-record). |
| `metakat_json` | The batch's `metakat.json`, its [known values](Preparing-input#known-values). |
| `engine_config_override` | Changes to the engine's configuration for this job. Meant for operators testing engine options; leave it out unless you were told which option to change. |

For example:

```json
{
  "proarc_json": { "type": "monograph", "objects": [ ... ] },
  "metakat_json": { "batch_id": "...", "elements": [ ... ] },
  "engine_config_override": null
}
```

An absent key and a `null` one mean the same: nothing is supplied. Any other key makes the job fail. A file that is a
plain ProArc record, with none of the three keys, is also accepted and read as `proarc_json`. `submit_job`
([below](#with-metakat-installed)) builds the file itself.

## Job states

A job passes through these states:

```mermaid
stateDiagram-v2
    [*] --> new: job created
    new --> queued: all required files uploaded
    queued --> processing: a worker takes the job
    processing --> done
    processing --> error: the attempt failed
    error --> queued: retried automatically
    error --> failed: no attempts left
    new --> cancelled
    queued --> cancelled
    processing --> cancelled
    error --> cancelled
    done --> [*]
    failed --> [*]
    cancelled --> [*]
```

What each state means, and whether it is final:

| State | Meaning | Final |
|---|---|---|
| `new` | Created, waiting for its files. | no |
| `queued` | Complete, waiting for a free worker. Jobs are taken in the order they were created. | no |
| `processing` | A worker is processing the job. | no |
| `error` | The last attempt failed. The job is queued again automatically, up to a number of attempts set by the operators (3 by default). | no |
| `done` | Finished; the result can be downloaded. | yes |
| `failed` | Every attempt failed; there is no result. | yes |
| `cancelled` | Cancelled by you; there is no result. | yes |

A job that stays in `processing` longer than a time limit set by the operators, for example because its worker
stopped, is also put back into the queue, and counts as an attempt. `error` is therefore not a reason to give up on a job: wait for `done` or `failed`.

## Responses you are likely to meet

The answers you will meet most often, and what they mean:

| When | Status and `code` | What it means |
|---|---|---|
| Any request | `401 API_KEY_MISSING`, `401 API_KEY_INVALID` | The `X-API-Key` header is missing, or the key is not valid. |
| Accessing a job | `403 API_KEY_FORBIDDEN_FOR_JOB`, `404 JOB_NOT_FOUND` | The job belongs to another key, or does not exist. |
| Creating a job | `404 ENGINE_NOT_FOUND`, `409 ENGINE_INACTIVE` | The named engine (or version) does not exist, or is switched off. |
| Uploading | `200 IMAGE_REUPLOADED` (and likewise for ALTO and metadata) | The file replaced one uploaded before. |
| Uploading | `415 IMAGE_INVALID` | The file could not be read as an image. |
| Uploading | `409 JOB_NOT_IN_NEW` | The job is no longer `new`: files can be added only before it is queued. |
| Downloading the result | `425 JOB_RESULT_NOT_READY` | The job is not finished yet; `details.state` gives its state. Try again later. |
| Downloading the result | `409 JOB_FAILED`, `409 JOB_CANCELLED` | The job ended without a result. |
| Downloading the result | `410 JOB_RESULT_GONE` | The job finished, but its result is no longer stored on the server. |
| Any request | `422 REQUEST_VALIDATION_ERROR` | The request does not match the API: `details` says which part. |

A job can be `done` and still have used less input than you sent: an unreadable ProArc record, for example, is skipped
rather than failing the job (see [[Preparing input]]).

## A ready-made client

The DocAPI repository includes a command-line client that runs the whole sequence: it creates the job, uploads every
image with its ALTO file and the metadata file, waits, and downloads and unpacks the result.

```bash
pip install "doc-api[client] @ git+https://github.com/DCGM/DocAPI.git"

python -m doc_client.dummy_client \
  --api-url https://metakat.smart.lib.cas.cz \
  --api-key "$KEY" \
  --images-dir batch \
  --alto-dir batch \
  --meta-file meta.json \
  --engine-name chapter \
  --result-dir result
```

- The page order is the natural order of the image file names (`2.jpg` before `10.jpg`).
- Each image's ALTO file is the file of the same name with the extension `.xml` in `--alto-dir`.
- `--meta-file`, the [metadata file](#the-metadata-file) written from the batch's JSON files, and `--engine-name` are
  optional.
- Without `--result-dir`, the client only submits the job and does not wait for it.

### With MetaKat installed

MetaKat has its own client, `submit_job`, which takes a batch directory as it is:

```bash
export DOCAPI_URL=https://metakat.smart.lib.cas.cz
python -m metakat.worker.docapi.submit_job BATCH_DIR --engine monograph \
  --api-key-file ~/.config/metakat/docapi_key --result-dir RESULT_DIR
```

- The batch holds the page images and their ALTO files, side by side or in `images/` and `alto/`.
- A `metakat.json` and a ProArc `packageInfo.json` in the batch directory are sent with the job as its metadata file,
  together with the file `--engine-config-override` names. You do not write the metadata file yourself.
- The key comes from `--api-key-file` or `DOCAPI_API_KEY`, never from the command line.
- Without `--engine`, the server's default engine runs. Without `--result-dir`, the job is only submitted.
