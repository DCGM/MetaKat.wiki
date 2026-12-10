MetaKat is a Python package for Python 3.12 or newer. It is installed in tiers: the base package reads and writes
MetaKat's data format, and each extra adds one capability on top, so a machine installs only what it uses. The exact
library versions are pinned in [`pyproject.toml`](https://github.com/DCGM/MetaKat/blob/main/pyproject.toml).

## Getting the code

```bash
git clone https://github.com/DCGM/MetaKat.git
cd MetaKat
git submodule update --init --recursive
```

Two dependencies are git submodules rather than packages from PyPI: [DocAPI](https://github.com/DCGM/DocAPI) in
`libs/DocAPI`, which provides the worker and client libraries, and
[text-geometry-aligner](https://github.com/DCGM/text-geometry-aligner) in `libs/text-geometry-aligner`, which finds
read values in the ALTO text. The submodules are registered with SSH addresses. Without an SSH key for GitHub, fetch
them over HTTPS instead:

```bash
git config --global url."https://github.com/".insteadOf "git@github.com:"
git submodule update --init --recursive
```

## Installation tiers

Create an environment first:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

The libraries are grouped into extras, so that each use installs only what it needs:

| Extra | Adds | For |
|---|---|---|
| *(none)* | pydantic, PyYAML, Pillow, natsort | Reading and writing MetaKat JSON. |
| `vis` | PyMuPDF, numpy, OpenCV | Rendering the interactive PDF of a processed batch, without any model. |
| `inference` | PyTorch, transformers, Ultralytics, OR-Tools, text-geometry-aligner | Running the pipeline. |
| `vlm` | `inference` and an OpenAI-compatible client, JSON Schema, Jinja2 | Engines that read pages with a vision-language model. |
| `worker` | `inference`, `vis`, `vlm` and the DocAPI worker library | The DocAPI worker. |
| `registry` | huggingface_hub, requests | Building engine packages from the [engine registry](https://github.com/DCGM/MetaKat/blob/main/engines/README.md) and uploading them to DocAPI. |
| `flash` | flash-attn | Optional: faster attention for the page-type text encoder on CUDA. It compiles against the installed PyTorch and CUDA; without it the results are the same to rounding. |
| `dev` | pytest, pytest-cov, lxml | The test suite. |
| `all` | `worker`, `registry` and `dev` | Development. |

`inference`, `vlm`, `worker` and `all` need the two submodules installed first; the base package and `vis` do not:

```bash
pip install -e libs/text-geometry-aligner -e libs/DocAPI
```

An engine whose libraries are missing is reported when a pipeline selects it, before any page is read, with the extra
that provides them.

PyTorch is installed from PyPI in the version `pyproject.toml` pins. For a GPU, check that this build supports your CUDA
driver, or install the matching PyTorch build first, following the [PyTorch instructions](https://pytorch.org/).

### The worker

```bash
pip install -e libs/text-geometry-aligner -e libs/DocAPI
pip install -e ".[worker]"
```

The `worker` extra is the complete set a job can need; how to configure and start the worker is in
[[Deploying the worker]]. vLLM, needed only for local vision-language models, is not part of it: install it in a
separate environment, since it pins its own PyTorch, and point the worker to it with `VLLM_EXECUTABLE`.

## Running MetaKat locally

Without DocAPI, `metakat.process_batch` processes one batch directory with an engine configuration, the same
configuration a DocAPI engine carries. A released engine's package, with its configuration and models, is built from the
engine registry, see [[Engines and models]]:

```bash
python -m metakat.process_batch \
    --batch-dir /data/batch \
    --engine-config /engines/monograph.v1.9.0/engine_config.yaml \
    --output-metakat-json /data/result/metakat.json \
    --output-mods-dir /data/result/mods
```

The batch directory holds the page images with their ALTO files beside them, under the same name with `.xml`
(`0001.jpg` and `0001.xml`). The pages are taken in the natural order of the file names. Relative paths in the
configuration are resolved against the configuration file's directory. Other options of `process_batch`:

| Option | Purpose |
|---|---|
| `--metakat-json`, `--proarc-json` | Known metadata to start from, as described in [[Preparing input]]. |
| `--engine-config-override`, `--set PATH VALUE` | Change the configuration for this run, see [[Configuration reference]]. |
| `--engine-name`, `--engine-version` | The engine name and version to record in the output. |
| `--device` | The device the models run on: `auto` (the default), `cpu`, `cuda` or `cuda:<index>`; see [Settings reference](Settings-reference#worker). |
| `--output-metakat-pdf` | Also write the interactive PDF, a developer aid for checking the results against the pages. `--pdf-downscale` makes it smaller. |
| `--output-mods-overview` | Also write all MODS records into one text file. |

The interactive PDF of an already processed batch can also be rendered later, with only the `vis` extra:

```bash
python -m metakat.io.pdf.writer \
    --batch-dir /data/batch \
    --metakat-json /data/result/metakat.json \
    --output-metakat-pdf /data/result/metakat.pdf
```

## Development installation

Working on MetaKat itself means an editable installation of everything, so that changes to the checkout take effect
without reinstalling:

```bash
pip install -e libs/text-geometry-aligner -e libs/DocAPI
pip install -e ".[all]"
pytest
```

The tests live beside the code, in a `tests` directory in each package, so `pytest metakat/chapter` runs those of one
stage. The tests that need a model runtime, the PDF exporter or the DocAPI worker need the corresponding extra, which
`all` includes.
