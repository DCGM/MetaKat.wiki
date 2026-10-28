Besides the page images and their ALTO, a batch can come with metadata to start from: a ProArc catalog record and a
MetaKat JSON with known values. How users supply them is described in
[Preparing input](Preparing-input#the-metadata-file-optional); this page describes how MetaKat reads them.

- [Worker metadata envelope](#worker-metadata-envelope)
- [Reading ProArc input](#reading-proarc-input)
  - [Index-aligned catalog fields](#index-aligned-catalog-fields)

## Worker metadata envelope

The DocAPI worker treats `job.engine_definition` as the base pipeline mapping.
When `meta_file` is present, it must be a JSON object. Each of these three keys
is optional and either an object or null:

```json
{
  "metakat_json": null,
  "proarc_json": null,
  "engine_config_override": null
}
```

An absent key and an explicitly null one mean the same thing: nothing is passed
to the pipeline for it. Every key that is present and non-null is passed on. A
key outside the three is an error.

A meta file carrying **none** of the three keys is read as a plain ProArc JSON
and used as `proarc_json`, which is how the file was supplied before the
envelope existed. The two shapes are unambiguous: a ProArc JSON identifies
itself with its own required `type` and `objects` keys and never has an
envelope key. The one exception is an empty object, which stays an empty
envelope — a ProArc JSON always carries its required keys, so `{}` cannot be
one. The fallback only chooses the container; what the document then has to be
is covered by [Reading ProArc input](#reading-proarc-input).

The worker merges `engine_config_override` into `job.engine_definition`, then
resolves paths against the downloaded engine directory. Any relative path,
absolute path, or symlink that resolves outside that directory raises
`ValueError`, causing the job to finish in the error state. The worker does
not support command-line-style `--set` assignments.

## Reading ProArc input

`parse_proarc_json` in `metakat/io_parsers/parser_proarc_json.py` is the single
gate for every ProArc document entering the pipeline, whether it arrives through
the worker meta file or the `--proarc-json` argument. Nothing validates a ProArc
document into the `ProarcIO` model directly: that would skip the two steps every
consumer of `ProarcIO` expects to have happened already — deriving each object's
`id` from its `pid`, and parsing its MODS `metadata` into the catalog fields.
An object that skipped them has a null `id` and no catalog values, which fails
later and further away, inside whichever engine first tries to use it.

The document is assembled first — each object's `id` derived and its MODS
parsed — and validated **once, as a whole**. Validating first and filling the
fields in afterwards would leave the model guarding nothing, because pydantic
does not check assignment: whatever the MODS parser produced would reach the
engines unchecked. Because the finished document is what gets validated,
`ObjectItem` describes what the parser actually emits, which is why the twelve
index-aligned fields are `List[Optional[str]]` — see
[the aligned groups](#index-aligned-catalog-fields).

Reading is best effort and never raises. A ProArc document that cannot be read
must not stop a batch: processing always runs, at worst without ProArc support.
The parser returns either a package with something in it or `None` — never an
empty package, so no engine is handed a record that offers nothing.

Identity is all-or-nothing. Every object's `pid` must yield a valid `UUID`,
because that identity is what places a record in the hierarchy — and a
hierarchy with one record missing still looks complete further down the
pipeline, where it would be read as a different structure than the catalog
describes. So one unidentifiable object discards the whole document rather than
just itself. Catalog fields are not all-or-nothing: an unparseable MODS costs
that one record its fields and nothing more.

| Input | Outcome |
|---|---|
| Any object's `pid` carries no valid UUID | Warning naming the pid; the whole document is discarded, `None` |
| The document fails `ProarcIO` validation | Warning that reading cannot be attempted; `None` |
| An object's MODS cannot be parsed | Warning naming the object; it is kept with its identity and no catalog fields |
| The document has no objects | Warning that nothing could be read; `None` |

### Index-aligned catalog fields

`title`/`subTitle`/`partName`/`partNumber` carry one entry per `titleInfo`
block and stay aligned with each other; `publisher`/`placeTerm`/`dateIssued`/
`edition` do the same over publication-era `originInfo` blocks,
`manufacturePublisher`/`manufacturePlaceTerm` over manufacture ones, and
`seriesName`/`seriesNumber` over series `relatedItem`s.

Keeping a group aligned means a block with no value for one of its fields still
occupies that index, as `null`. A record whose first `titleInfo` has only a
title and whose second has only a part number reads as:

```json
{ "title": ["Kytice", null], "partNumber": [null, "2"] }
```

The six role-derived name fields — `author`, `illustrator`, `photographer`,
`translator`, `editor`, `redaktor` — are a set of names rather than a column of
an aligned group, so they never hold a placeholder and stay `List[str]`.

The same function backs the standalone parser, which writes the parsed package
as JSON and exits non-zero when nothing usable could be read:

```bash
python -m metakat.io_parsers.parser_proarc_json \
  --package-info-file /data/packageInfo.json \
  --output-file /data/proarc.json
```
