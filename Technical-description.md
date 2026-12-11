<!-- summarizes: metakat/README.md (overview, Pipeline components, Supplied annotations, Pipeline configuration, Installation, Tests) @ bb4fa8f -->

This section describes how MetaKat works inside: the pipeline, what each stage decides and the approaches it decides
them by. It is written for developers and for anyone who needs to know why a result came out as it did. How to
install, configure and run MetaKat is in the [[Deployment guide]]; what MetaKat reads and writes is in the
[[User guide]].

<!-- pdf:only
This chapter gives an overview, enough to follow a result back to how it was made. The
[MetaKat wiki](https://github.com/DCGM/MetaKat/wiki/Technical-description) describes every stage in more detail, on a
page of its own, and the READMEs next to the code in the [MetaKat repository](https://github.com/DCGM/MetaKat), such
as the [pipeline README](https://github.com/DCGM/MetaKat/blob/main/metakat/README.md), document the data models,
every decision rule and all engine options.
-->
<!-- pdf:skip -->
This page gives an overview, enough to follow a result back to how it was made. The pages of this section describe
every part of MetaKat in more detail, and the READMEs next to the code in the
[MetaKat repository](https://github.com/DCGM/MetaKat) document the data models, every decision rule and all engine
options.
<!-- /pdf:skip -->

## The pipeline

MetaKat turns an ordered scan batch, which can hold several documents, into documents with structured metadata and
their internal parts. The pipeline first reads the page numbers printed in the whole batch. With them as evidence, it
decides the type and side of every page and where each document starts, and then completes the pagination of each
document. It then reads the title pages of each document and connects the documents into their hierarchy, such as the
shared title of a multipart monograph or the volumes and title of a periodical.
<!-- pdf:only
Within each document, it last reads the table of contents and links its entries to the pages where the chapters or
articles open. It does so in the four stages shown in the [Introduction](Home#what-it-recognizes), each set up under
its own key in the configuration and deciding one thing:
-->
<!-- pdf:skip -->
Within each document, it last reads the table of contents and links its entries to the pages where the chapters or
articles open. It does so in four stages:

![Processing of a batch in the MetaKat Worker](images/pipeline.svg)

Each stage is set up under its own key in the configuration and decides one thing:
<!-- /pdf:skip -->

| Stage | Configuration key | Decides |
|---|---|---|
| 1. [Page numbers](Page-number-processing) | `page_number` | The printed page number of every page, and NDK labels for unnumbered pages. |
| 2. [Page types and document boundaries](Page-type-processing) | `page_type` | The type and side of every page, and where each document starts. |
| 3. [Bibliographic metadata](Bibliographic-processing) | `biblio` | What the title pages say, and how the documents form monographs, multipart works or periodical volumes and issues. |
| 4. [Table of contents](TOC-processing) | `toc` | The chapters or articles of each document, from its table of contents, with their page ranges: extraction reads the entries, destination finds the opening pages, alignment links the two. |

All stages read and update one shared object, `MetakatIO`, described in [[Output formats]]. It starts from the batch
and any supplied metadata ([[Input parsing]]), and once the last stage is done, it is written as MetaKat JSON, MODS
records and optionally an interactive PDF ([[Exporters]]).

## Core and bind engines

Every stage is a pair of engines:

- The **core** engine does the analysis. It receives page images and ALTO files, and returns readings with their
  evidence: text, confidence, page, bounding box and ALTO IDs. It knows nothing about `MetakatIO`.
- The **bind** engine connects the core to `MetakatIO`. It selects the pages to process, invokes the core, writes its
  readings into the right elements, creates the IDs that link every value to its position on the page, and keeps
  supplied values that are marked as known.

The pipeline initializes `MetakatIO` from the batch and any supplied metadata, passes it through the enabled stages
in turn and, after the last one, validates and writes the result. For each stage, it loads the stage's pair of engines;
the bind engine prepares the input, invokes the core and writes the core's result into `MetakatIO`, which goes on to
the next stage:

```mermaid
%%{init: {"flowchart": {"rankSpacing": 18, "nodeSpacing": 18, "padding": 10}}}%%
flowchart LR
    subgraph Stage[For each enabled stage, in turn]
        direction LR
        Load[Load its<br/>engines] --> Bind
        subgraph Bind[Bind engine]
            direction LR
            Prepare[Prepare input<br/>from MetakatIO] --> Core[Core<br/>engine] --> Write[Write result<br/>to MetakatIO]
        end
    end
```

<!-- pdf:only
The core can therefore be replaced, for example a YOLO detector by a vision-language model, without changing how
results are written. A stage's engines are loaded only while it runs and are then released, together with their GPU
memory, so that the next stage, or a local VLM server, finds the GPU free. Which engines a stage
uses, and with which options, is set in the pipeline configuration, described in the [[Configuration reference]].
-->
<!-- pdf:skip -->
The core can therefore be replaced, for example a YOLO detector by a vision-language model, without changing how
results are written. A stage's engines are loaded only while it runs and are then released, together with their GPU
memory, so that the next stage, or a local VLM server, finds the GPU free. Which engines a stage
uses, and with which options, is set in the pipeline configuration, described in the [[Configuration reference]].
The engines of each stage:

| Stage | Core engines | Bind engines |
|---|---|---|
| `page_number` | [`page_number_core_engine_yolo`](Page-number-processing#engine-yolo--alto-page_number_core_engine_yolo) | `page_number_bind_engine_base` |
| `page_type` | [`page_type_core_engine_context`](Page-type-processing#engine-context-classification-page_type_core_engine_context), [`page_type_core_engine_vit`](Page-type-processing#engine-vit-page_type_core_engine_vit) | `page_type_bind_engine_base` |
| `biblio` | [`biblio_core_engine_yolo_monograph`, `…_periodical`](Bibliographic-processing#engine-yolo--alto), [`biblio_core_engine_vlm_prompts_monograph`, `…_periodical`](Bibliographic-processing#engine-vision-language-model) | [`biblio_bind_engine_monograph`, `biblio_bind_engine_periodical`](Bibliographic-processing#building-the-hierarchy) |
| `toc` | [`toc_core_engine_pipeline`](TOC-processing#extraction-destination-and-alignment), composed of an extraction, a destination and an alignment engine | [`toc_bind_engine_base`, `toc_bind_engine_article`](TOC-processing#writing-the-result) |
<!-- /pdf:skip -->

## How the stages decide

Every stage takes its values from what is printed on the pages and keeps where it read them: the page, the bounding
box and the ALTO words, with a confidence. Most of the reading is done by YOLO detectors, one trained for each task,
whose regions take their text from the page's ALTO. The bibliographic and TOC stages can read the pages with a
vision-language model instead: through an API with prompts developed for each kind of page, as the `openai` engines do
with GPT-6 Luna, or with MetaKat's fine-tuned Qwen3.5 models running locally, as the `.vlm` engines do. A model answers
with text, which MetaKat locates among the ALTO words, so that its values keep the same evidence.

**Page numbers.** A YOLO detector finds the printed number on each page, and a shared PERO OCR line reader reads it
from the scan. No page is judged alone: the numbers of a document are checked as a sequence, which corrects misread
numbers, recovers missed ones and gives unnumbered pages their labels under the NDK rules.

**Page types and document boundaries.** A model reads the whole batch as a sequence of pages, each described by its
image, its OCR text, its layout and its page number, and predicts the type and side of every page and where each
document starts. Each page is thus judged in its context: a page between a title page and a table of contents is not
a cover.

**Bibliographic metadata.** The stage reads each run of title pages as one record. A YOLO detector finds fields such
as the title, author, publisher, place and date, or the volume and issue number; a vision-language model reads more,
such as names with their roles, parallel titles and which values belong together. From the records, the stage decides
how the documents bind together: into monographs and the parts of a multipart monograph, or into a periodical's
issues, volumes and title.

**Table of contents.** The stage reads the entries of the table of contents and, separately, the chapter headings or
article openings on the other pages, with YOLO detectors or with a vision-language model, which also reads bylines,
parallel titles and reviewed works. It then links each entry to its first page. Entries whose printed page reference
matches exactly one page number are anchors, which fix the offset between the printed and the physical numbering. A
constraint solver resolves the other entries together, in TOC order, using each heading once and preferring an exact
page-number match to a title match. An entry without a consistent page is left without one rather than guessed.

## Supplied values

Every value in `MetakatIO` has a `text`, a `confidence` and an `id`, may be marked `annotated: true`, and may name
its `source`. An annotated value was supplied from outside, for example from a catalog or by a person, and must be
kept. The source says who produced the value: a MetaKat run with its engine, a catalogue with the record the value
was imported from, or a person (see [Sources and provenance](Exporters#sources-and-provenance)).

```json
"pageNumber": { "text": "55 [58]", "confidence": 1.0, "annotated": true }
```

- The page-number and page-type stages keep annotated values and skip their analysis when every page is annotated.
- The bibliographic stage keeps supplied titles, volumes and issues with their identity, and cuts the scan to fit them
  (see [Supplied structure](Bibliographic-processing#supplied-structure)). A ProArc package is read into such elements
  before any engine runs (see [[Input parsing]]).
- The TOC stage does not yet take supplied chapters and articles into account.
- The MODS export writes a field's annotated values and keeps what MetaKat read for it in provenance.

<!-- pdf:skip -->
## Development

MetaKat installs in tiers, from the bare data model to the full worker, so that each environment installs only what
it needs. The tiers are listed in the [repository README](https://github.com/DCGM/MetaKat/blob/main/metakat/README.md#installation). Engines are imported only
when a pipeline selects them. A missing dependency is reported before any page is read, with the tier that provides
it.

Tests live next to the code they test, in `tests` directories, so a path selects a subset:

```bash
pytest                       # the whole suite
pytest metakat/toc           # one stage
```

Tests that need a model runtime, the PDF exporter or the worker need the corresponding tier. The development
workflow is described in the [MetaKat README](https://github.com/DCGM/MetaKat/blob/main/metakat/README.md#tests).


## Pages of this section

Each part of MetaKat is described in detail on a page of its own:

| Page | Content |
|---|---|
| [[Page number processing]] | Reading printed page numbers, document postprocessing and NDK pagination. |
| [[Page type processing]] | Page classification and document boundaries. |
| [[Bibliographic processing]] | Reading title pages and building monographs, multipart works and periodicals. |
| [[TOC processing]] | Reading the table of contents and locating chapters and articles. |
| [[Shared components]] | Common models, line OCR and the vision-language model client. |
| [[Input parsing]] | The worker's metadata file and the reading of ProArc packages. |
| [[Exporters]] | MODS export with provenance, value sources, and the interactive PDF. |
| [[Configuration reference]] | The pipeline configuration, its paths and per-job overrides. |

<!-- /pdf:skip -->
