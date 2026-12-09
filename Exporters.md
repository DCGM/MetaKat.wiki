MetaKat writes its result, a `MetakatIO`, as MetaKat JSON. Two exporters turn it into other forms: MODS records,
which are part of the result, and the interactive PDF, a developer aid for checking the results against the pages.
What the MODS records hold is described for users in [Output formats](Output-formats#reading-mods-with-the-json-hierarchy); this page
describes how they are written.

- [MODS export](#mods-export)
  - [What a record holds](#what-a-record-holds)
  - [Provenance](#provenance)
- [Interactive PDF](#interactive-pdf)
  - [What the render offers](#what-the-render-offers)
  - [Optional image downscaling](#optional-image-downscaling)
  - [Outline](#outline)
  - [Links](#links)
  - [Annotations](#annotations)

## MODS export

`export_mods(metakat_io, output_dir)` writes one MODS 3.8 record per title,
volume, issue, supplement, chapter, article and page of a `MetakatIO`, each to
`<uuid>.xml`. It runs inside the pipeline (`process_batch(output_mods_dir=…)`,
which the worker writes to `mods/` next to `metakat.json`) or on its own:

```
python -m metakat.io_exporters.mods_exporter --metakat-json metakat.json \
    --output-dir mods [--overview metakat.mods.txt] [--no-provenance]
```

`--overview` also writes every record into one text file in the order of the
MetaKat JSON's `elements`, each under a header naming its position, type, title
or page number, and uuid, for reading side by side with the JSON. It is for
inspection only: the worker writes it, as `metakat.mods.txt`, beside
`result.zip` like the interactive PDF - never into the uploaded result - and
only when `STORE_MODS_OVERVIEW` is enabled.

### What a record holds

A record describes one unit. How units nest is not written: that stays in the
MetaKat JSON, and a record names its unit only by
`<identifier type="uuid">`. Every record is valid MODS 3.8; the tests check each
one against the Library of Congress schema.

| MetaKat | MODS |
|---|---|
| element type | `<genre>`; an article's `articleGenre` as `genre@type` |
| `title`, `subTitle`, `partNumber`, `partName` | `<titleInfo>` |
| agents | `<name><namePart>` whole, with `role/roleTerm` marcrelator code: `aut`, `ill`, `pht`, `trl`, `edt` - a redaktor is `edt`, as in Czech records |
| `affiliation` | `<name><affiliation>` |
| `publisher`, `placeTerm`, `dateIssued`, `edition`, `frequency` | `<originInfo eventType="publication">`, publisher as `agent/namePart` with role `publisher` |
| `copyrightDate` | `<originInfo eventType="copyright">` |
| manufacture fields | `<originInfo eventType="manufacture">`, printer as `agent` with role `manufacturer`, date as `dateOther type="manufacture"` |
| series fields | `<relatedItem type="series"><titleInfo>` |
| `statementOfResponsibility` | `<note type="statement of responsibility">` |
| `language`, `form` | `<language><languageTerm authority="iso639-2b">`, `<physicalDescription><form authority="marcform">` |
| internal part `abstract`, `keywords` | `<abstract>`, `<subject><topic>` |
| reviewed work | `<relatedItem type="reviewOf">` |
| page runs | `<part type="pageIndex">` and `<part type="pageNumber">` with `extent/start`, `end` |
| internal part `dateIssued` | provenance only: an internal part has no `<originInfo>` |
| page | `part@type`/`genre@type` = page type; `detail type="pageNumber"`; `detail type="pageIndex"`; side as `<note>`; `genre` is `reprePage` when `MetakatPage.representative` is set, otherwise `page` |

`email` and `hierarchy` have no MODS element and are not written yet.

#### Order

A record's elements come in the order its model declares their fields, so a
MetaKat record and its MODS read in the same order, and the schema is the
only place the order is defined. `section_order()` walks the model's fields
and writes each MODS section where its first field sits; values inside a
container follow field order too.

The identity fields - `type`, `id`, `parent_id`, `hierarchy` - lead every
model but not a DMF record, so their elements take the DMF's places: `<genre>`
after `<name>`, `<identifier>` before the `<part>` elements (last if there are
none), then `<recordInfo>` and the provenance extension. Fields without a MODS
element write nothing and take no place.

The tests hold the schema order to the NDK DMF tables - titleInfo, name,
genre, originInfo (publication, manufacture, copyright), language,
physicalDescription, abstract, note, subject, relatedItem, identifier, part
(pageNumber, pageIndex), recordInfo - including the order of the leaves inside
`titleInfo` and `originInfo`. They also require every field of both bases to
name its MODS section or declare it has none, so a new field cannot be added
without deciding where it goes.

#### Containers come only from groups

The code that creates values groups what it knows belongs together. A group
becomes one container; every ungrouped value gets its own. The exporter never
pairs or merges anything itself: a page run is written with an end only when a
`pageRange` group pairs them, so an ungrouped start stands alone and an
ungrouped end is not written. A container carries `lang` when its values share
one language.

#### Two readings of one field

Opening-page chapter/article titles are primary. TOC titles, subtitles and part numbers are exported separately
in `titleInfo type="alternative"`; parallel titles keep `type="translated"`. A TOC-only title is primary when no
opening-page title exists. Each exported source has its own provenance assertion and evidence. Other repeated
fields retain their existing selection rules. See
[Output formats — MODS export rules](Output-formats#mods-export-rules) for the contract and example.

### Provenance

The XML structure, evidence references, source identities, versioning and a worked example are documented in
[Output formats — MetaKat provenance](Output-formats#metakat-provenance). That page is the output-format reference.

The implementation is in `mods_exporter.py`: `_provenance` writes assertions/events, `_evidence` writes page,
image-region and ALTO references, and `_source` writes application/engine identities. `PROVENANCE_NS` and the
wrapper's `version` define the format version. Changes to this contract must update the exporter, its tests and
the output-format documentation together. `--no-provenance` disables the extension for standalone export.

## Interactive PDF

The interactive PDF is a visual, clickable view of what the pipeline found: the
batch images themselves, with the metadata drawn on top of the page it was read
from. It is produced in two interchangeable ways.

During processing, when `output_metakat_pdf` or `--output-metakat-pdf` is given
to `process_batch`, the PDF is written alongside the resulting MetaKat JSON.

Afterwards, `metakat/tools/create_interactive_pdf.py` renders an already
processed batch on its own, without running any engine. It takes the same three
input/output arguments, under the same names `process_batch` uses for them, so a
finished batch directory and the MetaKat JSON that batch produced are all that
is needed:

```bash
python -m metakat.tools.create_interactive_pdf \
  --batch-dir /data/batch \
  --metakat-json /data/result/metakat.json \
  --output-metakat-pdf /data/result/metakat.pdf
```

`--batch-dir` is the same page batch the pipeline read, and `--metakat-json` is
a MetaKat JSON describing it — typically the `--output-metakat-json` of an
earlier `process_batch` run. All three are required here, because there is
nothing to render without them. Both paths call the same exporter, so rendering
a processed batch produces the PDF that processing would have written.

Rendering needs only the `vis` extra. The exporter reaches the schemas and the
document grouping helper and nothing else, so an install that carries no engine
and no model runtime can still render a batch another machine processed.

### What the render offers

- one PDF page per MetaKat page, in batch order, built from the batch image, so
  every annotation sits over the page region it was detected in;
- a PDF outline of the documents and their internal parts (`chapter` and `article`), for navigation;
- a blue frame and a visible `DOCUMENT START` banner on each page whose
  `startsDocument.text` is `true`, plus a `Detected document starts` bookmark
  section for jumping between these pages;
- green frames for title pages and orange frames for TOC pages; when such a page
  also starts a document, its colored frame sits inside the blue document-start
  frame so both signals remain visible in thumbnails;
- clickable rectangles that move between a TOC entry and the chapter or article it points
  to, in both directions, with sticky-note tooltips showing the complete `MetakatInternalPart`
  metadata (titles, agents, `authorCipher*`, `reviewedWork*`, `articleGenre`, page ranges, etc.);
- sticky notes carrying the recognized page number, page type, and
  bibliographic values;
- an always-visible page-type name near the top-right corner,
  below the document-start banner, with its detail note immediately to the right;
  missing types show `NONE`;
- an always-visible page number on a white background in the
  bottom-right corner of every page, or `NONE` for a missing/empty number;
  this uses the final page-number value (including brackets for inferred numbers)
  and needs no detection geometry;
- a bounding box drawn over every detection the pipeline recorded.

Document-start markers are ordinary PDF page content, so they remain visible
without opening notes or enabling annotations, including in rendered sidebar
thumbnails. PDF does not provide a portable way to set a separate thumbnail
highlight or background color in Ubuntu's document viewer. The blue frame serves
as the thumbnail marker; the viewer's outline/bookmarks sidebar provides direct
navigation. Missing or false start flags are not marked, and document grouping
alone does not create a detected-start marker. Page dimensions and detection
coordinates stay unchanged.

The PDF is written atomically, through a temporary file in the destination
directory, so an interrupted render leaves no partial output in place.

### Optional image downscaling

For a smaller interactive PDF, add `--pdf-downscale` to `metakat.process_batch`.
The standalone renderer exposes the same feature as `--downscale`:

```bash
python -m metakat.tools.create_interactive_pdf \
  --batch-dir /data/batch --metakat-json /data/result/metakat.json \
  --output-metakat-pdf /data/result/compact.pdf --downscale
```

This mode inspects all mapped detection boxes and their text, estimating line
height for multiline readings. Available ALTO/PAGE XML contributes text-line
geometry in original image coordinates; punctuation glyphs are not mistaken for
full text lines. The reduction keeps estimated text at least 16 pixels high and
aims for a 2400-pixel long edge. Small text overrides this soft target, including
retaining full resolution. Pages without usable text evidence use a conservative
3000-pixel long-edge target. Images are never enlarged.

The standalone options `--min-text-pixels` and `--max-image-dimension` tune those
thresholds. Pipeline equivalents are `--pdf-min-text-pixels` and
`--pdf-max-image-dimension`; Python callers can use
`create_interactive_pdf(..., downscale=True, min_text_pixels=16,
max_image_dimension=2400)` or the corresponding `pdf_*` arguments to
`process_batch()`. Defaults leave downscaling disabled.

Only embedded image resolution changes. Physical PDF page dimensions, outlines,
links, vector boxes and notes keep their existing positions; source images and
MetaKatIO geometry are untouched. Reduced images use high-quality JPEG (quality
90), or lossless PNG for bitonal sources after antialiased reduction. Transparency
is flattened onto white. A re-encoding that would be larger than its source is
skipped, and EXIF-oriented images retain their original encoding. Downscale mode
also compresses and deduplicates PDF objects. Readability is a geometry-based
heuristic, not an OCR-quality guarantee; increase the text-height threshold for
small print or difficult scans. A PDF that is already compact may not shrink.

### Outline

The internal-part outline (`chapter` and `article`) uses compact labels in this order:

```text
part number | TOC title | page number
```

Missing values are omitted. The destination title (or reviewed-work title for untitled reviews) replaces the TOC title
only when the TOC title is unavailable. Document-level outline entries use `<type> | title`, or `<type>` when the
title is unavailable.

### Links

The clickable rectangle over a detected TOC entry carries the complete chapter or article description (both TOC-page
and opening-page fields, including agents, ciphers, reviewed works, and genres), has a visible sticky note, and opens
the resolved destination page. When destination-page geometry is available on that page (title, subtitle, reviewed-work
title/citation, or agent), the destination rectangle carries the same description, links back to the TOC entry, and
also has a visible sticky note.

### Annotations

The PDF also adds visible sticky notes for:

- a detected physical page number, beside its detection geometry;
- every bibliographic detection, beside its detection geometry;
- the complete bibliographic information for each issue or volume, in the
  upper-left corner of the first page classified as `titlePage`;
- each page type, in the upper-right corner of the page.

Every detection with a resolvable page and bounding box is additionally outlined
by a translucent red rectangle, which shows the geometry the values were read
from even where no note is attached.

Geometry-specific annotations are omitted when their detection-to-page or
bounding-box mapping is unavailable. Sticky-note contents are standard PDF
text annotations; their popup presentation depends on the PDF viewer.
