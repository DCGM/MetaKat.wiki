DocAPI is published as a Docker image, `ghcr.io/dcgm/doc-api`, built from [DCGM/DocAPI](https://github.com/DCGM/DocAPI)
for every release tag (`v1.5.0`, with the floating tags `v1.5`, `v1` and `latest`). It needs a PostgreSQL database and
a directory for its files. The reference setup is in the `doc_api/` directory of that repository:
[`compose.yml`](https://github.com/DCGM/DocAPI/blob/main/doc_api/compose.yml), the example settings
[`.env_example`](https://github.com/DCGM/DocAPI/blob/main/doc_api/.env_example),
[`.env_docs_example`](https://github.com/DCGM/DocAPI/blob/main/doc_api/.env_docs_example) and
[`.env_docker_example`](https://github.com/DCGM/DocAPI/blob/main/doc_api/.env_docker_example), and the
[`README.md`](https://github.com/DCGM/DocAPI/blob/main/doc_api/README.md) that explains them. This page walks through
them.

## Docker Compose

Create a directory for the deployment with a `compose.yml`:

```yaml
services:
  doc-api:
    image: ghcr.io/dcgm/doc-api:v1.5.0
    ports:
      - "9999:9999"
    volumes:
      - /srv/docapi/data:/app/doc_api_data
    env_file:
      - .env
    environment:
      DATABASE_URL: postgresql+asyncpg://${POSTGRES_USER:-postgres}:${POSTGRES_PASSWORD}@db:5432/${POSTGRES_DB}
    restart: unless-stopped
    depends_on:
      db:
        condition: service_healthy
    networks: [ doc_api_network ]

  db:
    image: postgres:16
    volumes:
      - /srv/docapi/db:/var/lib/postgresql/data/
    env_file:
      - .env
    environment:
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_USER: ${POSTGRES_USER:-postgres}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -q -d ${POSTGRES_DB:-postgres} -U ${POSTGRES_USER:-postgres}"]
      timeout: 45s
      interval: 5s
      retries: 20
    shm_size: 1g
    restart: unless-stopped
    networks: [ doc_api_network ]

networks:
  doc_api_network: {}
```

`/srv/docapi/data` receives everything DocAPI stores: uploaded images, ALTO and metadata files, results, artifacts,
engine packages and the server log (`logs/server.log`, rotated daily). Size it for the batches you expect, and choose
the host paths to suit your machine.

Compose fills the `${POSTGRES_*}` values from `.env`, and builds the server's `DATABASE_URL` from them, pointing at the
`db` service.

The reference `compose.yml` adds two optional pieces:

- a `db-backup` service (`prodrigestivill/postgres-backup-local`) with daily dumps kept for 7 days, 4 weeks and
  6 months;
- [Traefik](https://traefik.io/) labels to put DocAPI behind a reverse proxy with HTTPS instead of publishing port 9999.
  A public service should run behind HTTPS in some form, since every request carries an API key.

## The `.env` file

All settings live in one `.env` beside `compose.yml`, which all services read. Build it from the three example files of
the DocAPI repository:

```bash
cat .env_example .env_docs_example .env_docker_example > .env
```

- `.env_example` lists every server setting with its default.
- `.env_docs_example` holds the texts and examples of the `/docs` page. Leave it out to keep DocAPI's generic texts, or
  use [the MetaKat texts](#documentation-texts-for-metakat) instead.
- `.env_docker_example` holds the `POSTGRES_*` settings, which only Compose reads.

Change at least these values:

| Variable | Set it to |
|---|---|
| `POSTGRES_PASSWORD` | A database password. |
| `KEY_PREFIX` | The first part of every API key, e.g. `metakat`. Keys have the form `KEY_PREFIX.kid.secret`. |
| `ADMIN_KEY` | The administrator key, in the same form: `<KEY_PREFIX>.<kid>.<secret>`, where `kid` and `secret` contain only letters, digits, `-` and `_`. |
| `HMAC_SECRET` | A long random string. Changing it later invalidates every issued key. |
| `APP_BASE_URL` | The public address of the service, e.g. `https://metakat.example.org`. |
| `APP_URL_ROOT` | `/subpath` when the service is served under a subpath of that address, otherwise empty. |
| `SERVER_NAME`, `CONTACT_TO_GET_NEW_KEY` | Your service name and a contact; both are returned to clients whose key is rejected. |
| `JOB_TIMEOUT_SECONDS` | Longer than your longest batch takes to process, or 0; see [Job timeout](#job-timeout). |

One way to generate a key and a secret:

```bash
echo "metakat.$(openssl rand -hex 4).$(openssl rand -hex 20)"   # ADMIN_KEY
openssl rand -hex 32                                           # HMAC_SECRET
```

At startup DocAPI creates a key with the label `admin` from `ADMIN_KEY`, or updates the stored one when `ADMIN_KEY` has
changed, so changing the variable and restarting is also how the administrator key is replaced. All other keys are
created through the API, see [[DocAPI administration]].

The image runs with `PRODUCTION=true`. Do not override it: outside production mode DocAPI creates fixed test keys for
its test suite and reloads on code changes.

## Starting and checking

```bash
docker compose up -d
docker compose logs -f doc-api
```

On the first start DocAPI creates the database and its schema. An invalid setting, such as an unknown mail security
mode or a setting renamed in a newer version, stops it with an error in the log. Then check that the service answers
and accepts the administrator key:

```bash
curl -H "X-API-Key: $ADMIN_KEY" https://metakat.example.org/v1/me
```

The interactive API documentation is at `/docs`, e.g. <https://metakat.example.org/docs>.

## Job timeout

When a worker takes a job, the job is leased to it for `JOB_TIMEOUT_SECONDS`. A job still in `processing` after the
lease and a further `JOB_TIMEOUT_GRACE_SECONDS` is treated as abandoned: a check that runs every
`JOB_LEASE_CHECK_INTERVAL_SECONDS` queues it again, or marks it `failed` once it has used up its `JOB_MAX_ATTEMPTS`
(3 by default). A job that ended in `error` is queued again the same way. The default `JOB_TIMEOUT_SECONDS=0` turns the
expiry off: a leased job stays with its worker until the worker reports it done or failed, even if the worker stops.

The MetaKat worker does not extend its lease while it processes a batch. With a timeout, set `JOB_TIMEOUT_SECONDS` above
the time your longest batch takes, measured on your workers. Otherwise, with more than one worker, a long batch is
handed to a second worker while the first is still processing it, and the work is repeated.

## Upgrading

Read the release notes of every version between yours and the new one. Their "Breaking changes and upgrade notes"
section lists the settings to rename or add and says whether the database changes. For example, 1.4.0 renamed
`*_MAIL_FLOOD_LEVEL` to `*_MAIL_SEND_RECEIVER_LIMIT`; a setting under its old name stops the server at startup.

Then change the image tag in `compose.yml` and run `docker compose pull && docker compose up -d`.

When a new version changes the database schema, DocAPI refuses to start while `DATABASE_REQUIRE_MATCHING_SCHEMA=true`.
Stop the API, back up the database, and start once with `DATABASE_REQUIRE_MATCHING_SCHEMA=false` and
`DATABASE_ALLOW_SCHEMA_UPDATE=true` to migrate it; then set them back. The backup steps and the four database flags are
described in the DocAPI
[`README.md`](https://github.com/DCGM/DocAPI/blob/main/doc_api/README.md#database-compatibility-and-migrations).
DocAPI does not downgrade a schema.

## Other settings

The remaining variables in `.env_example` have working defaults and are described there:

| Variables | Purpose |
|---|---|
| `JOB_TIMEOUT_GRACE_SECONDS`, `JOB_MAX_ATTEMPTS` | Job retries, see [Job timeout](#job-timeout). |
| `DATABASE_REQUIRE_MATCHING_*`, `DATABASE_ALLOW_*_UPDATE` | Database compatibility checks and migrations, see [Upgrading](#upgrading). |
| `DELETE_JOB_*`, `*_RETENTION_SECONDS`, `OUTPUT_CLEANUP_TARGETS` | Delete the inputs and outputs of finished jobs after a time; off by default. |
| `ALLOWED_IMAGE_EXTENSIONS`, `REQUIRE_IMAGE_EXTENSION` | Which image names are accepted. MetaKat reads `.jpg`, `.jpeg`, `.png`, `.tif` and `.tiff`. |
| `RESULT_ZIP_VALIDATION`, `ARTIFACTS_ZIP_VALIDATION`, `ENGINE_FILES_ZIP_VALIDATION` | Reject uploaded result, artifact and engine archives that are not valid ZIP files. |
| `ALTO_VALIDATE_*`, `PAGE_VALIDATE_*` | Extra checks on uploaded ALTO and PAGE XML. Well-formed XML and decodable images are always required. |
| `INTERNAL_MAIL_*` | Error reports and job reports e-mailed to the administrators; without a server, nothing is sent. |
| `EXTERNAL_MAIL_*` | Job reports e-mailed to the owners of keys that have notifications turned on. |
| `SECRET_MASKING_*` | Hide API keys and passwords in engine settings, logs and e-mails shown to clients. |
| `MONITOR_*` | The monitor page: refresh rate, and the host name and addresses it shows. |
| `LOGGING_FILE_LEVEL`, `LOGGING_CONSOLE_LEVEL` | Log verbosity. |

### API documentation page

These variables decide what the service's `/docs` page shows:

| Variables | Purpose |
|---|---|
| `SHOW_SECTIONS` | Which endpoint groups `/docs` lists, from `User, Worker, Admin, Monitor`. A public service may show only `User`; the hidden endpoints still work. |
| `SHOW_GET_ENGINES`, `SHOW_PUT_IMAGE`, `SHOW_PUT_ALTO`, `SHOW_PUT_PAGE`, `SHOW_PUT_METADATA` | Leave out of `/docs` the endpoints your clients do not use (they still work); MetaKat uses images, ALTO and metadata, not PAGE XML. |
| `JOB_DEFINITION_*`, `META_JSON_*`, `RESULT_*` | Summary, description and examples shown for creating a job, uploading the metadata file and downloading the result. |

## Documentation texts for MetaKat

The `/docs` page of the MetaKat service at <https://metakat.smart.lib.cas.cz/docs> describes jobs, the metadata file
and the result in MetaKat's terms instead of DocAPI's generic ones, and links to this wiki for the details. To give
your own service the same page, set `SHOW_PUT_PAGE=false` and use the following texts instead of `.env_docs_example`
in your `.env`. A value in single quotes may span several lines and must not contain a single quote; the `*_EXAMPLES`
values are JSON. Adjust the engine names to the engines you register.

```bash
JOB_DEFINITION_SUMMARY=Create Job
JOB_DEFINITION_DESCRIPTION='Create a MetaKat job for one batch: the page images of one scanning run, in reading order. A batch may hold one document or many, e.g. a bound year of a journal or several volumes of a multipart work; MetaKat finds the boundaries itself.

List every image in `images` with a unique `name`, including its extension (`.jpg`, `.jpeg`, `.png`, `.tif`, `.tiff`), and its position in the batch, `order`. The order of the pages is `order`, not the file names.

Set `alto_required` to `true`: MetaKat reads the text from ALTO and does not run OCR itself, so a job without ALTO fails. Upload one ALTO file per image; it should describe that image.

Set `meta_json_required` to `true` only if you will upload a metadata file (a ProArc record, known values, or both); a metadata file is refused by a job created without it. PAGE XML is not used.

Each image can supply `image_url` and `alto_url` instead of an upload, for direct worker downloads. A required input needs either a URL or a normal upload; the job waits in `new` until all are there, then moves to `queued` by itself.

`engine_name`, and optionally `engine_version`, select the engine, e.g. `monograph`, `chapter` or `periodical`; `GET /v1/engines` lists them. Without it, the default engine is used.

Step by step: [Running jobs through DocAPI](https://github.com/DCGM/MetaKat/wiki/Running-jobs-through-DocAPI), input files: [Preparing input](https://github.com/DCGM/MetaKat/wiki/Preparing-input).'
JOB_DEFINITION_EXAMPLES='{
  "Book with chapters": {
    "summary": "Default",
    "description": "Three pages with ALTO and a metadata file, processed by the chapter engine.",
    "value": {"images": [{"name": "0001.jpg", "order": 0},
                         {"name": "0002.jpg", "order": 1},
                         {"name": "0003.jpg", "order": 2}],
              "alto_required": true, "meta_json_required": true,
              "engine_name": "chapter"}
  },
  "Without metadata": {
    "summary": "Images and ALTO only",
    "value": {"images": [{"name": "0001.jpg", "order": 0},
                         {"name": "0002.jpg", "order": 1}],
              "alto_required": true, "meta_json_required": false}
  },
  "Linked inputs": {
    "summary": "Image and ALTO supplied by URL",
    "value": {"images": [{"name": "0001.jpg", "order": 0,
                          "image_url": "https://files.example.org/0001.jpg",
                          "alto_url": "https://files.example.org/0001.xml"}],
              "alto_required": true}
  }
}'

# Metadata upload examples ----------------------------------------------------

META_JSON_SUMMARY=Upload Metadata JSON
META_JSON_DESCRIPTION='Upload the metadata file of a job: information MetaKat should start from. Send it as the JSON body with `Content-Type: application/json`; the job must be created with `meta_json_required: true`.

The file is an object with up to three keys, each optional; an absent key and `null` mean the same:

- `proarc_json`: the ProArc catalog record of the batch (its `packageInfo.json`), with the package `type` (`monograph` or `periodical`) and its `objects`, each with a `pid` (`uuid:...`), a `model` (`title`, `volume` or `unit`) and its MODS record as an XML string in `metadata`. MetaKat compares the title pages with it.
- `metakat_json`: supplied values, in the MetaKat JSON format of the result, each best naming its annotator as its `source`. Pages are matched to images through `page_to_image_mapping`; values marked `"annotated": true` are kept as supplied (page numbers and page types).
- `engine_config_override`: changes to the engine configuration for this job, for operators testing engine options.

Any other key makes the job fail. A plain ProArc record, without these keys, is also accepted as `proarc_json`. A ProArc record that cannot be read does not stop the job; it runs as if no record had been supplied.

Details: [The metadata file](https://github.com/DCGM/MetaKat/wiki/Running-jobs-through-DocAPI#the-metadata-file).'
META_JSON_EXAMPLES='{
  "SingleMonograph": {
    "summary": "ProArc record: single monograph",
    "value": {"proarc_json": {"type": "monograph", "objects": [
      {"pid": "uuid:11d0ac33-40c3-4c69-9423-37b5e7ff5c6a", "model": "volume",
       "metadata": "MODS XML metadata for single-volume monograph"}]}}
  },
  "MultipartMonograph": {
    "summary": "ProArc record: multipart monograph",
    "value": {"proarc_json": {"type": "monograph", "objects": [
      {"pid": "uuid:803cab7f-56f1-4c37-9cac-224cd7991cbf", "model": "title",
       "metadata": "MODS XML metadata for the monograph title"},
      {"pid": "uuid:2c4308f0-0b08-4015-9a87-9a13d39c9d77", "model": "volume",
       "metadata": "MODS XML metadata for volume 1"},
      {"pid": "uuid:acb2e195-4f62-4f3a-8ee4-53e3f5a86109", "model": "volume",
       "metadata": "MODS XML metadata for volume 2"}]}}
  },
  "Periodical": {
    "summary": "ProArc record: periodical",
    "value": {"proarc_json": {"type": "periodical", "objects": [
      {"pid": "uuid:f7d254f4-d417-4b9f-bb52-2e35ce7455fd", "model": "title",
       "metadata": "MODS XML metadata for the periodical title"},
      {"pid": "uuid:5b1ed7a3-4c7c-48f2-a2a3-8ff73e2dc2b1", "model": "volume",
       "metadata": "MODS XML metadata for volume 1 (2020)"},
      {"pid": "uuid:40e9d84c-b1a5-4f69-b88d-6fd2bb00ab5d", "model": "unit",
       "metadata": "MODS XML metadata for issue 1/2020"},
      {"pid": "uuid:fb1a2b5c-9c12-4c6a-98a7-9eacb775f0f2", "model": "unit",
       "metadata": "MODS XML metadata for issue 2/2020"},
      {"pid": "uuid:fd23192b-14fd-4e8b-91bd-89e2490f2f96", "model": "volume",
       "metadata": "MODS XML metadata for volume 2 (2021)"},
      {"pid": "uuid:985659fd-9a7a-4c42-947d-2b931cb98989", "model": "unit",
       "metadata": "MODS XML metadata for issue 1/2021"}]}}
  },
  "MetakatJson": {
    "summary": "MetaKat JSON: an annotated page and its source",
    "description": "A cataloguing department has checked that the first image is a title page with the page number 55 [58].",
    "value": {"metakat_json": {
      "batch_id": "5a7c9f0e-1b2d-4e3f-8a9b-0c1d2e3f4a5b",
      "sources": {"33333333-3333-4333-8333-333333333333": {
        "id": "33333333-3333-4333-8333-333333333333",
        "type": "organization", "role": "annotator", "name": "Cataloguing department"}},
      "elements": [
        {"type": "page", "id": "11111111-1111-4111-8111-111111111111",
         "batch_id": "5a7c9f0e-1b2d-4e3f-8a9b-0c1d2e3f4a5b", "batch_index": 0,
         "pageNumber": {"text": "55 [58]", "confidence": 1.0,
                        "id": "22222222-2222-4222-8222-222222222222", "annotated": true,
                        "source": "33333333-3333-4333-8333-333333333333"},
         "pageType": {"text": "titlePage", "confidence": 1.0, "annotated": true,
                      "source": "33333333-3333-4333-8333-333333333333"}}],
      "page_to_image_mapping": {"11111111-1111-4111-8111-111111111111": "0001.jpg"}}}
  }
}'

# Result download examples ----------------------------------------------------

RESULT_SUMMARY=Download Result
RESULT_DESCRIPTION='Download the result of a `done` job: a ZIP archive with

- `metakat.json`: the whole batch as a hierarchy of documents (titles, volumes, issues), their internal parts (chapters) and their pages. Bibliographic fields such as title, author, publisher, date and volume or issue number, page numbers and page types come with their confidence and the evidence they were read from.
- `mods/<id>.xml`: one MODS 3.8 record per title, volume, issue, chapter and page, with the fields that map to library records. `<id>` is the element id in `metakat.json`, which links the records into the hierarchy.

What each engine produces and the full format: [Output formats](https://github.com/DCGM/MetaKat/wiki/Output-formats).'
RESULT_EXAMPLE=(ZIP archive with metakat.json and mods/<id>.xml)
```

The `**Allowed roles:**` lines on the live page are added by DocAPI itself and are not part of these values.
