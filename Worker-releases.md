The MetaKat Python package and worker image use one version: `project.version` in `pyproject.toml`.
The Git tag is `vMAJOR.MINOR.PATCH`, and must match that value exactly. The worker starts at the existing
package version `0.1.0`. Engine versions such as `1.8.0` describe the separately distributed pipeline/model
packages, not the worker. DocAPI is also released independently.

## Version rules

- PATCH: compatible bug fixes, dependency or container rebuilds, with no operator action required.
- MINOR: added capabilities or compatible settings. During `0.x`, breaking changes also require a minor bump
  and explicit migration notes.
- MAJOR, from `1.0`: incompatible settings, engine contracts or deployment requirements.

Never reuse a published full release tag or replace its image. Even a dependency-only rebuild gets a new patch
version. Release notes describe behavior changes, supported engine contracts and any deployment steps.
Submodule commits and the container dependency lock are part of the release.

## CI and image publication

[The worker workflow](https://github.com/DCGM/MetaKat/blob/main/.github/workflows/worker.yml) builds on pull requests
and pushes to `main`. It installs the worker and both checked-out submodules as packages, checks dependencies,
and runs the test suite inside the image without external network access, including MODS XML schema checks.
It also starts the production image offline with a dummy key and checks clean shutdown on Docker stop.
No API credentials, model downloads,
SMTP or paid inference are needed. GitHub-hosted CI has no GPU; deployment GPU checks remain a separate step.

Pushing a full release tag runs the same checks, then publishes `ghcr.io/dcgm/metakat-worker`. Publication requires
the tagged commit to be on `main`, the tag to match the package version, and the tag to be the newest release.
An existing full image tag is rejected. Ordinary branch and PR builds do not publish images.

Published image tags are `v0.1.0` (exact release), `v0.1` (current minor), `v0` (current major), and `latest`.
Only image aliases move; Git release tags remain fixed. Production deployments should pin a full version or
an image digest. OCI labels and `--version` identify the release and source commits; the worker's result
provenance also records the MetaKat and DocAPI commits in containers.

Before the first release, a repository administrator must allow GitHub Actions to write packages. After the first
publication, check that the GHCR package is linked to DCGM/MetaKat and has the intended visibility. For a private
image, deployment hosts need `docker login ghcr.io` with a token permitted to read packages; public images can
be pulled anonymously. Keep registry credentials out of the repository.

## Making a release

1. Update `project.version` in `pyproject.toml` and the default `VERSION` build argument in `metakat/worker/docapi/docker/Dockerfile`.
   Update the example image reference in `metakat/worker/docapi/docker/worker.env.example` and deployment instructions when appropriate.
2. If dependencies change, update `metakat/worker/docapi/docker/requirements.lock` and run the complete container tests. The
   lock is a manually reviewed selection of the newest working releases. It includes transitive dependencies for Linux x86-64
   and Python 3.12; it deliberately excludes the three local packages, which are installed from the checkout.
3. Review and merge to `main`. Require the `worker` workflow job as a branch protection check in GitHub settings.
4. From an up-to-date `main`, validate and tag the release:

```bash
VERSION=$(python3 metakat/worker/docapi/docker/check_version.py)
git tag -a "v$VERSION" -m "Release MetaKat worker $VERSION"
git push origin "v$VERSION"
```

5. Check the release workflow, record the published image digest, and write release notes. Validate GPU access,
   queue polling and a representative small job on the target deployment before a wider rollout.

The initial `v0.1.0` image is planned until that tag is pushed and the workflow succeeds. Creating Docker and CI
files does not publish an image or change the live worker.

## Testing and updating dependencies

```bash
docker build --target test -f metakat/worker/docapi/docker/Dockerfile -t metakat-worker:test .
docker run --rm --network none metakat-worker:test
docker run --rm --network none metakat-worker:test --version
```

`pyproject.toml` declares supported minimum dependency versions rather than exact environment pins.
A normal package install may select newer releases. The worker's `requirements.lock` pins the entire tested
Docker runtime; image builds and CI install that exact selection without refreshing it. Resolution from the loose
package requirements is only a starting point: passing version constraints does not establish runtime compatibility. The checked-out submodules may add their own compatibility
constraints (for example, the aligner currently requires the OR-Tools 9.14 series).

Transformers has a justified compatibility bound, `>=4.57.6,<5.1`. Our mmBERT padding fix calls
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
