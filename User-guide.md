This guide is for anyone who sends scanned documents to MetaKat and uses what comes back: an archive running a few
batches by hand, or a developer connecting MetaKat to another product. It treats MetaKat as a black box. What goes in,
how to send it, and what comes out are described here; how MetaKat arrives at its results is in the technical
description.

## The service

MetaKat runs as a web service behind an HTTP API, **MetaKatAPI**, built on [DocAPI](https://github.com/DCGM/DocAPI):

- API: <https://metakat.smart.lib.cas.cz>
- Interactive API documentation, with every endpoint, request and response: <https://metakat.smart.lib.cas.cz/docs>

The interactive documentation is the authoritative reference for the API itself. This guide covers what is specific
to MetaKat: the content of the files you send and receive, and the steps and states you meet in practice.

## Access

Every request needs an **API key**, sent in the `X-API-Key` header. Keys are issued by the operators of the service; to
obtain one for the public service, contact <ikohut@fit.vutbr.cz>. A key sees only the jobs created with it.

## Engines

An **engine** is a named, versioned configuration of the MetaKat pipeline. A job runs on one engine; when a job names
none, the default engine is used. The engines available at the time of writing:

| Engine | Version | What it does |
|---|---|---|
| `chapter` (default) | v1.6.0 | Page numbers, page types, bibliographic metadata, and chapter extraction and alignment |
| `monograph` | v1.6.0 | Page numbers, page types and bibliographic metadata, without chapters |

The current list, with descriptions, is returned by `GET /v1/engines`.

## Workflow at a glance

```mermaid
flowchart LR
    A[Create a job:<br/>list of images] --> B[Upload images,<br/>ALTO files,<br/>optional metadata]
    B --> C[Job is queued<br/>automatically]
    C --> D[Poll the job state]
    D --> E[Download result.zip:<br/>MetaKat JSON + MODS]
```

1. **Create a job** with the list of page images of one batch, in order.
2. **Upload** every image, its ALTO file, and optionally one metadata file (ProArc record, known values). The job is
   queued as soon as the last required file arrives; there is no separate start request.
3. **Poll** the job until it is `done`.
4. **Download** the result: a ZIP archive with the MetaKat JSON and the MODS records.

## Pages of this guide

- [[Preparing input]]: what a batch is, image and ALTO requirements, and the optional metadata file.
- [[Running jobs through DocAPI]]: the requests step by step, job states, the responses you are likely to meet, and a
  ready-made command-line client.
- [[Output formats]]: the content of `result.zip`, the MetaKat JSON and the MODS records.
- [[MetaKatIO reference]]: the MetaKat JSON field by field, for integrators.

## Current limitations

- Every page needs an ALTO file; MetaKat does not run OCR itself.
- Chapters are extracted for books. Journal articles and reviews are not extracted yet.
- Only page numbers and page types can be supplied as fixed, already-known values (see [[Preparing input]]).
