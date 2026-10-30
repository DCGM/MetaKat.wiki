What a finished job returns, and how to read it. Field-by-field details of the MetaKat JSON are in
[[MetaKatIO reference]].

## The result archive

`GET /v1/jobs/{job_id}/result` returns a ZIP archive:

```
metakat.json          the complete result of the batch
mods/
  <uuid>.xml          one MODS record per title, volume, issue, supplement, chapter, article and page
  ...
```

The two describe the same result for two kinds of readers. **MetaKat JSON** is the complete result in one file: the
hierarchy, every value with its confidence and origin, and the positions on the pages; it is what software
integrating MetaKat should read. **MODS** expresses the supported bibliographic fields as standard library records, ready for systems that
import MODS. Some information, including hierarchy links and document-start decisions, remains in JSON only.

## MetaKat JSON

`metakat.json` is one object describing the whole batch. Its `elements` list holds every unit MetaKat found, each with
a `type`:

| `type` | What it is |
|---|---|
| `title` | A work above the individual documents: a periodical, or the shared title of a multipart monograph. |
| `volume` | A book, a volume of a multipart work, or a volume (year) of a periodical. |
| `issue` | An issue of a periodical. |
| `supplement` | A supplement of a periodical. |
| `page` | One page of the batch, one per uploaded image. |
| `chapter` | A chapter or section of a book, from its table of contents. |
| `article` | An article or review in a periodical. |

Elements refer to their parent by `parent_id`, which builds the hierarchy:

```mermaid
flowchart LR
    subgraph Periodical
        T1[title<br/>periodical] --> V1[volume] --> I1[issue] --> P1[pages]
        I1 --> C1[articles,<br/>chapters]
    end
    subgraph Multipart[Multipart monograph]
        T2[title<br/>multipart] --> V2[volume] --> P2[pages]
        V2 --> C2[chapters]
    end
    subgraph Monograph[Single monograph]
        V3[volume<br/>monograph] --> P3[pages]
        V3 --> C3[chapters]
    end
```

Pages and chapters belong to the lowest unit that contains them: the issue in a periodical, the volume otherwise.

## Reading the field tables

The tables below describe the current output, using the schema, binders and MODS exporter in
[MetaKat](https://github.com/DCGM/MetaKat). They follow the field inventory in
[issue #8](https://github.com/DCGM/MetaKat/issues/8), updated for the implemented format rather than the original
proposal. The JSON can hold more information than MODS, including document boundaries and separate readings of a
chapter title on its opening page and in the TOC.

**JSON paths** in the tables are relative to one object in `elements[]`, unless they explicitly start at the top
level. `[]` means a list: `title[].text`, for example, is the text of each title reading. Most bibliographic fields
are lists; page number, page type, side and document start are single objects. An unavailable field is normally
`null`, not an empty string.

**MODS paths** are relative to the record's `<mods>` element. XML namespace prefixes are omitted for readability.
Each element gets its own `mods/<id>.xml` file, including each page. Parent–child links remain in JSON; MODS records
are not nested to reproduce the batch hierarchy. Each record carries `<identifier type="uuid">` matching its JSON
`id`. Records use MODS 3.8 and the NDK DMF element order.

**VLM only?** describes automatic extraction by the currently implemented engines, not what can be supplied in
input metadata:

- **Yes**: currently extracted only by a VLM engine. It still requires the appropriate book, periodical or TOC
  engine and relevant text on the page; choosing any VLM engine does not enable every field.
- **No**: also available without a VLM, or produced by the pipeline itself. Availability still depends on the
  selected engine and its models.
- **Not extracted**: the schema/exporter supports it, but current engines do not automatically fill it. This is
  particularly relevant to articles and reviews, whose extraction is not yet implemented.

### Values, confidence and language

| Information | In JSON | In MODS | VLM only? |
|---|---|---|---|
| Extracted text | A value object: `text`, `confidence`, `lang`, `id`; e.g. `title[0].text` | The text at the field's path below | No |
| Confidence | `confidence`, from 0 to 1; useful for ranking and review, not a guarantee of correctness | In the provenance extension for exported readings/classifications, not in the ordinary text element | No |
| Language of a reading | `lang` on the value, when known | `lang` on supported containers such as `titleInfo`, `abstract` and `subject`; also in extraction provenance | Yes for automatic language tagging |
| Main or parallel title | `translated` on values in `title`, `subTitle`, `titleTocPage`, `subTitleTocPage`, `seriesName` | `titleInfo@type="translated"` for a parallel title, including within a series | Yes |
| Kind of named agent | `type` on a name value: `personal`, `corporate`, `conference`, `family`, or `null` | `name@type`, where the exporter supports it; the series-editor export currently omits it | Yes |
| Externally supplied authoritative value | Optional `annotated: true` on a value; protection currently covers page numbers, page types and document starts | No dedicated MODS flag | No |
| Boolean decision | `startsDocument.val` is `true` or `false`, with `confidence`, `id`, optional `lang` and `annotated`; it uses **`val`, not `text`** | No direct field | No |

The `lang` of a title says which language that title is written in. The separate `language` field below says which
language the document itself is written in. These need not be the same.

### Identity and hierarchy

These fields describe the records themselves, rather than text read from a page.

| Information | In JSON | In MODS | VLM only? |
|---|---|---|---|
| Record identifier | `id` | `identifier[@type="uuid"]`; also the record's filename | No |
| Kind of record | `type`: `title`, `volume`, `issue`, `supplement`, `page`, `chapter`, `article` | `genre`; pages use `page` or `reprePage`. An article's specialisation and a supplement's kind use `genre@type` | No |
| Parent record | `parent_id`; chapters may have another chapter as parent | JSON only; no host link is exported | No |
| Kind of bibliographic hierarchy | `hierarchy`: `monograph`, `multipart`, `periodical` on bibliographic records | No direct field | No |
| Values belonging to one statement | `groups[]`: `id`, `type`, `members` (value IDs or nested group IDs on the same record) | One container per group: e.g. `titleInfo`, `originInfo`, `name`, `relatedItem`, or `part`; group IDs themselves are not exported | No; VLM engines can provide richer grouping |

There is no `preview_page_id` in the current schema. The representative page is marked on the page record with
`representative`, described next.

### Pages (`type: "page"`)

One record is returned per input image. Page type, side and document boundaries are different outputs: a title page
need not start a new document, and a document can begin without a title page.

| Information | In JSON | In MODS | VLM only? |
|---|---|---|---|
| Batch identifier | `batch_id` | No direct field | No |
| Position in the complete scan batch | `batch_index` (integer, **0-based**) | No direct field | No |
| Position within the containing issue or leaf volume | `pageIndex` (integer, **1-based**, when attached to a document) | `part/detail[@type="pageIndex"]/number` | No |
| Representative page of its document | `representative` (boolean), usually the title page | `genre` = `reprePage` when true, otherwise `page` | No |
| Printed or inferred page number | `pageNumber.text` | `part/detail[@type="pageNumber"]/number` and the same part's `extent[@unit="pages"]/start` | No |
| Page type | `pageType.text`, e.g. `titlePage`, `tableOfContents`, `normalPage`, `frontCover`, `backCover` | `genre@type`; also `part@type` on the page-number part when one exists | No |
| Page side | `side.text`: `left`, `right`, `singlePage` | `note` containing that label | No; supplied by the context page-type engine |
| Starts a bottom-level document | `startsDocument.val`; for a periodical this means an issue boundary | JSON only, including its confidence; it is not written to MODS provenance either | No; inferred by the context page-type engine or supplied as annotation |
| Image dimensions | `imageDim.width`, `imageDim.height` | No direct field | No |
| ALTO dimensions | `altoDim.width`, `altoDim.height` | No direct field | No |

A page number in square brackets, such as `[12]`, is an inferred number, not evidence that the number is printed on
that page. A missing number is `pageNumber: null`. The document-start confidence belongs to the selected boolean:
when `val` is false, it expresses confidence in **not** starting a document.

### Bibliographic records (`title`, `volume`, `issue`, `supplement`)

These four record types share a field set, but use it at the appropriate level. A periodical title holds the shared
title and ISSN; a volume holds its volume designation/year; an issue holds its issue designation/date. A single book
is a `volume`; a multipart work can also have a `title` above its volumes. A series describes a publishing series,
not the parent document hierarchy.

| Information | In JSON | In MODS | VLM only? |
|---|---|---|---|
| Title | `title[].text` | `titleInfo/title` | No |
| Subtitle | `subTitle[].text` | `titleInfo/subTitle` | No |
| Part, volume or issue number/designation | `partNumber[].text` | `titleInfo/partNumber` | No |
| Part name | `partName[].text` | `titleInfo/partName` | No |
| Edition | `edition[].text` | `originInfo[@eventType="publication"]/edition` | No; the YOLO periodical engine does not extract it |
| Frequency of publication | `frequency[].text` | `originInfo[@eventType="publication"]/frequency` | Yes; periodical engine |
| Place of publication | `placeTerm[].text` | `originInfo[@eventType="publication"]/place/placeTerm[@type="text"]` | No |
| Publisher | `publisher[].text` | Normally `originInfo[@eventType="publication"]/agent/namePart`, with agent role `publisher`; see statement rule below | No |
| Phrase standing for the publisher | `publisherStatement[].text`, e.g. “nákladem vlastním” | The publication agent's `namePart` in place of the resolved publisher name | Yes |
| Publication date | `dateIssued[].text` | `originInfo[@eventType="publication"]/dateIssued` | No |
| Place of distribution | `distributionPlaceTerm[].text` | `originInfo[@eventType="distribution"]/place/placeTerm[@type="text"]` | Yes |
| Distributor | `distributor[].text` | `originInfo[@eventType="distribution"]/agent/namePart`, with agent role `distributor` | Yes |
| Distribution date | `distributionDate[].text` | `originInfo[@eventType="distribution"]/dateOther[@type="distribution"]` | Yes |
| Place of printing | `manufacturePlaceTerm[].text` | `originInfo[@eventType="manufacture"]/place/placeTerm[@type="text"]` | No |
| Printer | `manufacturePublisher[].text` | Normally `originInfo[@eventType="manufacture"]/agent/namePart`, with agent role `manufacturer`; see statement rule below | No |
| Phrase standing for the printer | `manufacturePublisherStatement[].text` | The manufacture agent's `namePart` in place of the resolved printer name | Yes |
| Printing date | `manufactureDate[].text` | `originInfo[@eventType="manufacture"]/dateOther[@type="manufacture"]` | Yes |
| Copyright date | `copyrightDate[].text` | `originInfo[@eventType="copyright"]/copyrightDate` | Yes |
| Language of the document | `language[].text` (ISO 639-2/B code) | `language/languageTerm[@type="code"][@authority="iso639-2b"]` | Yes |
| Language translated from | `originalLanguage[].text` | `language[@objectPart="translation"]/languageTerm[@type="code"][@authority="iso639-2b"]` | Yes |
| Physical form | `form.text` (currently `print`) | `physicalDescription/form[@authority="marcform"]` | Not extracted |
| Printed description of illustrations, maps, etc. | `illustrativeContent[].text` | `physicalDescription/note[@type="physical details"]` | Yes; book engine |
| Statement of responsibility, as printed | `statementOfResponsibility[].text` | `note[@type="statement of responsibility"]` | Yes |
| Series title | `seriesName[].text` | `relatedItem[@type="series"]/titleInfo/title` | No; book VLM supports richer series descriptions |
| Number within a series | `seriesPartNumber[].text` | `relatedItem[@type="series"]/titleInfo/partNumber` | No |
| Series part name | `seriesPartName[].text` | `relatedItem[@type="series"]/titleInfo/partName` | Yes; book engine |
| Series ISSN | `seriesIssn[].text` | `relatedItem[@type="series"]/identifier[@type="issn"]` | Yes; book engine |
| Series editor | `seriesEditor[].text` | `relatedItem[@type="series"]/name/namePart`, with role `edt` | Yes; book engine |
| Series editor's terms of address | `seriesEditorTermsOfAddress[].text` | JSON only in the current exporter | Yes; book engine |
| Series editor's affiliation | `seriesEditorAffiliation[].text` | JSON only in the current exporter | Yes; book engine |
| ISBN, including printed qualifiers | `isbn[].text` | `identifier[@type="isbn"]` | Yes; a set ISBN goes on the multipart `title` when one exists |
| ISSN of the periodical | `issn[].text` | `identifier[@type="issn"]` | Yes; periodical title |

**Publisher/printer statement rule.** When a statement and the resolved name belong to the same publication or
manufacture group, MODS transcribes the statement as the agent's name. The resolved name is retained in JSON and
written in a MODS `note` beginning `Skutečný nakladatel:` or `Skutečný tiskař:`. Without that statement, the name
itself is the agent's `namePart`.

### People and organisations

These fields are shared by bibliographic records and internal parts. The **VLM only?** column here describes
bibliographic extraction; current chapter extraction does not read agents on destination pages. TOC agents are
listed separately below. A name's role is determined by the field containing it.

| Information | In JSON | In MODS | VLM only? |
|---|---|---|---|
| Author | `author[].text` | `name/namePart`, role `aut` | No |
| Illustrator | `illustrator[].text` | `name/namePart`, role `ill` | No |
| Photographer | `photographer[].text` | `name/namePart`, role `pht` | No; YOLO books only |
| Translator | `translator[].text` | `name/namePart`, role `trl` | No; YOLO books only |
| Editor | `editor[].text` | `name/namePart`, role `edt` | No |
| Periodical editor | `redaktor[].text` | `name/namePart`, role `edt`; the original field name remains in provenance | No; periodical engine |
| Composer | `composer[].text` | `name/namePart`, role `cmp` | Yes |
| Reviewer | `reviewer[].text` | `name/namePart`, role `rev` | Yes |
| Issuing body | `issuingBody[].text` | `name/namePart`, role `isb` | Yes |
| Contributor | `contributor[].text` | `name/namePart`, role `ctb` | Yes |
| Agent in another role | `other[].text` | `name/namePart`, role `oth` | Yes |
| Academic title or other terms of address | `termsOfAddress[].text` | `name/namePart[@type="termsOfAddress"]` in the agent's group | Yes |
| Affiliation or printed description of the agent | `affiliation[].text` | `name/affiliation` in the agent's group | Yes |
| Phrase indicating additional unnamed agents, e.g. “a kol.” | `etal[].text` | A separate `name/etal` | Yes |
| E-mail | `email[].text` | JSON only | Not extracted |

Roles are exported as `name/role/roleTerm[@type="code"][@authority="marcrelator"]`.

### Chapters and articles (`chapter`, `article`)

Unsuffixed text fields describe the part's **own opening/destination page**. Fields ending in **`TocPage`** describe
its entry on the **table-of-contents page**. JSON keeps both readings; they can differ. Current engines create book
chapters; article and review metadata below describes format support, not a currently available extraction engine.

| Information | In JSON | In MODS | VLM only? |
|---|---|---|---|
| Destination-page title | `title[].text` | `titleInfo/title` | No |
| TOC-entry title | `titleTocPage[].text` | `titleInfo/title`, unless it backs a destination reading; see selection rule below | No |
| Destination-page subtitle | `subTitle[].text` | `titleInfo/subTitle` | Not extracted |
| TOC-entry subtitle | `subTitleTocPage[].text` | `titleInfo/subTitle`, subject to the selection rule | No |
| Part/chapter number on the destination page | `partNumber[].text` | `titleInfo/partNumber` | Not extracted |
| Part/chapter number in the TOC | `partNumberTocPage[].text` | `titleInfo/partNumber`, subject to the selection rule | No |
| Whole TOC designation, e.g. “Kapitola 3.” | `designationTocPage[].text` | JSON only; normalization may use it to supply a title for a titleless entry | Yes |
| Kind of TOC entry | `entryKindTocPage.text`: `heading` or `item` | JSON only | Yes |
| Names read in the TOC | `authorTocPage[]`, `illustratorTocPage[]`, `photographerTocPage[]`, `translatorTocPage[]`, `editorTocPage[]`, `composerTocPage[]`, `reviewerTocPage[]`, `issuingBodyTocPage[]`, `contributorTocPage[]`, `otherTocPage[]` (each name in `.text`) | `name/namePart` with the corresponding role code from the people table; subject to the selection rule | Yes |
| TOC agent's terms of address | `termsOfAddressTocPage[].text` | `name/namePart[@type="termsOfAddress"]`, when grouped with its name | Yes |
| TOC agent's affiliation | `affiliationTocPage[].text` | `name/affiliation`, when grouped with its name | Yes |
| Additional unnamed TOC agents | `etalTocPage[].text` | `name/etal`, subject to the selection rule | Yes |
| Synopsis printed with the TOC entry | `abstractTocPage[].text` | `abstract`, subject to the selection rule and language | Yes |
| Unparsed TOC page reference, e.g. “125., 138., 286” | `pageReferenceTocPage[].text` | JSON only | No; VLM also supports references beyond numeric forms |
| Printed start page(s) cited in the TOC | `pageNumberStartTocPage[].text` | `part[@type="pageNumber"]/extent[@unit="pages"]/start` | No |
| Printed end page(s) cited in the TOC | `pageNumberEndTocPage[].text` | `part[@type="pageNumber"]/extent[@unit="pages"]/end` | No |
| Resolved start scan(s) | `pageIndexStart[]`: each entry is `[pageIndex, entry_id]` | `part[@type="pageIndex"]/extent[@unit="pages"]/start` | No |
| Resolved end scan(s) | `pageIndexEnd[]`: each entry is `[pageIndex, entry_id]` | `part[@type="pageIndex"]/extent[@unit="pages"]/end` | No |
| Scan carrying the TOC entry | `pageIndexTocPage` (one integer) | JSON only | No |
| Article/review specialisation | `articleGenre.text`: `review`, `interview`, `cover`, `tableOfContents` | `genre@type`; `genre` remains `article` | Not extracted |
| Date printed on the part's own page | `dateIssued[].text` | Provenance extension only; no `originInfo` is written for an internal part | Not extracted |
| Language of the part | `language[].text` | `language/languageTerm[@type="code"][@authority="iso639-2b"]` | Not extracted |
| Abstract on the destination page | `abstract[].text` | `abstract` | Not extracted |
| Keywords | `keywords[].text` | `subject/topic` | Not extracted |
| Reviewed work's title | `reviewedWorkTitle[].text` | `relatedItem[@type="reviewOf"]/titleInfo/title` | Not extracted |
| Reviewed work's author | `reviewedWorkAuthor[].text` | `relatedItem[@type="reviewOf"]/name/namePart`, role `aut` | Not extracted |
| Reviewed work's imprint as one printed string | `reviewedWorkImprint[].text` | `relatedItem[@type="reviewOf"]/originInfo/publisher` | Not extracted |

**Selection of destination and TOC readings.** When a destination-page field is present, the exporter normally uses
it for the ordinary MODS value and retains the corresponding TOC reading as an additional event in its provenance.
When there is no destination reading, it exports the TOC reading itself. Parallel TOC titles marked `translated`
are exported separately, as are TOC synopses known to be in another language. For agents, this preference is by role,
not a match of individual names. JSON retains all readings unchanged.

`pageIndexStart`/`pageIndexEnd` refer to **1-based page positions in the containing document**, not `batch_index` and
not the printed number. Their second tuple item identifies the range entry, not the page. A `pageRange` group can
bind a scan range to the printed range it corresponds to. Unresolved chapter positions remain `null`; a TOC entry
can still be returned without an aligned destination page. In MODS, an end is written only when grouped with a start;
an ungrouped end is not exported.

### Batch, evidence and processing details

These paths start at the **top level** of `metakat.json`.

| Information | In JSON | In MODS | VLM only? |
|---|---|---|---|
| Batch identity | `batch_id` | No direct field | No |
| Software identity | `application.name`, `application.version` | Source in provenance; bibliographic/internal-part records also have generated `recordInfo` | No |
| Engine identity | `engine.name`, `engine.version`, when available | Source in provenance | No |
| Records and hierarchy | `elements[]`, linked by `parent_id` | One record per element; hierarchy remains in JSON | No |
| Page image, ALTO and PAGE XML filenames | `page_to_image_mapping`, `page_to_alto_mapping`, `page_to_xml_mapping` (page ID → filename) | No direct field | No |
| Page a reading came from | `detection_to_page_mapping` (value ID → page ID) | Evidence in provenance, when present | No |
| Region a reading came from | `detection_to_bbox` (value ID → `[x, y, width, height]`) | Evidence in provenance as `pixel:x,y,w,h` | No |
| Coordinate convention | `bbox_coordinates`: `unit="px"`, `origin="top-left"`, `format="xywh"`, `reference="image"` | Used to interpret provenance regions | No |
| Source OCR elements | `detection_to_alto` (value ID → `blocks`, `lines`, `words`, containing ALTO IDs) | Evidence in provenance, when available | No |
| VLM processing reports | `vlm_processing_reports[]`: calls, stages, affected `element_ids`, model/provider, prompt/schema references, image sizes, timings, attempts, token usage and cost | JSON only; not embedded in each MODS record | Yes |

A VLM report's `cost.amount` can be `null` when the cost is unknown; it does not mean zero. Reports cover a call once,
even when it concerned several pages or records. Confidence and page/OCR evidence belong to individual readings;
tokens and cost belong to processing reports.

### Provenance

Records with exported readings or classifications include `<extension type="metakatProvenance">`, which says
where those values came from. It uses MetaKat's own namespace, `https://github.com/DCGM/MetaKat/ns/provenance/1.0`, and follows
the structure of a PREMIS event. For each value it gives:

- which MODS element holds the value;
- whether the value was read from the page (`extract`) or chosen by a classifier (`classify`);
- the value as observed and its confidence;
- the evidence: the page (as `urn:uuid:` of the page), the region on the page image (`pixel:x,y,w,h`), and the IDs of
  the ALTO elements it was read from;
- the sources: MetaKat itself and the engine that ran, each with name and version.

A system that does not need the provenance can ignore the extension; the rest of the record is plain MODS.

Implementation references: [JSON schema](https://github.com/DCGM/MetaKat/blob/2ad000a/metakat/schemas/base_objects.py),
[MODS exporter](https://github.com/DCGM/MetaKat/blob/2ad000a/metakat/io_exporters/mods_exporter.py),
[bibliographic field binding](https://github.com/DCGM/MetaKat/blob/2ad000a/metakat/biblio/engines/bind/biblio_binding.py),
and [chapter field binding](https://github.com/DCGM/MetaKat/blob/2ad000a/metakat/chapter/engines/bind/chapter_bind_engine_base.py).
