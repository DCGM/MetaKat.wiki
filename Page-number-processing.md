<!-- summarizes: metakat/page_number/README.md @ bb4fa8f -->

Page-number processing reads the page number printed on each page and works out the pagination of every document in
the batch, including pages that carry no number. It writes the result to `MetakatPage.pageNumber`. It is the first
stage of the pipeline, and it runs a second time after the page-type stage.

This page explains how the stage works and what decides its results. The data models, every rule and threshold and
all engine options are in the [page-number README](https://github.com/DCGM/MetaKat/blob/main/metakat/page_number/README.md).

- [What the stage does](#what-the-stage-does)
- [Engine: YOLO + ALTO (`page_number_core_engine_yolo`)](#engine-yolo--alto-page_number_core_engine_yolo)
- [Document postprocessing](#document-postprocessing)
- [NDK pagination](#ndk-pagination)
- [Two passes around the page-type stage](#two-passes-around-the-page-type-stage)
- [Writing the result](#writing-the-result)
- [Configuration](#configuration)
- [Limitations](#limitations)

## What the stage does

A *physical* page number is the number printed on a page. It is different from the page references printed in a
table of contents, which are handled by [TOC processing](TOC-processing).

The stage works in three steps:

1. **Detection.** A detector finds the page number on every page, and its text is read and parsed.
2. **Document postprocessing.** The readings of the whole batch are checked against each other: where page numbers
   are usually printed, and whether the numbers form a sequence. Misread numbers are corrected, missed ones are
   recovered, and each reading gets a review confidence.
3. **NDK pagination.** Pages without a printed number receive the label a cataloguer would assign under the NDK
   description rules, such as `[1]`, `[12a]` or a plain `12` in a gap.

Like the other stages, it is split into a **core** engine, which does all the analysis, and a **bind** engine,
which writes the result into `MetakatIO`.

Numbers supplied with `annotated: true` are authoritative. The stage never changes them, and skips the analysis
entirely when every page already has one. In a partly annotated batch, the annotated pages still serve as context
for the others.

## Engine: YOLO + ALTO (`page_number_core_engine_yolo`)

A YOLO detector finds page-number regions on each page image. Their text is taken from one of two sources:

- **Shared line OCR**, when available: the detected region is read directly from the scan. This also works when the
  ALTO missed the number. See [Shared components](Shared-components#line-ocr).
- **ALTO**: otherwise, the ALTO words inside the region are used.

A parser extracts one Arabic or Roman numeral from the text, ignoring decoration such as `– 12 –`. When a page has
more than one candidate, the one closest to the top or bottom edge of the page wins, weighed against the detector's
confidence.

## Document postprocessing

Single-page detection makes mistakes: a year in a running head is read as a page number, a number is misread, a faint
number is missed. Postprocessing corrects these using the whole document.

**Numbering chunks.** A batch can contain several books or issues. The batch is first split wherever the numbering
clearly restarts, changes from Roman to Arabic, or jumps. Each chunk is then processed on its own. A chunk is a
working assumption, not a document boundary. Pages between two chunks whose membership is unclear are left alone.

**Positions.** Within a chunk, the engine learns where page numbers are printed, such as bottom centre, or top
outer corner alternating on left and right pages. Up to two firm positions are accepted. A reading far from any
learned position is less trusted. Pages without a detection are searched again at the learned positions, in the ALTO
text, which recovers numbers the detector missed.

**Sequence.** When the reliable numbers before and after a page agree on the expected value, a missing or misread
number on that page is corrected to it. This is done only between consistent neighbours, so genuine restarts,
Roman-to-Arabic changes and missing scans are preserved.

**Confidence.** Each number gets a review score, not a calibrated probability:

| Situation | Confidence |
|---|---|
| No learned position (for example, a very short document) | 0.5 |
| At a firm learned position | up to about 0.98 |
| Also agrees with a strong sequence | up to 0.99 |
| Corrected from the sequence | at most 0.85 |
| Contradicts the sequence, for example a running-head year | at most 0.35 |

Readings with almost no positional support are dropped.

## NDK pagination

The final step supplies labels for pages without a printed number. It follows the pagination notation of the NDK
description rules for monographs (2.5) and periodicals (8.8). It does **not** simply put every missing number in
brackets:

| Situation | Label |
|---|---|
| A missing number inside a continuous sequence | The plain number: `12` between 11 and 13. |
| Extra unnumbered leaves between consecutive numbers | The preceding number with a letter: `[12a]`, `[12b]`. |
| Unnumbered pages before the first printed number | Bracketed numbers counted back: `[1]` to `[4]` before 5. |
| Unnumbered pages before page 1 | Bracketed letter labels: `[1a]`, `[1b]`. |
| Unnumbered pages after the last printed number | Bracketed continuation (`[259]`, `[260]`), depending on the page types. |
| Roman pagination | The same rules in Roman numerals, with case preserved. |

Gaps are filled only when they are short (at most 8 scans) and bounded by reliable numbers on both sides. Supplied
labels have no geometry and lower confidence (0.7 to 0.9) than printed ones, so they stand out for review. A
commissioner can choose the form of labels before page 1 (`[1a]`, `[a]` or `[1aa]`) and enable recto/verso
numbering of leaves (`1r`, `1v`), which NDK allows as an alternative.

Some cases are not handled, because the rules need information the scans do not give: two pages on one scan,
numbered columns, printing errors written as `55 [58]`, and inserts that belong to the following page.

## Two passes around the page-type stage

The pipeline runs page numbering twice, `page_number → page_type → page_number`, and the second pass knows what the
first did not:

| Pass | Knows | Produces |
|---|---|---|
| Preliminary | Only the pages | Printed numbers and plain numbers in gaps. These are input for the page-type stage. |
| Final | The documents and the page types and sides found by the page-type stage | Everything, including the labels at document edges |

The page types decide the edges. Covers and end sheets before page 1 get letter labels. Pages after the last number,
such as back end sheets, blank pages or an index, continue the numbering in brackets. Parts of the binding, such as
the spine or edges, get no label. Known left/right sides are checked against odd and even numbers.

The final pass replaces every number of the preliminary pass, except annotated ones.

## Writing the result

The bind engine `page_number_bind_engine_base`:

- passes all pages with an image and ALTO to the core in batch order;
- writes each number to `MetakatPage.pageNumber` with its confidence, together with its bounding box, page and ALTO
  IDs. Supplied NDK labels have no geometry;
- in the preliminary pass, replaces an existing number only by one with a higher confidence. In the final pass it
  replaces every non-annotated number;
- never touches annotated numbers.

## Configuration

```json
"page_number": {
  "core": {
    "name": "page_number_core_engine_yolo",
    "model_path": "page_number/core/model.pt",
    "labels": { "PageNumber": "cislo strany" }
  },
  "bind": { "name": "page_number_bind_engine_base" }
}
```

Postprocessing is on by default and can be tuned or disabled under `postprocess` in the core mapping.
`postprocess.ndk_pagination` switches the NDK labels on or off; with `false`, the pipeline also skips the final pass.
The NDK options (`profile`, `tail_mode`, `leading_label_style`, `recto_verso`) are under `postprocess.ndk`. The detector's training setup is
described in its [model card](https://huggingface.co/BUT-FIT/metakat-page-number-yolo/tree/v1.0.3#training).

## Limitations

- Short documents or sparse layouts may not give enough readings to learn a position, so their numbers stay at
  uncertain confidence.
- Two consecutive books with continuous numbering may remain one chunk.
- A genuine printing error cannot always be told from an OCR error, which is why corrected numbers stay reviewable.
- The thresholds are heuristics tuned on the evaluation batches.
