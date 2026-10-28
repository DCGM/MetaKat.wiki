DocAPI is published as a Docker image, `ghcr.io/dcgm/doc-api`, built from [DCGM/DocAPI](https://github.com/DCGM/DocAPI)
for every release tag (`v1.1.1`, with the floating tags `v1.1`, `v1` and `latest`). It needs a PostgreSQL database and
a directory for its files. The reference setup is the
[`doc_api/compose.yml`](https://github.com/DCGM/DocAPI/blob/main/doc_api/compose.yml) and
[`doc_api/.env_example`](https://github.com/DCGM/DocAPI/blob/main/doc_api/.env_example) in that repository; this page
walks through them.

## Docker Compose

Create a directory for the deployment with a `compose.yml`:

```yaml
services:
  doc-api:
    image: ghcr.io/dcgm/doc-api:v1.1.1
    ports:
      - "9999:9999"
    volumes:
      - /srv/docapi/data:/app/doc_api_data
    env_file:
      - .env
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

The reference `compose.yml` adds two optional pieces:

- a `db-backup` service (`prodrigestivill/postgres-backup-local`) with daily dumps kept for 7 days, 4 weeks and
  6 months;
- [Traefik](https://traefik.io/) labels to put DocAPI behind a reverse proxy with HTTPS instead of publishing port 9999.
  A public service should run behind HTTPS in some form, since every request carries an API key.

The reference file also sets `JOB_DEFINITION_*`, `META_JSON_*` and `RESULT_*` variables. They only change the texts and
examples shown on the `/docs` page, so you can describe your own engines and metadata there; see
[API documentation page](#api-documentation-page) and the values of the MetaKat service in
[Documentation texts for MetaKat](#documentation-texts-for-metakat).

## The `.env` file

Copy [`.env_example`](https://github.com/DCGM/DocAPI/blob/main/doc_api/.env_example) beside `compose.yml` as `.env`.
Both services read it. Change at least these values:

| Variable | Set it to |
|---|---|
| `POSTGRES_PASSWORD` | A database password. `DATABASE_URL` is assembled from the `POSTGRES_*` values and the host `db`, the database service. |
| `KEY_PREFIX` | The first part of every API key, e.g. `metakat`. Keys have the form `KEY_PREFIX.kid.secret`. |
| `ADMIN_KEY` | The administrator key, in the same form: `<KEY_PREFIX>.<kid>.<secret>`, where `kid` and `secret` contain only letters, digits, `-` and `_`. |
| `HMAC_SECRET` | A long random string. |
| `APP_BASE_URL` | The public address of the service, e.g. `https://metakat.example.org`. |
| `APP_URL_ROOT` | `/subpath` when the service is served under a subpath of that address, otherwise empty. |
| `SERVER_NAME`, `CONTACT_TO_GET_NEW_KEY` | Your service name and a contact; both are returned to clients whose key is rejected. |
| `JOB_TIMEOUT_SECONDS` | Longer than your longest batch takes to process; see [Job timeout](#job-timeout). |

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

On the first start DocAPI creates the database and its schema. Then check that the service answers and accepts the
administrator key:

```bash
curl -H "X-API-Key: $ADMIN_KEY" https://metakat.example.org/v1/me
```

The interactive API documentation is at `/docs`, e.g. <https://metakat.example.org/docs>.

## Job timeout

When a worker takes a job, the job is leased to it for `JOB_TIMEOUT_SECONDS` (300 by default). A job still in
`processing` after the lease and a further `JOB_TIMEOUT_GRACE_SECONDS` is treated as abandoned: the next time any worker
asks for work, it is queued again, or marked `failed` once it has used up its `JOB_MAX_ATTEMPTS` (3 by default). A job
that ended in `error` is queued again the same way.

The MetaKat worker does not extend its lease while it processes a batch. Set `JOB_TIMEOUT_SECONDS` above the time your
longest batch takes, measured on your workers. Otherwise, with more than one worker, a long batch is handed to a second
worker while the first is still processing it, and the work is repeated.

## Upgrading

Change the image tag in `compose.yml`, then `docker compose pull && docker compose up -d`. When a new version changes
the database schema, DocAPI refuses to start with "Database schema is out of date and DATABASE_ALLOW_UPDATE=False". Back
up the database, start once with `DATABASE_ALLOW_UPDATE=true` in `.env` to migrate it, and set it back to `false`.
(The image itself defines a `DATABASE_ALLOW_UPGRADE` variable, which DocAPI does not read; the setting that counts is
`DATABASE_ALLOW_UPDATE`.)

## Other settings

The remaining variables in `.env_example` have working defaults:

| Variables | Purpose |
|---|---|
| `JOB_TIMEOUT_GRACE_SECONDS`, `JOB_MAX_ATTEMPTS` | Job retries, see [Job timeout](#job-timeout). |
| `RESULT_ZIP_VALIDATION`, `ARTIFACTS_ZIP_VALIDATION`, `ENGINE_FILES_ZIP_VALIDATION` | Reject uploaded result, artifact and engine archives that are not valid ZIP files. |
| `ALTO_VALIDATE_*`, `PAGE_VALIDATE_*` | Extra checks on uploaded ALTO and PAGE XML. Well-formed XML and decodable images are always required. |
| `INTERNAL_MAIL_*` | Error reports e-mailed to the administrators; unset, nothing is sent. |
| `LOGGING_FILE_LEVEL`, `LOGGING_CONSOLE_LEVEL` | Log verbosity. |
| `DATABASE_FORCE` | Skip creating and migrating the database and assume it is ready. |

### API documentation page

| Variables | Purpose |
|---|---|
| `SHOW_SECTIONS` | Which endpoint groups `/docs` lists, from `User, Worker, Admin`. A public service usually shows only `User`; the hidden endpoints still work. |
| `SHOW_PUT_IMAGE`, `SHOW_PUT_ALTO`, `SHOW_PUT_PAGE`, `SHOW_PUT_METADATA` | Leave out of `/docs` the upload endpoints your workers do not use (they still work); MetaKat uses images, ALTO and metadata, not PAGE XML. |
| `JOB_DEFINITION_*`, `META_JSON_*`, `RESULT_*` | Summary, description and examples shown for creating a job, uploading the metadata file and downloading the result. |

## Documentation texts for MetaKat

The `/docs` page of the MetaKat service at <https://metakat.smart.lib.cas.cz/docs> describes jobs, the metadata file
and the result in MetaKat's terms instead of DocAPI's generic ones. To give your own service the same page, set in
`.env`:

```bash
SHOW_SECTIONS="User, Admin"
SHOW_PUT_PAGE=false
```

and add these variables to the `doc-api` service of `compose.yml`, beside `env_file`. They are multi-line, which is why
they sit in `compose.yml` rather than in `.env`. The `*_EXAMPLES` values are JSON.

```yaml
services:
  doc-api:
    environment:
      JOB_DEFINITION_SUMMARY: |
        Create Job
      JOB_DEFINITION_DESCRIPTION: |
        Create a new job with the specified images and options.

        The job definition must include a list of `images`, each with a unique `name` and `order`.

        If ALTO XML and ProARC JSON files are required, the respective flags `alto_required`,
        `meta_json_required` must be set to `true`.

        The images must have specified extensions (e.g., `.jpg`, `.png`) in their names.
      JOB_DEFINITION_EXAMPLES: |
        {
          "IMAGE job": {
            "summary": "Default",
            "description": "Simple job with two images.",
            "value": {
              "images": [
                {
                  "name": "image0.jpg",
                  "order": 0
                },
                {
                  "name": "image1.jpg",
                  "order": 1
                }
              ],
              "meta_json_required": false,
              "alto_required": false
            }
          }
        }
      META_JSON_SUMMARY: |
        Upload ProARC JSON
      META_JSON_DESCRIPTION: |
        Upload the ProARC JSON for a job.
      META_JSON_EXAMPLES: |
        {
          "SingleMonograph": {
            "summary": "Single monograph",
            "value": {
              "type": "monograph",
              "objects": [
                {
                  "pid": "uuid:11d0ac33-40c3-4c69-9423-37b5e7ff5c6a",
                  "model": "volume",
                  "metadata": "MODS XML metadata for single-volume monograph"
                }
              ]
            }
          },
          "MultipartMonograph": {
            "summary": "Multipart monograph",
            "value": {
              "type": "monograph",
              "objects": [
                {
                  "pid": "uuid:803cab7f-56f1-4c37-9cac-224cd7991cbf",
                  "model": "title",
                  "metadata": "MODS XML metadata for the monograph title"
                },
                {
                  "pid": "uuid:2c4308f0-0b08-4015-9a87-9a13d39c9d77",
                  "model": "volume",
                  "metadata": "MODS XML metadata for volume 1"
                },
                {
                  "pid": "uuid:acb2e195-4f62-4f3a-8ee4-53e3f5a86109",
                  "model": "volume",
                  "metadata": "MODS XML metadata for volume 2"
                }
              ]
            }
          },
          "Periodical": {
            "summary": "Periodical",
            "value": {
              "type": "periodical",
              "objects": [
                {
                  "pid": "uuid:f7d254f4-d417-4b9f-bb52-2e35ce7455fd",
                  "model": "title",
                  "metadata": "MODS XML metadata for the periodical title"
                },
                {
                  "pid": "uuid:5b1ed7a3-4c7c-48f2-a2a3-8ff73e2dc2b1",
                  "model": "volume",
                  "metadata": "MODS XML metadata for volume 1 (2020)"
                },
                {
                  "pid": "uuid:40e9d84c-b1a5-4f69-b88d-6fd2bb00ab5d",
                  "model": "unit",
                  "metadata": "MODS XML metadata for issue 1/2020"
                },
                {
                  "pid": "uuid:fb1a2b5c-9c12-4c6a-98a7-9eacb775f0f2",
                  "model": "unit",
                  "metadata": "MODS XML metadata for issue 2/2020"
                },
                {
                  "pid": "uuid:c1762fd9-9b1e-4ee3-bc5f-7e4cf4f9a76b",
                  "model": "volume",
                  "metadata": "MODS XML metadata for volume 2 (2021)"
                },
                {
                  "pid": "uuid:e9c56aa2-54d9-4e2f-b19b-2e9658c058a9",
                  "model": "unit",
                  "metadata": "MODS XML metadata for issue 1/2021"
                }
              ]
            }
          }
        }
      RESULT_SUMMARY: |
        Download MetaKat JSON
      RESULT_DESCRIPTION: |
        Download the result ZIP archive with a single file metakat.json.

        Metakat JSON [documentation](https://docs.google.com/document/d/1Uykam-HV7cmiWf2_Ct5eZ3INlOgpAwMIyvtJUX-EhDk/edit?usp=sharing), [schema](https://drive.google.com/file/d/18hxPafmylLpIu6WI4AdKT7MVh9ADIMdJ/view?usp=sharing), and [Pydantic](https://drive.google.com/file/d/1ScqdxQRyVH_CsYBojd2EEFZAD6ptnyi7/view?usp=sharing).
      RESULT_EXAMPLE: |
        The ZIP archive with metakat.json
```

These are the texts the service runs with now. Some of them describe MetaKat as it was before the current version, so
correct them when you deploy it:

- the metadata file is described as a plain ProArc JSON. It is still accepted, but the current format is the object
  with `proarc_json`, `metakat_json` and `engine_config_override` described in [[Preparing input]];
- the result is described as a ZIP with `metakat.json` only. It also holds `mods/`, one MODS record per title, volume,
  issue, chapter and page, see [[Output formats]];
- the links in `RESULT_DESCRIPTION` lead to older documents of the format; [[Output formats]] and
  [[MetaKatIO reference]] describe the current one;
- the example job has `alto_required` set to `false`, while MetaKat fails every job without ALTO.

The `**Allowed roles:**` lines on the live page are added by DocAPI itself and are not part of these values.
