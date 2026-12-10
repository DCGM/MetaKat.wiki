<!-- summarizes: metakat/toc/README.md @ bb4fa8f -->

TOC processing finds the internal parts of each document - the chapters of a book, the articles and reviews of a
periodical issue - by reading its table of contents (TOC) and locating each entry on the pages it points to. It is
the last stage of the pipeline and writes `chapter` and `article` elements into the MetaKat result.

This page explains how the stage works and what decides its results. The data models, every decision rule and all
engine options are in the [TOC README](https://github.com/DCGM/MetaKat/blob/main/metakat/toc/README.md).

- [What the stage does](#what-the-stage-does)
- [Extraction, destination and alignment](#extraction-destination-and-alignment)
- [Extraction: reading the TOC](#extraction-reading-the-toc)
- [Destination: reading the opening pages](#destination-reading-the-opening-pages)
- [Alignment: linking entries to pages](#alignment-linking-entries-to-pages)
- [Writing the result](#writing-the-result)
- [Configurations](#configurations)
- [When a TOC is not resolved](#when-a-toc-is-not-resolved)

## What the stage does

The stage runs once per bottom-level document - a monograph, a volume without issues, or a periodical issue - as
established by the [bibliographic stage](Bibliographic-processing). It builds on the results of the earlier stages:

| Input | From |
|---|---|
| Which pages are TOC pages | [Page type processing](Page-type-processing) (`tableOfContents`) |
| The physical page number of each page | [Page number processing](Page-number-processing) |
| Which document each page belongs to | [Bibliographic processing](Bibliographic-processing) |
| Page images and their ALTO OCR | The input batch |

For each TOC entry it produces an internal part with:

- what the TOC says: title, subtitle, part number, authors and other agents, synopsis, the printed page reference
  and, for periodicals, author ciphers and reviewed works;
- what the part's own opening page says: its title, agents, reviewed works and genre, when they were found there;
- the first and last page of the part in the scan, when they could be resolved;
- its place in the hierarchy: a section of a chapter is a child of that chapter.

Every value keeps its provenance: the page it was read on, its bounding box, its ALTO elements and a confidence.
TOC readings and opening-page readings are always kept apart. Fields read in the TOC end in `TocPage`
(`titleTocPage`), and fields read on the part's own page do not (`title`).

Like the other stages, TOC processing is split into a **core** engine, which analyses the pages, and a **bind**
engine, which writes its result into `MetakatIO` and decides nothing of its own.

## Extraction, destination and alignment

The core engine, `toc_core_engine_pipeline`, is composed of three parts. Each one can be replaced by another
implementation, such as a different model or algorithm, without changing the other two. How they pass their results on:

```mermaid
flowchart LR
    T[TOC pages] --> E[Extraction<br/>read the TOC entries]
    N[Other pages] --> D[Destination<br/>read headings and openings]
    E --> A[Alignment<br/>link entries to pages]
    D --> A
    P[Physical page numbers] --> A
    A --> R[Chapters / articles<br/>with page ranges]
```

- **Extraction** reads the TOC pages together and returns one hierarchical TOC, even when it spans several pages.
- **Destination** reads the remaining pages of the document and proposes where parts may begin: chapter headings
  in books, article and review openings in periodicals.
- **Alignment** links each TOC entry to its first page, using the printed page numbers, the headings found by
  destination, or both, and determines where each part ends.

The pipeline around them:

- uses the longest consecutive run of `tableOfContents` pages as the TOC. A document without any is left without
  internal parts;
- skips destination and alignment when extraction finds no entries;
- ignores destination evidence found on the TOC pages themselves;
- finally removes entries that have no title, reviewed work or designation anywhere (for example, a page number
  read without its text). Their children move up a level.

## Extraction: reading the TOC

Three extraction engines are available.

### Engine: YOLO + ALTO (`toc_extraction_engine_yolo_alto`)

A YOLO detector finds the parts of each entry on the page: level-1 and level-2 titles, part numbers, page numbers
and the synopsis printed with an entry. The text of each part is taken from the ALTO.

- **Columns.** Before it pairs titles with page numbers, the engine looks for vertical alignment axes of the page
  numbers to decide whether the TOC is printed in several columns. This prevents a title from taking the page
  number of a neighbouring column.
- **Entries.** Each title starts an entry and collects the part number, page number and synopsis printed beside it.
  A page number with no title still becomes an entry, so that it can end the preceding chapter (see
  [end inference](#where-a-part-ends)).
- **Hierarchy.** Level-1 and level-2 titles give the nesting. Entries from all TOC pages are read as one sequence,
  so a TOC continuing onto the next page keeps its structure.

This engine does not read subtitles, agents or reviewed works. The VLM engines below read them.

### Engine: vision-language model (`toc_extraction_engine_vlm_prompts`)

All TOC pages are sent in one request to a vision-language model, with their images and their ALTO text. The model
returns the entries as JSON. Two bundled prompt profiles exist: `book` (the default) and `article`, which also reads
bylines, sections, parallel titles and reviews.

The model returns text, not positions. Each value is therefore located afterwards among the ALTO words of the TOC
pages, which gives it a page, a bounding box and its ALTO IDs. A value that cannot be located keeps only its page.
The endpoint, which can be a remote API or a local model, is configured as described in
[Shared components](Shared-components#vision-language-model-client).

### Engine: windowed VLM (`toc_extraction_engine_vlm_windowed`)

This engine runs fine-tuned local Qwen3.5 models (book or article checkpoints) through vLLM. Each TOC page is split
into reading-order windows of up to 32 lines. Each window is sent with its OCR text and with the TOC context read so
far, so that headings and numbering carry across windows and pages. Images are scaled so that body text is
24 pixels high, as during training. The entries are then located in the ALTO and assembled into one TOC in the same
way as for the prompt-based engine.

The model is configured under `vlm.vllm_server`. A reply must be complete: when a dense window still runs out of
output tokens, the engine splits the window in two and reads both halves in order, carrying the context across.

## Destination: reading the opening pages

Three engines read the pages the entries point to: two for books, one for periodicals.

### Engine: YOLO + ALTO (`toc_destination_engine_yolo_alto`)

A YOLO detector finds headings on the pages that are not TOC pages, and their text is read from the ALTO. Each
heading is a candidate first page of a chapter. `chapter` uses it.

### Engine: chapter-opening VLM (`toc_destination_engine_vlm_chapter_opening`)

A fine-tuned local Qwen3.5 model reads each non-TOC page of a book and proposes the chapter and section openings on
it, each with its title, parallel titles, designation and part number. A proposal is anchored in the ALTO by its title,
or by its designation or number when it has no title. `chapter.vlm` and `chapter.openai.gpt-6-luna.medium` use it.

### Engine: article-opening VLM (`toc_destination_engine_vlm_article_opening`)

A fine-tuned local Qwen3.5 model reads each non-TOC page of a periodical issue and proposes the article and review
openings on it. Each proposal carries the title, subtitle, agents, author ciphers, reviewed works and genre printed
there. One page may hold several openings. Like the windowed engine, it is configured under `vlm.vllm_server`.
`article.vlm` and `article.openai.gpt-6-luna.medium` use it.

## Alignment: linking entries to pages

Alignment is the core decision of the stage, made by the fuzzy alignment engine (`toc_alignment_engine_fuzzy`). It
combines two independent kinds of evidence, and works with either one alone:

- **Page numbers.** The page reference printed in the TOC (for a range or list, its first page) is compared with
  the physical page numbers read by the page-number stage. Arabic and Roman numerals are distinguished.
- **Titles.** The TOC title is compared with the headings and openings found by destination, using a fuzzy similarity
  that ignores case, accents and punctuation. A heading may contain more than its TOC entry (`1. ÚVOD` matches
  `Úvod`), but a short or stray heading cannot match a long entry. When destination reads them, reviewed works,
  subtitles, agents and author ciphers are compared too.

The alignment proceeds in two steps:

1. **Anchors.** Entries whose printed page number matches exactly one physical page number are anchor candidates.
   The engine selects the largest consistent chain of anchors, in which TOC order and page order agree. The anchors
   fix the offset between printed and physical numbering and bound where the entries between them may lie.
2. **Global resolution.** All remaining entries are resolved together by a constraint solver (Google OR-Tools
   CP-SAT). The solver chooses for each entry at most one page, so that the whole document is consistent: each
   heading is used at most once, pages follow the TOC order (when the TOC numbering is increasing), and positions
   stay close to those predicted by the anchors. An exact page-number match always takes precedence over a title match on another page.

An entry that has no consistent candidate stays in the result without pages. The engine does not guess.

### Where a part ends

When the TOC prints a range (`23-41`), its end is located the same way as its start. Otherwise the end is
inferred: a part ends on the page before the next part at the same or a higher level begins, and the last part ends
with the document. A part never ends before it starts, and a section never ends its parent chapter. Ends are
inferred only when the TOC numbering is consistently increasing, because otherwise the next entry is not a reliable
boundary.

The main options of the alignment engine:

<!-- pdf:caption Main options of the fuzzy alignment engine -->
| Option | Default | Meaning |
|---|---|---|
| `minimum_title_substring_similarity` | `0.7` | Minimum similarity for a title match. |
| `maximum_destination_page_position_offset_from_expected` | `2` | How many pages a match may lie from the position predicted by the anchors. |
| `toc_monotonic_order_constraints` | `auto` | Whether resolved pages must follow the TOC order: `yes`, `no`, or `auto`, which requires it when the TOC numbering is consistently increasing (`minimum_toc_number_monotonicity_ratio`, default `0.9`). |
| `use_anchors` | `true` | Whether exact page-number matches are fixed before global resolution. |
| `infer_chapter_ends` | `true` | Whether ends not printed in the TOC are inferred. |
| `minimum_toc_monotonicity_score_for_end_inference` | `0.9` | How consistently increasing the TOC numbering must be for ends to be inferred. |

## Writing the result

Two bind engines write the result:

- **`toc_bind_engine_base`** writes `chapter` elements under each issue or leaf volume. From the opening page it
  also writes the part number and the parallel titles, when the destination engine read them.
- **`toc_bind_engine_article`** writes `article` elements under periodical issues. It also writes everything read on
  the opening page: titles and parallel titles, agents with their affiliations, author ciphers, reviewed works,
  abstract, keywords and genre.

For each part, the binder:

- converts the resolved first and last page into `pageIndexStart` and `pageIndexEnd`;
- writes the TOC page reference as printed (`pageReferenceTocPage`) and parsed into start and end numbers
  (`pageNumberStartTocPage`, `pageNumberEndTocPage`). These are the printed numbers, not the physical page numbers;
- groups values that belong together, such as the title readings of one part, the resolved page range with the TOC
  reference it was aligned to, and an agent's name with its affiliation, so that they are exported as one MODS
  element;
- records the bounding box, page and ALTO IDs of every value;
- places the new elements directly after their issue, volume or supplement, each part followed by its sections.

The binder does not attach pages to documents, which is the bibliographic stage's job. A pipeline with a TOC stage
must therefore include the bibliographic stage. How the parts appear in MODS is described in
[Output formats](Output-formats).

## Configurations

The released engines combine the stages as follows:

| Engine | Extraction | Destination | Bind |
|---|---|---|---|
| `chapter` | `toc_extraction_engine_yolo_alto` | `toc_destination_engine_yolo_alto` | `toc_bind_engine_base` |
| `chapter.vlm` | `toc_extraction_engine_vlm_windowed` (book model) | `toc_destination_engine_vlm_chapter_opening` | `toc_bind_engine_base` |
| `chapter.openai.gpt-6-luna.medium` | `toc_extraction_engine_vlm_prompts` (`book` profile, GPT-6 Luna) | `toc_destination_engine_vlm_chapter_opening` | `toc_bind_engine_base` |
| `article.vlm` | `toc_extraction_engine_vlm_windowed` (article model) | `toc_destination_engine_vlm_article_opening` | `toc_bind_engine_article` |
| `article.openai.gpt-6-luna.medium` | `toc_extraction_engine_vlm_prompts` (`article` profile, GPT-6 Luna) | `toc_destination_engine_vlm_article_opening` | `toc_bind_engine_article` |

All of them use `toc_alignment_engine_fuzzy`. Other combinations are possible, for example a VLM extraction with
`toc_destination_engine_yolo_alto`, but no released engine uses them. The engines with a Qwen model need a worker with
vLLM; see
[Engines and models](Engines-and-models) for the released engines and their models.

```json
"toc": {
  "core": {
    "name": "toc_core_engine_pipeline",
    "extraction":  { "name": "toc_extraction_engine_yolo_alto", "model_path": "toc/extraction/model.pt" },
    "destination": { "name": "toc_destination_engine_yolo_alto", "model_path": "toc/destination/model.pt" },
    "alignment":   { "name": "toc_alignment_engine_fuzzy" }
  },
  "bind": { "name": "toc_bind_engine_base" }
}
```

## When a TOC is not resolved

What MetaKat does when a TOC cannot be read or linked to its pages:

| Situation | Result |
|---|---|
| No page of the document is classified as `tableOfContents` | No internal parts. |
| Extraction finds no entries, or the VLM reply stays invalid | No internal parts. The error is logged. |
| An entry's page number and title match no page consistently | The part is kept with its TOC readings but without pages. |
| The TOC numbering is not consistently increasing | Pages are not forced into TOC order, and ends not printed in the TOC are left unset. |
| A part's end is printed but not found within the expected distance | The end is inferred instead. |

The logs explain each decision: which TOC pages were used, the selected anchors, the evidence behind every match,
and why an entry stayed unresolved. At `DEBUG` they also list every candidate. Use them before changing thresholds.
