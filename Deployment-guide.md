How to run your own MetaKat service: the API that clients talk to, the workers that process the batches, and the
engines the workers run. Clients only ever see the API; how to use it is in the [[User guide]].

## The parts

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 260}}}%%
flowchart LR
    Client[MetaCheck and other clients] -->|create jobs, upload files, download results| API
    Admin[Administrator] -->|keys, engine packages| API
    subgraph Server[API server]
        API[MetaKat API: a DocAPI deployment] --- DB[(PostgreSQL)]
        API --- Files[(Data volume: uploads, results, engine packages)]
    end
    Worker[MetaKat Workers, GPU] -->|lease a job, download its files and the engine package, upload the result| API
    VLMUse((VLM)) <-.->|optional: a part of the pipeline performed by a VLM| Worker
    VLM[External VLM service: OpenAI-compatible API, e.g. OpenRouter; commercial models such as OpenAI, Google, Anthropic, open models such as Qwen, Mistral, Llama, or a local Czech provider] <-.->|external| VLMUse
    Local[Local VLM: vLLM on the worker's GPU, only while its stage runs] <-.->|local| VLMUse
```

- **The MetaKat API** is a deployment of [DocAPI](https://github.com/DCGM/DocAPI), which is developed separately as a
  general API for batch document processing that other applications with similar needs can use as well. It stores
  the jobs in PostgreSQL and their files on a data volume, authenticates every request by its API key, and hands
  queued jobs to workers. It needs no GPU and runs as a Docker image.
- **MetaKat Workers** do the processing. A worker polls DocAPI for a job, downloads its images, ALTO and metadata, runs
  the MetaKat pipeline on them and uploads the result. Workers only make outgoing requests to DocAPI, so they can run
  anywhere that reaches it, for example on GPU machines behind a firewall. Any number of workers can serve one DocAPI.
- **Engines** are what a job runs. An engine is a named, versioned pipeline configuration registered in DocAPI,
  together with a ZIP package of the model files it uses. A worker downloads an engine's package the first time a job
  needs it and keeps it for later jobs.
- **Vision-language models** are used by engines that read title pages or tables of contents with a VLM. The worker
  calls an OpenAI-compatible endpoint, such as OpenRouter with Zero Data Retention or a local Czech provider, sending
  only the selected page images and their OCR text, with a key held on the worker; or it serves a local model with vLLM
  on its own GPU while that stage runs. See [Engines and models](Engines-and-models#vision-language-models) and
  [Deploying the worker](Deploying-the-worker#vision-language-models).
- **API keys** have one of four roles: `admin` manages keys and engines, `worker` is held by workers, `user` is given
  to clients, and `readonly` can only read.

## Setting up a service

1. [[Deploying DocAPI]]: start DocAPI and PostgreSQL with Docker Compose and set the administrator key.
2. [[DocAPI administration]]: create a `worker` key for your workers and `user` keys for your clients.
3. [[Engines and models]]: put together an engine package with the models and register it as the default engine.
4. [[Deploying the worker]]: install and start one or more workers with the `worker` key.
5. Send a test batch as described in [[Running jobs through DocAPI]].

[[Installing MetaKat]] covers the Python installation on its own, also for running MetaKat locally without DocAPI and
for development. [[Configuration reference]] describes the pipeline configuration an engine consists of.
