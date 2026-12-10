MetaKat returns its result as a ZIP archive of two parts:

- `metakat.json`, the whole batch in one file: the hierarchy of its records, every value read with its confidence and
  evidence, and information on the processing.
- `mods/<id>.xml`, one MODS 3.8 record for each record of the hierarchy, with the fields that map to library records.

<!-- pdf:skip -->
**On this page**

- [Document hierarchy](#document-hierarchy)
- [Bibliographic fields: title, volume, issue, supplement](#bibliographic-records-title-volume-issue-supplement)
- [Internal-part fields: chapter, article](#internal-parts-chapter-article)
- [Page fields](#pages)
- [Reading MODS with the JSON hierarchy](#reading-mods-with-the-json-hierarchy)
  - [MODS export rules](#mods-export-rules)
  - [MetaKat provenance](#metakat-provenance)
  - [Small MODS/provenance example](#small-modsprovenance-example)
  - [Provenance versioning and availability](#provenance-versioning-and-availability)
- [How JSON stores values](#how-json-stores-values)
  - [Page-number notation](#page-number-notation)
  - [JSON groups](#json-groups)
- [Batch and processing information](#batch-and-processing-information)
  - [VLM report objects](#vlm-report-objects)
- [Complete JSON example](#worked-example)
<!-- /pdf:skip -->

## Document hierarchy

MetaKat describes a batch as a hierarchy of records, one for each document, page and internal part it finds. The
documents are:

- `title`: the work shared by the volumes of a multipart monograph, or a periodical.
- `volume`: a book, a volume of a multipart monograph, or a volume (year) of a periodical.
- `issue`: an issue of a periodical volume.
- `supplement`: something issued with a book volume, such as a map, an atlas or plates, or with a periodical
  volume or issue.

A book volume, an issue and a supplement hold the `page` records of their pages, one for each image; a supplement
bound into a book can take up pages in its middle, and the book's pages after it belong to the book again. Any of
the three can also hold internal parts, `chapter` or `article`, which can nest under the headings of a table
of contents and own no pages: an internal part's page range says which of its document's pages it takes up. Every
engine produces the documents and their pages; the chapter and article [engines](User-guide#engines) also produce the
chapters and articles. Each record is one object in `elements[]` of `metakat.json`, linked to its parent by
`parent_id`, and one MODS file, `mods/<id>.xml`, under the same `id`; the fields of each kind of record, and where they
go in MODS, are in the [field tables](#bibliographic-records-title-volume-issue-supplement). Of the
[forms a batch can take](Preparing-input#the-batch-directory), single-volume monographs give one volume for each book,
and a multipart monograph gives its volumes under their shared title.

A periodical goes one level deeper: its title holds its volumes (years), each volume its issues, and each issue its
pages and articles. A supplement issued with a periodical goes under the issue it came with, or under its volume in
place of an issue. Monographs and a periodical with two volumes and a supplement give these records:

<!-- pdf:place b -->
<!-- pdf:caption Records of monographs and of a periodical -->
```mermaid
%%{init: {"themeVariables": {"fontSize": "13px"}, "flowchart": {"nodeSpacing": 18, "rankSpacing": 22, "padding": 6, "diagramPadding": 4}}}%%
flowchart TB
    subgraph PERIODICAL["One periodical"]
        direction LR
        T2["title<br/>Periodical&nbsp;&nbsp;"]
        T2 -----> Y1["volume<br/>Year 1"]
        T2 -----> Y2["volume<br/>Year 2"]
        Y1 -----> I1["issue<br/>Issue 1"]
        Y1 -----> I2["issue<br/>Issue 2"]
        Y2 -----> I3["issue<br/>Issue 1"]
        I1 -----> R1["pages<br/>articles"]
        I2 -----> R2["pages<br/>articles"]
        I3 -----> R3["pages<br/>articles"]
        I3 -----> S["supplement<br/>Supplement 1"]
        S ---> R4["pages<br/>articles"]
    end
    subgraph MULTI["One multipart monograph"]
        direction LR
        T["title<br/>Shared title"]
        T --> V1["volume<br/>Part 1"]
        T --> V2["volume<br/>Part 2"]
        T --> V3["volume<br/>Part 3"]
        V1 --> P1["pages<br/>chapters"]
        V2 --> P2["pages<br/>chapters"]
        V3 --> P3["pages<br/>chapters"]
        V3 --> S3["supplement<br/>Supplement 1"]
        S3 --> RS3["pages<br/>chapters"]
    end
    subgraph SINGLE["Single-volume monographs"]
        direction LR
        A["volume<br/>Book A"] -----> PA["pages<br/>chapters"]
        B["volume<br/>Book B"] -----> PB["pages<br/>chapters"]
        B -----> SB["supplement<br/>Supplement 1"]
        SB --> RSB["pages<br/>chapters&nbsp;"]
        C["volume<br/>Book C"] -----> PC["pages<br/>chapters"]
        A ~~~~~~ SB
        C ~~~~~~ SB
    end
    SINGLE ~~~ PERIODICAL
    MULTI ~~~ PERIODICAL
    classDef gap fill:none,stroke:none
```

<!-- pdf:appendix Output fields -->
The three tables follow the [document hierarchy](#document-hierarchy). **Used by** identifies the record types a field
describes; **all** means all types in that table. These are shared field sets, so a particular record or engine will leave many fields
empty. **JSON field** is relative to one object in `elements[]`. **MODS** is relative to that object's `<mods>` record;
“JSON only” means the field is not exported to MODS. Long MODS paths continue on the next line within their cell.

**Engines** lists which complete engine can produce each value: **M** = `monograph`, **P** = `periodical`,
**C** = `chapter` / `chapter.vlm`, **A** = `article.vlm`. The marks reflect the v1.9.0 engine configurations and current
processing code. C includes the monograph bibliographic stage as well as chapter extraction; A includes the periodical
bibliographic stage as well as article/review extraction. A superscript
**ᵛ** means **only a VLM variant reads the value** (for bibliographic values the `*.openai.gpt-6-luna.medium`
engines, for TOC values `chapter.vlm`, `chapter.openai.gpt-6-luna.medium` and `article.vlm`); an unmarked letter means both standard (YOLO) and VLM
variants support it. For example, `M, Pᵛ, C` means photographer names are read by both book-engine modes but only by
the VLM periodical engine. **—** means no current engine reads the value; the schema can still hold it.
Structural fields are set by the listed engines' pipelines rather than read from the page. Availability means
implemented support, not that every scan or every record type will yield a value; it also depends on the configured
models. These marks describe automatic extraction, not externally supplied annotations or null-valued extra keys.

The JSON column names the value to read, for example `title.text` and `title.translated`. For a list-valued
field these mean the members of each item: `title[0].text`, `title[0].translated`, and so on. The
[How JSON stores values](#how-json-stores-values) section specifies which fields are lists and their common members.
Semicolon-separated JSON fields and MODS locations correspond **in the same order**:
`title.text; title.translated` maps to `titleInfo/title; titleInfo@type`. The engine lists follow the same order.
An agent's `author.type` is separate from the record's own `type`.
All optional fields can be `null`.

## Bibliographic records: title, volume, issue, supplement

These records describe the work and its publication. A periodical's shared title and ISSN belong to `title`, its
volume number and year to `volume`, and its issue number and date to `issue`. A book's bibliographic description
belongs to `volume`; a multipart `title` holds the description shared across volumes. A publishing series is
recorded in the `series…` fields, separately from that parent hierarchy. Their fields:

| JSON field | Used by | MODS | Meaning | Engines |
|---|---|---|---|---|
| `type` | all | `genre`;<br>a periodical supplement also has `genre@type=`<br>`"issue_supplement"` or `"volume_supplement"` | Record kind: `title`, `volume`, `issue`, `supplement`; supplement kind follows its parent. | M, P, C |
| `id` | all | `identifier[@type="uuid"]` | Record UUID; also the MODS filename. | M, P, C |
| `parent_id` | volume, issue, supplement | JSON only | UUID of the parent record; `null` for a root. | M, P, C |
| `hierarchy` | title, volume | JSON only | `monograph`, `multipart` or `periodical`; a `title` is multipart or periodical. | M, P, C |
| `title.text`;<br>`title.translated` | all | `titleInfo/title`;<br>`titleInfo`<br>`@type="translated"` | Title of the work, book, named issue or supplement. A periodical volume normally has only a number and year.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | M, P, C;<br>Mᵛ, Pᵛ, Cᵛ |
| `subTitle.text`;<br>`subTitle.translated` | all | `titleInfo/subTitle`;<br>`titleInfo`<br>`@type="translated"` | Subtitle.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | M, P, C;<br>Mᵛ, Pᵛ, Cᵛ |
| `partNumber.text` | all | `titleInfo/partNumber` | Part, volume or issue designation. | M, P, C |
| `partName.text` | all | `titleInfo/partName` | Name of a part, such as a named book volume or special issue. | M, Pᵛ, C |
| `author.text`;<br>`author.type` | all | `name/namePart`;<br>`name@type` | Author. MODS role `aut`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | M, P, C;<br>Mᵛ, Pᵛ, Cᵛ |
| `illustrator.text`;<br>`illustrator.type` | all | `name/namePart`;<br>`name@type` | Illustrator. MODS role `ill`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | M, P, C;<br>Mᵛ, Pᵛ, Cᵛ |
| `photographer.text`;<br>`photographer.type` | all | `name/namePart`;<br>`name@type` | Photographer; non-VLM extraction is available for books. MODS role `pht`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | M, Pᵛ, C;<br>Mᵛ, Pᵛ, Cᵛ |
| `translator.text`;<br>`translator.type` | all | `name/namePart`;<br>`name@type` | Translator; non-VLM extraction is available for books. MODS role `trl`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | M, Pᵛ, C;<br>Mᵛ, Pᵛ, Cᵛ |
| `editor.text`;<br>`editor.type` | all | `name/namePart`;<br>`name@type` | Editor. MODS role `edt`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | M, P, C;<br>Mᵛ, Pᵛ, Cᵛ |
| `composer.text`;<br>`composer.type` | all | `name/namePart`;<br>`name@type` | Composer. MODS role `cmp`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Mᵛ, Pᵛ, Cᵛ;<br>Mᵛ, Pᵛ, Cᵛ |
| `reviewer.text`;<br>`reviewer.type` | all | `name/namePart`;<br>`name@type` | Reviewer. MODS role `rev`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Mᵛ, Pᵛ, Cᵛ;<br>Mᵛ, Pᵛ, Cᵛ |
| `issuingBody.text`;<br>`issuingBody.type` | all | `name/namePart`;<br>`name@type` | Issuing organisation. MODS role `isb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Mᵛ, Pᵛ, Cᵛ;<br>Mᵛ, Pᵛ, Cᵛ |
| `contributor.text`;<br>`contributor.type` | all | `name/namePart`;<br>`name@type` | Contributor. MODS role `ctb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Mᵛ, Pᵛ, Cᵛ;<br>Mᵛ, Pᵛ, Cᵛ |
| `other.text`;<br>`other.type` | all | `name/namePart`;<br>`name@type` | Person or organisation in another role. MODS role `oth`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Mᵛ, Pᵛ, Cᵛ;<br>Mᵛ, Pᵛ, Cᵛ |
| `termsOfAddress.text` | all | `name/namePart`<br>`[@type="termsOfAddress"]` | Academic title or rank, grouped with its name. | Mᵛ, Pᵛ, Cᵛ |
| `nameDate.text` | all | `name/namePart`<br>`[@type="date"]` | Life dates printed with a name. | Mᵛ, Pᵛ, Cᵛ |
| `nameDescription.text` | all | `name/description` | Printed description of the person, position or profession. | Mᵛ, Pᵛ, Cᵛ |
| `affiliation.text` | all | `name/affiliation` | Institution named as an agent’s affiliation, grouped with that name. | Mᵛ, Pᵛ, Cᵛ |
| `etal.text` | all | `name/etal` | Phrase indicating additional unnamed agents, e.g. “a kol.”; a separate `name`. | Mᵛ, Pᵛ, Cᵛ |
| `email.text` | all | JSON only | E-mail associated with a name. | — |
| `placeTerm.text` | all | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/place/placeTerm`<br>`[@type="text"]` | Place of publication. | M, P, C |
| `publisher.text` | all | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/agent/namePart` | Publisher; agent role `publisher`. See the statement rule below. | M, P, C |
| `publisherStatement.text` | all | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/agent/namePart` | Printed phrase standing for the publisher, e.g. “nákladem vlastním”. | Mᵛ, Pᵛ, Cᵛ |
| `dateIssued.text` | all | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/dateIssued` | Publication date; on a periodical volume, its year or years. | M, P, C |
| `edition.text` | title, volume | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/edition` | Edition statement; non-VLM extraction is available for books. | M, C |
| `frequency.text` | title, supplement | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/frequency` | Frequency of a periodical or independently issued supplement. | Pᵛ |
| `distributionPlaceTerm.text` | all | `originInfo`<br>`[@eventType=`<br>`"distribution"]`<br>`/place/placeTerm`<br>`[@type="text"]` | Place of distribution. | Mᵛ, Pᵛ, Cᵛ |
| `distributor.text` | all | `originInfo`<br>`[@eventType=`<br>`"distribution"]`<br>`/agent/namePart` | Distributor; agent role `distributor`. | Mᵛ, Pᵛ, Cᵛ |
| `distributionDate.text` | all | `originInfo`<br>`[@eventType=`<br>`"distribution"]`<br>`/dateOther`<br>`[@type="distribution"]` | Distribution date. | Mᵛ, Pᵛ, Cᵛ |
| `manufacturePlaceTerm.text` | all | `originInfo`<br>`[@eventType=`<br>`"manufacture"]`<br>`/place/placeTerm`<br>`[@type="text"]` | Place of printing. | M, P, C |
| `manufacturePublisher.text` | all | `originInfo`<br>`[@eventType=`<br>`"manufacture"]`<br>`/agent/namePart` | Printer; agent role `manufacturer`. See the statement rule below. | M, P, C |
| `manufacturePublisherStatement`<br>`.text` | all | `originInfo`<br>`[@eventType=`<br>`"manufacture"]`<br>`/agent/namePart` | Printed phrase standing for the printer. | Mᵛ, Pᵛ, Cᵛ |
| `manufactureDate.text` | all | `originInfo`<br>`[@eventType=`<br>`"manufacture"]`<br>`/dateOther`<br>`[@type="manufacture"]` | Printing date. | Mᵛ, Pᵛ, Cᵛ |
| `copyrightDate.text` | all | `originInfo`<br>`[@eventType="copyright"]`<br>`/copyrightDate` | Copyright date printed in the document. | Mᵛ, Pᵛ, Cᵛ |
| `language.text` | all | `language/languageTerm`<br>`[@type="code"]`<br>`[@authority="iso639-2b"]` | Language or languages of the document. | Mᵛ, Pᵛ, Cᵛ |
| `originalLanguage.text` | all | `language`<br>`[@objectPart=`<br>`"translation"]`<br>`/languageTerm`<br>`[@type="code"]`<br>`[@authority="iso639-2b"]` | Language or languages the document was translated from. | Mᵛ, Pᵛ, Cᵛ |
| `form.text` | all | `physicalDescription/form`<br>`[@authority="marcform"]` | Physical form; the currently defined value is `print`. | — |
| `illustrativeContent.text` | volume, supplement | `physicalDescription/note`<br>`[@type="physical `<br>`details"]` | Printed statement about illustrations, maps, etc.; book VLM engine. | Mᵛ, Cᵛ |
| `statementOfResponsibility`<br>`.text` | all | `note`<br>`[@type="statement of `<br>`responsibility"]` | Responsibility statement transcribed as printed. | Mᵛ, Pᵛ, Cᵛ |
| `seriesName.text`;<br>`seriesName.translated` | volume | `relatedItem`<br>`[@type="series"]`<br>`/titleInfo/title`;<br>`relatedItem`<br>`[@type="series"]`<br>`/titleInfo`<br>`@type="translated"` | Publishing-series title, distinct from the parent work.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | M, C;<br>Mᵛ, Cᵛ |
| `seriesPartNumber.text` | volume | `relatedItem`<br>`[@type="series"]`<br>`/titleInfo/partNumber` | Number within the series. | M, C |
| `seriesPartName.text` | volume | `relatedItem`<br>`[@type="series"]`<br>`/titleInfo/partName` | Series part name. | Mᵛ, Cᵛ |
| `seriesIssn.text` | volume | `relatedItem`<br>`[@type="series"]`<br>`/identifier`<br>`[@type="issn"]` | ISSN of the publishing series. | Mᵛ, Cᵛ |
| `seriesEditor.text`;<br>`seriesEditor.type` | volume | `relatedItem`<br>`[@type="series"]/name`<br>`/namePart`;<br>JSON only | Editor of the publishing series. MODS role `edt`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Mᵛ, Cᵛ;<br>Mᵛ, Cᵛ |
| `seriesEditorTermsOfAddress`<br>`.text` | volume | JSON only | Series editor’s academic title or rank. | Mᵛ, Cᵛ |
| `seriesEditorDate.text` | volume | JSON only | Series editor’s printed life dates. | Mᵛ, Cᵛ |
| `seriesEditorDescription.text` | volume | JSON only | Printed description of the series editor. | Mᵛ, Cᵛ |
| `seriesEditorAffiliation.text` | volume | JSON only | Series editor’s affiliation. | Mᵛ, Cᵛ |
| `isbn.text` | all | `identifier[@type="isbn"]` | ISBN as printed, including qualifiers; a multipart set’s ISBN belongs to its `title`. | Mᵛ, Pᵛ, Cᵛ |
| `issn.text` | title | `identifier[@type="issn"]` | ISSN of the periodical; a series’ ISSN is `seriesIssn`. | Pᵛ |
| `groups` | all | Shared MODS<br>container | Links values that belong to one title, imprint, name or series. | M, P, C |

## Internal parts: chapter, article

An internal part can be read in two places: its own opening page and the TOC entry pointing to it. Unsuffixed text
fields hold readings from the **opening page**; fields ending in **`TocPage`** hold readings from the **TOC**. JSON
keeps both so provenance is always preserved; MODS prefers opening-page values where both exist and falls back to TOC
values otherwise. The fields of an internal part:

| JSON field | Used by | MODS | Meaning | Engines |
|---|---|---|---|---|
| `type` | all | `genre` | `chapter` or `article`. | C, Aᵛ |
| `id` | all | `identifier[@type="uuid"]` | Record UUID; also the MODS filename. | C, Aᵛ |
| `parent_id` | all | JSON only | Containing volume, issue or supplement, or parent chapter/article for a nested part. | C, Aᵛ |
| `pageIndexStart` | all | `part[@type="pageIndex"]`<br>`/extent/start` | Resolved start scan of each run; 1-based within its document. | C, Aᵛ |
| `pageIndexEnd` | all | `part[@type="pageIndex"]`<br>`/extent/end` | Resolved or inferred end scan of each run. | C, Aᵛ |
| `title.text`;<br>`title.translated` | all | `titleInfo/title`;<br>`titleInfo`<br>`@type="translated"` | Title read on the part’s own opening page.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | C, Aᵛ;<br>Aᵛ |
| `subTitle.text`;<br>`subTitle.translated` | all | `titleInfo/subTitle`;<br>`titleInfo`<br>`@type="translated"` | Subtitle on the opening page; may be an article’s introductory summary.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | Aᵛ;<br>Aᵛ |
| `partNumber.text` | all | `titleInfo/partNumber` | Chapter/part number on the opening page. | Aᵛ |
| `author.text`;<br>`author.type` | all | `name/namePart`;<br>`name@type` | Author, read on the opening page. MODS role `aut`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `illustrator.text`;<br>`illustrator.type` | all | `name/namePart`;<br>`name@type` | Illustrator, read on the opening page. MODS role `ill`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `photographer.text`;<br>`photographer.type` | all | `name/namePart`;<br>`name@type` | Photographer, read on the opening page. MODS role `pht`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `translator.text`;<br>`translator.type` | all | `name/namePart`;<br>`name@type` | Translator, read on the opening page. MODS role `trl`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `editor.text`;<br>`editor.type` | all | `name/namePart`;<br>`name@type` | Editor, read on the opening page. MODS role `edt`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `composer.text`;<br>`composer.type` | all | `name/namePart`;<br>`name@type` | Composer, read on the opening page. MODS role `cmp`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `reviewer.text`;<br>`reviewer.type` | all | `name/namePart`;<br>`name@type` | Reviewer, read on the opening page. MODS role `rev`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `issuingBody.text`;<br>`issuingBody.type` | all | `name/namePart`;<br>`name@type` | Issuing organisation, read on the opening page. MODS role `isb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `contributor.text`;<br>`contributor.type` | all | `name/namePart`;<br>`name@type` | Contributor, read on the opening page. MODS role `ctb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `other.text`;<br>`other.type` | all | `name/namePart`;<br>`name@type` | Agent in another role, read on the opening page. MODS role `oth`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `termsOfAddress.text` | all | `name/namePart`<br>`[@type="termsOfAddress"]` | Opening-page agent’s academic title or rank. | Aᵛ |
| `nameDate.text` | all | `name/namePart`<br>`[@type="date"]` | Opening-page agent’s printed life dates. | Aᵛ |
| `nameDescription.text` | all | `name/description` | Opening-page description of the agent. | Aᵛ |
| `affiliation.text` | all | `name/affiliation` | Opening-page agent’s affiliation. | Aᵛ |
| `etal.text` | all | `name/etal` | Opening-page phrase indicating further unnamed agents. | Aᵛ |
| `authorCipher.text` | all | JSON only | Author/reviewer initials or cipher printed apart from a full name on the opening page (e.g. “J. N.”, “-ek-”). | Aᵛ |
| `email.text` | all | JSON only | E-mail associated with an agent. | — |
| `articleGenre.text` | article | `genre@type` (with `genre` = `article`) | `review`, `interview`, `cover` or `tableOfContents`. | Aᵛ |
| `dateIssued.text` | article | Provenance<br>extension only | Date read on the article’s page; no `originInfo` is written for an internal part. | — |
| `language.text` | all | `language/languageTerm`<br>`[@type="code"]`<br>`[@authority="iso639-2b"]` | Language or languages of the part. | — |
| `abstract.text` | all | `abstract` | Abstract on the opening page. | — |
| `keywords.text` | all | `subject/topic` | Keywords printed with the part. | — |
| `reviewedWorkTitle.text` | article (review) | `relatedItem`<br>`[@type="reviewOf"]`<br>`/titleInfo/title` | Title of the reviewed work read on the opening page. Plain text value; no `translated`. | Aᵛ |
| `reviewedWorkAuthor.text` | article (review) | `relatedItem`<br>`[@type="reviewOf"]/name`<br>`/namePart`;<br>role `aut` | Author of the reviewed work read on the opening page. Plain text value; no agent `type`. | Aᵛ |
| `reviewedWorkImprint.text` | article (review) | `relatedItem`<br>`[@type="reviewOf"]`<br>`/originInfo/publisher` | Reviewed work’s place, publisher and date as one printed string on the opening page. | Aᵛ |
| `reviewedWorkCitation.text` | article (review) | JSON only | Full unparsed review header/citation line as printed on the opening page. | Aᵛ |
| `pageIndexTocPage` | all | JSON only | Scan carrying the TOC entry; 1-based within its document. | C, Aᵛ |
| `entryKindTocPage.text` | all | JSON only | TOC entry kind: `heading` grouping entries below it, or `item`. | Cᵛ, Aᵛ |
| `titleTocPage.text`;<br>`titleTocPage.translated` | all | `titleInfo/title`;<br>`titleInfo`<br>`@type="translated"` | Title read in the TOC entry.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. Exported with the TOC title in its alternative container when an opening-page title exists; otherwise primary. | C, Aᵛ;<br>Cᵛ, Aᵛ |
| `subTitleTocPage.text`;<br>`subTitleTocPage.translated` | all | `titleInfo/subTitle`;<br>`titleInfo`<br>`@type="translated"` | Subtitle in the TOC entry.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. Exported with the TOC title in its alternative container when an opening-page title exists; otherwise primary. | C, Aᵛ;<br>Cᵛ, Aᵛ |
| `partNumberTocPage.text` | all | `titleInfo/partNumber` | Chapter/part number in the TOC. Exported with the TOC title in its alternative container when an opening-page title exists; otherwise primary. | C, Aᵛ |
| `designationTocPage.text` | all | JSON only | Whole printed TOC marker, e.g. “Kapitola VIII.”; separate from its number. | Cᵛ, Aᵛ |
| `authorTocPage.text`;<br>`authorTocPage.type` | all | `name/namePart`;<br>`name@type` | Author, read in the TOC entry. MODS role `aut`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `illustratorTocPage.text`;<br>`illustratorTocPage.type` | all | `name/namePart`;<br>`name@type` | Illustrator, read in the TOC entry. MODS role `ill`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `photographerTocPage.text`;<br>`photographerTocPage.type` | all | `name/namePart`;<br>`name@type` | Photographer, read in the TOC entry. MODS role `pht`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `translatorTocPage.text`;<br>`translatorTocPage.type` | all | `name/namePart`;<br>`name@type` | Translator, read in the TOC entry. MODS role `trl`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `editorTocPage.text`;<br>`editorTocPage.type` | all | `name/namePart`;<br>`name@type` | Editor, read in the TOC entry. MODS role `edt`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `composerTocPage.text`;<br>`composerTocPage.type` | all | `name/namePart`;<br>`name@type` | Composer, read in the TOC entry. MODS role `cmp`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `reviewerTocPage.text`;<br>`reviewerTocPage.type` | all | `name/namePart`;<br>`name@type` | Reviewer, read in the TOC entry. MODS role `rev`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `issuingBodyTocPage.text`;<br>`issuingBodyTocPage.type` | all | `name/namePart`;<br>`name@type` | Issuing organisation, read in the TOC entry. MODS role `isb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `contributorTocPage.text`;<br>`contributorTocPage.type` | all | `name/namePart`;<br>`name@type` | Contributor, read in the TOC entry. MODS role `ctb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `otherTocPage.text`;<br>`otherTocPage.type` | all | `name/namePart`;<br>`name@type` | Agent in another role, read in the TOC entry. MODS role `oth`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `termsOfAddressTocPage.text` | all | `name/namePart`<br>`[@type="termsOfAddress"]` | TOC agent’s academic title or rank. | Cᵛ, Aᵛ |
| `nameDateTocPage.text` | all | `name/namePart`<br>`[@type="date"]` | TOC agent’s printed life dates. | Cᵛ, Aᵛ |
| `nameDescriptionTocPage.text` | all | `name/description` | Printed description of the TOC agent. | Cᵛ, Aᵛ |
| `affiliationTocPage.text` | all | `name/affiliation` | TOC agent’s affiliation. | Cᵛ, Aᵛ |
| `etalTocPage.text` | all | `name/etal` | TOC phrase indicating further unnamed agents. | Cᵛ, Aᵛ |
| `authorCipherTocPage.text` | all | JSON only | Author/reviewer initials or cipher printed in the TOC entry (e.g. “Č. P.”). | Cᵛ, Aᵛ |
| `abstractTocPage.text` | all | `abstract` | Synopsis printed with the TOC entry. | Cᵛ, Aᵛ |
| `reviewedWorkTitleTocPage.text` | article (review) | `relatedItem`<br>`[@type="reviewOf"]`<br>`/titleInfo/title` | Title of the reviewed work read in the TOC entry; exported to MODS when no opening-page `reviewedWorkTitle` exists. | Aᵛ |
| `reviewedWorkAuthorTocPage.text` | article (review) | `relatedItem`<br>`[@type="reviewOf"]/name`<br>`/namePart`;<br>role `aut` | Author of the reviewed work read in the TOC entry; exported to MODS when no opening-page `reviewedWorkAuthor` exists. | Aᵛ |
| `reviewedWorkCitationTocPage.text` | article (review) | JSON only | Full unparsed review citation line as printed in the TOC entry. | Aᵛ |
| `pageReferenceTocPage.text` | all | JSON only | Unparsed reference as printed in the TOC, e.g. “125., 138., 286”. | C, Aᵛ |
| `pageNumberStartTocPage.text` | all | `part[@type="pageNumber"]`<br>`/extent/start` | Start of each printed page reference or range in the TOC. | C, Aᵛ |
| `pageNumberEndTocPage.text` | all | `part[@type="pageNumber"]`<br>`/extent/end` | End of each printed range in the TOC. | C, Aᵛ |
| `groups` | all | Shared MODS<br>container | Links title readings, agents, reviewed works and page ranges. | C, Aᵛ |

## Pages

There is one page record per input image. Its printed page number, position in the scan, page type and document
boundary are separate facts. A title page need not begin a new document, and a document can begin without one. The fields of a page:

| JSON field | Used by | MODS | Meaning | Engines |
|---|---|---|---|---|
| `type` | page | `genre` = `page` or `reprePage` | Always `page` in JSON; MODS also reflects `representative`. | M, P, C |
| `id` | page | `identifier[@type="uuid"]` | Page UUID; also the MODS filename. | M, P, C |
| `batch_id` | page | JSON only | UUID of the processed batch. | M, P, C |
| `batch_index` | page | JSON only | Position among all images in the batch, starting at **0**. | M, P, C |
| `parent_id` | page | JSON only | UUID of the issue, book volume or supplement containing the page. | M, P, C |
| `pageIndex` | page | `part/detail`<br>`[@type="pageIndex"]`<br>`/number` | Position within the containing document, starting at **1**. | M, P, C |
| `representative` | page | `genre` = `reprePage` when true,<br>otherwise `page` | Marks the page representing its document, usually a title page. | M, P, C |
| `pageNumber.text` | page | `part/detail`<br>`[@type="pageNumber"]`<br>`/number` and<br>`part/extent/start` | Printed or inferred page number; brackets such as `[12]` indicate an inferred number. | M, P, C |
| `pageType.text` | page | `genre@type`;<br>also `part@type`<br>on the page-number part | Page label, e.g. `titlePage`, `tableOfContents`, `normalPage`, `frontCover`, `backCover`. | M, P, C |
| `side.text` | page | `note` | `left`, `right` or `singlePage`; supplied by the context page-type engine. | M, P, C |
| `startsDocument.val` | page | JSON only | `val: true` starts a bottom-level document, e.g. a periodical issue. | M, P, C |
| `imageDim` | page | JSON only | Image dimensions: `width` and `height`. | M, P, C |
| `altoDim` | page | JSON only | ALTO dimensions: `width` and `height`. | M, P, C |

<!-- /pdf:appendix -->

## Reading MODS with the JSON hierarchy

Each MODS file describes **one element**. The hierarchy is in **`metakat.json`**, through each element's `id`,
`type` and `parent_id`; the MODS records do not contain links to their parent records. The filename `mods/<id>.xml`
and the record's `identifier[@type="uuid"]` use the same element ID as JSON.

A supported way to consume the result is therefore:

1. Read `elements[]` from JSON and reconstruct the hierarchy using `parent_id`.
2. For each element, open `mods/<id>.xml` and read its metadata using standard MODS tools.
3. Use the MODS provenance extension when confidence or evidence is needed.

This lets an integration use **JSON for the hierarchy and MODS for the descriptive metadata**. JSON also retains
information with no MODS equivalent, such as `startsDocument`, unparsed TOC page references and processing reports; read
those JSON fields too when needed. Page records remain children of their document; chapter/article ranges say
which pages belong to an internal part.

### MODS export rules

The [field tables](#bibliographic-records-title-volume-issue-supplement) give the export destinations. Records use MODS
3.8 and follow NDK DMF element ordering.
Values that belong to one statement share a container: one imprint becomes one `originInfo`, for example. These
associations come from JSON `groups`; ungrouped values receive separate containers. A page-range end is exported
only when grouped with its start, and all page-range extents use `unit="pages"`.

Three export details matter when comparing JSON with MODS:

- **Opening-page and TOC titles:** a chapter/article's opening-page title is primary (`titleInfo` without `type`).
  Its TOC title is also written in ordinary MODS, in a separate `titleInfo type="alternative"`, together with its
  associated TOC subtitle and part number. Each reading has its own provenance assertions and evidence. If no
  opening-page title exists, the TOC title is primary. Parallel-language titles retain `type="translated"`.
  This follows the [clarification in issue #10](https://github.com/DCGM/MetaKat/issues/10#issuecomment-6039699177).
  Other repeated fields keep their existing selection: opening-page agents take precedence by role, and a
  same-language TOC synopsis backs the opening-page abstract in provenance. JSON retains both readings.
- **Publisher/printer statements:** when a phrase such as “nákladem vlastním” and the resolved name share a group,
  MODS writes the phrase as the publication/manufacture agent's name. The resolved name goes into a `note` beginning
  `Skutečný nakladatel:` or `Skutečný tiskař:`. Without a phrase, the name itself is exported as the agent.
- **Names and classifications:** name roles use `role/roleTerm` with `type="code"` and `authority="marcrelator"`.
  Main names can carry `name@type`, but the current series-editor export omits it. A parallel title uses
  `titleInfo@type="translated"`; a known language uses `lang` on supported containers.

For example, both title readings are present without interpreting the provenance extension:

```xml
<mods:mods xmlns:mods="http://www.loc.gov/mods/v3" version="3.8">
  <mods:titleInfo>
    <mods:title>Title on the chapter opening page</mods:title>
  </mods:titleInfo>
  <mods:titleInfo type="alternative">
    <mods:title>Title in the table of contents</mods:title>
  </mods:titleInfo>
</mods:mods>
```

### MetaKat provenance

Records with exported readings or classifications include:

```xml
<mods:extension type="metakatProvenance">
  <mkp:provenance version="1.1">…</mkp:provenance>
</mods:extension>
```

Here `mods` is `http://www.loc.gov/mods/v3`, and `mkp` is MetaKat's namespace
`https://github.com/DCGM/MetaKat/ns/provenance/1.0`. Prefixes can vary; use the namespace URI to identify elements.
The extension records **what was read, how confident the producer was, where the evidence is, and which software
and engine produced it**. It is MetaKat's own format, organised around assertions and events; it is not a PREMIS
record. Ordinary MODS readers can ignore the extension.

**An `assertion` identifies the MODS value:**

- `target`: `#` followed by the `ID` of the MODS container holding the value.
- `property`: the MODS property holding that value, such as `title`, `namePart`, or the `type` attribute of a genre.
- `index`: the 1-based occurrence of the property within that container.
- `selectedEvent`: ID of the event whose reading was selected for the ordinary MODS value.

An assertion can hold several `event` readings, for example an opening-page abstract and its same-language TOC
reading. Primary and alternative titles instead have separate assertions targeting their own MODS containers. An internal
part's `dateIssued` has no ordinary MODS destination: its assertion has **no `target`** and retains the date only
in provenance. The extension does not automatically preserve every JSON field: values marked “JSON only” in the
tables remain in JSON unless the table explicitly says provenance-only.

**Each `event` describes one reading or classification:**

- `id`: the extracted value's JSON UUID, or a generated identifier combining record ID, field and label for a
  classification. `selectedEvent` refers to this identifier.
- `action`: what the value's source did: `extract` for a text reading and `classify` for a classifier label by a
  MetaKat run, `import` for a value imported from a catalogue, `annotate` for a value set by a person. `field`: the
  originating MetaKat field, such as `title`, `titleTocPage`, `pageType` or `side`.
- `observedValue`: the reading, with `lang` when known; it can differ from another reading of the same assertion.
- `confidence`: a number from 0 to 1, intended for review/ranking rather than a calibrated probability. Absent when
  the source gives none, as a catalogue does.
- `evidence`, when available: `page` is the page UUID as `urn:uuid:…`. Optional `xywh` is the image region as
  `pixel:x,y,width,height`, measured from the top-left corner of the page image. Coordinates are whole pixels;
  fractional boxes are expanded to the smallest enclosing integer-pixel rectangle. A classification can identify
  its page without a text region; missing evidence does not make a reading invalid.
- `evidence/altoRef`, when available: one reference per source OCR element, with `element` (`TextBlock`, `TextLine`,
  `String`) and `id` (its exact ALTO `ID`). Blocks precede lines, then words; each level is in reading order. IDs are
  local to the named page's ALTO file. The JSON page-to-file maps locate the corresponding image and OCR files.
- `source`: who produced the value. A MetaKat run is two entries: the application (`type="software"`,
  `role="application"`, `name`, `version`) and the engine when known (`role="engine"`, `name`, optional `version`).
  Any other source is one entry with its role: `catalogue`, with `identifier` naming the record the value was imported
  from (for ProArc, its `pid`), or `annotator`. A value with no known source has no `source`.

**Supplied values.** Where a field has values marked `annotated`, such as those imported from a catalogue, only those
are written to the ordinary MODS elements. What MetaKat read for the field stays in provenance, as further events of
the assertion of the first annotated value.

The current exporter writes the outcome and sources, but **does not write `eventDateTime`**: the value model has no
reading timestamp. A MODS `recordCreationDate` is the record's export time, not the time the value was read.

### Small MODS/provenance example

This shortened record describes a title read on a page. `selectedEvent` identifies the reading used in
`titleInfo/title`; the extension supplies its confidence, image region, ALTO block and software/engine identities.
Other MODS fields are omitted here.

```xml
<mods:mods xmlns:mods="http://www.loc.gov/mods/v3"
           xmlns:mkp="https://github.com/DCGM/MetaKat/ns/provenance/1.0"
           version="3.8">
  <mods:titleInfo ID="TITLE_INFO_1" lang="cze">
    <mods:title>Kytice</mods:title>
  </mods:titleInfo>
  <mods:extension type="metakatProvenance">
    <mkp:provenance version="1.1">
      <mkp:assertion target="#TITLE_INFO_1" property="title" index="1"
                     selectedEvent="c1a2b3c4-d5e6-4f70-8a9b-1c2d3e4f5a6b">
        <mkp:event id="c1a2b3c4-d5e6-4f70-8a9b-1c2d3e4f5a6b"
                   action="extract" field="title">
          <mkp:observedValue lang="cze">Kytice</mkp:observedValue>
          <mkp:confidence>0.94</mkp:confidence>
          <mkp:evidence page="urn:uuid:a1000000-0000-4000-8000-000000000001"
                        xywh="pixel:412,980,1650,210">
            <mkp:altoRef element="TextBlock" id="TB_3" />
          </mkp:evidence>
          <mkp:source type="software" role="application"
                      name="MetaKat" version="1.0.0" />
          <mkp:source type="software" role="engine"
                      name="chapter" version="v1.9.0" />
        </mkp:event>
      </mkp:assertion>
    </mkp:provenance>
  </mods:extension>
</mods:mods>
```

The page in `evidence@page` matches a JSON page `id`; `TB_3` identifies a block in that page's ALTO. To read the
selected title, follow the assertion's `target` to `TITLE_INFO_1` and its `property="title"`, `index="1"` to the first
`mods:title` there. Other readings, if present, are additional events in this same assertion.

### Provenance versioning and availability

The namespace identifies the major format version. A breaking change requires a new namespace; additive changes
keep the namespace and increment `provenance@version`, so readers should tolerate unknown optional additions.
The current namespace is **1.0** and the wrapper version **1.1**; 1.1 added the `import` and `annotate` actions, the
`catalogue` and `annotator` roles, `identifier` on a source, and leaving out `confidence`. The example's
application/engine versions identify software, not the provenance format. The application version is the release of
the worker image that ran, such as `1.0.0`, or `local` for any other run.

The result normally includes provenance for exported readings and classifications. A record with neither has no
extension. Standalone MODS export can disable it with `--no-provenance`. The extension stays inside valid MODS 3.8;
its MetaKat-specific contents must be interpreted using the format above.

## How JSON stores values

Every record and value has a UUID `id`. Unknown field names are rejected when JSON is supplied as input; they are
not silently ignored. Record relationships come from `parent_id`, not their position in `elements`. Pages retain
the scan order through `batch_index`; other records can appear between them.

The value-object formats have these exact members:

- **Text**: `text` (string), `confidence` (number from 0 to 1), `lang` (language code or `null`), `id` (UUID),
  optional `annotated` (boolean). Most descriptive fields are **Text[]**, even for a single reading.
- **Title**: all Text members **plus `translated`** (boolean or `null`). `true` means a parallel title printed in
  another language; `false` means the main title; `null` means unknown. It does not say that the whole work is a
  translation. Applies to `title`, `subTitle`, `titleTocPage`, `subTitleTocPage` and `seriesName`.
- **Agent**: all Text members **plus `type`** (`personal`, `corporate`, `conference`, `family`, or `null`). The field
  name, such as `author` or `translator`, gives the role; `.type` says what kind of person or body it is. The record's
  own `type`, such as `volume`, is a separate field.
- **Label**: `text` (the field's label/code), `confidence`, `lang`, `id`, optional `annotated`. Unlike Text, its ID is
  generated if omitted on input; it has no OCR region. The label vocabulary is stated in its table row (or linked
  below for page types). `language` and `originalLanguage` are lists of labels.
- **Boolean**: `val` (a JSON boolean, not a string), `confidence`, `lang`, `id`, optional `annotated`. Used by
  `startsDocument`; confidence belongs to the selected true/false decision. Its ID is generated if omitted.
- **Dimensions**: `width`, `height`, both positive numbers. No text, confidence or value ID.
- **Range[]**: a list of `[pageIndex, entry_id]` pairs, used by `pageIndexStart`/`pageIndexEnd`. The index is 1-based
  within the containing document; the UUID identifies the range entry, not the page. Several pairs allow
  discontinuous runs. No text or confidence is attached to a pair.
- **Group[]**: objects with `id`, `type`, `members`; see [JSON groups](#json-groups).
  These are containers of value/group IDs, not readings with a confidence.

`id`, `parent_id`, `batch_id`, record `type`, `hierarchy`, indices and `representative` are plain values, not wrapped
objects. Missing values are normally `null`; `annotated` is omitted when unset. Extra title/agent members can be
returned as `null` when their type or translation status is unknown, including with non-VLM engines. The engine marks describe automatic recognition of these extra properties, not whether their keys can appear.

For example, a title and an author can be returned as:

```json
{
  "title": [
    {
      "text": "Kytice", "translated": false,
      "confidence": 0.94, "lang": "cze", "id": "f3b9e87a-3691-4944-bc1b-b0132f2275a7"
    }
  ],
  "author": [
    {
      "text": "Karel Jaromír Erben", "type": "personal",
      "confidence": 0.93, "lang": null, "id": "f3b9e87a-3691-4944-bc1b-b0132f2275a8"
    }
  ]
}
```

The title text is at `elements[n].title[0].text`, its parallel-title status at
`elements[n].title[0].translated`, and the agent kind at `elements[n].author[0].type`.
Confidence is useful for ranking/review, not a calibrated probability. `lang` describes the language of a particular
reading; `language` describes the document itself. Languages use ISO 639-2/B codes such as `cze`, `ger` and `eng`.

Only explicit `annotated: true` protects externally supplied page numbers, page types, document starts, and the
values of supplied titles, volumes and issues (see [[Preparing input]]). Missing, `null` or `false` does not. The flag marks an externally authoritative value,
not necessarily one verified by a person. An unavailable document-start decision is `null`; the first page is not
inherently forced to null.

### Page-number notation

A number is a string, so Roman numerals and archival notation are preserved. An unprinted number in a supported
running sequence can be supplied as a **plain number** (`12`); the lack of brackets does not prove it was physically
printed. Missing counted pages before the first printed number can be `[1]`–`[4]` before page 5. Unnumbered front
matter before page 1 can be `[1a]`, `[1b]`; inserted leaves can have letter suffixes such as `[12a]`, and supported
trailing pages continue in brackets. Exact inference depends on the page-number engine. Inferred labels have no
observed OCR region and lower confidence; unresolved pages have `pageNumber: null`. See [[Page number processing]]
for the current rules, supported cases and configuration. Page-type labels are listed in [[Dataset - Page types]].

### JSON groups

`groups` links values that were read together: one title, imprint, person or series. A group has `id`, `type` and
`members`; members are value IDs or nested group IDs on the same record. This preserves, for example, which place,
publisher and date belong to one imprint. The exporter writes a group into one corresponding MODS container;
ungrouped values get separate containers. A `pageRange` group pairs a run's start and end. MODS writes an end only
when grouped with a start. All MODS page-range extents use `unit="pages"`.

The group types are:

- `titleInfo`: one title statement, with its title, subtitle and part designations.
- `part`: one part number/name within a title statement; nested `part` groups express further divisions.
- `originInfoPublication`: one publication statement, including place, publisher, date, edition or frequency.
- `originInfoDistribution`: one distribution statement, with place, distributor and date.
- `originInfoManufacture`: one printing statement, with place, printer and date.
- `agent`: one name with its terms of address, life dates, description, affiliation or e-mail. These details follow
  the name to the records that keep it; they are not attached to a record that excludes that name.
- `series`: one series, its titles, ISSNs and editors.
- `seriesTitleInfo`: one series title in one language, with its number and part name; nested in `series`.
- `reviewedWork`: one reviewed work's title, author and imprint.
- `pageRange`: one run's printed page endpoints and/or resolved scan endpoints.

A member belongs to at most one group, and a group may itself belong to at most one parent group. Grouping adds
precision; it is not required for a valid record. A copyright date, for example, has no dedicated group type.

## Batch and processing information

At the top of `metakat.json`, `batch_id` identifies the scan batch, `application` identifies the MetaKat that wrote
the file, and `engine` identifies the chosen engine when known. Both identity objects have `name` and `version`;
`engine` and its `version` can be `null`. The application version is the release of the worker image that ran, such
as `1.0.0`, or `local` for any other run. `elements` contains all the records described above.

`sources` maps a source id to who produced values: its `type` (`software`, `person`, `organization`, `hardware`), its
`role` (`application` for a MetaKat run, with the `engine` it ran; `catalogue`, with the record's `identifier`;
`annotator`), its `name`, and optionally its `version`. A value names its producer by that id in its `source`; a value
without one has an unknown producer, as in a file written before sources existed. Values a run created name the run's
own source.

The evidence fields are maps keyed by UUID strings:

- `page_to_image_mapping`, `page_to_alto_mapping`, `page_to_xml_mapping`: page ID → source filename. PAGE XML is
  present when available; ALTO is the OCR source used by the engines.
- `detection_to_page_mapping`: extracted-value ID → page ID.
- `detection_to_bbox`: extracted-value ID → `[x, y, width, height]`. `bbox_coordinates` fixes `unit: "px"`,
  `origin: "top-left"`, `format: "xywh"`, `reference: "image"`: pixels of that page's image.
- `detection_to_alto`: extracted-value ID → `blocks`, `lines`, `words`, containing the source ALTO IDs in reading
  order. These correspond to `TextBlock/@ID`, `TextLine/@ID` and `String/@ID`. IDs are local to the page's ALTO file;
  a detection has an entry only when the OCR provides at least one ID. Empty levels are `[]`.

Evidence need not be disjoint: a reading printed inside another, such as an affiliation inside an agent’s
description, can share source words or an overlapping region. Different value IDs do not imply different OCR text.

Engines that use a vision-language model can also include `vlm_processing_reports`: the calls made, affected
elements, model, prompt/schema references, image sizes, attempts, timings, tokens and cost. Reports are omitted when
unavailable. An unknown `cost.amount` is `null`, not zero. These reports stay in JSON, separately from per-value provenance in MODS.
Each call is reported once even if it concerns several elements; token and cost totals include its reported
attempts. `tokens.cached_input` is part of `tokens.input`, and `tokens.reasoning` is part of `tokens.output`.

### VLM report objects

These are processing records, not value objects. All paths below are relative to one
`vlm_processing_reports[]` item:

- `id`: report UUID; `element_ids`: UUIDs of the pages and records concerned.
- `status`: `ok` or `failed`; `stage`: pipeline stage; `core_engine`: implementation name.
- `metakat_engine`: `{name, version}` or `null`, identifying the configured engine.
- `started_utc`: timestamp; `duration_s`: elapsed seconds.
- `api`, `api_url`, `model`: requested service and model; `reasoning_effort`: setting or `null`.
- `zdr`: boolean recording whether the request required Zero Data Retention routing (`true` for OpenRouter
  `provider.zdr` routing). `false` means that requirement was not enabled; it does not establish that data was
  retained. This is a request setting, separate from the extracted metadata and its confidence.
- `prompts[]`: each has `role` (`system`, `developer`, `user`, `schema`), `origin` (`metakat`, `engine`, or `null`),
  `path`, `sha256`. The origin makes the path relative to the package or engine directory; otherwise it is absolute.
- `images[]`: each has `page_id`, `original` and `sent` dimensions as `[width, height]`, and optional
  `smallest_text_px` (a measurement on the original image).
- `tokens`: `input`, `cached_input`, `cache_write`, `output`, `reasoning`; counts can be `null` when unknown.
- `cost`: `amount`, `currency`, `source`; source is `provider`, `config`, `local`, `mixed`, or `null`.
- `attempts[]`: each has `status` (`ok`, `invalid_reply`), `error`, `duration_s`, `generation_id`, `served_model`,
  `provider`, `tokens`, `cost`, `usage`. Optional identifiers/errors can be `null`; tokens/cost use the shapes above;
  `usage` is the provider's usage object, or `null`.

## Worked example

This example shows a three-page book: title page, TOC, and a chapter opening. The volume, chapter and pages share
links through their UUIDs; the publication group associates a place, publisher and date. The chapter retains both
its TOC title and opening-page title, with a resolved page range. Some evidence mappings and null/default fields
are omitted to keep the example focused. The software/engine versions are illustrative.

<details>
<summary>Show the MetaKat JSON example</summary>

```json
{
  "batch_id": "5a7c9f0e-1b2d-4e3f-8a9b-0c1d2e3f4a5b",
  "application": {
    "name": "MetaKat",
    "version": "1.0.0"
  },
  "engine": {
    "name": "chapter",
    "version": "v1.9.0"
  },
  "elements": [
    {
      "type": "volume",
      "id": "0b6e2d1c-3f4a-4b5c-9d8e-7f6a5b4c3d2e",
      "parent_id": null,
      "hierarchy": "monograph",
      "title": [
        {
          "text": "Dějiny města Brna",
          "confidence": 0.97,
          "lang": "cze",
          "id": "c1a2b3c4-d5e6-4f70-8a9b-1c2d3e4f5a6b",
          "translated": false
        }
      ],
      "author": [
        {
          "text": "Jan Novák",
          "confidence": 0.93,
          "id": "c2a2b3c4-d5e6-4f70-8a9b-1c2d3e4f5a6b",
          "type": "personal"
        }
      ],
      "placeTerm": [
        {
          "text": "V Brně",
          "confidence": 0.95,
          "id": "c3a2b3c4-d5e6-4f70-8a9b-1c2d3e4f5a6b"
        }
      ],
      "publisher": [
        {
          "text": "Moravská knihovna",
          "confidence": 0.91,
          "id": "c4a2b3c4-d5e6-4f70-8a9b-1c2d3e4f5a6b"
        }
      ],
      "dateIssued": [
        {
          "text": "1928",
          "confidence": 0.98,
          "id": "c5a2b3c4-d5e6-4f70-8a9b-1c2d3e4f5a6b"
        }
      ],
      "language": [
        {
          "text": "cze",
          "confidence": 0.99,
          "id": "c6a2b3c4-d5e6-4f70-8a9b-1c2d3e4f5a6b"
        }
      ],
      "groups": [
        {
          "type": "originInfoPublication",
          "members": [
            "c3a2b3c4-d5e6-4f70-8a9b-1c2d3e4f5a6b",
            "c4a2b3c4-d5e6-4f70-8a9b-1c2d3e4f5a6b",
            "c5a2b3c4-d5e6-4f70-8a9b-1c2d3e4f5a6b"
          ],
          "id": "af000000-0000-4000-8000-000000000001"
        }
      ]
    },
    {
      "type": "page",
      "id": "a1000000-0000-4000-8000-000000000001",
      "batch_id": "5a7c9f0e-1b2d-4e3f-8a9b-0c1d2e3f4a5b",
      "batch_index": 0,
      "parent_id": "0b6e2d1c-3f4a-4b5c-9d8e-7f6a5b4c3d2e",
      "pageIndex": 1,
      "representative": true,
      "pageNumber": {
        "text": "[1]",
        "confidence": 0.8,
        "id": "b1000000-0000-4000-8000-000000000001"
      },
      "pageType": {
        "text": "titlePage",
        "confidence": 0.96,
        "id": "d1000000-0000-4000-8000-000000000001"
      },
      "side": {
        "text": "right",
        "confidence": 0.9,
        "id": "e1000000-0000-4000-8000-000000000001"
      },
      "startsDocument": {
        "confidence": 0.99,
        "id": "f1000000-0000-4000-8000-000000000001",
        "val": true
      },
      "imageDim": {
        "width": 2480,
        "height": 3508
      },
      "altoDim": {
        "width": 2480,
        "height": 3508
      }
    },
    {
      "type": "page",
      "id": "a1000000-0000-4000-8000-000000000002",
      "batch_id": "5a7c9f0e-1b2d-4e3f-8a9b-0c1d2e3f4a5b",
      "batch_index": 1,
      "parent_id": "0b6e2d1c-3f4a-4b5c-9d8e-7f6a5b4c3d2e",
      "pageIndex": 2,
      "pageNumber": {
        "text": "[2]",
        "confidence": 0.8,
        "id": "b1000000-0000-4000-8000-000000000002"
      },
      "pageType": {
        "text": "tableOfContents",
        "confidence": 0.94,
        "id": "d1000000-0000-4000-8000-000000000002"
      }
    },
    {
      "type": "page",
      "id": "a1000000-0000-4000-8000-000000000003",
      "batch_id": "5a7c9f0e-1b2d-4e3f-8a9b-0c1d2e3f4a5b",
      "batch_index": 2,
      "parent_id": "0b6e2d1c-3f4a-4b5c-9d8e-7f6a5b4c3d2e",
      "pageIndex": 3,
      "pageNumber": {
        "text": "3",
        "confidence": 0.97,
        "id": "b1000000-0000-4000-8000-000000000003"
      },
      "pageType": {
        "text": "normalPage",
        "confidence": 0.99,
        "id": "d1000000-0000-4000-8000-000000000003"
      }
    },
    {
      "type": "chapter",
      "id": "9c000000-0000-4000-8000-000000000001",
      "parent_id": "0b6e2d1c-3f4a-4b5c-9d8e-7f6a5b4c3d2e",
      "title": [
        {
          "text": "Počátky osídlení",
          "confidence": 0.9,
          "lang": "cze",
          "id": "9d000000-0000-4000-8000-000000000001",
          "translated": false
        }
      ],
      "titleTocPage": [
        {
          "text": "Počátky osídlení",
          "confidence": 0.92,
          "lang": "cze",
          "id": "9d000000-0000-4000-8000-000000000002",
          "translated": false
        }
      ],
      "partNumberTocPage": [
        {
          "text": "I",
          "confidence": 0.9,
          "id": "9d000000-0000-4000-8000-000000000003"
        }
      ],
      "pageNumberStartTocPage": [
        {
          "text": "3",
          "confidence": 0.95,
          "id": "9d000000-0000-4000-8000-000000000004"
        }
      ],
      "pageIndexStart": [
        [
          3,
          "9e000000-0000-4000-8000-000000000001"
        ]
      ],
      "pageIndexTocPage": 2,
      "pageIndexEnd": [
        [
          3,
          "9e000000-0000-4000-8000-000000000002"
        ]
      ],
      "groups": [
        {
          "id": "af000000-0000-4000-8000-000000000002",
          "type": "pageRange",
          "members": [
            "9e000000-0000-4000-8000-000000000001",
            "9e000000-0000-4000-8000-000000000002",
            "9d000000-0000-4000-8000-000000000004"
          ]
        },
        {
          "id": "af000000-0000-4000-8000-000000000003",
          "type": "titleInfo",
          "members": [
            "9d000000-0000-4000-8000-000000000001",
            "9d000000-0000-4000-8000-000000000002",
            "9d000000-0000-4000-8000-000000000003"
          ]
        }
      ]
    }
  ],
  "detection_to_page_mapping": {
    "c1a2b3c4-d5e6-4f70-8a9b-1c2d3e4f5a6b": "a1000000-0000-4000-8000-000000000001",
    "b1000000-0000-4000-8000-000000000003": "a1000000-0000-4000-8000-000000000003"
  },
  "page_to_alto_mapping": {
    "a1000000-0000-4000-8000-000000000001": "0001.xml"
  },
  "page_to_image_mapping": {
    "a1000000-0000-4000-8000-000000000001": "0001.jpg"
  },
  "bbox_coordinates": {
    "unit": "px",
    "origin": "top-left",
    "format": "xywh",
    "reference": "image"
  },
  "detection_to_bbox": {
    "c1a2b3c4-d5e6-4f70-8a9b-1c2d3e4f5a6b": [
      412.0,
      980.0,
      1650.0,
      210.0
    ]
  },
  "detection_to_alto": {
    "c1a2b3c4-d5e6-4f70-8a9b-1c2d3e4f5a6b": {
      "blocks": [
        "TB_3"
      ],
      "lines": [
        "TL_7",
        "TL_8"
      ],
      "words": []
    }
  }
}
```

</details>
