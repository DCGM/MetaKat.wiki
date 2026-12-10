<!-- summarizes: metakat/io/mods/README.md, metakat/README.md (Sources, Interactive PDF metadata) @ bb4fa8f -->

MetaKat's result is a `MetakatIO`, written as MetaKat JSON. Two exporters turn it into other forms:

- **MODS records**, which are part of every result;
- the **interactive PDF**, a visual aid for checking the result against the scans.

What the outputs contain is described for users in [Output formats](Output-formats). This page describes how they
are produced. The full rules are in the
[MODS README](https://github.com/DCGM/MetaKat/blob/main/metakat/io/mods/README.md) and the
[interactive PDF section](https://github.com/DCGM/MetaKat/blob/main/metakat/README.md#interactive-pdf-metadata) of
the MetaKat README.

## MODS records

The exporter writes one MODS 3.8 record per title, volume, issue, supplement, chapter, article and page, each to
`<uuid>.xml`. It runs as part of the pipeline (the worker writes the records to `mods/` beside `metakat.json`), or
on its own:

```bash
python -m metakat.io.mods.writer --metakat-json metakat.json --output-dir mods
```

The records follow the NDK metadata profiles (DMF) for monographs and periodicals. Each MetaKat field is written to
its MODS element: titles to `<titleInfo>`, agents to `<name>` with a MARC relator role, the imprint to `<originInfo>`,
series to `<relatedItem type="series">`, page ranges to `<part>`, and so on.

**Groups decide the structure.** The stage that read the values also decided which belong together: a title with its
subtitle, a publisher with its place and date, a name with its role and affiliation. Each group becomes one MODS
element. The exporter never pairs values on its own. A value that is not in a group gets an element of its own.

**Opening page before TOC.** For a chapter or article, the title read on its own opening page is the primary
`<titleInfo>`. The title from the table of contents is written as an alternative title. When only the TOC title
exists, it is the primary one.

**Supplied values first.** A value marked `annotated`, such as one imported from a catalogue, is authoritative. Where a
field has annotated values, only those are written to MODS, and what MetaKat read for the field is kept in
provenance. A field without an annotated value is written as read.

**Provenance.** Each record carries a MetaKat extension, `<extension type="metakatProvenance">`. For every value
written, it records:

- the value and its confidence, when its source gives one;
- the page it was read on, its region on the page image, and the ALTO blocks, lines and words it came from;
- what the source did (`extract`, `classify`, `import` or `annotate`) and who the source is, see below.

The extension is versioned, so a reader can tell which format it reads; the current version is 1.1, which added
imported and annotated values. `--no-provenance` writes plain MODS without it.

## Sources and provenance

Every value can name who produced it, in `source`: an entry of `MetakatIO.sources`. A source is a MetaKat run with the
engine it ran, a catalogue such as ProArc, with the identifier of the record the value comes from, or a person who set
or corrected the value. A run gives every value it creates its own source, and values supplied with the batch keep
theirs, so a value read in an earlier run still names that run. The MODS provenance writes each value's source.

The version of MetaKat in its outputs is the release of the worker image that ran, such as `1.0.0`; any other run,
such as a local one, reports `local` (see [[Worker releases]]).

## Reading MODS

The same field tables also work in reverse: `metakat/io/mods/reader.py` reads catalogue MODS records into titles,
volumes and issues, with every value annotated. It is how a ProArc package is read, see
[Input parsing](Input-parsing#reading-proarc-input).

## Interactive PDF

The interactive PDF shows the scans with everything MetaKat found drawn over them. It is written by `process_batch`
with `--output-metakat-pdf`, by the worker when `STORE_METAKAT_PDF` is set, or afterwards from a finished result:

```bash
python -m metakat.io.pdf.writer \
  --batch-dir /data/batch --metakat-json /data/result/metakat.json --output-metakat-pdf /data/result/metakat.pdf
```

It contains:

- one PDF page per scan, in batch order;
- an outline of the hierarchy: periodical, volume and issue, or multipart work and parts, then the chapters and
  articles of each document;
- frames marking document starts (blue), title pages (green) and TOC pages (orange);
- the page type and page number of every page, always visible;
- a box over every detected value, and sticky notes with the values read there;
- clickable links between each TOC entry and the page its chapter or article starts on, in both directions, with
  the full metadata of the part in a note.

Pages are scaled to a common height, so a batch with mixed scan sizes is easy to browse. With `--pdf-downscale`, the
images are reduced to keep the file small while text stays legible.

Rendering needs only the `vis` installation tier, so a batch processed elsewhere can be inspected on a machine
without any models.
