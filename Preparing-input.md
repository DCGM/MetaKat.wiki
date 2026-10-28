What MetaKat needs for one job, and the formats of the files.

## The batch

A job processes one **batch**: the ordered page images of one scanning run. A batch may hold one document or many, for
example a bound year of a journal with all its issues, or several volumes of a multipart work; MetaKat finds the
boundaries itself. Keep in one batch the pages that belong together, in reading order, so that MetaKat can see a
document from its cover to its last page.

Each page consists of:

| File | Required | Notes |
|---|---|---|
| Page image | yes | One image per page. Extensions `.jpg`, `.jpeg`, `.png`, `.tif`, `.tiff`. |
| ALTO XML | yes | The OCR of the same page, one file per image. |

The **order** of the pages is the `order` you give each image when you create the job, not the file names. Image
names must be unique within the job and must carry their extension. An ALTO file is uploaded for a named image, so it
needs no particular file name.

### ALTO

MetaKat reads the text, and the position of every word, from ALTO; it does not run OCR itself. Any ALTO producer works,
including the ALTO files libraries already keep beside their scans. The ALTO must describe the uploaded image: the
`WIDTH` and `HEIGHT` of its `Page` should be the size of the image. When they differ, MetaKat records a warning in the
worker's log, and the positions of the text may not match the image.

## The metadata file (optional)

One JSON file per job can carry information MetaKat should start from. It is uploaded to
`PUT /v1/jobs/{job_id}/files/metadata`, which the API names "Upload ProARC JSON". The file is an object with up to three
keys, each optional:

```json
{
  "proarc_json": { "type": "monograph", "objects": [ ... ] },
  "metakat_json": { "batch_id": "...", "elements": [ ... ] },
  "engine_config_override": null
}
```

| Key | Content |
|---|---|
| `proarc_json` | A ProArc catalog record of the batch, see [ProArc record](#proarc-record). |
| `metakat_json` | A MetaKat JSON with values already known, see [Known values](#known-values). |
| `engine_config_override` | Changes to the engine's configuration for this job. Meant for operators testing engine options; leave it out unless you were told which option to change. |

An absent key and a `null` one mean the same: nothing is supplied. Any other key makes the job fail. A file that is a
plain ProArc record, with none of the three keys, is also accepted and read as `proarc_json`.

### ProArc record

The ProArc record is the `packageInfo.json` exported by [ProArc](https://github.com/proarc/proarc): the package
`type` (`monograph` or `periodical`) and its `objects`, each with its `pid` (`uuid:…`), its `model` and its MODS
record as an XML string in `metadata`.

```json
{
  "type": "periodical",
  "objects": [
    {"pid": "uuid:f7d254f4-d417-4b9f-bb52-2e35ce7455fd", "model": "title",  "metadata": "<mods:mods ...>...</mods:mods>"},
    {"pid": "uuid:5b1ed7a3-4c7c-48f2-a2a3-8ff73e2dc2b1", "model": "volume", "metadata": "<mods:mods ...>...</mods:mods>"},
    {"pid": "uuid:40e9d84c-b1a5-4f69-b88d-6fd2bb00ab5d", "model": "unit",   "metadata": "<mods:mods ...>...</mods:mods>"}
  ]
}
```

MetaKat compares what it reads on the title pages with the catalog record. A record describing exactly one volume is
taken as certain about the structure: the batch is then treated as that one volume.

The record is read on a best-effort basis: a record that cannot be read never stops a job. The job then runs as if no
record had been supplied, and the problem appears only in the worker's log. In particular:

- `model` must be `title`, `volume` or `unit`. A record using other model names (such as `monograph`,
  `periodicalvolume`, `periodicalitem`) is currently ignored as a whole.
- Every `pid` must carry a valid UUID; one invalid `pid` makes the whole record ignored.
- An object whose MODS cannot be parsed keeps its place in the hierarchy but contributes no catalog values.

### Known values

Values that are already known, typically checked by a person, can be supplied in `metakat_json`, a MetaKat JSON in the
format of the result (see [[MetaKatIO reference]]). Its pages are matched to the uploaded images through
`page_to_image_mapping`, which maps a page's `id` to its image name; each supplied page must carry the `batch_index` of
its image in the job order. Images without a supplied page get a new one.

A value marked `"annotated": true` is kept exactly as supplied, whatever its confidence:

```json
{
  "type": "page",
  "id": "11111111-1111-4111-8111-111111111111",
  "batch_id": "5a7c9f0e-1b2d-4e3f-8a9b-0c1d2e3f4a5b",
  "batch_index": 0,
  "pageNumber": {"text": "55 [58]", "confidence": 1.0,
                 "id": "22222222-2222-4222-8222-222222222222", "annotated": true},
  "pageType": {"text": "titlePage", "confidence": 1.0, "annotated": true}
}
```

Only explicit `true` protects a value; a missing flag, `null` or `false` does not. The flag says that the value comes
from outside and must be preserved; it does not by itself claim that a person checked it.

At present this protection is applied to **page numbers and page types** only. When every page of the batch has an
annotated value, MetaKat skips its own recognition for that field; otherwise it recognizes the rest and keeps the
annotated values. Supplying values of other fields is accepted, but they are not yet guaranteed to survive processing.
