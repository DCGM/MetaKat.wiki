An **engine** is what a job runs: a pipeline configuration, registered in DocAPI under a name and a version, together
with a **package**, a ZIP of the model files the configuration points to. This page describes how to put an engine
together and which models each part of the pipeline needs. How to register it is in
[DocAPI administration](DocAPI-administration#engines), and what the configuration can contain is in
[[Configuration reference]].

## The engine registry

Every engine MetaKat ships is defined in the
[engine registry](https://github.com/DCGM/MetaKat/blob/main/engines/README.md), the `engines/` directory of the
repository, and its package is built from there with the models published on Hugging Face. Nothing in a package is
made by hand: an engine version is its entry in the registry, and the models it names at their tags.

```text
engines/
  models.yaml                      the models: Hugging Face repo, tag, files and their sha256
  stages/<stage>/<name>.yaml       one stage's configuration, shared by the engines that use it
  <engine>/<version>.yaml          one engine version: its description and its stages
  <engine>/<version>.lock.json     what that version resolves to, written once
```

A stage configuration refers to model files as `model:<repo name>@<tag>/<path>` rather than by a path; the build
replaces each reference by the file's place in the package. An engine version picks a stage file for each stage it
runs, and may override settings of one:

```yaml
name: chapter.vlm
version: v1.11.0
description: |
  ...shown to the users, in Czech and English...
stages:
  page_number: page_number/metakat-page-number-yolo-v1.0.3
  page_type: page_type/metakat-page-type-v1.0.4
  biblio: biblio/metakat-monograph-biblio-qwen-v1.0.0
  toc: toc/metakat-chapter-toc-qwen-v1.1.0
```

**A released version never changes.** The lock file records every file of the version with its sha256, a test checks
every version against its lock, and another checks its configuration against the pipeline the way a job would. A
changed model, stage or description is a new version.

### Building and registering an engine

The build needs the `registry` extra (`pip install -e ".[registry]"`). It downloads each model at its tag, checks every
file's sha256, and writes the package; with `--upload` it also registers the version in DocAPI and uploads its ZIP:

```bash
python -m metakat.engine_registry list
DOCAPI_API_KEY=... python -m metakat.engine_registry build chapter.vlm --output-dir DIR \
    --cache-dir HF_CACHE --link --upload --docapi-url https://... --cleanup
```

- An engine named without a version is built at its latest version; `--all` builds the latest version of every engine.
- A version is created in DocAPI inactive and not default. Activating it, which deactivates the other versions of its
  name, is the deployment's decision: pass `--activate`, or do it in [DocAPI administration](DocAPI-administration#engines).
- Pipeline engines are created public, the shared OCR private.
- A version DocAPI already has is skipped; one it has with a different definition stops the run.
- Lost connections and server errors are retried; a run that fails part way can simply be run again, and does only
  what is missing.

The management key is read from `DOCAPI_API_KEY` or `--docapi-api-key-file`, never from the command line.

### Adding an engine version

1. Add any new model to `models.yaml`, with its files and their sha256 at the tag on Hugging Face.
2. Add a stage file for a stage that is new or changed; leave the existing ones as they are.
3. Add `<engine>/<version>.yaml`.
4. Run `python -m metakat.engine_registry lock <engine> <version>` and the tests, and commit both files.
5. Build and upload it as above.

### The package

The build writes the package as a directory with the configuration at its root (`engine_config.json`, and
`engine_config.yaml` as its readable copy) and the model files below it in `models/<repo name>/`. A model shared by
several stages is in the package once. With `--zip` it is also packed as the ZIP the workers download, and
`<engine>.<version>.build.json` records where every file came from.

The worker unpacks the package into its own directory and resolves the paths of the configuration against it. A path
leading outside the package, absolute or through a symbolic link, fails the job.

To try a configuration before registering it, run it locally on a test batch, see
[Installing MetaKat](Installing-MetaKat#running-metakat-locally): a configuration error then shows at once rather than
as a failed job.

## Models

The trained MetaKat models are published on Hugging Face under [BUT-FIT](https://huggingface.co/BUT-FIT), each version
under its own tag:

| Stage | Engine | Model |
|---|---|---|
| Page numbers | `page_number_core_engine_yolo` | [metakat-page-number-yolo](https://huggingface.co/BUT-FIT/metakat-page-number-yolo): a YOLO detector of printed page numbers. |
| Page types | `page_type_core_engine_context` | [metakat-page-type](https://huggingface.co/BUT-FIT/metakat-page-type): the context classifier exported from [classification-with-context](https://github.com/DCGM/classification-with-context), with the DINOv2 image encoder and the mmBERT text encoder it was trained with. |
| Page types | `page_type_core_engine_vit` | A Hugging Face ViT image classifier (`model_dir`) that classifies each page on its own. No released engine uses it. |
| Bibliographic metadata | `biblio_core_engine_yolo_monograph`, `biblio_core_engine_yolo_periodical` | [metakat-monograph-biblio-yolo](https://huggingface.co/BUT-FIT/metakat-monograph-biblio-yolo), [metakat-periodical-biblio-yolo](https://huggingface.co/BUT-FIT/metakat-periodical-biblio-yolo): YOLO detectors of the fields on monograph or periodical title pages. |
| Bibliographic metadata | `biblio_core_engine_vlm_monograph`, `biblio_core_engine_vlm_periodical` | [metakat-monograph-biblio-qwen](https://huggingface.co/BUT-FIT/metakat-monograph-biblio-qwen), [metakat-periodical-biblio-qwen](https://huggingface.co/BUT-FIT/metakat-periodical-biblio-qwen): fine-tuned local Qwen3.5 models reading monograph or periodical title pages. |
| Bibliographic metadata | `biblio_core_engine_vlm_prompts_monograph`, `biblio_core_engine_vlm_prompts_periodical` | A general vision-language model with bundled prompts, see [Vision-language models](#vision-language-models). |
| TOC, books | `toc_core_engine_pipeline` with YOLO engines | [metakat-chapter-toc-yolo](https://huggingface.co/BUT-FIT/metakat-chapter-toc-yolo) reads the TOC pages, [metakat-chapter-title-page-yolo](https://huggingface.co/BUT-FIT/metakat-chapter-title-page-yolo) the chapter headings. |
| TOC, books | `toc_extraction_engine_vlm_windowed`, `toc_destination_engine_vlm_chapter_opening` | [metakat-chapter-toc-qwen](https://huggingface.co/BUT-FIT/metakat-chapter-toc-qwen) reads book TOCs, [metakat-chapter-title-page-qwen](https://huggingface.co/BUT-FIT/metakat-chapter-title-page-qwen) the chapter openings; both are fine-tuned local Qwen3.5 models. |
| TOC, periodicals | `toc_extraction_engine_vlm_windowed`, `toc_destination_engine_vlm_article_opening` | [metakat-article-toc-qwen](https://huggingface.co/BUT-FIT/metakat-article-toc-qwen) reads article TOCs, [metakat-article-title-page-qwen](https://huggingface.co/BUT-FIT/metakat-article-title-page-qwen) the article and review openings. |
| Shared OCR | `ocr` | [pero-ocr-eu-cz-print-newspapers](https://huggingface.co/BUT-FIT/pero-ocr-eu-cz-print-newspapers): the PERO OCR model the stages read text lines with, see [Shared components](Shared-components#line-ocr). |

The `bind` engines and `toc_alignment_engine_fuzzy` need no model files. The context page-type classifier works only
with the exact encoders it was trained with; its repository holds all three, and its configuration can check the image
encoder's sha256 before loading it.

### The shared OCR

The OCR is not part of a pipeline engine. DocAPI serves it to the workers as its own private engine, `ocr`, and a worker
uses the most recently uploaded active version. It is registered in the registry under the name and tag of its model,
with the OCR configuration in place of stages, and built and uploaded like any other engine. Its checkpoint comes twice,
for the GPU and for the CPU, so one package runs on any worker.

### Vision-language models

`biblio_core_engine_vlm_prompts_{monograph,periodical}` and the TOC VLM engines (`toc_extraction_engine_vlm_prompts`, `toc_extraction_engine_vlm_windowed`, `toc_destination_engine_vlm_article_opening`) read title pages, tables of contents, or article opening pages with a vision-language model instead of a detector. The model is either:

- **behind an API**: any OpenAI-compatible endpoint, such as [OpenRouter](https://openrouter.ai/), OpenAI or your own
  vLLM server. The configuration names the endpoint, the model, e.g. `qwen/qwen3-vl-235b-a22b-instruct`, and in
  `api_key_env` the environment variable holding the key. The key itself stays on the workers, see
  [Deploying the worker](Deploying-the-worker#vision-language-models), and never appears in the engine or the job.
- **local**: the model's files go into the package like any other model, configured under `vlm.vllm_server`, and the
  worker serves them with vLLM while the stage runs. The worker machine needs vLLM installed and a GPU that can hold the
  model.

```json
{
  "name": "biblio_core_engine_vlm_prompts_monograph",
  "vlm": {
    "api_url": "https://openrouter.ai/api/v1",
    "model": "qwen/qwen3-vl-235b-a22b-instruct",
    "api_key_env": "OPENROUTER_API_KEY"
  }
}
```

With an API model, page images leave your infrastructure for the API provider; choose the provider accordingly.

## The released engines

An engine runs the stages its configuration contains, in the fixed order 1. page numbers, 2. page types and document
boundaries, 3. bibliographic metadata, 4. table of contents; a stage left out is skipped. Engines that differ in their
stages or models are separate engines. The registry defines these, each at its latest version:

| Engine | Version | Bibliographic metadata | TOC extraction | TOC destination | External service |
|---|---|---|---|---|---|
| `monograph` | v1.9.0 | metakat-monograph-biblio-yolo | - | - | no |
| `monograph.vlm` | v1.11.0 | metakat-monograph-biblio-qwen | - | - | no |
| `monograph.openai.gpt-6-luna.medium` | v1.9.0 | GPT-6 Luna | - | - | yes |
| `chapter` | v1.9.0 | metakat-monograph-biblio-yolo | metakat-chapter-toc-yolo | metakat-chapter-title-page-yolo | no |
| `chapter.vlm` | v1.11.0 | metakat-monograph-biblio-qwen | metakat-chapter-toc-qwen | metakat-chapter-title-page-qwen | no |
| `chapter.openai.gpt-6-luna.medium` | v1.10.0 | GPT-6 Luna | GPT-6 Luna | metakat-chapter-title-page-qwen | yes |
| `periodical` | v1.9.0 | metakat-periodical-biblio-yolo | - | - | no |
| `periodical.vlm` | v1.10.0 | metakat-periodical-biblio-qwen | - | - | no |
| `periodical.openai.gpt-6-luna.medium` | v1.9.0 | GPT-6 Luna | - | - | yes |
| `article.vlm` | v1.10.0 | metakat-periodical-biblio-qwen | metakat-article-toc-qwen | metakat-article-title-page-qwen | no |
| `article.openai.gpt-6-luna.medium` | v1.10.0 | GPT-6 Luna | GPT-6 Luna | metakat-article-title-page-qwen | yes |

All of them run stage 1, page numbers, with metakat-page-number-yolo and stage 2, page types and document boundaries,
with metakat-page-type; alignment, the third part of stage 4, needs no model. GPT-6 Luna is reached through OpenRouter
with medium reasoning effort. The engines marked as using an external service send selected page images and their text
to it; their descriptions say so to the users. The engines with a Qwen model, the four `.vlm` engines and the GPT-6
Luna chapter and article engines, serve it with vLLM on the worker, so they need a worker running the `-vllm` image, see [Deploying the worker](Deploying-the-worker#docker).
