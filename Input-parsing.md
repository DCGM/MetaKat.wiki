<!-- summarizes: metakat/README.md (DocAPI worker, Reading ProArc input) @ 377fe1b -->

Besides the page images and their ALTO, a batch can come with metadata to start from: a MetaKat JSON with known
values, a ProArc catalog record, or both. How users supply them is described in
[Preparing input](Preparing-input#the-metadata-file-optional). This page describes how MetaKat reads them. The full
rules are in the [MetaKat README](https://github.com/DCGM/MetaKat/blob/main/metakat/README.md#reading-proarc-input).

## Worker metadata envelope

A DocAPI job may carry one metadata file. The worker reads it as an envelope with three optional keys:

```json
{
  "metakat_json": null,
  "proarc_json": null,
  "engine_config_override": null
}
```

- `metakat_json`: known values. Those marked `annotated: true` are kept as supplied by every stage.
- `proarc_json`: a ProArc catalog record, see below.
- `engine_config_override`: changes to the engine's pipeline configuration for this job only.

Any other key is an error. A file that has none of the three keys is read as a plain ProArc JSON, which is how the
file was supplied before the envelope existed.

The override is merged into the engine's configuration, and every path in the result must stay inside the downloaded
engine directory. A job cannot point an engine at files elsewhere on the worker, and cannot change the settings of a
local model.

## Reading ProArc input

A ProArc record, from the worker's metadata file or from `--proarc-json`, is read by one parser,
`parse_proarc_json`. It derives each catalog object's identity from its `pid` and parses the object's MODS into
catalog fields such as titles, part numbers, names by role, publishers, places, dates and series.

Reading is best effort and never stops a batch:

| Input | Outcome |
|---|---|
| An object's `pid` holds no valid UUID | The whole record is discarded, because a hierarchy with one object missing would be misleading. |
| The record is not a valid ProArc document, or has no objects | The record is discarded. |
| One object's MODS cannot be parsed | That object is kept with its identity but without catalog fields. |

In every case processing continues, at worst without ProArc support. The record is currently used only by the
[bibliographic stage](Bibliographic-processing#using-a-proarc-record), to choose between title-page readings of a
single volume.

The parser can also be run on its own, to check what MetaKat reads from a ProArc package:

```bash
python -m metakat.io_parsers.parser_proarc_json \
  --package-info-file /data/packageInfo.json --output-file /data/proarc.json
```
