**The release tag is the version.** A release is a Git tag `vMAJOR.MINOR.PATCH` on `main`, and the worker image built
from it carries the version `MAJOR.MINOR.PATCH`. MetaKat records it in its outputs (the MetaKat JSON's `application`
and the MODS provenance of the values the run produced), prints it with `--version`, and writes it into the job
summary. Anything else, a local build or a run from a checkout, reports the version `local`. Outputs carry the version
only, never a commit: a release version is exactly one tagged commit. The `version` in `pyproject.toml` is a
placeholder pip needs; nothing reads it.

Engine versions such as `v1.9.0` describe the separately distributed pipeline and model packages (see
[[Engines and models]]), not the worker. DocAPI is also released independently.

## Version rules

- PATCH: compatible bug fixes, dependency or container rebuilds, with no operator action required.
- MINOR: added capabilities or compatible settings. During `0.x`, breaking changes also require a minor bump
  and explicit migration notes.
- MAJOR, from `1.0`: incompatible settings, engine contracts or deployment requirements.

Never reuse a published full release tag or replace its image. Even a dependency-only rebuild gets a new patch
version. Release notes describe behavior changes, supported engine contracts and any deployment steps.
Submodule commits and the container dependency lock are part of the release.

## CI and image publication

[The release workflow](https://github.com/DCGM/MetaKat/blob/main/.github/workflows/worker.yml) runs only when a
release tag is pushed; branches and pull requests build no image. It:

1. takes the version from the tag (`check_version.py`) and checks that the tagged commit is on `main` and the tag is
   the newest release;
2. builds the test image and runs the test suite inside it without external network access, including MODS XML
   schema checks;
3. builds the production image and checks it offline: `--version`, the CUDA build of PyTorch, startup with a dummy
   key and clean shutdown on Docker stop;
4. checks that the image's outputs record the release version (`check_outputs.py`);
5. builds the `-vllm` image and checks that it shares the production image's `base` layers and adds exactly one
   vLLM layer below MetaKat's own, that its vLLM is installed
   with a CUDA 13.0 PyTorch and `VLLM_EXECUTABLE` exists (vLLM's command line needs a GPU even for `--version`, so
   serving a model is validated on a GPU before a release), and that its outputs record the release version too;
6. publishes both images to `ghcr.io/dcgm/metakat-worker`, refusing a version that already exists.

Both builds read and write a build cache in GHCR (`metakat-worker:buildcache` and `:buildcache-vllm`), so a release
rebuilds only the layers whose inputs changed. No API credentials, model downloads, SMTP or paid inference are
needed. GitHub-hosted CI has no GPU; deployment GPU
checks remain a separate step.

Published image tags are `vX.Y.Z` (exact release), `vX.Y` (current minor), `vX` (current major) and `latest`, each
with its `-vllm` counterpart (`vX.Y.Z-vllm`, …, `latest-vllm`). Only image aliases move; Git release tags remain
fixed. Production deployments should pin a full version or
an image digest. OCI labels and `--version` identify the release and source commits.

The GHCR package is public, so deployment hosts pull without logging in. Keep registry credentials out of the
repository.

## Two images

- `ghcr.io/dcgm/metakat-worker:vX.Y.Z`, the worker. It runs every engine without a local VLM, including those whose
  only VLM is behind an API.
- `ghcr.io/dcgm/metakat-worker:vX.Y.Z-vllm`, the same image plus vLLM, which also runs the engines with a local Qwen
  model: the four `.vlm` engines and the GPT-6 Luna chapter and article engines.

The `-vllm` image is the worker image with one more layer, right above `base` (system packages and MetaKat's locked
wheels, about 9 GB) and below MetaKat's code: vLLM in an environment of its own, `/opt/vllm`, with
`VLLM_EXECUTABLE=/opt/vllm/bin/vllm`. MetaKat never imports vLLM; it starts `vllm serve` as a separate process while
a local-VLM stage runs. The environments are separate because each vLLM release pins its own PyTorch and CUDA wheels:
`requirements-vllm.lock` holds vLLM 0.24.0 with PyTorch 2.11.0 / CUDA 13.0, beside MetaKat's PyTorch 2.13.0 /
CUDA 12.9. The two images share `base`; the vLLM layer adds about 9 GB (4 GB to download). Since it lies below MetaKat's code, a
new release reuses it unless `requirements-vllm.lock` changed. The host driver must
support CUDA 13.0 for it. CI has no GPU, so serving a model is validated on a GPU before a release.

`v1.0.0` was published before the `-vllm` image existed and has only the plain image; `v1.1.0` is the first release
with both.

## Making a release

1. Update the example image reference in `metakat/worker/docapi/docker/worker.env.example` and the deployment
   instructions when appropriate.
2. If dependencies change, update `metakat/worker/docapi/docker/requirements.lock` (or `requirements-vllm.lock` for
   vLLM, then validate local-VLM jobs on a GPU) and run the complete container tests. The
   lock is a manually reviewed selection of the newest working releases. It includes transitive dependencies for Linux x86-64
   and Python 3.12; it deliberately excludes the three local packages, which are installed from the checkout.
3. Review and merge to `main`. Since branches are not built in CI, run the container tests locally before merging (see
   below).
4. From an up-to-date `main`, tag the release and push the tag:

```bash
git tag -a v1.0.0 -m "Release MetaKat worker 1.0.0"
git push origin v1.0.0
```

5. Check the release workflow, record the published image digest, and write release notes. Validate GPU access,
   queue polling and a representative small job on the target deployment before a wider rollout.

A release exists only once its workflow succeeds; a failed workflow publishes nothing.

## Testing and updating dependencies

```bash
docker build --target test -f metakat/worker/docapi/docker/Dockerfile -t metakat-worker:test .
# a local build reports the version "local"
docker run --rm --network none metakat-worker:test
docker run --rm --network none metakat-worker:test --version
```

`pyproject.toml` declares supported minimum dependency versions rather than exact environment pins.
A normal package install may select newer releases. The worker's `requirements.lock` pins the entire tested
Docker runtime; image builds and CI install that exact selection without refreshing it. Resolution from the loose
package requirements is only a starting point: passing version constraints does not establish runtime compatibility. The checked-out submodules may add their own compatibility
constraints (for example, the aligner currently requires the OR-Tools 9.14 series).

Transformers has a justified compatibility bound, `>=4.49.0,<5.1`. 4.49.0 adds `Dinov2WithRegistersConfig`, which the
page-type image encoder needs. Our mmBERT padding fix calls
`ModernBertModel._update_attention_mask`, which is removed in 5.1; DINO's attention checkpoint names also
change in 5.18. Tiny-model regression tests cover strict DINO checkpoint loading and the ModernBERT padded
forward pass. The 2026-12-04 lock selects 5.0.0. Supporting later Transformers requires adapting the
encoders and validating their output, rather than only relaxing the bound.


The lock was established on 2026-12-04 for Python 3.12 / Linux x86-64 with uv 0.13.7. Its core versions are
PyTorch 2.13.0+cu129 / CUDA 12.9, Transformers 5.0.0, NumPy 2.5.5, OpenCV 5.1.0.95 and PyMuPDF 2.2.
CUDA 12.9 is an intentional worker-image requirement. PyTorch 2.13.0+cu129 and torchvision 0.28.0+cu129
are the newest matching Python 3.12 / Linux x86-64 wheels on that official channel. The lock retains their
`--find-links` locations so pip installs the selected CUDA builds; the loose package TOML does not choose a
CUDA flavor. The earlier host environment is not used as a version constraint.

This selection passed 1,323 tests in a clean installed image with networking disabled, the offline worker
startup/shutdown check and CUDA/BF16 computation on an RTX 3090. Non-VLM monograph (36 pages) and
periodical (4 pages) jobs also completed through local DocAPI in the Compose container on that GPU, using
encoder batches of one and a limited GPU memory budget. The installed package ran without a repository
source mount; JSON/schema/page coverage, MODS and PDF outputs were checked. The image includes the compiler
toolchain required for ModernBERT GPU compilation, and CI exercises an offline TorchInductor-compiled operation.
No paid inference was used for this validation.

For an intentional refresh, generate a **candidate** from the repository root. `--upgrade` requests the newest
releases allowed by the package requirements, rather than preferring the existing lock:

```bash
uv pip compile metakat/worker/docapi/docker/requirements.in --upgrade --python-version 3.12 \
  --python-platform x86_64-manylinux_2_28 --torch-backend cu129 --emit-find-links \
  --no-emit-package metakat --no-emit-package doc-api --no-emit-package text-geometry-aligner \
  --output-file /tmp/metakat-worker-candidate.lock --no-header --no-annotate
```

Review the candidate against the committed lock. Copy the reviewed candidate into
`metakat/worker/docapi/docker/requirements.lock` in the working tree, build a clean image and run the complete
test suite, offline startup/shutdown check and representative non-VLM API jobs. Validate CUDA and model loading
when changing the inference runtime. Commit the lock only after those checks pass. If a candidate fails, diagnose
it and choose a working version or add a justified compatibility cap; resolution success alone is insufficient. To keep tested versions while checking compatibility with edited
package requirements, omit `--upgrade` and pass the existing lock as `--constraint`, writing to a temporary output
file. Never generate a lock by copying unrelated installed packages.
The three local distributions are supplied by the recursive checkout, never fetched from PyPI. The Dockerfile
installs them with `--no-deps` only after installing the full lock, then runs `pip check`.

See [[Deploying the worker]] for persistent storage, credentials, updates and rollback.
