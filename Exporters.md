MetaKat writes its result, a `MetakatIO`, as MetaKat JSON. Two exporters turn it into other forms: MODS records,
which are part of the result, and the interactive PDF, a developer aid for checking the results against the pages.
What the MODS records hold is described for users in [Output formats](Output-formats#mods-records); this page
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

A chapter's title, subtitle and part number can be read on its own page and in
its TOC entry. The own-page reading is written; the TOC reading becomes a
second event in the same provenance assertion. A TOC reading with no
own-page counterpart is written itself.

### Provenance

`<extension type="metakatProvenance">` holds one `<mkp:provenance
version="1.0">`, in namespace
`https://github.com/DCGM/MetaKat/ns/provenance/1.0`, with one `assertion` per
written value:

- `target` - `#ID` of the MODS container; absent for a value that has no place
  in the record (an internal part's date). `property` - the MODS element
  holding the value; `index` - its position among such elements in the
  container. `selectedEvent` - the event whose value was written.
- `event` - `id` is the MetaKat `Value.id` (for a classification, the unit id,
  field and label); `action` is `extract` for read text and `classify` for a
  label chosen by a classifier; `field` is the MetaKat field. Its children
  follow the PREMIS event: when, the outcome, who. The outcome is everything
  the producer gave - the value, how sure it is, and where on the page it
  found it:
  - `eventDateTime` - when the event happened: the value read, imported or
    annotated. It comes first, as PREMIS `eventDateTime` does, and holds an
    `xs:dateTime` in UTC to the second, `2026-09-30T10:12:00Z` - the form of
    `recordCreationDate`, but fixed by this format, so it takes no `encoding`.
    It is defined but not written yet: `MetakatIO` holds no time to fill it
    from. `recordCreationDate` is when the MODS was written, not when a value
    was read;
  - `observedValue`, with `lang` when known;
  - `confidence` - a number from 0 to 1, how confident the producer is in
    the value. How it is computed is the producer's business; the format
    fixes only the range, which the MetaKat schema enforces on every
    confidence it holds;
  - `evidence` - `page` is the page it was read on as a `urn:uuid:` URN
    (RFC 4122), and `xywh` the region as a W3C Media Fragments spatial
    dimension, `pixel:x,y,w,h`: whole pixels of the page image from its
    top-left corner, the space `MetakatIO.bbox_coordinates` declares. Media
    Fragments admits only whole pixels, so a box on half pixels is widened
    to the smallest one enclosing it. Inside it, one `altoRef` per ALTO
    element the value was read from, from `MetakatIO.detection_to_alto`:
    `element` is the ALTO element name (`TextBlock`, `TextLine`, `String`)
    and `id` its `ID` attribute, copied verbatim - producers name IDs as
    they like, so the kind of element is never read from the ID. Blocks come
    first, then lines, then words, each in reading order; a level the ALTO
    gave no IDs is absent, and a value without any has no `altoRef`. The IDs
    are unique only within the page's ALTO file, which is why they sit
    inside the evidence naming the page. `altoRef` is MetaKat's own element,
    but it maps directly onto METS: `id` is what `mets:area/@BEGIN` holds
    with `BETYPE="IDREF"`, and the page's ALTO file is its `FILEID`;
  - `source` - who produced the value; one per agent, since an event can
    have several, as PREMIS links several agents to one event. `type` is
    from the PREMIS agentType vocabulary (`software`, `person`,
    `organization`, `hardware`), `role` says what part the agent played, and
    every `software` source is identified the same way, by `name` and
    `version`. The exporter writes two:
    - `role="application"` - MetaKat itself, from `MetakatIO.application`.
      Its version is a fixed `1.0.0` until the worker exposes the running
      version;
    - `role="engine"` - the engine MetaKat ran, from `MetakatIO.engine`,
      when set.

`--no-provenance` writes plain MODS without the extension.

#### Versioning

The format is versioned on two levels, so a reader always knows what it is
reading:

- **Namespace - the major version.** A breaking change - an element or
  attribute renamed or removed, or its meaning changed - gets a new namespace
  (`…/provenance/2.0`). A reader that knows only 1.0 then does not mistake
  the new content for something it understands, and one reader can support
  both by recognising both namespaces.
- **`version` on `<mkp:provenance>` - the minor version.** An additive change,
  such as a new optional element, attribute or `action` value, keeps the
  namespace and raises `version` (1.0 → 1.1). Readers that do not know the
  addition skip it.

The `<mkp:provenance>` wrapper exists for this attribute: `<mods:extension>`
admits no `version` of its own, and `type="metakatProvenance"` is a label, not
a version. Both are set in `mods_exporter.py` (`PROVENANCE_NS` and the
`version` written with the wrapper); a change to the format updates them, the
tests and this page together.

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
- a PDF outline of the documents and their chapters, for navigation;
- a blue frame and a visible `DOCUMENT START` banner on each page whose
  `startsDocument.text` is `true`, plus a `Detected document starts` bookmark
  section for jumping between these pages;
- green frames for title pages and orange frames for TOC pages; when such a page
  also starts a document, its colored frame sits inside the blue document-start
  frame so both signals remain visible in thumbnails;
- clickable rectangles that move between a TOC entry and the chapter it points
  to, in both directions;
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

The chapter outline uses compact labels in this order:

```text
part number | TOC title | page number
```

Missing values are omitted. The destination title replaces the TOC title only
when the TOC title is unavailable. Document-level outline entries use
`monograph | title`, or `monograph` when the title is unavailable.

### Links

The clickable rectangle over a detected TOC entry carries the complete chapter
description and opens the resolved destination page. When destination-title
geometry is available on that page, the title rectangle carries the same
description, links back to the TOC entry, and has a visible sticky note.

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
