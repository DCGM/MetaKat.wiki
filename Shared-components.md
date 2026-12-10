<!-- summarizes: metakat/common/README.md, metakat/common/vlm/README.md @ bb4fa8f -->

Several pipeline stages share three components: common data models, a line OCR engine, and a client for
vision-language models (VLMs). This page describes what they do and how they are configured. Their full
documentation is in the [common README](https://github.com/DCGM/MetaKat/blob/main/metakat/common/README.md) and the
[VLM client README](https://github.com/DCGM/MetaKat/blob/main/metakat/common/vlm/README.md).

## Common models

All stages describe what they read with the same small set of models:

- `BoundingBox`: a rectangle on the page;
- `PageDimensions`: the size of a page image or ALTO canvas;
- `DetectionEvidence`: a text read from a page, with its confidence, bounding box, page and, where available, the
  IDs of the ALTO blocks, lines and words it was read from.

Each value MetaKat writes is created from such evidence. This is how every value in the output keeps the page,
region and ALTO words it was read from.

## Runtime device selection

`metakat.common.device` centralizes device selection for all in-process engines (shared OCR, YOLO, and page-type).
Processes set `METAKAT_DEVICE` or pass `--device` (`auto`, `cpu`, `cuda`, or `cuda:<index>`, zero-based within visible
`CUDA_VISIBLE_DEVICES`). `auto` uses `cuda:0` when CUDA is available and falls back to `cpu`; explicit CUDA requests
fail clearly when unavailable or out of range.

Portable engine archives omit `device` so the MetaKat process controls all in-process models uniformly, while an
optional `device` key remains available in stage configs (and legacy `yolo_device` in YOLO configs) for tailored
per-model setups. Local vLLM servers (including fine-tuned VLM models) run in a separate subprocess and never set a
device in engine configs; they use `VLLM_CUDA_VISIBLE_DEVICES` (or inherited `CUDA_VISIBLE_DEVICES`). See
[Settings reference](Settings-reference#worker) for deployment details.

## Line OCR

Some stages read short texts directly from the scan instead of relying on the ALTO, for example the page-number
stage reads each detected number. They use a shared line OCR engine based on exported
[PERO OCR](https://github.com/DCGM/pero-ocr) models (CTC or Transformer). It takes cropped text lines and returns
their transcriptions.

The OCR model is not part of each engine. It is published once in DocAPI as a private engine named `ocr`, built from
the [engine registry](https://github.com/DCGM/MetaKat/blob/main/engines/README.md): a ZIP with a `config.json` and the PERO model, with both the
CUDA checkpoint and its `.cpu` variant. The worker fetches the most
recently uploaded active version, caches it, and chooses the matching checkpoint variant at load time according to
MetaKat's resolved runtime device. Standalone runs pass the configuration with `--ocr-engine-config`. When no OCR
model is available, stages fall back to the ALTO text.

## Vision-language model client

Every engine that reads pages with a VLM uses one shared client: the bibliographic VLM engines, the TOC extraction
VLM engines and the article-opening engine. The engine supplies its prompts, a JSON schema of the expected answer,
and the mapping of the answer to its result. The client handles everything else: sending the request, enforcing the
JSON format, retries, image sizes, costs and reports.

### Endpoints

The client works with any OpenAI-compatible endpoint:

| Provider | `api_url` |
|---|---|
| OpenAI | `https://api.openai.com/v1` |
| OpenRouter, which also serves Anthropic, Google, Qwen and other models | `https://openrouter.ai/api/v1` |
| A local vLLM server | for example `http://localhost:8000/v1` |

### Configuration

An engine configures the client in its `vlm` mapping:

```json
"vlm": {
  "api_url": "https://openrouter.ai/api/v1",
  "model": "qwen/qwen3-vl-8b-instruct",
  "api_key_env": "OPENROUTER_API_KEY",
  "response_format": "schema",
  "max_attempts": 3,
  "zdr": true
}
```

The main settings:

| Key | Meaning |
|---|---|
| `api_url`, `model` | The endpoint and the model name it knows. |
| `api_key_env` | The environment variable that holds the API key on the worker, so the key does not travel with the job. `api_key` gives the key directly. |
| `response_format` | How the model is held to JSON: `schema` (structured output), `json` (JSON mode) or `raw` (the prompt only), depending on what the model supports. |
| `max_attempts` | How many times an invalid answer is requested again. |
| `zdr` | OpenRouter only: use only endpoints that do not retain data. |
| `image_preprocessing` | How far large images are scaled down before sending. |
| `prompt_cache` | Whether the shared part of the prompt is cached across requests. |
| `pricing` | Token prices, for an endpoint that does not report the cost. |

API keys never appear in the logs.

### Answers, retries and costs

Every answer must parse as JSON and validate against the engine's schema. An invalid answer is requested again, up
to `max_attempts` times. Errors that retrying cannot fix, such as a wrong key or an unknown model, fail at once.

Every call is recorded in the result as a `vlm_processing_reports` entry. It holds the model and provider that served
it, the tokens used, the cost, the pages sent with their image sizes, and the prompt files with their checksums.
Each call is recorded once, so the reports add up to what a batch cost. When the cost is not known, it is left empty
rather than reported as zero.

### Image size

Large scans are scaled down before sending, keeping the aspect ratio. By default an image has at most 12 million
pixels. An engine can instead scale a page so that its smallest text reaches a given height, measured in the ALTO.

MetaKat's fine-tuned local models, for title pages, tables of contents and chapter and article openings, are scaled
differently: body text to 24 pixels high, exactly as in their training.

### Local models

A local model is configured under `vlm.vllm_server` and served by vLLM only while its stage runs. The worker starts the
server, sends the requests to it like to any other endpoint, and stops it afterwards, so that the GPU memory is free for
the next stage. The model files come with the engine, while the vLLM installation and GPU assignment come from the
worker's environment (`VLLM_EXECUTABLE`, `VLLM_GPU_MEMORY_UTILIZATION`, `VLLM_STARTUP_TIMEOUT`,
`VLLM_CUDA_VISIBLE_DEVICES`, `VLLM_PORT`, `VLLM_GPU_WAIT_TIMEOUT`). Before a start the worker waits until the GPU has
vLLM's share free, and a start spoiled by another process changing GPU memory is tried again, up to three times in
all. A job override cannot set up or change a `vllm_server` block.
