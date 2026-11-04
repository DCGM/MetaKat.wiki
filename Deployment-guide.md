How to run your own MetaKat service: the API that clients talk to, the workers that process the batches, and the
engines the workers run. Clients only ever see the API; how to use it is in the [[User guide]].

## The parts

```mermaid
flowchart TB
    Client[Clients]
    Admin[Administrator]

    subgraph Server[API server, no GPU]
        DB[(PostgreSQL)] --- API[DocAPI] --- Files[(Data volume: uploads, results, engine packages)]
    end

    subgraph GPU[GPU machines]
        Worker[MetaKat workers, any number] -.->|optional| Local[Local VLM served by vLLM, only while its stage runs]
    end

    subgraph External[External VLM service]
        VLM[OpenAI-compatible API, e.g. OpenRouter with Zero Data Retention] --> Providers[Model providers]
    end

    Client -->|create jobs, upload files, download results| API
    Admin -->|keys, engines| API
    API <-->|lease a job, download its files, upload the result| Worker
    Worker -.->|VLM engines only: selected page images and their OCR text| VLM
```

- **[DocAPI](https://github.com/DCGM/DocAPI)** is a general job queue for document processing, used by MetaKat as its
  public API. It stores the jobs in PostgreSQL and their files on a data volume, authenticates every request by its API
  key, and hands queued jobs to workers. It needs no GPU and runs as a Docker image.
- **MetaKat workers** do the processing. A worker polls DocAPI for a job, downloads its images, ALTO and metadata, runs
  the MetaKat pipeline on them and uploads the result. Workers only make outgoing requests to DocAPI, so they can run
  anywhere that reaches it, for example on GPU machines behind a firewall. Any number of workers can serve one DocAPI.
- **Engines** are what a job runs. An engine is a named, versioned pipeline configuration registered in DocAPI,
  together with a ZIP package of the model files it uses. A worker downloads an engine's package the first time a job
  needs it and keeps it for later jobs.
- **Vision-language models** are used by engines that read title pages or tables of contents with a VLM. The worker
  calls an OpenAI-compatible endpoint, such as OpenRouter with Zero Data Retention, sending only the selected page
  images and their OCR text, with a key held on the worker; or it serves a local model with vLLM on its own GPU while
  that stage runs. See [Engines and models](Engines-and-models#vision-language-models) and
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
