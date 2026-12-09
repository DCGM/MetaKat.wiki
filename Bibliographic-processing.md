<!-- summarizes: metakat/biblio/README.md @ 377fe1b -->

Bibliographic processing reads the title pages of each document and builds the document hierarchy: the monographs,
the parts of a multipart monograph and their common title, or the issues of a periodical with their volumes and the
periodical's title. It writes `MetakatTitle`, `MetakatVolume`, `MetakatIssue` and `MetakatSupplement` elements with
their bibliographic fields, and attaches every page to its document.

This page explains how the stage works and what decides its results. The result model, every rule and all engine
options are in the [bibliographic README](https://github.com/DCGM/MetaKat/blob/main/metakat/biblio/README.md).

- [What the stage does](#what-the-stage-does)
- [Reading title pages](#reading-title-pages)
- [Engine: YOLO + ALTO](#engine-yolo--alto)
- [Engine: vision-language model](#engine-vision-language-model)
- [Building the hierarchy](#building-the-hierarchy)
- [Using a ProArc record](#using-a-proarc-record)
- [Configuration](#configuration)
- [Known limitations](#known-limitations)

## What the stage does

The stage runs after [page-type processing](Page-type-processing), whose document starts split the batch into
bottom-level documents, and before [TOC processing](TOC-processing), which works inside those documents.

It is split into two engines with a clear boundary:

1. The **core** engine reads what is printed on the title pages: titles, part numbers, names with their roles,
   imprints, series and, for periodicals, the volume and issue numbering. It groups the values into the
   statements they form, such as one title, one imprint or one person, and gives each value its page, position and
   confidence.
2. The **bind** engine decides what those readings describe: which document each reading names, what kind of scan
   it is, how the documents bind into volumes and a title, and where a document actually holds two parts or issues.

## Reading title pages

The core does not read whole documents. It reads **spans**: runs of consecutive pages classified as `titlePage`,
such as a half-title followed by a title page, or a lone title page. A document may have none, one or several spans.
Each span is read as one record, because its pages together describe one document.

Every value read keeps its provenance: the page, the bounding box of its words, their ALTO IDs and a confidence.
Values that belong together are grouped, so that a publisher stays with its place and date, and a person with their
role and affiliation. The groups become single MODS elements on export.

Two families of core engines are available, each in a monograph and a periodical variant.

## Engine: YOLO + ALTO

`biblio_core_engine_yolo_monograph` and `biblio_core_engine_yolo_periodical` use a YOLO detector trained on title
pages of books or of periodicals. It finds regions such as title, subtitle, author, publisher, place and date of
publication, series, or volume and issue number. Their text is taken from the ALTO.

A detector cannot tell which values belong together, so the engine groups only what one page shows: one title, one
imprint and one manufacture statement per page, each name as its own person. Where a field holds one value and
several are detected, the most confident wins.

## Engine: vision-language model

`biblio_core_engine_vlm_prompts_monograph` and `biblio_core_engine_vlm_prompts_periodical` send the images and OCR
text of a span to a vision-language model in one request. They use prompts and an output schema developed for
book or periodical title pages. The model returns a structured record. It reads more than the detector does: name
types, terms of address, life dates, affiliations, parallel titles, supplements, and which statements belong
together.

The model returns text, not positions. Each value is therefore located afterwards among the ALTO words of the span,
which gives it a page, a bounding box and ALTO IDs. A value the model read differently from the OCR keeps only the
span's first page, without a box.

The model can run behind an API, such as OpenAI, OpenRouter or any compatible endpoint, or locally through vLLM
with model files shipped in the engine. See [Shared components](Shared-components#vision-language-model-client).

## Building the hierarchy

Two bind engines exist, because a batch holds either monographs or one periodical, never both:

| A batch holds | Bind engine | Documents become | Above them |
|---|---|---|---|
| One or several unrelated monographs | `biblio_bind_engine_monograph` | One `monograph` volume each | Nothing |
| One multipart monograph | `biblio_bind_engine_monograph` | Its parts, `multipart` volumes | One title of the whole work |
| One periodical | `biblio_bind_engine_periodical` | Its issues | Its volumes, in scan order, under one periodical title |

The binder works as follows:

- **One unit per document.** Each document is named by its strongest span, the one whose title page and title are
  read most confidently. A document without a readable title stays unnamed.
- **Monographs or a multipart work.** The scan is a multipart monograph when at least half of the named documents
  read a part number or name, or the ISBN of a whole set. One stray part number therefore does not turn a batch of
  unrelated books into a multipart work.
- **Missed boundaries.** Consecutive parts of one work, or consecutive issues, often look like one document to the
  page-type stage. When a document holds a second confidently read title page, at least ten pages after the first
  or describing a different issue, a new document is started there. Half-titles and series title pages never split
  a document.
- **Volumes of a periodical.** Issues are grouped into volumes by the volume number and year they read. A new volume
  starts only when an issue disagrees with the current volume on everything both of them read.
- **The title.** A periodical's title is the title most of its issues agree on. Outliers such as a misread title or a
  heading are outvoted. A multipart work takes its title from its most confidently read part, and the names,
  imprint and series that more than half of the parts share.
- **Supplements.** A title page that the VLM recognizes as a supplement's, such as a map, an atlas or a periodical
  supplement, becomes a `MetakatSupplement` with its own title and numbering.
- **Pages.** Every page is attached to its document. The page the document's title was read from is marked as its
  representative page.

The page-type stage's boundaries are kept. The only boundaries the binder adds are the missed ones described above.
With `multipart_boundaries: binder`, the monograph binder instead decides the parts of a multipart work alone, from
the title pages it reads.

## Using a ProArc record

When the batch is one document and comes with a ProArc catalog record of exactly one volume, the record helps decide
which group of neighbouring title pages describes the book. The group whose readings the record corroborates best,
with the title first, is chosen and becomes the single volume, with the record's identifier.

The record never supplies values. Every field written is a reading from the scan, with its own confidence and
position, also when the record disagrees with it. How the record is read is described in
[Input parsing](Input-parsing).

## Configuration

```json
"biblio": {
  "core": {
    "name": "biblio_core_engine_yolo_monograph",
    "model_path": "biblio/core/model.pt"
  },
  "bind": { "name": "biblio_bind_engine_monograph" }
}
```

Use a monograph core with the monograph binder, and a periodical core with the periodical binder. The YOLO engines
map the detector's labels under `labels`. The VLM engines configure their model under `vlm`. The binders have no
thresholds to configure; their only option is the monograph binder's `multipart_boundaries` (`page_type` or
`binder`).

## Known limitations

- A batch mixing kinds, such as monographs with a multipart work, or two periodicals, is bound as one kind, and
  two works share one title.
- A misclassified cover before a second issue or part may stay with the previous document.
- Only a ProArc record with exactly one volume is used. Other records are ignored.
- The YOLO detectors read fewer fields than the VLM engines, and no released configuration maps detector labels to
  the periodical volume number and year.
