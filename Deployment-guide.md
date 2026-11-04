How to run your own MetaKat service: the API that clients talk to, the workers that process the batches, and the
engines the workers run. Clients only ever see the API; how to use it is in the [[User guide]].

## The parts

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 150, "nodeSpacing": 20, "rankSpacing": 35}}}%%
flowchart LR
    Client[MetaCheck and other clients] <-->|jobs, pages, results| API
    Admin[Administrator] <-->|API keys, engines| API
    subgraph Server[Local API server]
        API[MetaKat API on DocAPI] <--> DB[(PostgreSQL)]
        API <--> Files[(Data volume: job files, results, engines)]
    end
    subgraph GPU[Local GPU servers]
        Worker[MetaKat Workers, any number] <-.->|optional: VLM| Inference[Inference API, OpenAI-compatible]
        Inference <-.->|local| Local[Local VLM, vLLM]
    end
    API <-->|jobs, files, engines, results| Worker
    subgraph Ext[External VLM servers]
        Providers[Model providers: OpenAI, Google, Anthropic; Qwen, Mistral, Llama; a local Czech provider]
    end
    Inference <-.->|external| Providers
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
  reaches them through one OpenAI-compatible inference API: either a local model it serves with vLLM on its own GPU
  while that stage runs, or external VLM servers, such as OpenRouter with Zero Data Retention or a local Czech provider,
  which receive only the selected page images and their OCR text, with a key held on the worker. See
  [Engines and models](Engines-and-models#vision-language-models) and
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
