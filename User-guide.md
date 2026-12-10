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
none, the default engine is used. The engines MetaKat ships, at the time of writing all at v1.9.0:

| Engine | Use for | What it extracts |
|---|---|---|
| `monograph` | Books, standalone or the parts of one multipart work | Page numbers, page types, separate books or parts, bibliographic details |
| `chapter` | Books | As `monograph`, plus the table of contents linked to the chapter pages |
| `chapter.vlm` | Books | As `chapter`, with a hierarchical table of contents read by a local fine-tuned VLM |
| `periodical` | Periodicals | Page numbers, page types, separate issues, bibliographic details of issues, volumes and title |
| `article.vlm` | Periodicals | As `periodical`, plus articles and reviews from the tables of contents and the article opening pages |
| `*.openai.gpt-6-luna.medium` | As the engine named before the dot | Bibliographic details, and for `chapter` the table of contents, read by GPT-6 Luna through OpenRouter |

The engines whose name contains `openai` send selected page images and their text to an external AI service. Requests
use zero data retention; do not send private data unless you have decided that this is sufficient for you. The other
engines process everything on MetaKat's own servers.

Which of them a service offers, and which is its default, is up to its operators. `GET /v1/engines` returns the engines
available to you, with their descriptions.

## Pages of this guide

- [[Preparing input]]: what a batch is, image and ALTO requirements, and the optional metadata file.
- [[Running jobs through DocAPI]]: the requests step by step, job states, the responses you are likely to meet, and a
  ready-made command-line client.
- [[Output formats]]: the result archive, hierarchy, field-by-field JSON/MODS mappings and JSON examples.

## Current limitations

- Every page needs an ALTO file; MetaKat does not run OCR itself.
- A batch holds one kind of document: books, the parts of one multipart work, or one periodical. Do not mix them.
- Known values can be supplied for page numbers, page types, and titles, volumes and issues (see [[Preparing input]]);
  supplied chapters and articles are not taken into account yet.
