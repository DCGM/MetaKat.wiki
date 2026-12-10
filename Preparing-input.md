A job needs one batch of page images, each with the ALTO file of its text, and may come with one metadata file
saying what is already known about the batch: a ProArc catalogue record, or values a person has checked. This page
describes what belongs in a batch, what the images and ALTO files must meet, and the format of the metadata file. How
to send them is in [[Running jobs through DocAPI]].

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

The **order** of the pages is the order in which you list the images, not their file names. Image names must be
unique within the batch and must carry their extension. An ALTO file belongs to a named image, so it needs no
particular file name.

### ALTO

MetaKat reads the text, and the position of every word, from ALTO; it does not run OCR itself. Any ALTO producer works,
including the ALTO files libraries already keep beside their scans. The ALTO must describe its image: the
`WIDTH` and `HEIGHT` of its `Page` must be the size of the image. MetaKat finds values by laying the regions it detects
on the image over the words of the ALTO, and it does not yet rescale them when the two sizes differ
([MetaKat#48](https://github.com/DCGM/MetaKat/issues/48)): it only records a warning in the worker's log, and the
regions then cover the wrong words, so page numbers, metadata and TOC entries are missed or read wrong.

## The metadata file (optional)

One JSON file per batch can carry information MetaKat should start from. It is an object with up to three keys, each
optional:

| Key | Content |
|---|---|
| `proarc_json` | A ProArc catalog record of the batch, see [ProArc record](#proarc-record). |
| `metakat_json` | A MetaKat JSON with values already known, see [Known values](#known-values). |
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

The record is taken as known: each object becomes a title, volume or issue in the result, with the object's `pid` as
its `id`, so that you can match the result back to your records, and with the catalog values marked as known.

- **Structure.** List the objects in the order of the scan; each belongs under the nearest object before it one level
  up. A level you supply is taken as complete: if the package holds three volumes, MetaKat divides the batch into
  exactly three volumes, in order, and gives each its pages.
- **Values.** The catalog values are kept, and what MetaKat reads on the title pages is added after them. The MODS
  records of the result carry the catalog values; what MetaKat read is kept in their provenance (see
  [[Output formats]]). When nothing MetaKat reads resembles a supplied title, it warns in the worker's log that the
  record may describe another scan, and keeps the record all the same.

The `type` and `model` of an object decide what it becomes:

| `type` | `model` | Becomes |
|---|---|---|
| `monograph` | `volume` | a monograph; with a `title` before it, a part of that multipart monograph |
| `monograph` | `title` | the title of a multipart monograph |
| `periodical` | `title`, `volume`, `unit` | the periodical's title, its volumes, and its issues |

The record is read on a best-effort basis: a record that cannot be read never stops a job. The job then runs as if no
record had been supplied, and the problem appears only in the worker's log. In particular:

- `model` must be one of those above for the package `type`. A record using ProArc's other model names (such as
  `periodicalitem`), or a `unit` in a monograph package, is ignored as a whole.
- Every `pid` must carry a valid UUID and appear once; otherwise the whole record is ignored.
- An object whose MODS cannot be parsed keeps its place in the hierarchy but contributes no catalog values.

### Known values

Values that are already known, typically checked by a person, can be supplied in `metakat_json`, a MetaKat JSON in the
format of the result (see [[Output formats]]). Its pages are matched to the images of the batch through
`page_to_image_mapping`, which maps a page's `id` to its image name; each supplied page must carry the `batch_index` of
its image in the batch order. Images without a supplied page get a new one.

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

This protection applies to:

- **page numbers and page types**: when every page of the batch has an annotated value, MetaKat skips its own
  recognition for that field; otherwise it recognizes the rest and keeps the annotated values;
- **titles, volumes and issues**: supplied elements of these types are kept with their `id` and place in the hierarchy,
  exactly as a [ProArc record](#proarc-record) is, and MetaKat adds what it reads to them.

Chapters and articles supplied in the MetaKat JSON are not taken into account yet.
