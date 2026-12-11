This guide is for anyone who sends scanned documents to MetaKat and uses what comes back: an archive running a few
batches by hand, or a developer connecting MetaKat to another product. It treats MetaKat as a black box. What goes in,
how to send it, and what comes out are described here; how MetaKat arrives at its results is in the technical
description.
<!-- pdf:only
The [User guide on the MetaKat wiki](https://github.com/DCGM/MetaKat/wiki/User-guide) is its maintained version, kept
up to date with every release, and the full reference of the API is the service's Swagger documentation.
-->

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
[Deploying DocAPI](Deploying-DocAPI#keys)).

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
1. page numbers, 2. page types and document boundaries, 3. bibliographic metadata and 4. table of contents. MetaKat
provides four engines, each for one kind of batch:

| Engine | For |
|---|---|
| `monograph` | Books: stages 1 to 3. |
| `chapter` | Books with their chapters: all four stages. |
| `periodical` | Periodicals: stages 1 to 3. |
| `article` | Periodicals with their articles: all four stages. |

Each comes in variants that read title pages and tables of contents with different models; the name of the variant
follows the engine's, as in `chapter.vlm`:

- **no suffix**: MetaKat's YOLO detectors, which find the fields, entries and headings on a page and take their text
  from the ALTO. `article` has no such variant.
- **`.vlm`**: MetaKat's fine-tuned Qwen vision-language models, run on the service's own servers. They read a whole
  table of contents with its hierarchy and more fields than the detectors, such as name details, parallel titles and
  the statements that belong together.
- **`.openai.gpt-6-luna.medium`**: OpenAI's general model GPT-6 Luna, reached through OpenRouter, for title pages and
  tables of contents; the chapter and article openings are read with Qwen.

The `.openai` variants send the title pages and TOC pages they read, with their text, to this external service.
Requests use zero data retention; do not send private data unless you have decided that this is sufficient for you.
The other variants process everything on the service's own servers. The models and versions of every engine are
listed in [[Engines and models]].

Which engines a service offers, and which is its default, is up to its operators. `GET /v1/engines` returns the engines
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
