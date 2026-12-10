<!-- summarizes: metakat/README.md (DocAPI worker, Reading ProArc input) @ bb4fa8f -->

Besides the page images and their ALTO, a batch can come with metadata to start from: a MetaKat JSON with known
values, a ProArc catalog record, or both. How users supply them is described in
[Preparing input](Preparing-input#what-is-already-known-optional) and [Running jobs through DocAPI](Running-jobs-through-DocAPI#the-metadata-file). This page describes how MetaKat reads them. The full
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

A ProArc package (`packageInfo.json`), from the worker's metadata file or from `--proarc-json`, is read into
MetaKat's own format before any engine runs. It is read in two steps:

1. The package is turned into MODS records (`metakat/io/mods/inputs/proarc.py`). Each record gets its element type,
   hierarchy and parent from the package `type`, each object's `model`, and the order of the objects.
2. Each MODS record is read into a title, volume or issue element (`metakat/io/mods/reader.py`), the reverse of the
   [MODS export](Exporters#mods-records). The element's `id` is the object's `pid`, and every value is `annotated`,
   without a confidence, with the catalogue as its [source](Exporters#sources-and-provenance).

The object types and the elements they become:

<!-- pdf:caption ProArc object types and the MetaKat elements they become -->
| `type` | `model` | Element | Hierarchy |
|---|---|---|---|
| `monograph` | `volume`, no `title` in the package | volume | `monograph` |
| `monograph` | `title` | title | `multipart` |
| `monograph` | `volume`, under a `title` | volume | `multipart` |
| `periodical` | `title` | title | `periodical` |
| `periodical` | `volume` | volume | `periodical` |
| `periodical` | `unit` (an issue) | issue | - |

The objects are taken to be in the order of the scan, and each goes under the nearest object before it one level up.
A level that is supplied is taken to be complete. The [bibliographic stage](Bibliographic-processing#supplied-structure)
keeps these elements and cuts the scan to fit them.

Reading MODS keeps what a catalogue record means rather than how it is written: both MODS publisher forms are read,
personal names are read as "Family, Given", `nonSort` is put back in front of the title, trailing ISBD punctuation is
removed, and placeholders such as `[s.n.]` are skipped so that they do not outrank what MetaKat reads. Classification,
subjects, locations and most notes are not read.

Reading is best effort and never stops a batch:

<!-- pdf:caption What happens to ProArc input MetaKat cannot use -->
| Input | Outcome |
|---|---|
| The package is not a `monograph` or `periodical` package with a list of objects | The package is left out. |
| A `pid` holds no valid UUID, or is listed twice | The package is left out. |
| A `model` the package type does not have, such as ProArc's own `periodicalitem` | The package is left out. |
| One object's MODS cannot be parsed | Its element is kept with its identity and no values. |
| The MetaKat JSON already has an element with the same id | The MetaKat JSON's element is kept. |

A package that is left out is reported in the worker's log, and the batch runs as if none had been supplied.
