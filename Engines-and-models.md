An engine is what a job runs: a named, versioned configuration of the MetaKat pipeline with a package of the models
it uses. MetaKat's engines are defined in the
[engine registry](https://github.com/DCGM/MetaKat/blob/main/engines/README.md) of the repository, which builds their
packages from the models on Hugging Face and registers them in DocAPI, see
[Registering the engines](Deployment-guide#registering-the-engines). A released version never changes; a changed model
or setting is a new version.

## The released engines

The engines differ in the documents they are for and in the models of stages 3 and 4; what they produce for the users
is described in [Engines](User-guide#engines). What each needs on the worker:

| Engine | Version | For | Worker image | OpenRouter key |
|---|---|---|---|---|
| `monograph` | v1.9.0 | Books | plain | no |
| `monograph.vlm` | v1.11.0 | Books | `-vllm` | no |
| `monograph.openai.gpt-6-luna.medium` | v1.9.0 | Books | plain | yes |
| `chapter` | v1.9.0 | Books with chapters | plain | no |
| `chapter.vlm` | v1.11.0 | Books with chapters | `-vllm` | no |
| `chapter.openai.gpt-6-luna.medium` | v1.10.0 | Books with chapters | `-vllm` | yes |
| `periodical` | v1.9.0 | Periodicals | plain | no |
| `periodical.vlm` | v1.10.0 | Periodicals | `-vllm` | no |
| `periodical.openai.gpt-6-luna.medium` | v1.9.0 | Periodicals | plain | yes |
| `article.vlm` | v1.10.0 | Periodicals with articles | `-vllm` | no |
| `article.openai.gpt-6-luna.medium` | v1.10.0 | Periodicals with articles | `-vllm` | yes |

Every engine also needs the OCR engine, `pero-ocr-eu-cz-print-newspapers`, which the registry registers as a private
engine that workers use for every job. The `.vlm` engines carry Qwen models of several GB, so their packages take
longer to build and upload, and the upload can run into the time and size limits of a reverse proxy. The `openai`
engines send selected page images and their text to OpenRouter; their descriptions tell the users so.

## Models

The models are published on Hugging Face under [BUT-FIT](https://huggingface.co/BUT-FIT), each version under its own
tag. The engines use these:

| Model | Reads |
|---|---|
| [metakat-page-number-yolo](https://huggingface.co/BUT-FIT/metakat-page-number-yolo) | Page numbers, in every engine. |
| [metakat-page-type](https://huggingface.co/BUT-FIT/metakat-page-type) | Page types and document boundaries, in every engine. |
| [metakat-monograph-biblio-yolo](https://huggingface.co/BUT-FIT/metakat-monograph-biblio-yolo), [metakat-periodical-biblio-yolo](https://huggingface.co/BUT-FIT/metakat-periodical-biblio-yolo) | The fields of book and periodical title pages. |
| [metakat-monograph-biblio-qwen](https://huggingface.co/BUT-FIT/metakat-monograph-biblio-qwen), [metakat-periodical-biblio-qwen](https://huggingface.co/BUT-FIT/metakat-periodical-biblio-qwen) | The same with a fine-tuned Qwen model. |
| [metakat-chapter-toc-yolo](https://huggingface.co/BUT-FIT/metakat-chapter-toc-yolo), [metakat-chapter-title-page-yolo](https://huggingface.co/BUT-FIT/metakat-chapter-title-page-yolo) | Book tables of contents and chapter headings. |
| [metakat-chapter-toc-qwen](https://huggingface.co/BUT-FIT/metakat-chapter-toc-qwen), [metakat-chapter-title-page-qwen](https://huggingface.co/BUT-FIT/metakat-chapter-title-page-qwen) | The same with fine-tuned Qwen models. |
| [metakat-article-toc-qwen](https://huggingface.co/BUT-FIT/metakat-article-toc-qwen), [metakat-article-title-page-qwen](https://huggingface.co/BUT-FIT/metakat-article-title-page-qwen) | Periodical tables of contents and the opening pages of articles. |
| [pero-ocr-eu-cz-print-newspapers](https://huggingface.co/BUT-FIT/pero-ocr-eu-cz-print-newspapers) | The text lines the stages read, in every engine. |
