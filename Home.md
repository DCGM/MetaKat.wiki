MetaKat reads digitized books and periodicals and describes them: it finds where each document begins and
ends, what every page is, what is printed on the title pages, and how the table of contents maps onto the
pages. Its output is structured, catalog-ready metadata, so that people describing a scanned collection
can check and correct a proposal instead of typing everything by hand.

## What MetaKat is

Digitization produces long, ordered runs of page images, usually with OCR text in ALTO XML beside them.
Turning such a run into catalog records is mostly manual work: someone has to page through the scans,
mark where each volume or issue starts, assign page numbers and page types, copy the title, authors,
publisher and dates from the title page, and transcribe the table of contents.

MetaKat does this first pass automatically. You give it a **batch**: the page images of one scanning run, in
order, with their ALTO files. A batch may contain several documents, for example a bound year of a journal
holding many issues, or several volumes of a multipart work. MetaKat:

- splits the batch into its individual documents (books, periodical issues);
- describes every document and links it to the larger work it belongs to: a periodical title and its
  volume, or the shared title of a multipart monograph;
- describes the parts inside a document, such as the chapters of a book or the articles and reviews of a periodical issue.

Every value MetaKat produces, such as a title, an author or a page number, comes with two pieces of
information. A **confidence** says how sure MetaKat is about the value. A **source** says on which page it was
found and exactly which printed words it was read from. A cataloguer can therefore check any value against the
scan, and tell values read directly from the page from those MetaKat inferred.

## What it recognizes

MetaKat works in stages. Each stage builds on the results of the one before it:

```mermaid
flowchart LR
    Batch[Ordered page images + OCR] --> Numbers[Page numbers]
    Numbers --> Types[Page types and document boundaries]
    Types --> Biblio[Bibliographic metadata]
    Biblio --> TOC[Table of contents and internal parts]
    TOC --> Out[Described documents]
```

1. **Page numbers.** MetaKat reads the page number printed on each page and works out the pagination of
   the whole document, including pages that carry no number. These get numbers in the NDK notation a
   cataloguer would use: a gap in a running sequence is filled with the plain number (`12` between 11 and 13),
   pages before the first printed number get bracketed numbers (`[1]` to `[4]` when the numbering starts at 5),
   unnumbered pages before page 1 get bracketed letter labels (`[1a]`, `[1b]`), and extra inserted leaves take
   the preceding number with a letter suffix (`[12a]`). Supplied numbers carry a lower confidence than printed
   ones, so they stand out for review.
2. **Page types and document boundaries.** MetaKat looks at each page together with the pages around it,
   their images, text and page numbers, and decides three things: the page type from the NDK description
   rules (title page, table of contents, cover, blank, index, normal page and so on), whether it is a left,
   right or single page, and whether a new document, such as a book or an issue, begins on it. From these
   decisions it splits the batch into its individual documents.
3. **Bibliographic metadata.** From a document's title pages, MetaKat reads the title and subtitle, part
   number and name, authors and other contributors with their roles, publisher, place and date of
   publication, edition, series, and for periodicals the volume and issue numbering. It then assembles the
   hierarchy: a periodical title with its volumes and issues, or a multipart work with its parts.
4. **Table of contents and internal parts.** MetaKat reads the table of contents, finds the page each entry points
   to, and checks the entry against the heading or opening page printed there. The result is the document's
   chapter or article/review structure with page ranges and opening-page metadata.

## What you get back

For each batch, MetaKat returns:

- **MetaKat JSON**: one file describing the whole batch, with every page, every document, the hierarchy
  connecting them, and the confidence and origin of each value. This is the complete result, meant to be
  read by other software.
- **MODS records**: one MODS 3.8 record for every title, volume, issue, chapter, article and page, following the NDK
  (Czech National Digital Library) metadata rules, ready to be imported into library systems.

## Using existing metadata

What MetaKat returns, it can also take in. A batch can be sent together with MetaKat JSON or MODS records that
already describe it, completely or in part: a record from a library catalog, an export from a system such as
[ProArc](https://github.com/proarc/proarc), or page numbers and page types a person has already checked. MetaKat uses
them as guidance. The supplied values are marked as known and kept as they are, and MetaKat fills in whatever is
missing.

<!-- pdf:skip -->
- [ ] **TODO:** loading MODS into MetaKat's own format with the values marked as known is not implemented yet. MODS
  is currently accepted only inside a ProArc `packageInfo.json` and is compared with what MetaKat reads on the title
  pages; only page numbers and page types are kept exactly as supplied. Update this section once the MODS reader is
  done.
<!-- /pdf:skip -->
<!-- pdf:only
Loading MODS records into MetaKat's own format, with their values marked as known, is not yet supported. MODS is
currently accepted only inside a ProArc `packageInfo.json` and compared with what MetaKat reads on the title pages;
only page numbers and page types are kept exactly as supplied.
-->

## How MetaKat is used

MetaKat runs as a web service. A client application, or a script, sends the batch to the MetaKat API,
waits until processing finishes, and downloads the result. Using it requires an API key. The service and
its API documentation are at <https://metakat.smart.lib.cas.cz/docs>.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 150, "nodeSpacing": 20, "rankSpacing": 35}}}%%
flowchart LR
    Client[MetaCheck and other clients] <-->|jobs, pages, results| API
    Admin[Administrator] <-->|API keys, engines| API
    subgraph Server[Local API server]
        API[MetaKat API on DocAPI] <--> DB[(PostgreSQL)]
        API <--> Files[(Data volume: job files, results, engines)]
    end
    subgraph GPU[Local GPU servers]
        Worker[MetaKat Workers, any number] <-.->|optional: VLM| Inference[Inference API, OpenAI-compatible]
        Inference <-.->|local| Local[Local VLM, vLLM]
    end
    API <-->|jobs, files, engines, results| Worker
    subgraph Ext[External VLM servers]
        Providers[Model providers: OpenAI, Google, Anthropic; Qwen, Mistral, Llama; a local Czech provider]
    end
    Inference <-.->|external| Providers
```

The MetaKat API is a deployment of [DocAPI](https://github.com/DCGM/DocAPI), which is developed separately as a
general API for batch document processing, so other applications that need it can use it as well. Behind the API,
MetaKat Workers on GPU machines take the waiting batches one at a time, process them and return the results, so adding
workers lets more batches be processed at once. Administrators issue the API keys and choose the
engines: the versions of MetaKat's models and settings that the workers run.

A part of the pipeline, reading title pages or tables of contents, can be performed by a vision-language model (VLM)
instead of a detector. The mechanism is always the same: the worker sends the images of the pages that stage reads,
with their OCR text, to an OpenAI-compatible inference API, and locates what the model read in the OCR. Through this
one access point it reaches either a model deployed locally, served by vLLM on the worker's own GPU, or external VLM
servers: commercial models such as OpenAI, Google or Anthropic, or open models such as Qwen, Mistral or Llama at a
provider, a local Czech one among them. The external servers receive only those pages, never the whole batch. Every
engine's description says whether it uses external servers; engines without a VLM keep the whole batch on MetaKat's
own machines.

<!-- pdf:skip -->
The rest of this wiki is organized by what you want to do:

| Section | For whom |
|---|---|
| **[[User guide]]** | Anyone sending batches to MetaKat or integrating it into another product: what to send, how to send it, what comes back. |
| **[[Deployment guide]]** | Administrators running their own MetaKat service. |
| **[[Technical description]]** | Readers who want to know how each stage works inside. |
| **[[Datasets]]** | The annotated data MetaKat is trained and evaluated on. |
| **[[Publications]]** | Papers connected to the project. |
| **[[Annotation instructions]]** | Annotators working on the MetaKat datasets in Label Studio. |
<!-- /pdf:skip -->
<!-- pdf:only
The rest of this manual is organized by what you want to do:

| Part | For whom |
|---|---|
| **User guide** | Anyone sending batches to MetaKat or integrating it into another product: what to send, how to send it, what comes back. |
| **Deployment guide** | Administrators running their own MetaKat service. |
| **Technical description** | Readers who want to know how each stage works inside. |
| **Appendix** | The annotated datasets MetaKat is trained and evaluated on, and the publications connected to the project. |

The online documentation, including the annotation instructions for the datasets, is at
<https://github.com/DCGM/MetaKat/wiki>.
-->

The source code is at <https://github.com/DCGM/MetaKat>.
