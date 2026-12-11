MetaKat reads digitized books and periodicals and describes them: it finds where each document begins and
ends, what every page is, what is printed on the title pages, and how the table of contents maps onto the
pages. Its output is structured, catalog-ready metadata, so that people describing a scanned collection
can check and correct a proposal instead of typing everything by hand.

<!-- pdf:skip -->
MetaKat is an output of the project Smart digiline – machine learning for digitization of printed heritage
(ID: DH23P03OVV066), funded by the Ministry of Culture of the Czech Republic from the research programme NAKI III.
More info at <https://smart.lib.cas.cz/>.

Software MetaKat je výstupem projektu Smart digilinka – strojové učení pro digitalizaci tištěného dědictví
(ID: DH23P03OVV066) podpořeného z dotačního programu Ministerstva kultury ČR NAKI III. Více o projektu
<https://smart.lib.cas.cz/>.
<!-- /pdf:skip -->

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

Every value MetaKat produces, such as a title, an author or a page number, comes with three pieces of information.
Its **confidence** says how sure MetaKat is about the value. Its **evidence** says on which page the value was found
and exactly which printed words it was read from, so a cataloguer can check it against the scan and tell values read
directly from the page from those MetaKat inferred. Its **source** says who produced it: the MetaKat run and engine,
or, for a value supplied with the batch, the catalogue record or the person it came from.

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

## What is new in MetaKat

MetaKat automates the first pass over a whole scanning run, which until now has been left to people. Its methods,
models and training data were developed for this purpose in the project, and they bring the following:

- **The batch read as one sequence.** A page is not classified alone. One model reads the whole batch, each page by
  its image, OCR text, layout and page number, and decides the type and side of every page and where each document
  starts. This is how a bound year of a journal is split into its issues without a person paging through it.
- **Pagination solved as a sequence.** Printed page numbers are checked against each other, so misread numbers are
  corrected, missed ones recovered and unnumbered pages labelled under the NDK rules.
- **A bibliographic hierarchy, not only fields.** From the title pages MetaKat reads names together with their
  roles and which values belong together, and it binds the documents into monographs, multipart works, or a
  periodical's titles, volumes and issues.
- **A table of contents linked to the pages.** Entries are matched to the pages where chapters and articles open by a
  constraint solver that resolves them together, anchored by the page references that are unambiguous. An entry
  without a consistent page is left without one rather than guessed.
- **Evidence for every value.** Even when a vision-language model reads a page, its answer is located among the
  page's OCR words, so every value, read or inferred, can be traced to the scan and checked there.
- **A catalogue record as a constraint.** A supplied ProArc record decides how the scan is divided, and a record that
  does not match what is printed is reported instead of being silently accepted.
- **Models and data of its own.** The detectors, the page-type model and the fine-tuned vision-language models are
  trained on [[Datasets]] annotated in the project, from which BiblioPage has been published at ICDAR 2025
  ([[Publications]]). The models run locally, so the pages need not leave the institution.

<!-- pdf:only
MetaKat is written in Python 3.12, which connects the parts: the data model of the result, the pipeline, its engines
and the worker. Established libraries do the generic work, such as PyTorch for the neural networks, Ultralytics for
the detectors, OR-Tools for constraint solving and vLLM for serving the models. What is new is what MetaKat builds
with them: the methods, the trained models and the datasets listed above. MetaKat is thus neither an information
system assembled from known methods nor added functions of an existing application. It is a new, standalone system
that also works with existing ones, such as ProArc and DocAPI, through their interfaces.
-->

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

## Where to read next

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

- The **[User guide](User-guide)** is for anyone sending batches to MetaKat or integrating it into another product:
  what to send, how to send it, what comes back.
- The **[Deployment guide](Deployment-guide)** is for administrators running their own MetaKat service.
- The **[Technical description](Technical-description)** is for readers who want to know how the pipeline works
  inside and how its stages decide.
- The **appendix** lists the fields of the output, the released engines with their models, and the settings of DocAPI
  and the worker.

The online documentation, which also describes each stage of the pipeline with its engines, the datasets MetaKat is
trained and evaluated on and their annotation instructions, is at <https://github.com/DCGM/MetaKat/wiki>.
-->

The source code is at <https://github.com/DCGM/MetaKat>.
