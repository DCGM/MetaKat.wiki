This guide is for anyone who sends scanned documents to MetaKat and uses what comes back: an archive running a few
batches by hand, or a developer connecting MetaKat to another product. It treats MetaKat as a black box. What goes in,
how to send it, and what comes out are described here; how MetaKat arrives at its results is in the technical
description.

## The service

MetaKat runs as a web service, **MetaKatAPI**, an HTTP API built on [DocAPI](https://github.com/DCGM/DocAPI). One
public instance is currently available, at <https://metakat.smart.lib.cas.cz>. Its interactive Swagger documentation,
at [`/docs`](https://metakat.smart.lib.cas.cz/docs), lists every endpoint with its requests and responses and lets you
try them out; it is the authoritative reference for the API itself. A monitor page, at
[`/monitor`](https://metakat.smart.lib.cas.cz/monitor), shows the progress of your jobs and the activity of the
service once you sign in with your API key.

Every request needs an **API key**, sent in the `X-API-Key` header; a key sees only the jobs created with it. Keys for
the public instance are requested at <ikohut@fit.vutbr.cz>. The service can also e-mail you a report when each of
your jobs finishes. The reports go to an address stored with your key, which only the operators can set: give the
address when you request the key, or ask them to add it later (see
[DocAPI administration](DocAPI-administration#keys)).

## Workflow at a glance

A job is created, filled with files, processed, and its result downloaded:

<!-- pdf:place b -->
```mermaid
%%{init: {"flowchart": {"rankSpacing": 30, "padding": 12}}}%%
flowchart LR
    A[Create<br/>a job] --> B[Upload images,<br/>ALTO, metadata]
    B --> C[Queued<br/>automatically]
    C --> D[Poll the<br/>job state]
    D --> E[Download<br/>result.zip]
```

1. **Create a job**, optionally naming the [engine](#engines) to run.
2. **Upload images, ALTO, metadata**: every page image, its ALTO file, and optionally one metadata file (ProArc
   record, known values).
3. **Queued automatically**: the job is queued as soon as the last required file arrives; there is no separate start
   request.
4. **Poll the job state** until it is `done`.
5. **Download result.zip**: a ZIP archive with the MetaKat JSON and the MODS records.

## Engines

An **engine** is a named, versioned configuration of the MetaKat pipeline. A job runs on one engine; when a job names
none, the default engine is used. The pipeline has four stages (see [What it recognizes](Home#what-it-recognizes)):
1. page numbers, 2. page types and document boundaries, 3. bibliographic metadata and 4. table of contents, whose
extraction reads the TOC pages, destination finds the pages where chapters and articles open, and alignment links the
two. Every engine runs stages 1 to 3; the chapter and article engines also run stage 4. Stages 1 and 2 and alignment
work the same in every engine; the engines differ in the models of the other parts. The engines MetaKat ships, at the
time of writing at v1.9.0, except `chapter.vlm` and `monograph.vlm` at v1.11.0 and `article.vlm`, `periodical.vlm`
and the GPT-6 Luna chapter and article engines at v1.10.0:

| Engine | Documents | Bibliographic metadata | TOC extraction | TOC destination |
|---|---|---|---|---|
| `monograph` | Books | YOLO | - | - |
| `monograph.vlm` | Books | Qwen | - | - |
| `monograph.openai.gpt-6-luna.medium` | Books | GPT-6 Luna | - | - |
| `chapter` | Books | YOLO | YOLO | YOLO |
| `chapter.vlm` | Books | Qwen | Qwen | Qwen |
| `chapter.openai.gpt-6-luna.medium` | Books | GPT-6 Luna | GPT-6 Luna | Qwen |
| `periodical` | Periodicals | YOLO | - | - |
| `periodical.vlm` | Periodicals | Qwen | - | - |
| `periodical.openai.gpt-6-luna.medium` | Periodicals | GPT-6 Luna | - | - |
| `article.vlm` | Periodicals | Qwen | Qwen | Qwen |
| `article.openai.gpt-6-luna.medium` | Periodicals | GPT-6 Luna | GPT-6 Luna | Qwen |

- **YOLO**: MetaKat's detectors, trained for books or periodicals, finding the fields, entries and headings on a page;
  the text inside comes from the ALTO.
- **Qwen**: MetaKat's fine-tuned vision-language models, run on MetaKat's own servers. They read title pages, a whole
  table of contents with its hierarchy, and the opening pages of chapters, articles and reviews, and read more fields
  than the detectors, such as name details, parallel titles and the statements that belong together.
- **GPT-6 Luna**: OpenAI's general vision-language model, reached through OpenRouter with medium reasoning effort.

The engines whose name contains `openai` send selected page images and their text to this external service. Requests
use zero data retention; do not send private data unless you have decided that this is sufficient for you. The other
engines process everything on MetaKat's own servers. The GPT-6 Luna chapter and article engines read the opening
pages there too, with Qwen, so only title pages and TOC pages leave. The models of every engine are listed in
[Engines and models](Engines-and-models#the-released-engines).

Which of them a service offers, and which is its default, is up to its operators. `GET /v1/engines` returns the engines
available to you, with their descriptions.

## Current limitations

- Every page needs an ALTO file; MetaKat does not run OCR itself.
- A batch holds one kind of document: books, the parts of one multipart work, or one periodical. Do not mix them.
- Known values can be supplied for page numbers, page types, and titles, volumes and issues (see [[Preparing input]]);
  supplied chapters and articles are not taken into account yet.

## Pages of this guide

- [[Preparing input]]: the batch directory, image and ALTO requirements, and the optional supplied metadata.
- [[Running jobs through DocAPI]]: the requests in the order of the API documentation, from creating a job to
  downloading its result, the responses you are likely to meet, and two ready-made command-line clients.
- [[Output formats]]: the result archive, hierarchy, field-by-field JSON/MODS mappings and JSON examples.
