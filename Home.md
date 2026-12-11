<!-- pdf:skip -->
The user guide and the technical documentation are also available as one PDF, the
[MetaKat manual](https://github.com/DCGM/MetaKat/blob/main/docs/manual/MetaKat-manual.pdf), built from this wiki.
<!-- /pdf:skip -->

In the digitization of books and periodicals, MetaKat reads their scans and describes them: it finds where each
document begins and ends, what every page is, the documents' bibliographic metadata, and how the table of contents
maps onto the pages. Its output is structured, catalog-ready metadata.

<!-- pdf:skip -->
MetaKat is an output of the project Smart digiline – machine learning for digitization of printed heritage
(ID: DH23P03OVV066), funded by the Ministry of Culture of the Czech Republic from the research programme NAKI III.
More info at <https://smart.lib.cas.cz/>.

Software MetaKat je výstupem projektu Smart digilinka – strojové učení pro digitalizaci tištěného dědictví
(ID: DH23P03OVV066) podpořeného z dotačního programu Ministerstva kultury ČR NAKI III. Více o projektu
<https://smart.lib.cas.cz/>.
<!-- /pdf:skip -->

MetaKat is open source. Its code is at <https://github.com/DCGM/MetaKat>, its worker images are published as
`ghcr.io/dcgm/metakat-worker`, and its models are on Hugging Face. The [[User guide]] describes how to send batches to
a MetaKat service and what comes back, and the [[Deployment guide]] how any institution can run its own service.
<!-- pdf:only
The official and complete reference is the MetaKat wiki at <https://github.com/DCGM/MetaKat/wiki>, which this manual
is built from and which is kept up to date with every release. Besides what the manual contains, it describes each
stage of the pipeline with its engines and the datasets MetaKat is trained and evaluated on, with their annotation
instructions. The technical details below that, the data models, every decision rule and all engine options, are in
the READMEs next to the code in the repository.
-->

## Purpose and approach

Scanning produces long, ordered runs of page images with their OCR text. Turning such a run into catalogue records is
mostly manual work: someone has to page through the scans, mark where each volume or issue starts, assign page numbers
and page types, copy the bibliographic data from the title pages and transcribe the tables of contents. MetaKat does
this first pass automatically, and a cataloguer only checks and corrects its proposal against the scan.

MetaKat processes a batch: the page images of one scanning run, in order, with their OCR text. A batch may hold several
documents, such as a bound year of a journal with many issues or several volumes of a multipart work. MetaKat splits
the batch into its documents, links each document to the larger work it belongs to, such as a periodical and its
volume, and describes the parts inside it, such as chapters, articles and reviews. It writes the result as MODS
records under the NDK rules, the form in which Czech libraries record their digitized documents, and it can start from
the catalogue record of the scan in ProArc, so it fits into the libraries' existing digitization workflow.

Every value MetaKat produces, such as a title, an author or a page number, comes with three pieces of information.
Its **confidence** says how sure MetaKat is about the value. Its **evidence** says on which page the value was found
and exactly which printed words it was read from, so a cataloguer can check it against the scan and tell values read
directly from the page from those MetaKat inferred. Its **source** says who produced it: the MetaKat run and engine,
or, for a value supplied with the batch, the catalogue record or the person it came from.

MetaKat is the outcome of research in the project, which designed its processing, its methods and its training data:

- **A pipeline for the whole description.** The main outcome of the research is the design of the processing as a
  whole, which takes a raw scanning run to the complete description that a library otherwise makes by hand. It is
  divided into stages (<!-- pdf:skip -->see the figure in [What it recognizes](#what-it-recognizes)<!-- /pdf:skip --><!-- pdf:only
`\hyperref[fig:Home:1]{Figure~\ref*{fig:Home:1}}`{=latex}-->) that follow the way a library describes a scanned
  document: first the pages, then the documents and the periodicals and multipart works they belong to, and last the
  chapters and articles inside each document.
  Each stage decides one part of the description and passes it on as evidence for the next, and every value keeps its
  trace to the printed page. The result is the full structural and bibliographic description of the run, in the form
  the libraries' systems take in.
- **Building on existing metadata.** A batch can come with what is already known about it: a catalogue record from
  ProArc, or values a person has already checked. MetaKat keeps them, uses them to guide its own decisions and fills
  in what is missing. It also compares a catalogue record with what is printed in the scan and warns when they
  disagree, so that a record describing another scan is caught.
- **Processing in context.** MetaKat does not judge a page alone. It reads the batch as one sequence and decides
  every page in the context of the pages around it and of what the earlier stages found. The types of the pages and
  where each document starts, the page numbers of a whole document, and the links between a table of contents and
  the pages it points to are each decided together, so that they stay consistent with each other.
- **Datasets and models for Czech collections.** The detectors, the page-type model and the fine-tuned
  vision-language models are trained on [[Datasets]] annotated in the project from Czech digital libraries, with
  prints from the 15th century to today, following the NDK rules. BiblioPage, the first of them, has been published
  at ICDAR 2025 ([[Publications]]).

<!-- pdf:only
MetaKat is written in Python 3.12, which connects its parts: the data model of the result, the pipeline, its engines
and the worker. Established libraries do the generic work, such as PyTorch for the neural networks, Ultralytics for
the detectors, OR-Tools for constraint solving and vLLM for serving the models, while the methods, the trained models
and the datasets above are MetaKat's own. MetaKat is therefore not an information system assembled from known
methods, nor added functions or an adaptation of an existing application: it is a standalone system that works with
existing ones, such as ProArc and DocAPI, only through their interfaces.
-->

## License

MetaKat's own code is under the [MIT License](https://github.com/DCGM/MetaKat/blob/main/LICENSE). The worker images
also contain [Ultralytics](https://github.com/ultralytics/ultralytics), which runs the YOLO detectors, and
[PyMuPDF](https://github.com/pymupdf/PyMuPDF), which writes the interactive PDF, both under the GNU Affero General
Public License v3. The images as a whole are therefore distributed under AGPL-3.0, and their complete source is the
MetaKat repository with the packages pinned in `metakat/worker/docapi/docker/requirements*.lock`. This does not affect
MetaKat's outputs, nor programs that use MetaKat through its API. The models are each under the license on their
model card: the YOLO detectors under AGPL-3.0, the fine-tuned Qwen models under Apache-2.0 and the PERO OCR model
under BSD-3-Clause.

## What it recognizes

MetaKat works in stages. Each stage builds on the results of the one before it:

![Processing of a batch in the MetaKat Worker](images/pipeline.svg)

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
4. **Table of contents.** MetaKat reads the entries of the table of contents (extraction), finds the pages where
   chapters, articles and reviews open (destination), and links each entry to its opening page (alignment). The
   result is the document's chapter or article/review structure with page ranges and opening-page metadata.

## What you get back

For each batch, MetaKat returns:

- **MetaKat JSON**: one file describing the whole batch, with every page, every document, the hierarchy
  connecting them, and the confidence, evidence and source of each value. This is the complete result, meant to be
  read by other software.
- **MODS records**: one MODS 3.8 record for every title, volume, issue, chapter, article and page, following the NDK
  (Czech National Digital Library) metadata rules, ready to be imported into library systems.

## Using existing metadata

A batch can come with what is already known about it, and MetaKat builds on that instead of starting from scratch:

- **A catalogue record from [ProArc](https://github.com/proarc/proarc).** The titles, volumes and issues it lists
  appear in the result under their ProArc identifiers, so the result can be matched back to the catalogue. MetaKat
  divides the scan into exactly the volumes or issues the record lists, keeps the catalogue values, and adds what it
  reads on the title pages alongside them. When what it reads does not match the record, it warns that the record may
  describe another scan.
- **Values a person has already checked**, such as page numbers, page types, where each document starts, or titles,
  volumes and issues. They are kept exactly as given, and MetaKat uses them as guidance for the rest.

Chapters and articles that are already known are not used yet. How to send either kind of metadata is described in
[[Preparing input]].

## How MetaKat is used

MetaKat runs as a web service. A client application, or a script, sends the batch to the MetaKat API,
waits until processing finishes, and downloads the result. Using it requires an API key. The service and
its API documentation are at <https://metakat.smart.lib.cas.cz/docs>. Its parts, and how a batch passes between them:

![Deployment of the MetaKat service](images/deployment.svg)

The MetaKat API is a deployment of [DocAPI](https://github.com/DCGM/DocAPI), which is developed separately as a
general API for batch document processing, so other applications that need it can use it as well. Behind the API,
MetaKat Workers on GPU machines take the waiting batches one at a time, process them and return the results, so adding
workers lets more batches be processed at once. Administrators issue the API keys and choose the
engines: the versions of MetaKat's models and settings that the workers run.

Some stages, those reading title pages or tables of contents, can use a vision-language model (VLM) instead of a
detector. Every VLM is reached through the same shared layer: the worker sends the images of the pages the stage
reads, with their OCR text, to an OpenAI-compatible inference API, and then locates what the model read in the OCR.
Behind this layer, the model can be either:

- **a local model**, served by vLLM on the worker's own GPU, such as MetaKat's own models fine-tuned for reading
  title pages, tables of contents and the opening pages of chapters and articles. The pages never leave MetaKat's machines.
- **a model at an external provider**: a commercial model from OpenAI, Google or Anthropic, or an open model such as
  Qwen, Mistral or Llama hosted by a provider, a local Czech one among them. The provider receives only the pages
  that stage reads, never the whole batch.

The engine decides which model each stage uses, and every engine's description says whether it sends pages to an
external provider. Engines without a VLM, and engines with local models only, keep the whole batch on MetaKat's own
machines.

<!-- pdf:only
## This manual

This document is MetaKat's user manual and its technical documentation. Its chapters are organized by what you want
to do:

- The **[Technical description](Technical-description)** is for readers who want to know how MetaKat is implemented:
  the pipeline, its engines and how its stages decide.
- The **[User guide](User-guide)** is for anyone sending batches to MetaKat or integrating it into another product:
  what to send, how to send it, what comes back.
- The **[Deployment guide](Deployment-guide)** is for administrators running their own MetaKat service: the
  architecture of the service and how to install, configure and update it.
- The **appendix** lists the fields of the output, the released engines with their models, and the settings of DocAPI
  and the worker.

-->
<!-- pdf:skip -->
## Where to read next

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
