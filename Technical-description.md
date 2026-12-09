This section describes how MetaKat works inside: the pipeline, the contract of each stage, the engines that implement
them and the decision rules they apply. It is written for developers of MetaKat and for anyone who needs to know why a
result came out as it did. How to install, configure and run MetaKat is in the [[Deployment guide]]; what MetaKat
reads and writes, from the user's side, is in the [[User guide]].

This section is the documentation of MetaKat's internals: a change to an engine updates its page here together with
the code and its tests.

- [The pipeline](#the-pipeline)
- [Pipeline components](#pipeline-components)
- [Configuration handling](#configuration-handling)
- [Supplied annotations](#supplied-annotations)
- [Dependency tiers](#dependency-tiers)
- [Tests](#tests)
- [Pages of this section](#pages-of-this-section)

## The pipeline

MetaKat turns an ordered scan batch into documents with structured metadata and a table of contents (TOC). A batch can
contain several documents; the pipeline first identifies their boundaries, then describes each document and its
internal parts. It also attempts to identify and describe the higher-level hierarchy connecting these documents, such
as a shared title for a multipart monograph, or a volume and title for periodical issues.

```mermaid
flowchart TD
    Batch[Ordered scan batch] --> Numbers[Page numbers]
    Numbers --> Types[Page types + document boundaries]
    Types -->|Bottom-level documents: books, periodical issues| Biblio

    subgraph Documents[Process the separated documents]
        Biblio[Biblio: document metadata + hierarchy]

        subgraph TOC[TOC]
            Entries[TOC processing]
            Destinations[Destination pages processing]
            Align[Alignment]
            Entries --> Align
            Destinations --> Align
        end

        Biblio --> Entries
        Biblio --> Destinations
    end

    Align --> Result[Structured documents and their internal parts]
```

- **[Page numbers](Page-number-processing):** Read printed page numbers and resolve pagination, retaining the
  distinction between printed numbers and inferred numbers written in brackets.
- **[Page types](Page-type-processing):** Identify each page's role and, where supported, its left/right/single
  placement. Establish the boundaries that split the batch into bottom-level documents, such as individual books or
  periodical issues.
- **[Biblio](Bibliographic-processing):** Read metadata from the title pages of those documents and attach their pages
  to the resulting document elements. It also relates documents through higher-level elements, such as a periodical
  volume and title, or the shared title of a multipart work, so this stage can consider evidence across document
  boundaries.
- **[TOC](TOC-processing) (`toc` in configuration):** Work within each bottom-level document. Process its TOC
  entries, read the destination pages, and align the two to locate its internal parts. For books, destination
  processing reads chapter titles (`chapter` elements). For periodicals, the same stage handles articles and reviews
  (`article` elements), whose destination pages are metadata-rich opening pages.

These stages update a shared `MetakatIO` (described in the [[Output formats]]), preserving page order and
recording document hierarchy and internal parts together. Enabled stages run in the order above; their engine
implementations are configurable. The diagram below shows how each stage is invoked and its result passed to the next
stage.

The pipeline initializes `MetakatIO` from the batch and any supplied metadata, then passes that object through each
enabled pipeline component in pipeline order. Every pipeline component has a core engine, which produces
component-specific results, and a bind engine, which integrates those results into `MetakatIO`. The bind engine
envelopes the core engine: it may preprocess the current `MetakatIO` and other inputs, invokes the core with the
prepared source data, and postprocesses the core result into an updated `MetakatIO`. That updated object becomes the
input to the next component.

The engine pipeline is configured independently of the document input and output. Configuration files and
command-line overrides are combined first; all configured paths are then resolved centrally before any engine is
loaded.

```mermaid
flowchart TD
    Base[Pipeline configuration] --> Merge[Merge configuration]
    Override[Optional override] --> Merge
    Set[Optional assignments] --> Merge
    Merge --> Resolve[Resolve configured paths]
    Resolve --> Prepared[Prepared engine configuration]

    Batch[Ordered page batch] --> Initialize[Initialize shared IO]
    Metadata[Optional MetaKat and source metadata] --> Initialize
    Initialize --> Current[Current MetakatIO]

    Prepared --> Pair
    Current --> Pair

    subgraph Component[For each enabled pipeline component]
        Pair[Load core and bind engine pair] --> Preprocess

        subgraph Bind[Bind engine]
            Preprocess[Preprocess MetakatIO and source inputs]
            Core[Core engine]
            Postprocess[Postprocess core result into MetakatIO]

            Preprocess -->|Prepared source data| Core
            Core -->|Component result| Postprocess
        end

        Postprocess --> Updated[Updated MetakatIO]
    end

    Updated --> More{Another enabled component?}
    More -->|Yes| Pair
    More -->|No| Validate[Validate final MetakatIO]
    Validate --> Result[Return or write configured outputs]
```

The supplied metadata is read as described in [[Input parsing]]; the outputs are written by the [[Exporters]].

## Pipeline components

Components run in the order shown below. The hierarchy mirrors their pipeline configuration: each top-level component
selects one `core` and one `bind` implementation. An omitted component is skipped. Links lead to the detailed
documentation for each available implementation.

A component's engines exist only while it runs: they are loaded when it starts and released when it ends, together
with the GPU memory PyTorch keeps cached for them, so the next component - or a separate process such as a local vLLM
server - finds the GPU free.

1. [`page_number`](Page-number-processing#purpose)
   - [`core`](Page-number-processing#page-number-core-engine-contract)
     - [`page_number_core_engine_yolo`](Page-number-processing#engine-yolo--alto-page_number_core_engine_yolo)
   - [`bind`](Page-number-processing#available-bind-implementation)
     - [`page_number_bind_engine_base`](Page-number-processing#engine-base-page_number_bind_engine_base)
2. [`page_type`](Page-type-processing#purpose)
   - [`core`](Page-type-processing#available-core-implementation)
     - [`page_type_core_engine_vit`](Page-type-processing#engine-vit-page_type_core_engine_vit)
     - [`page_type_core_engine_context`](Page-type-processing#engine-context-classification-page_type_core_engine_context)
   - [`bind`](Page-type-processing#available-bind-implementation)
     - [`page_type_bind_engine_base`](Page-type-processing#engine-base-page_type_bind_engine_base)
3. [`biblio`](Bibliographic-processing#purpose)
   - [`core`](Bibliographic-processing#available-core-implementation)
     - [`biblio_core_engine_yolo_monograph`](Bibliographic-processing#engine-yolo--alto-biblio_core_engine_yolo_monograph-biblio_core_engine_yolo_periodical), [`biblio_core_engine_yolo_periodical`](Bibliographic-processing#engine-yolo--alto-biblio_core_engine_yolo_monograph-biblio_core_engine_yolo_periodical)
     - [`biblio_core_engine_vlm_prompts_monograph`](Bibliographic-processing#engine-vision-language-model-biblio_core_engine_vlm_prompts_monograph-biblio_core_engine_vlm_prompts_periodical), [`biblio_core_engine_vlm_prompts_periodical`](Bibliographic-processing#engine-vision-language-model-biblio_core_engine_vlm_prompts_monograph-biblio_core_engine_vlm_prompts_periodical)
   - [`bind`](Bibliographic-processing#available-bind-implementation)
     - [`biblio_bind_engine_monograph`](Bibliographic-processing#engine-monograph-biblio_bind_engine_monograph)
     - [`biblio_bind_engine_periodical`](Bibliographic-processing#engine-periodical-biblio_bind_engine_periodical)
4. [`toc`](TOC-processing#purpose)
   - [`core`](TOC-processing#toc-core-engine-contract)
     - [`toc_core_engine_pipeline`](TOC-processing#replaceable-three-stage-pipeline-processing)
       - [`extraction`](TOC-processing#stage-1-contract-toc-extraction)
         - [`toc_extraction_engine_yolo_alto`](TOC-processing#engine-yolo--alto-toc_extraction_engine_yolo_alto)
         - [`toc_extraction_engine_vlm_prompts`](TOC-processing#engine-vision-language-model-toc_extraction_engine_vlm_prompts)
         - [`toc_extraction_engine_vlm_windowed`](TOC-processing#engine-local-windowed-vllm-toc_extraction_engine_vlm_windowed)
       - [`destination`](TOC-processing#stage-2-contract-toc-destination)
         - [`toc_destination_engine_yolo_alto`](TOC-processing#engine-yolo--alto-toc_destination_engine_yolo_alto)
         - [`toc_destination_engine_vlm_article_opening`](TOC-processing#engine-article-opening-vlm-toc_destination_engine_vlm_article_opening)
       - [`alignment`](TOC-processing#stage-3-contract-toc-alignment)
         - [`toc_alignment_engine_fuzzy`](TOC-processing#engine-fuzzy-alignment-toc_alignment_engine_fuzzy)
   - [`bind`](TOC-processing#available-bind-implementation)
     - [`toc_bind_engine_base`](TOC-processing#engine-base-toc_bind_engine_base)
     - [`toc_bind_engine_article`](TOC-processing#engine-article-toc_bind_engine_article)

## Configuration handling

What a pipeline configuration contains, how overrides are merged and how `--set` addresses a value is described for
operators in the [[Configuration reference]]. This section covers how the configuration is handled inside.

The pipeline configuration is a mapping of pipeline components. Each enabled component contains both a `core` and
`bind` mapping, and each of those mappings selects an engine through `name`. Omitting a component disables it;
providing only one half is an error.

Engine-specific options belong beside `name` in the relevant mapping. Their meaning and accepted values are defined by
that engine and are documented on the engine's page, not in this pipeline-level overview.

```yaml
<component>:
  core:
    name: <core-engine-name>
    <core-option>: <value>
  bind:
    name: <bind-engine-name>
    <bind-option>: <value>
```

`process_batch.py` is configured by one complete YAML or JSON engine pipeline; input and output paths remain separate
command-line arguments (see [Installing MetaKat](Installing-MetaKat#running-metakat-locally)). `--engine-config` is
required, `--engine-config-override` is optional and `--set PATH VALUE` may be repeated. Configuration precedence, from
lowest to highest, is:

1. the main engine configuration;
2. the override file;
3. repeated `--set` assignments in command-line order.

Mappings are merged recursively. A leaf replaces the corresponding leaf, lists are replaced as complete values, and new
keys are allowed. Replacing a mapping with a non-mapping or the reverse is an error.

After all overrides are applied, fields ending in `_path`, `_dir`, `_paths`, or `_dirs` are resolved centrally.
Relative paths use the directory containing the main pipeline configuration; absolute paths remain absolute. Engines
receive only their nested, prepared mapping and never resolve paths or load a separate configuration file themselves.
The DocAPI worker resolves the paths against the downloaded engine directory instead, as described under
[Worker metadata envelope](Input-parsing#worker-metadata-envelope).

The Python `process_batch()` boundary similarly accepts only the final prepared `engine_config`, plus decoded
`metakat_data` and `proarc_data` objects. YAML/JSON loading, merging, assignments, and path resolution belong outside
that function.

Before IO initialization and engine loading, `process_batch()` logs the complete final pipeline configuration at
`INFO`. The logged value is a separate recursively sanitized view; the configuration passed to engines is not
modified. Values under potential secret keys are replaced with `<redacted>`. Detection is case-insensitive, recognizes
snake case, kebab case, and camel case, and covers passwords, passphrases, secrets, credentials, authorization,
cookies, connection strings, DSNs, tokens, and API, access, private, signing, encryption, or SSH keys.

## Supplied annotations

Text readings use value objects with `text`, `confidence`, `lang` and `id`. The classifier fields `pageType`, `side`,
`startsDocument`, `language`, `form` and `articleGenre` use the same object shape with a typed `text` value. Document
starts are booleans, not strings. Classifier values generate an ID when none is supplied; extracted text values still
require one. Older classifier value/confidence arrays are accepted as input, but JSON output uses objects.

Every value supports an optional `annotated` boolean. Missing flags are omitted from output; null and false do not
protect a value. Only explicit `true` marks an externally supplied value that the supported binder must preserve,
regardless of confidence. It does not imply human verification. For example:

```json
{
  "pageNumber": {
    "text": "55 [58]", "confidence": 1.0,
    "id": "11111111-1111-4111-8111-111111111111", "annotated": true
  },
  "pageType": {"text": "titlePage", "confidence": 1.0, "annotated": true}
}
```

Pass a supplied MetaKatIO document to the CLI with `--metakat-json /data/batch/supplied-metakat.json`; the JSON object
above illustrates fields inside a page element, not a complete input document.

Annotation enforcement is currently implemented only for page numbers and page types. Their binders skip the core when
every relevant page value is annotated. Otherwise the core still sees the whole processable scan, and binding preserves
annotated values while updating other pages. Skipping an all-annotated page-type batch also skips optional
side/document-start inference. Other stages and fields will receive annotation handling separately.

## Dependency tiers

MetaKat installs in tiers rather than as one package; the tiers and the commands are listed in
[Installing MetaKat](Installing-MetaKat#installation-tiers). The base install carries the schemas, the pipeline
configuration handling and the IO layer, but no engine; each extra adds one capability on top of it, so an environment
installs only the tiers it uses.

Engine implementations are imported only when a pipeline selects them, so a tier left uninstalled costs nothing at run
time. A component whose dependencies are absent is reported before any page is read, naming the missing module and the
extra that provides it.

`inference` is one tier for the whole pipeline rather than one per engine. What it carries beyond the detector - array
handling, image decoding, OCR geometry alignment, constraint solving - are general-purpose building blocks that any
engine may reach for, so selecting a pipeline does not mean tracking which engine needs which library. VLM engines
additionally need `vlm` for the API client and reply validation; `worker` includes it.

The torch runtime - torch, torchvision and transformers - comes with `inference`. `pyproject.toml` groups it
separately as an implementation detail; that grouping is not meant to be installed on its own.

`vis` is the base install plus what visualization needs and no model runtime: PyMuPDF for the PDF exporter, which
reaches only the schemas and the document grouping helper, so a processed batch can be rendered where no engine is
installed, and numpy and OpenCV for the window that reviews sampled article title pages (see
[[Article title page sampler]]). Its numpy and OpenCV are the versions `inference` pins.

The `worker` extra is the complete set needed to process a job: every engine a job may select, plus the PDF exporter
the worker writes when `STORE_METAKAT_PDF` is set. `doc-api` is requested through its own `worker` extra, which keeps
the API service's database and ASGI stack out of the installation.

Two of the declared dependencies are git submodules rather than published packages: `text-geometry-aligner`, which
`inference` needs, and `doc-api`, which `worker` needs. A tier naming either one has to find it in the checkout rather
than on an index, which is why they are installed from `libs/` first.

Runtime versions are pinned to a known-good set rather than left to the resolver, so upgrading them is a deliberate,
wholesale change rather than something that happens on a fresh install. An editable install places a pointer to the
checkout rather than a copy, so edits take effect without reinstalling, and no `PYTHONPATH` is needed; the two
submodules are installed the same way for the same reason.

## Tests

Tests live beside the code they exercise, in a `tests` directory within each package, so a path selects a subset and
no separate mapping has to be remembered. `testpaths` is configured, so an invocation without arguments runs
everything:

```bash
pytest                                                  # the whole suite
pytest metakat/toc                                      # one component
pytest metakat/toc/engines/core/toc_alignment           # one pipeline stage
pytest metakat/page_number/engines/core                 # parsers, resolver, loaders
pytest metakat/worker/docapi/tests                      # the DocAPI worker
```

Single files, single tests and keyword selection work as usual, the last being the simplest way to reach the cases of
a parametrized test:

```bash
pytest metakat/toc/engines/core/toc_alignment/tests/test_engine_fuzzy.py
pytest metakat/tests/test_engine_config.py::test_deep_merge_replaces_only_leaves_and_lists
pytest -k "anchor"
```

Which tests can run depends on the installed tier, and the directory layout is what separates them. Most of the suite
needs only the base install and `dev`; the tests that exercise a model runtime, the PDF exporter or the DocAPI worker
fail to collect without the corresponding extra. `metakat[all]` runs all of them.

The tests directories carry no `__init__.py`, which keeps them out of an installed distribution. Because several test
modules share a file name across different packages, pytest is configured with `--import-mode=importlib`, which
imports each file under a name derived from its path.

## Pages of this section

| Page | Content |
|---|---|
| [[Page number processing]] | Reading printed page numbers, document postprocessing and NDK archival pagination. |
| [[Page type processing]] | Page classification, the ViT and context engines, and the resolution of document boundaries. |
| [[Bibliographic processing]] | Reading title pages with YOLO or a vision-language model, and building titles, volumes and issues. |
| [[TOC processing]] | The three-stage TOC pipeline: extraction, destination reading, and alignment for chapters and articles. |
| [[Shared components]] | Common geometry and evidence models, and the vision-language model client. |
| [[Input parsing]] | The worker's metadata file and the reading of ProArc records. |
| [[Exporters]] | MODS export with provenance, and the interactive PDF. |
| [[Article title page sampler]] | Collecting article title pages from digital libraries for the datasets. |
