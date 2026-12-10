Before a job can run, its files are gathered in one directory. This page shows what that directory holds; the
sections after the overview give the details, needed only when something is unclear. How to send the directory is in
[[Running jobs through DocAPI]]: the [submission script that comes with MetaKat](Running-jobs-through-DocAPI#with-metakat-installed),
`python -m metakat.worker.docapi.submit_job batch/`, sends it as it is.

## The batch directory

One directory holds one batch, the pages of one scanning run, and becomes one job:

```text
batch/
├── 0001.jpg            the first page
├── 0001.xml            its ALTO: the text of the page and where each word is
├── 0002.jpg
├── 0002.xml
├── ...
├── 0412.jpg
├── 0412.xml
├── packageInfo.json    optional supplied metadata: the ProArc record of the batch
└── metakat.json        optional supplied metadata: a MetaKat JSON, e.g. annotated page numbers
```

- **One image per page.** Name the images so that they sort in the reading order of the scan, as the numbers above
  do; MetaKat processes the pages in that order.
- **One ALTO file per image**, under the image's name with `.xml`. MetaKat reads the text from it and does not run OCR.
  The images and ALTO files may also be kept apart, in `images/` and `alto/`.
- **Supplied metadata**, optional: the ProArc record of the batch, a MetaKat JSON with annotated values, or both. MetaKat reads the pages
  either way, and keeps what you supply alongside what it reads.

A batch holds one of:

- one or more single-volume monographs, unrelated to each other;
- one multipart monograph with its volumes;
- one periodical with its volumes and issues, such as a bound year of a journal.

MetaKat finds where each document begins. Keep the pages that belong together in one batch, so that MetaKat sees each
document from its cover to its last page.

## Images and ALTO

An image is a `.jpg`, `.jpeg`, `.png`, `.tif` or `.tiff` file; other files in the directory are not pages. Image names
must be unique within the batch.

Any ALTO producer works, including the ALTO files libraries already keep beside their scans. The ALTO must describe
the same page as its image, and the `WIDTH` and `HEIGHT` of its `Page` must give its size. MetaKat finds values by
laying the regions it detects on the image over the words of the ALTO. When the ALTO was made from a scan of another
resolution, the regions are first scaled by the ALTO size over the image size, and every box in the output is still in
pixels of the image. Scaling cannot fix an image cropped differently from the ALTO's scan: the worker's log warns when
the two sizes differ in shape by more than 1 %, and the regions may then cover the wrong words, so page numbers,
metadata and TOC entries are missed or read wrong. An ALTO `Page` without `WIDTH` and `HEIGHT` is taken as the size
of the image, also with a warning.

## Supplied metadata (optional)

Supplied metadata is what MetaKat starts from instead of the pages alone: a ProArc record, `packageInfo.json`, and a
MetaKat JSON, `metakat.json`. Both travel with the job in its [metadata file](Running-jobs-through-DocAPI#the-metadata-file).

### ProArc record

`packageInfo.json` is the ProArc record of the batch, as exported by [ProArc](https://github.com/proarc/proarc): the package
`type` (`monograph` or `periodical`) and its `objects`, each with its `pid` (`uuid:…`), its `model` and its MODS
record as an XML string in `metadata`. The record describes the batch, so it takes one of the three forms a batch can
have, with the objects listed in the order of the scan:

- **Single-volume monographs**: `"type": "monograph"`, one `volume` per monograph, and no `title`.
- **One multipart monograph**: `"type": "monograph"`, one `title` first, then a `volume` per part.
- **One periodical**: `"type": "periodical"`, at most one `title` first, then each `volume` followed by its issues,
  `unit`.

No other model is allowed: a `unit` in a monograph, or ProArc's other model names such as `periodicalitem`, make the
record unreadable. MetaKat does not yet check the order and the number of titles
([MetaKat#50](https://github.com/DCGM/MetaKat/issues/50)), so a record that breaks them builds a wrong hierarchy.

The examples are those of the API documentation, with the MODS shortened. Single-volume monographs, here one:

```json
{
  "type": "monograph",
  "objects": [
    {"pid": "uuid:11d0ac33-40c3-4c69-9423-37b5e7ff5c6a", "model": "volume",
     "metadata": "MODS XML metadata for single-volume monograph"}
  ]
}
```

One multipart monograph with two volumes:

```json
{
  "type": "monograph",
  "objects": [
    {"pid": "uuid:803cab7f-56f1-4c37-9cac-224cd7991cbf", "model": "title",
     "metadata": "MODS XML metadata for the monograph title"},
    {"pid": "uuid:2c4308f0-0b08-4015-9a87-9a13d39c9d77", "model": "volume",
     "metadata": "MODS XML metadata for volume 1"},
    {"pid": "uuid:acb2e195-4f62-4f3a-8ee4-53e3f5a86109", "model": "volume",
     "metadata": "MODS XML metadata for volume 2"}
  ]
}
```

One periodical with two volumes, 2020 and 2021, and their issues:

```json
{
  "type": "periodical",
  "objects": [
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
     "metadata": "MODS XML metadata for issue 1/2021"}
  ]
}
```

The record is taken as known: each object becomes a title, volume or issue in the result, with the object's `pid` as
its `id`, so that you can match the result back to your records, and with the catalog values marked as known.

- **Structure.** Each object belongs under the nearest object before it one level up. A level you supply is taken as complete: if the package holds three volumes, MetaKat divides the batch into
  exactly three volumes, in order, and gives each its pages.
- **Values.** The catalog values are kept, and what MetaKat reads on the title pages is added after them. The MODS
  records of the result carry the catalog values; what MetaKat read is kept in their provenance (see
  [[Output formats]]). When nothing MetaKat reads resembles a supplied title, it warns in the worker's log that the
  record may describe another scan, and keeps the record all the same.

The record is read on a best-effort basis: a record that cannot be read never stops a job. The job then runs as if no
record had been supplied, and the problem appears only in the worker's log. In particular:

- A record with a model the list above does not allow is ignored as a whole.
- Every `pid` must carry a valid UUID and appear once; otherwise the whole record is ignored.
- An object whose MODS cannot be parsed keeps its place in the hierarchy but contributes no catalog values.

### MetaKat JSON

`metakat.json` is a MetaKat JSON in the format of the result, holding values supplied from outside, typically
annotated by a person (see [[Output formats]]). Its pages are matched to the images of the batch through
`page_to_image_mapping`, which maps a page's `id` to its image name; each supplied page must carry the `batch_index` of
its image in the batch order. Images without a supplied page get a new one.

A value marked `"annotated": true` is kept exactly as supplied, whatever its confidence. Name who supplied it, too:
list the annotator once in `sources`, a person (`"type": "person"`) or a team (`"type": "organization"`) with
`"role": "annotator"`, and point each value to it with `source`. Here a cataloguing department has checked the number
and type of the first page:

```json
{
  "batch_id": "5a7c9f0e-1b2d-4e3f-8a9b-0c1d2e3f4a5b",
  "sources": {
    "33333333-3333-4333-8333-333333333333": {
      "id": "33333333-3333-4333-8333-333333333333",
      "type": "organization", "role": "annotator", "name": "Cataloguing department"
    }
  },
  "elements": [
    {
      "type": "page",
      "id": "11111111-1111-4111-8111-111111111111",
      "batch_id": "5a7c9f0e-1b2d-4e3f-8a9b-0c1d2e3f4a5b",
      "batch_index": 0,
      "pageNumber": {"text": "55 [58]", "confidence": 1.0, "id": "22222222-2222-4222-8222-222222222222",
                     "annotated": true, "source": "33333333-3333-4333-8333-333333333333"},
      "pageType": {"text": "titlePage", "confidence": 1.0, "annotated": true,
                   "source": "33333333-3333-4333-8333-333333333333"}
    }
  ],
  "page_to_image_mapping": {"11111111-1111-4111-8111-111111111111": "0001.jpg"}
}
```

The source travels with the values into the result: the MODS provenance records them as annotated by that source
(see [Sources and provenance](Exporters#sources-and-provenance)). A value without a source is still kept, but its
provenance names no one and records it as read, like MetaKat's own values, so it cannot be told apart from them.

Only explicit `true` protects a value; a missing flag, `null` or `false` does not. The flag says that the value comes
from outside and must be preserved; it does not by itself claim that a person checked it.

This protection applies to:

- **page numbers and page types**: when every page of the batch has an annotated value, MetaKat skips its own
  recognition for that field; otherwise it recognizes the rest and keeps the annotated values;
- **titles, volumes and issues**: supplied elements of these types are kept with their `id` and place in the hierarchy,
  exactly as a [ProArc record](#proarc-record) is, and MetaKat adds what it reads to them.

Chapters and articles supplied in the MetaKat JSON are not taken into account yet.
