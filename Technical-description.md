<!-- summarizes: metakat/README.md (overview, Pipeline components, Supplied annotations, Pipeline configuration, Installation, Tests) @ bb4fa8f -->

This section describes how MetaKat works inside: the pipeline, what each stage decides and which engines implement
it. It is written for developers and for anyone who needs to know why a result came out as it did. How to install,
configure and run MetaKat is in the [[Deployment guide]]; what MetaKat reads and writes is in the [[User guide]].

The pages here summarize. The data models, every decision rule and all engine options are documented in the READMEs
next to the code, in the [MetaKat repository](https://github.com/DCGM/MetaKat), and each page links to its README.

## The pipeline

MetaKat turns an ordered scan batch into documents with structured metadata and their internal parts. A batch can
hold several documents. The pipeline first finds their boundaries, then describes each document and its parts, and
connects the documents into a higher-level hierarchy, such as the shared title of a multipart monograph, or the volumes
and title of a periodical. It does so in four stages:

![Processing of a batch in the MetaKat Worker](images/pipeline.svg)

Each stage is set up under its own key in the configuration and decides one thing:

| Stage | Configuration key | Decides |
|---|---|---|
| 1. [Page numbers](Page-number-processing) | `page_number` | The printed page number of every page, and NDK labels for unnumbered pages. |
| 2. [Page types and document boundaries](Page-type-processing) | `page_type` | The type and side of every page, and where each document starts. |
| 3. [Bibliographic metadata](Bibliographic-processing) | `biblio` | What the title pages say, and how the documents form monographs, multipart works or periodical volumes and issues. |
| 4. [Table of contents](TOC-processing) | `toc` | The chapters or articles of each document, from its table of contents, with their page ranges: extraction reads the entries, destination finds the opening pages, alignment links the two. |

The page-number stage runs twice: before the page-type stage, to give it page numbers as evidence, and after it,
when the document boundaries and page types are known.

All stages read and update one shared object, `MetakatIO`, described in [[Output formats]]. It starts from the batch
and any supplied metadata ([[Input parsing]]), and is finally written as MetaKat JSON, MODS records and optionally an
interactive PDF ([[Exporters]]).

## Core and bind engines

Every stage is a pair of engines:

- The **core** engine does the analysis. It receives page images and ALTO files, and returns readings with their
  evidence: text, confidence, page, bounding box and ALTO IDs. It knows nothing about `MetakatIO`.
- The **bind** engine connects the core to `MetakatIO`. It selects the pages to process, invokes the core, writes its
  readings into the right elements, creates the IDs that link every value to its position on the page, and keeps
  supplied values that are marked as known.

The core can therefore be replaced, for example a YOLO detector by a vision-language model, without changing how
results are written. A stage's engines are loaded only while it runs and are then released, together with their GPU
memory, so that the next stage, or a local VLM server, finds the GPU free. The engines of each stage:

| Stage | Core engines | Bind engines |
|---|---|---|
| `page_number` | [`page_number_core_engine_yolo`](Page-number-processing#engine-yolo--alto-page_number_core_engine_yolo) | `page_number_bind_engine_base` |
| `page_type` | [`page_type_core_engine_context`](Page-type-processing#engine-context-classification-page_type_core_engine_context), [`page_type_core_engine_vit`](Page-type-processing#engine-vit-page_type_core_engine_vit) | `page_type_bind_engine_base` |
| `biblio` | [`biblio_core_engine_yolo_monograph`, `…_periodical`](Bibliographic-processing#engine-yolo--alto), [`biblio_core_engine_vlm_prompts_monograph`, `…_periodical`](Bibliographic-processing#engine-vision-language-model) | [`biblio_bind_engine_monograph`, `biblio_bind_engine_periodical`](Bibliographic-processing#building-the-hierarchy) |
| `toc` | [`toc_core_engine_pipeline`](TOC-processing#extraction-destination-and-alignment), composed of an extraction, a destination and an alignment engine | [`toc_bind_engine_base`, `toc_bind_engine_article`](TOC-processing#writing-the-result) |

## Configuration

A pipeline configuration is a mapping of stages. Each enabled stage has a `core` and a `bind` mapping, each selecting
an engine by `name`, with the engine's options beside it:

```yaml
<stage>:
  core:
    name: <core-engine-name>
    <core-option>: <value>
  bind:
    name: <bind-engine-name>
```

Omitting a stage disables it. Anything the pipeline does not support is an error before any page is processed: an
unknown stage or engine, only one of `core` and `bind`, or a setting the selected engine does not read (each engine
lists the settings it accepts). Configurations can be overridden by a
second file and by single assignments. All paths ending in `_path` or `_dir` are resolved centrally, against the
configuration's directory or, in the worker, against the downloaded engine, which they may not leave. How operators
write and override configurations is described in the [[Configuration reference]].

The final configuration is logged before processing, with all secrets, such as API keys and passwords, redacted.

The engines MetaKat ships are defined in the [engine registry](https://github.com/DCGM/MetaKat/blob/main/engines/README.md), which pins
every model by its Hugging Face tag and sha256 and by default registers each engine in DocAPI with references to them.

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

The pages that follow describe:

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
