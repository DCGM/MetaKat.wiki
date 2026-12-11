An engine is what a job runs: a named, versioned configuration of the MetaKat pipeline and the models it uses. The
released engines name their models on Hugging Face, from where the workers download them; an engine can also bring its
model files with it from DocAPI. MetaKat's engines are defined in the
[engine registry](https://github.com/DCGM/MetaKat/blob/main/engines/README.md) of the repository, which registers
them in DocAPI, see
[Registering the engines](Deployment-guide#registering-the-engines). A released version never changes; a changed model
or setting is a new version. What the engines are for is described in [Engines](User-guide#engines).

## The released engines

Every engine finds page numbers with metakat-page-number-yolo v1.0.3 and page types and document boundaries with
metakat-page-type v1.0.4, and reads text lines with the OCR engine pero-ocr-eu-cz-print-newspapers v1.0.0, which the
registry registers as a private engine that workers use for every job. The engines differ in the models of the
bibliographic stage and of the table of contents, whose alignment needs no model. The latest version of every
engine is v1.12.0, with these models, named without the `metakat-` prefix:

| Engine | Bibliographic metadata | TOC extraction | TOC destination |
|---|---|---|---|
| `monograph` | monograph-biblio-yolo v5.0.0 | - | - |
| `monograph.vlm` | monograph-biblio-qwen v1.0.0 | - | - |
| `monograph.openai.gpt-6-luna.medium` | GPT-6 Luna | - | - |
| `chapter` | monograph-biblio-yolo v5.0.0 | chapter-toc-yolo v2.0.1 | chapter-title-page-yolo v2.0.1 |
| `chapter.vlm` | monograph-biblio-qwen v1.0.0 | chapter-toc-qwen v1.0.0 | chapter-title-page-qwen v1.0.0 |
| `chapter.openai.gpt-6-luna.medium` | GPT-6 Luna | GPT-6 Luna | chapter-title-page-qwen v1.0.0 |
| `periodical` | periodical-biblio-yolo v5.0.0 | - | - |
| `periodical.vlm` | periodical-biblio-qwen v1.0.0 | - | - |
| `periodical.openai.gpt-6-luna.medium` | GPT-6 Luna | - | - |
| `article.vlm` | periodical-biblio-qwen v1.0.0 | article-toc-qwen v1.0.0 | article-title-page-qwen v1.0.1 |
| `article.openai.gpt-6-luna.medium` | GPT-6 Luna | GPT-6 Luna | article-title-page-qwen v1.0.1 |

The engines with a Qwen model, the `.vlm` engines and the GPT-6 Luna chapter and article engines, need a worker with
the `-vllm` image, and the worker downloads several GB of their models on the first job. The engines with GPT-6 Luna need
an OpenRouter key on the worker, and send the title pages and TOC pages they read, with their text, to OpenRouter;
their descriptions tell the users so.

## Models

The models are published on Hugging Face under [BUT-FIT](https://huggingface.co/BUT-FIT), each version under its own
tag; those named `metakat-` are trained on the [[Datasets]]. GPT-6 Luna is OpenAI's general model, which the engines reach through
OpenRouter with medium reasoning effort. The models:

| Model | Kind | Reads |
|---|---|---|
| [metakat-page-number-yolo](https://huggingface.co/BUT-FIT/metakat-page-number-yolo) | YOLO detector | Printed page numbers. |
| [metakat-page-type](https://huggingface.co/BUT-FIT/metakat-page-type) | Context classifier | Page types from the image and text of each page and its neighbours. |
| [metakat-monograph-biblio-yolo](https://huggingface.co/BUT-FIT/metakat-monograph-biblio-yolo), [metakat-periodical-biblio-yolo](https://huggingface.co/BUT-FIT/metakat-periodical-biblio-yolo) | YOLO detector | The fields of book and periodical title pages. |
| [metakat-monograph-biblio-qwen](https://huggingface.co/BUT-FIT/metakat-monograph-biblio-qwen), [metakat-periodical-biblio-qwen](https://huggingface.co/BUT-FIT/metakat-periodical-biblio-qwen) | Fine-tuned Qwen | The same, with more fields. |
| [metakat-chapter-toc-yolo](https://huggingface.co/BUT-FIT/metakat-chapter-toc-yolo), [metakat-chapter-title-page-yolo](https://huggingface.co/BUT-FIT/metakat-chapter-title-page-yolo) | YOLO detector | The entries of book tables of contents, and chapter headings. |
| [metakat-chapter-toc-qwen](https://huggingface.co/BUT-FIT/metakat-chapter-toc-qwen), [metakat-chapter-title-page-qwen](https://huggingface.co/BUT-FIT/metakat-chapter-title-page-qwen) | Fine-tuned Qwen | Book tables of contents with their hierarchy, and the opening pages of chapters. |
| [metakat-article-toc-qwen](https://huggingface.co/BUT-FIT/metakat-article-toc-qwen), [metakat-article-title-page-qwen](https://huggingface.co/BUT-FIT/metakat-article-title-page-qwen) | Fine-tuned Qwen | Periodical tables of contents, and the opening pages of articles and reviews. |
| [pero-ocr-eu-cz-print-newspapers](https://huggingface.co/BUT-FIT/pero-ocr-eu-cz-print-newspapers) | PERO OCR | Text lines, for the stages that read text from the image. |
