The pipeline configuration says which stages run and with which engines and options. It is the `definition` of a
DocAPI engine, the `--engine-config` file of a local run, and the target of a job's `engine_config_override`. It is a
YAML or JSON object.

## Structure

The configuration has one entry per pipeline stage. Each enabled stage has a `core` engine, which produces the stage's
results, and a `bind` engine, which writes them into MetaKat's data; each selects its implementation by `name`, and the
engine's options sit beside it:

```yaml
page_number:
  core:
    name: page_number_core_engine_yolo
    model_path: models/metakat-page-number-yolo/model.pt
    yolo_confidence_threshold: 0.25
  bind:
    name: page_number_bind_engine_base
page_type:
  core: { name: page_type_core_engine_context, ... }
  bind: { name: page_type_bind_engine_base }
biblio:
  core: { name: biblio_core_engine_yolo_monograph, ... }
  bind: { name: biblio_bind_engine_monograph }
toc:
  core: { name: toc_core_engine_pipeline, extraction: { ... }, destination: { ... }, alignment: { ... } }
  bind: { name: toc_bind_engine_base } # or toc_bind_engine_article
```

The stages always run in this order, whatever the order in the file. A stage left out is skipped.

Anything the pipeline does not support is an error, raised before any page is processed: an unknown stage, a key beside
`core` and `bind`, a stage with only one of them, an unknown engine `name`, and a setting the selected engine does not
read. A misspelt or outdated setting is therefore never silently ignored with the engine running on its default.

The engines each stage offers, and their options:

| Stage | `core` engines | `bind` engine | Options |
|---|---|---|---|
| `page_number` | `page_number_core_engine_yolo` | `page_number_bind_engine_base` | [[Page number processing]] |
| `page_type` | `page_type_core_engine_vit`, `page_type_core_engine_context` | `page_type_bind_engine_base` | [[Page type processing]] |
| `biblio` | `biblio_core_engine_yolo_monograph`, `biblio_core_engine_yolo_periodical`, `biblio_core_engine_vlm_prompts_monograph`, `biblio_core_engine_vlm_prompts_periodical` | `biblio_bind_engine_monograph`, `biblio_bind_engine_periodical` | [[Bibliographic processing]] |
| `toc` | `toc_core_engine_pipeline`, with stages `extraction` (`toc_extraction_engine_yolo_alto`, `toc_extraction_engine_vlm_prompts`, `toc_extraction_engine_vlm_windowed`), `destination` (`toc_destination_engine_yolo_alto`, `toc_destination_engine_vlm_article_opening`) and `alignment` (`toc_alignment_engine_fuzzy`) | `toc_bind_engine_base`, `toc_bind_engine_article` | [[TOC processing]] |

Released engines take their configuration from the
[engine registry](https://github.com/DCGM/MetaKat/blob/main/engines/README.md), which pins every model by its Hugging
Face tag and sha256 and by default registers each engine in DocAPI with references to them. The options of each engine are described with the engine, on the page linked above, in the
[[Technical description]]. The options of the vision-language model client shared by the VLM engines are described in
[Shared components](Shared-components#configuration).

## Paths

Every option whose name ends in `_path`, `_dir`, `_paths` or `_dirs` is a path, or a list of paths. Relative paths are
resolved against the directory of the configuration: for a local run the directory of the `--engine-config` file, for
a DocAPI job the unpacked engine package. A DocAPI job whose paths lead outside the package fails. A path may also
name files on Hugging Face as `hf://<owner>/<repo>@<tag or commit>[/<path>]`; they are downloaded into the Hugging
Face cache, and the field gets their local path. The released engines name their models this way and DocAPI
holds them without files; an engine can also come with its files in its package.

## Overrides

A configuration can be changed for one run without editing it. The changes are applied in this order, each over the
previous:

1. the configuration itself;
2. an override: a second YAML or JSON object, `--engine-config-override` locally, or `engine_config_override` in a
   DocAPI job's metadata file;
3. locally, any number of `--set PATH VALUE`, in command-line order.

An override is merged into the configuration key by key: an object is merged into the object at the same place, any
other value, lists included, replaces the value there, and new keys are added. Replacing an object with a non-object or
the other way round is an error.

`--set` addresses one value by its keys joined with colons. The value is read as JSON when it parses as JSON (`0.5`,
`true`, `null`, `[1, 2]`), and as a string otherwise:

```bash
python -m metakat.process_batch ... \
    --set page_number:core:yolo_confidence_threshold 0.4 \
    --set biblio:core:vlm:model qwen/qwen3-vl-8b-instruct
```

### Per-job overrides through DocAPI

A client can change the engine's configuration for one job with `engine_config_override` in the job's metadata file
(see [The metadata file](Running-jobs-through-DocAPI#the-metadata-file)):

```json
{
  "engine_config_override": {
    "page_number": { "core": { "yolo_confidence_threshold": 0.4 } }
  }
}
```

The override is merged as above, then the paths are resolved against the engine package; `--set` has no counterpart
here. Two limits keep a job from reaching beyond its engine: paths must stay inside the package, and an override may not
add an `hf://` reference or set up a local vision-language model (a `vllm_server` key anywhere), because that would start a process on the worker. It may
choose another API model. Either violation fails the job before any page is read.

Overrides are meant for operators trying engine options. A result produced with an override is still recorded under the
engine's name and version, so register a lasting change as a new engine version instead, see
[Deploying DocAPI](Deploying-DocAPI#engines).

## Logging of the configuration

Before loading any engine, MetaKat logs the final configuration, after all overrides, at `INFO` level. Values under
keys that look like secrets, such as passwords, tokens and API keys, are replaced with `<redacted>` in the log. Keep keys
out of configurations anyway: VLM engines take the name of an environment variable in `api_key_env`, not the key.
