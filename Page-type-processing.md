<!-- summarizes: metakat/page_type/README.md @ 377fe1b -->

Page-type processing decides, for every page of a batch, what kind of page it is, whether it is a left, right or
single page, and whether a new document starts on it. The document starts split the batch into its bottom-level
documents, such as books and periodical issues, which all later stages work with. The stage writes `pageType`,
`side` and `startsDocument` into each `MetakatPage`.

This page explains how the stage works and what decides its results. The model files, feature contracts and all
engine options are in the [page-type README](https://github.com/DCGM/MetaKat/blob/main/metakat/page_type/README.md).

- [What the stage does](#what-the-stage-does)
- [Engine: context classification (`page_type_core_engine_context`)](#engine-context-classification-page_type_core_engine_context)
- [Engine: ViT (`page_type_core_engine_vit`)](#engine-vit-page_type_core_engine_vit)
- [Writing the result](#writing-the-result)
- [Supplying known values](#supplying-known-values)
- [Configuration](#configuration)
- [Limitations](#limitations)

## What the stage does

The stage receives the whole batch at once, in scan order, because a page is much easier to classify in context. A
page following a title page and preceding a table of contents is probably not a cover. An issue's first page usually
follows the previous issue's back matter.

Page types follow the NDK description rules: `titlePage`, `tableOfContents`, `frontCover`, `backCover`, `blank`,
`index`, `normalPage` and others. A page's side is `left`, `right` or `singlePage`.

It runs after the [preliminary page-number pass](Page-number-processing#two-passes-around-the-page-type-stage) and
uses the page numbers found there as one of its inputs. Its results are then used by the final page-number pass, the
[bibliographic stage](Bibliographic-processing), which builds one document per detected start, and the
[TOC stage](TOC-processing), which reads the pages typed `tableOfContents`.

Two core engines are available. The context engine predicts all three outputs. The ViT engine predicts only the page
type and derives the document starts from the sequence of page types.

## Engine: context classification (`page_type_core_engine_context`)

This is the main engine. It describes each page by four kinds of features:

| Feature | Source |
|---|---|
| Image | DINOv2 image embedding of the whole page |
| Text | mmBERT embedding of the page's OCR text |
| Layout statistics | Statistics of the text and layout in the ALTO, such as amount of text, line lengths and block positions |
| Pagination | The page number from the preliminary pass: its magnitude, parity and numeral system |

A BERT-style model then reads the sequence of pages and predicts, for every page, its type and side. For every pair
of adjacent pages, it predicts whether a new document starts between them. Each prediction comes with a confidence.

Missing inputs are allowed: a page without OCR or without an image keeps its place in the sequence, and the model
uses what remains. Page numbers supplied as bracketed (inferred) values are ignored, because they are not printed
evidence.

Long batches are processed in overlapping windows of 512 pages. Predictions in the overlaps are merged with more
weight given to the window in which a page lies near the centre. The document starts are taken directly from the
model.

The model is trained in a separate repository (`classification-with-context`) and exported into a self-contained
file that MetaKat loads together with the two encoders.

## Engine: ViT (`page_type_core_engine_vit`)

The older engine classifies each page image independently with a Vision Transformer. It predicts only the page
type: no side, and no document starts of its own.

Document starts are derived from the page types by a separate resolver. It finds the most likely split of the batch
into documents, each with opening pages (covers, title page), content and closing pages (back cover, end sheets).
Unconfident page types carry little weight. Cutting a document after its opening pages, or just before its closing
pages, is penalized. The weights of this policy are configurable under `boundary_policy`.

## Writing the result

The bind engine `page_type_bind_engine_base`:

- passes all pages to the core in batch order, including pages with missing images or OCR;
- writes the page type, side and document start of every page with its confidence;
- sets the first page of the batch as a document start with confidence 1.0, because it starts the first document by
  definition;
- never changes values marked `annotated: true`.

Unlike the page-number stage, the binder does not compare confidences: a new prediction replaces an existing value
unless that value is annotated.

## Supplying known values

Known page types can be supplied with `annotated: true`. They are kept, and the core is skipped when all pages have
one.

Known document boundaries can be supplied the same way, as `startsDocument` with `annotated: true`. In that case
**every** page must have a value, including `false` on pages that do not start a document, otherwise the batch is
rejected. The context model then receives the boundaries as an input, which also improves its page types and sides.

## Configuration

```json
"page_type": {
  "core": {
    "name": "page_type_core_engine_context",
    "checkpoint_path": "page_type/core/context.pt",
    "image_checkpoint_path": "page_type/core/dino/exported_last.pt",
    "text_model_dir": "page_type/core/mmbert"
  },
  "bind": { "name": "page_type_bind_engine_base" }
}
```

The context engine needs the exported model and the two encoders. The window size, overlap and merging policy are
stored in the model file and can be overridden. For the ViT engine, `model_dir` names a Hugging Face image
classifier, and `labels` maps the model's labels to page types.

## Limitations

- Confidences are model scores, not calibrated probabilities.
- The context model's results depend on page numbers from the preliminary pass. Without them it still works, but
  loses one signal.
- The ViT engine's boundary weights are initial values that still need tuning on development data.
- Side is not yet protected by `annotated: true`.
