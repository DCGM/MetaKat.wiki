An **engine** is what a job runs: a pipeline configuration, registered in DocAPI under a name and a version, together
with a **package**, a ZIP of the model files the configuration points to. This page describes how to put an engine
together and which models each part of the pipeline needs. How to register it is in
[DocAPI administration](DocAPI-administration#engines), and what the configuration can contain is in
[[Configuration reference]].

## The engine package

A package is a directory with the configuration at its root and the files of every engine below it, one directory per
pipeline stage, then per `core` or `bind` engine, then per model, named after the engine and the date of the model:

```text
engine_config.yaml
engine_config.json
page_number/core/page_number_core_engine_yolo.2026-02-28/best.pt
page_type/core/page_type_core_engine_vit.2026-08-05/{config.json, model.safetensors, preprocessor_config.json}
biblio/core/biblio_core_engine_yolo.2026-12-08/best.pt
toc/core/toc_core_engine_pipeline/stages/toc_destination_engine_yolo_alto/best.pt
toc/core/toc_core_engine_pipeline/stages/toc_extraction_engine_yolo_alto/best.pt
```

Only the paths in the configuration matter to MetaKat; the layout is a convention that keeps the models of different
stages and dates apart. Every path in the configuration is relative to the package root:

```yaml
page_number:
  core:
    name: page_number_core_engine_yolo
    model_path: page_number/core/page_number_core_engine_yolo.2026-02-28/best.pt
    # ...
  bind:
    name: page_number_bind_engine_base
```

The worker unpacks the package into its own directory and resolves the paths against it. A path leading outside the
package, absolute or through a symbolic link, fails the job.

The configuration travels to DocAPI as JSON, in the engine's `definition`; `engine_config.yaml` is only the readable
copy kept with it. Convert and pack from inside the directory, so the files sit at the root of the ZIP:

```bash
cd monograph-v1.9.0
python -c 'import json, sys, yaml; json.dump(yaml.safe_load(open("engine_config.yaml")), sys.stdout, indent=2)' \
    > engine_config.json
zip -r -n .safetensors:.pt:.bin ../monograph-v1.9.0.zip .
```

The `-n .safetensors:.pt:.bin` flag stores already-incompressible model weights without wasting time on DEFLATE, which matters for multi-gigabyte local VLM engine packages (`chapter.vlm`, `article.vlm`).

Before registering the engine, run it locally on a test batch with the same configuration, see
[Installing MetaKat](Installing-MetaKat#running-metakat-locally). A configuration error then shows at once rather than
as a failed job.

## Models

Each engine reads its model files from the paths in its configuration.

<!-- pdf:skip -->
- [ ] **TODO:** publish the trained MetaKat models and link each of them in the table below.
<!-- /pdf:skip -->

| Stage | Engine | Model files |
|---|---|---|
| Page numbers | `page_number_core_engine_yolo` | A YOLO detector (`.pt`) of printed page numbers. |
| Page types | `page_type_core_engine_vit` | A Hugging Face ViT image classifier, as a directory (`model_dir`). Classifies each page on its own. |
| Page types | `page_type_core_engine_context` | The context classifier exported from [classification-with-context](https://github.com/DCGM/classification-with-context) (`checkpoint_path`), and the two encoders it was trained with: the DINOv2 image encoder (`image_checkpoint_path`) and [mmBERT-base](https://huggingface.co/jhu-clsp/mmBERT-base) (`text_model_dir`). |
| Bibliographic metadata | `biblio_core_engine_yolo_monograph`, `biblio_core_engine_yolo_periodical` | A YOLO detector of the bibliographic fields on monograph or periodical title pages. |
| Bibliographic metadata | `biblio_core_engine_vlm_prompts_monograph`, `biblio_core_engine_vlm_prompts_periodical` | A general vision-language model with bundled monograph or periodical prompts, either behind an API or local, see [Vision-language models](#vision-language-models). |
| TOC (chapters & articles) | `toc_core_engine_pipeline` | Composes `extraction` (`toc_extraction_engine_yolo_alto` YOLO detector, `toc_extraction_engine_vlm_prompts` prompt-based VLM, or `toc_extraction_engine_vlm_windowed` fine-tuned local Qwen3.5 windowed VLM), `destination` (`toc_destination_engine_yolo_alto` YOLO detector for book chapters, or `toc_destination_engine_vlm_article_opening` fine-tuned local Qwen3.5 VLM for article/review openings), and `alignment` (`toc_alignment_engine_fuzzy`, no model). |

The `bind` engines need no model files.

The context page-type classifier works only with the exact encoders it was trained with. mmBERT-base is public; download
the revision it was trained with into the package:

```bash
hf download jhu-clsp/mmBERT-base --revision c5955035435e2bf121cde7f3c8863ef52ff35d82 \
    --local-dir page_type/core/mmbert
```

The image encoder is a DINOv2 ViT-B/14 with registers exported from LightlyTrain, the one the classifier was trained
with, and belongs with the trained models; a public DINOv2 checkpoint is not a substitute. Setting its SHA-256 as
`image_checkpoint_sha256` makes a wrong file rejected before it is loaded.

### Vision-language models

`biblio_core_engine_vlm_prompts_{monograph,periodical}` and the TOC VLM engines (`toc_extraction_engine_vlm_prompts`, `toc_extraction_engine_vlm_windowed`, `toc_destination_engine_vlm_article_opening`) read title pages, tables of contents, or article opening pages with a vision-language model instead of a detector. The model is either:

- **behind an API**: any OpenAI-compatible endpoint, such as [OpenRouter](https://openrouter.ai/), OpenAI or your own
  vLLM server. The configuration names the endpoint, the model, e.g. `qwen/qwen3-vl-235b-a22b-instruct`, and in
  `api_key_env` the environment variable holding the key. The key itself stays on the workers, see
  [Deploying the worker](Deploying-the-worker#vision-language-models), and never appears in the engine or the job.
- **local**: the model's files go into the package like any other model, and the worker serves them with vLLM while the
  stage runs. The worker machine needs vLLM installed and a GPU that can hold the model.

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

## Choosing the stages

An engine runs the stages its configuration contains, in the fixed order page numbers, page types, bibliographic
metadata, TOC; a stage left out is skipped. Engines differing only in their stages or models are therefore separate
engines — for example `monograph` vs. `chapter` (YOLO TOC) vs. `chapter.vlm` (local fine-tuned TOC VLM), and
`periodical` vs. `article.vlm` (local fine-tuned article TOC + opening-page VLMs).
