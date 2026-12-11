How to run a job against the MetaKat API, request by request. The steps follow the interactive documentation at
<https://metakat.smart.lib.cas.cz/docs>: each names its endpoint as the documentation does, and the examples are the
ones offered there, so each request can also be tried from that page. What goes into the files is in
[[Preparing input]]; to send a prepared batch directory in one command, use a [ready-made client](#ready-made-clients).

The examples use `curl` and two shell variables:

```bash
API=https://metakat.smart.lib.cas.cz
KEY=<your API key>
```

## Create the job

**Who am I?** (`GET /v1/me`, optional) checks the key and returns its label and role:

```bash
curl -H "X-API-Key: $KEY" "$API/v1/me"
```

**Get Engines** (`GET /v1/engines`, optional) lists the engines you can choose from. Without a choice, the job runs on
the default engine:

```bash
curl -H "X-API-Key: $KEY" "$API/v1/engines"
```

**Create Job** (`POST /v1/jobs`) lists every image of the batch with a unique `name`, including its extension, and
its position in the batch, `order`: the pages are processed in this order, not in the order of the file names.
`alto_required` must be `true`, as MetaKat needs ALTO for every page. `meta_json_required` is `true` only if you will
upload a [metadata file](#the-metadata-file); a job created without it refuses one. `engine_name`, and optionally
`engine_version`, select the engine. The documentation's default example, *Book with chapters*:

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

Its two other examples differ only in the body. *Images and ALTO only* sets `"meta_json_required": false` and names no
engine. *Image and ALTO supplied by URL* gives each image an `image_url` and an `alto_url`, from which the worker
downloads the files itself; they are then not uploaded:

```json
{
  "images": [
    {"name": "0001.jpg", "order": 0,
     "image_url": "https://files.example.org/0001.jpg", "alto_url": "https://files.example.org/0001.xml"}
  ],
  "alto_required": true
}
```

For a real batch, generate the body from the batch directory, here from its JPEG files in the order of their names,
which must then sort in page order:

```bash
ls batch | grep '\.jpg$' | jq -R . | jq -s '{images: [to_entries[] | {name: .value, order: .key}],
    alto_required: true, meta_json_required: true, engine_name: "chapter"}' > job.json
curl -X POST "$API/v1/jobs" -H "X-API-Key: $KEY" -H "Content-Type: application/json" -d @job.json
```

The new job's ID is `data.id` in the response; the job is in state `new`:

```bash
JOB=<data.id from the response>
```

## Upload the files

**Upload IMAGE** and **Upload ALTO XML** take each image and its ALTO file under the image's name, as a multipart form
field `file`:

```bash
curl -X PUT "$API/v1/jobs/$JOB/images/0001.jpg/files/image" -H "X-API-Key: $KEY" \
     -F "file=@batch/0001.jpg"
curl -X PUT "$API/v1/jobs/$JOB/images/0001.jpg/files/alto" -H "X-API-Key: $KEY" \
     -F "file=@batch/0001.xml"
# ... the same for every image ...
```

### The metadata file

Build the metadata file from the [batch directory](Preparing-input#the-batch-directory): put its `packageInfo.json`,
the [ProArc record](Preparing-input#proarc-record), under the key `proarc_json`, and its `metakat.json`, the supplied
[MetaKat JSON](Preparing-input#metakat-json), under `metakat_json`:

```bash
jq -n --slurpfile p batch/packageInfo.json --slurpfile m batch/metakat.json \
   '{proarc_json: $p[0], metakat_json: $m[0]}' > meta.json
```

Leave out the key of a file the batch does not have, together with its `--slurpfile`; an absent key and a `null` one
mean the same: nothing is supplied. A third key, `engine_config_override`, changes the engine's configuration for this
job; it is meant for operators testing engine options, so leave it out unless you were told which option to change.
Any other key makes the job fail. A file that is a plain ProArc record, with none of the three keys, is also accepted
and read as `proarc_json`.

**Upload Metadata JSON** then takes `meta.json` as the JSON body, if the job was created with
`"meta_json_required": true`:

```bash
curl -X PUT "$API/v1/jobs/$JOB/files/metadata" -H "X-API-Key: $KEY" -H "Content-Type: application/json" \
     --data-binary @meta.json
```

Uploading a file again replaces it, as long as the job is still `new`. When the last required file has arrived, the
job moves to `queued` by itself.

## Wait for the result

**Get Job** (`GET /v1/jobs/{job_id}`) returns the job. Poll it every few seconds or minutes, depending on the batch
size:

```bash
curl -H "X-API-Key: $KEY" "$API/v1/jobs/$JOB"
```

`data.state` is the job's state, one of:

<!-- pdf:caption Job states -->
| State | Meaning | Final |
|---|---|---|
| `new` | Created, waiting for its files. | no |
| `queued` | Complete, waiting to be processed. Jobs are processed in the order they were created. | no |
| `processing` | Being processed. | no |
| `error` | The last attempt failed; the job is retried automatically. | no |
| `done` | Finished; the result can be downloaded. | yes |
| `failed` | Every attempt failed; there is no result. | yes |
| `cancelled` | Cancelled by you; there is no result. | yes |

A job may go from `processing` back to `queued`, and from `error` back to `queued`, before it ends. Neither is a reason
to give up on it: wait for `done` or `failed`. MetaKat does not report intermediate progress: `data.progress` is 0 until
the job is finished and 1 afterwards. When the job ends, `data.final_log_user` sums it up: for a `done` job the
engine, the worker, the input and output counts and the documents found, for a `failed` one a short message.

**Download Result** (`GET /v1/jobs/{job_id}/result`) returns the result, a ZIP archive described in
[[Output formats]], once the state is `done`:

```bash
curl -H "X-API-Key: $KEY" -o result.zip "$API/v1/jobs/$JOB/result"
```

**Update Job** (`PATCH /v1/jobs/{job_id}`) cancels a job that is not finished yet (`new`, `queued`, `processing` or
`error`):

```bash
curl -X PATCH "$API/v1/jobs/$JOB" -H "X-API-Key: $KEY" -H "Content-Type: application/json" \
     -d '{"state": "cancelled"}'
```

**Get Jobs** (`GET /v1/jobs`) lists your jobs, newest first. Its query parameters filter them: `state`, repeated for
several states, `engine_name` and `engine_version`, and `from_created_date` or `from_finished_date` for the jobs
created or finished since a time; `limit` and `offset` page through them, and `sort_by` and `sort_order` sort them.

## Responses

Every response is a JSON envelope: `status` (the HTTP status), `code` (a machine-readable result such as
`JOB_CREATED`), `detail` (a human-readable message) and, where there is something to return, `data`. Only the result
download returns a ZIP file instead. The codes you will meet most often, and what they mean:

<!-- pdf:caption Response codes -->
| When | Status and `code` | What it means |
|---|---|---|
| Any request | `401 API_KEY_MISSING`, `401 API_KEY_INVALID` | The `X-API-Key` header is missing, or the key is not valid. |
| Accessing a job | `403 API_KEY_FORBIDDEN_FOR_JOB`, `404 JOB_NOT_FOUND` | The job belongs to another key, or does not exist. |
| Creating a job | `404 ENGINE_NOT_FOUND`, `409 ENGINE_INACTIVE` | The named engine (or version) does not exist, or is switched off. |
| Uploading | `200 IMAGE_REUPLOADED` (and likewise for ALTO and metadata) | The file replaced one uploaded before. |
| Uploading | `415 IMAGE_INVALID` | The file could not be read as an image. |
| Uploading | `409 META_JSON_NOT_REQUIRED` | The job was created without `meta_json_required`, so it takes no metadata file. |
| Uploading | `409 JOB_NOT_IN_NEW` | The job is no longer `new`: files can be added only before it is queued. |
| Downloading the result | `425 JOB_RESULT_NOT_READY` | The job is not finished yet; `details.state` gives its state. Try again later. |
| Downloading the result | `409 JOB_FAILED`, `409 JOB_CANCELLED` | The job ended without a result. |
| Downloading the result | `410 JOB_RESULT_GONE` | The job finished, but its result is no longer stored on the server. |
| Any request | `422 REQUEST_VALIDATION_ERROR` | The request does not match the API: `details` says which part. |

A job can be `done` and still have used less input than you sent: an unreadable ProArc record, for example, is skipped
rather than failing the job (see [[Preparing input]]).

## Ready-made clients

Two command-line clients run the whole sequence: they create the job, upload every image with its ALTO file and the
metadata file, wait, and download and unpack the result.

### With MetaKat installed

MetaKat's submission script, `submit_job`, needs MetaKat with the DocAPI client, installed from a clone of the
[MetaKat repository](https://github.com/DCGM/MetaKat) at the release the service's workers run, such as the one from
[Registering the engines](Deployment-guide#registering-the-engines), and takes a [batch directory](Preparing-input#the-batch-directory)
as it is:

```bash
pip install -e . "doc-api[client] @ git+https://github.com/DCGM/DocAPI.git"
mkdir -p ~/.config/metakat && printf '%s\n' "$KEY" > ~/.config/metakat/docapi_key
chmod 600 ~/.config/metakat/docapi_key

export DOCAPI_URL=https://metakat.smart.lib.cas.cz
python -m metakat.worker.docapi.submit_job batch/ --engine monograph \
  --api-key-file ~/.config/metakat/docapi_key --result-dir result/
```

- The batch holds the page images and their ALTO files, side by side or in `images/` and `alto/`.
- A `metakat.json` and a ProArc `packageInfo.json` in the batch directory are sent with the job as its metadata file,
  together with the file `--engine-config-override` names. You do not write the metadata file yourself.
- The key comes from `--api-key-file` or `DOCAPI_API_KEY`, never from the command line.
- Without `--engine`, the server's default engine runs. Without `--result-dir`, the job is only submitted.

### Without MetaKat

The DocAPI repository has a client of its own, which needs only DocAPI installed and the metadata file written by hand:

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
- The key is taken only from the command line, where other users of the machine can see it; on a shared machine
  use `submit_job`.

