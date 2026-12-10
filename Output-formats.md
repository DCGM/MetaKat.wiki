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
  - [MetaKat provenance](#metakat-provenance)
  - [Choices within standard MODS](#choices-within-standard-mods)
- [How JSON stores values](#how-json-stores-values)
  - [JSON groups](#json-groups)
  - [Conventions of MetaKat JSON](#conventions-of-metakat-json)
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
and a multipart monograph gives its volumes under their shared title. A periodical goes one level deeper: its title holds its volumes (years), each volume its issues, and each issue its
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
“JSON only” means the field is not exported to MODS. Each `›` steps into the element that follows it.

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
`title.text; title.translated` maps to `<titleInfo>` › `<title>`; `<titleInfo type="translated">`. The engine lists follow the same order.
An agent's `author.type` is separate from the record's own `type`.
All optional fields can be `null`.

## Bibliographic records: title, volume, issue, supplement

These records describe the work and its publication. A periodical's shared title and ISSN belong to `title`, its
volume number and year to `volume`, and its issue number and date to `issue`. A book's bibliographic description
belongs to `volume`; a multipart `title` holds the description shared across volumes. A publishing series is
recorded in the `series…` fields, separately from that parent hierarchy. Their fields:

| JSON field | Used by | MODS | Meaning | Engines |
|---|---|---|---|---|
| `type` | all | `<genre>`;<br>a periodical supplement also has<br>`<genre type="issue_supplement">` or<br>`<genre type="volume_supplement">` | Record kind: `title`, `volume`, `issue`, `supplement`; supplement kind follows its parent. | M, P, C |
| `id` | all | `<identifier type="uuid">` | Record UUID; also the MODS filename. | M, P, C |
| `parent_id` | volume, issue, supplement | JSON only | UUID of the parent record; `null` for a root. | M, P, C |
| `hierarchy` | title, volume | JSON only | `monograph`, `multipart` or `periodical`; a `title` is multipart or periodical. | M, P, C |
| `title.text`;<br>`title.translated` | all | `<titleInfo>` › `<title>`;<br>`<titleInfo type="translated">` | Title of the work, book, named issue or supplement. A periodical volume normally has only a number and year.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | M, P, C;<br>Mᵛ, Pᵛ, Cᵛ |
| `subTitle.text`;<br>`subTitle.translated` | all | `<titleInfo>` › `<subTitle>`;<br>`<titleInfo type="translated">` | Subtitle.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | M, P, C;<br>Mᵛ, Pᵛ, Cᵛ |
| `partNumber.text` | all | `<titleInfo>` › `<partNumber>` | Part, volume or issue designation. | M, P, C |
| `partName.text` | all | `<titleInfo>` › `<partName>` | Name of a part, such as a named book volume or special issue. | M, Pᵛ, C |
| `author.text`;<br>`author.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Author. MODS role `aut`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | M, P, C;<br>Mᵛ, Pᵛ, Cᵛ |
| `illustrator.text`;<br>`illustrator.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Illustrator. MODS role `ill`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | M, P, C;<br>Mᵛ, Pᵛ, Cᵛ |
| `photographer.text`;<br>`photographer.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Photographer; non-VLM extraction is available for books. MODS role `pht`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | M, Pᵛ, C;<br>Mᵛ, Pᵛ, Cᵛ |
| `translator.text`;<br>`translator.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Translator; non-VLM extraction is available for books. MODS role `trl`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | M, Pᵛ, C;<br>Mᵛ, Pᵛ, Cᵛ |
| `editor.text`;<br>`editor.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Editor. MODS role `edt`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | M, P, C;<br>Mᵛ, Pᵛ, Cᵛ |
| `composer.text`;<br>`composer.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Composer. MODS role `cmp`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Mᵛ, Pᵛ, Cᵛ;<br>Mᵛ, Pᵛ, Cᵛ |
| `reviewer.text`;<br>`reviewer.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Reviewer. MODS role `rev`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Mᵛ, Pᵛ, Cᵛ;<br>Mᵛ, Pᵛ, Cᵛ |
| `issuingBody.text`;<br>`issuingBody.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Issuing organisation. MODS role `isb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Mᵛ, Pᵛ, Cᵛ;<br>Mᵛ, Pᵛ, Cᵛ |
| `contributor.text`;<br>`contributor.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Contributor. MODS role `ctb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Mᵛ, Pᵛ, Cᵛ;<br>Mᵛ, Pᵛ, Cᵛ |
| `other.text`;<br>`other.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Person or organisation in another role. MODS role `oth`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Mᵛ, Pᵛ, Cᵛ;<br>Mᵛ, Pᵛ, Cᵛ |
| `termsOfAddress.text` | all | `<name>` › `<namePart type="termsOfAddress">` | Academic title or rank, grouped with its name. | Mᵛ, Pᵛ, Cᵛ |
| `nameDate.text` | all | `<name>` › `<namePart type="date">` | Life dates printed with a name. | Mᵛ, Pᵛ, Cᵛ |
| `nameDescription.text` | all | `<name>` › `<description>` | Printed description of the person, position or profession. | Mᵛ, Pᵛ, Cᵛ |
| `affiliation.text` | all | `<name>` › `<affiliation>` | Institution named as an agent’s affiliation, grouped with that name. | Mᵛ, Pᵛ, Cᵛ |
| `etal.text` | all | `<name>` › `<etal>` | Phrase indicating additional unnamed agents, e.g. “a kol.”; a separate `name`. | Mᵛ, Pᵛ, Cᵛ |
| `email.text` | all | JSON only | E-mail associated with a name. | — |
| `placeTerm.text` | all | `<originInfo eventType="publication">` › `<place>` › `<placeTerm type="text">` | Place of publication. | M, P, C |
| `publisher.text` | all | `<originInfo eventType="publication">` › `<agent>` › `<namePart>` | Publisher; agent role `publisher`. See the statement rule below. | M, P, C |
| `publisherStatement.text` | all | `<originInfo eventType="publication">` › `<agent>` › `<namePart>` | Printed phrase standing for the publisher, e.g. “nákladem vlastním”. | Mᵛ, Pᵛ, Cᵛ |
| `dateIssued.text` | all | `<originInfo eventType="publication">` › `<dateIssued>` | Publication date; on a periodical volume, its year or years. | M, P, C |
| `edition.text` | title, volume | `<originInfo eventType="publication">` › `<edition>` | Edition statement; non-VLM extraction is available for books. | M, C |
| `frequency.text` | title, supplement | `<originInfo eventType="publication">` › `<frequency>` | Frequency of a periodical or independently issued supplement. | Pᵛ |
| `distributionPlaceTerm.text` | all | `<originInfo eventType="distribution">` › `<place>` › `<placeTerm type="text">` | Place of distribution. | Mᵛ, Pᵛ, Cᵛ |
| `distributor.text` | all | `<originInfo eventType="distribution">` › `<agent>` › `<namePart>` | Distributor; agent role `distributor`. | Mᵛ, Pᵛ, Cᵛ |
| `distributionDate.text` | all | `<originInfo eventType="distribution">` › `<dateOther type="distribution">` | Distribution date. | Mᵛ, Pᵛ, Cᵛ |
| `manufacturePlaceTerm.text` | all | `<originInfo eventType="manufacture">` › `<place>` › `<placeTerm type="text">` | Place of printing. | M, P, C |
| `manufacturePublisher.text` | all | `<originInfo eventType="manufacture">` › `<agent>` › `<namePart>` | Printer; agent role `manufacturer`. See the statement rule below. | M, P, C |
| `manufacturePublisherStatement`<br>`.text` | all | `<originInfo eventType="manufacture">` › `<agent>` › `<namePart>` | Printed phrase standing for the printer. | Mᵛ, Pᵛ, Cᵛ |
| `manufactureDate.text` | all | `<originInfo eventType="manufacture">` › `<dateOther type="manufacture">` | Printing date. | Mᵛ, Pᵛ, Cᵛ |
| `copyrightDate.text` | all | `<originInfo eventType="copyright">` › `<copyrightDate>` | Copyright date printed in the document. | Mᵛ, Pᵛ, Cᵛ |
| `language.text` | all | `<language>` › `<languageTerm type="code" authority="iso639-2b">` | Language or languages of the document. | Mᵛ, Pᵛ, Cᵛ |
| `originalLanguage.text` | all | `<language objectPart="translation">` › `<languageTerm type="code" authority="iso639-2b">` | Language or languages the document was translated from. | Mᵛ, Pᵛ, Cᵛ |
| `form.text` | all | `<physicalDescription>` › `<form authority="marcform">` | Physical form; the currently defined value is `print`. | — |
| `illustrativeContent.text` | volume, supplement | `<physicalDescription>` › `<note type="physical details">` | Printed statement about illustrations, maps, etc.; book VLM engine. | Mᵛ, Cᵛ |
| `statementOfResponsibility`<br>`.text` | all | `<note type="statement of responsibility">` | Responsibility statement transcribed as printed. | Mᵛ, Pᵛ, Cᵛ |
| `seriesName.text`;<br>`seriesName.translated` | volume | `<relatedItem type="series">` › `<titleInfo>` › `<title>`;<br>`<relatedItem type="series">` › `<titleInfo type="translated">` | Publishing-series title, distinct from the parent work.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | M, C;<br>Mᵛ, Cᵛ |
| `seriesPartNumber.text` | volume | `<relatedItem type="series">` › `<titleInfo>` › `<partNumber>` | Number within the series. | M, C |
| `seriesPartName.text` | volume | `<relatedItem type="series">` › `<titleInfo>` › `<partName>` | Series part name. | Mᵛ, Cᵛ |
| `seriesIssn.text` | volume | `<relatedItem type="series">` › `<identifier type="issn">` | ISSN of the publishing series. | Mᵛ, Cᵛ |
| `seriesEditor.text`;<br>`seriesEditor.type` | volume | `<relatedItem type="series">` › `<name>` › `<namePart>`;<br>JSON only | Editor of the publishing series. MODS role `edt`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Mᵛ, Cᵛ;<br>Mᵛ, Cᵛ |
| `seriesEditorTermsOfAddress`<br>`.text` | volume | JSON only | Series editor’s academic title or rank. | Mᵛ, Cᵛ |
| `seriesEditorDate.text` | volume | JSON only | Series editor’s printed life dates. | Mᵛ, Cᵛ |
| `seriesEditorDescription.text` | volume | JSON only | Printed description of the series editor. | Mᵛ, Cᵛ |
| `seriesEditorAffiliation.text` | volume | JSON only | Series editor’s affiliation. | Mᵛ, Cᵛ |
| `isbn.text` | all | `<identifier type="isbn">` | ISBN as printed, including qualifiers; a multipart set’s ISBN belongs to its `title`. | Mᵛ, Pᵛ, Cᵛ |
| `issn.text` | title | `<identifier type="issn">` | ISSN of the periodical; a series’ ISSN is `seriesIssn`. | Pᵛ |
| `groups` | all | Shared MODS container | Links values that belong to one title, imprint, name or series. | M, P, C |

## Internal parts: chapter, article

An internal part can be read in two places: its own opening page and the TOC entry pointing to it. Unsuffixed text
fields hold readings from the **opening page**; fields ending in **`TocPage`** hold readings from the **TOC**. JSON
keeps both so provenance is always preserved; MODS prefers opening-page values where both exist and falls back to TOC
values otherwise. The fields of an internal part:

| JSON field | Used by | MODS | Meaning | Engines |
|---|---|---|---|---|
| `type` | all | `<genre>` | `chapter` or `article`. | C, Aᵛ |
| `id` | all | `<identifier type="uuid">` | Record UUID; also the MODS filename. | C, Aᵛ |
| `parent_id` | all | JSON only | Containing volume, issue or supplement, or parent chapter/article for a nested part. | C, Aᵛ |
| `pageIndexStart` | all | `<part type="pageIndex">` › `<extent>` › `<start>` | Resolved start scan of each run; 1-based within its document. | C, Aᵛ |
| `pageIndexEnd` | all | `<part type="pageIndex">` › `<extent>` › `<end>` | Resolved or inferred end scan of each run. | C, Aᵛ |
| `title.text`;<br>`title.translated` | all | `<titleInfo>` › `<title>`;<br>`<titleInfo type="translated">` | Title read on the part’s own opening page.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | C, Aᵛ;<br>Aᵛ |
| `subTitle.text`;<br>`subTitle.translated` | all | `<titleInfo>` › `<subTitle>`;<br>`<titleInfo type="translated">` | Subtitle on the opening page; may be an article’s introductory summary.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | Aᵛ;<br>Aᵛ |
| `partNumber.text` | all | `<titleInfo>` › `<partNumber>` | Chapter/part number on the opening page. | Aᵛ |
| `author.text`;<br>`author.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Author, read on the opening page. MODS role `aut`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `illustrator.text`;<br>`illustrator.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Illustrator, read on the opening page. MODS role `ill`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `photographer.text`;<br>`photographer.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Photographer, read on the opening page. MODS role `pht`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `translator.text`;<br>`translator.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Translator, read on the opening page. MODS role `trl`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `editor.text`;<br>`editor.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Editor, read on the opening page. MODS role `edt`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `composer.text`;<br>`composer.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Composer, read on the opening page. MODS role `cmp`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `reviewer.text`;<br>`reviewer.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Reviewer, read on the opening page. MODS role `rev`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `issuingBody.text`;<br>`issuingBody.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Issuing organisation, read on the opening page. MODS role `isb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `contributor.text`;<br>`contributor.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Contributor, read on the opening page. MODS role `ctb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `other.text`;<br>`other.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Agent in another role, read on the opening page. MODS role `oth`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Aᵛ;<br>Aᵛ |
| `termsOfAddress.text` | all | `<name>` › `<namePart type="termsOfAddress">` | Opening-page agent’s academic title or rank. | Aᵛ |
| `nameDate.text` | all | `<name>` › `<namePart type="date">` | Opening-page agent’s printed life dates. | Aᵛ |
| `nameDescription.text` | all | `<name>` › `<description>` | Opening-page description of the agent. | Aᵛ |
| `affiliation.text` | all | `<name>` › `<affiliation>` | Opening-page agent’s affiliation. | Aᵛ |
| `etal.text` | all | `<name>` › `<etal>` | Opening-page phrase indicating further unnamed agents. | Aᵛ |
| `authorCipher.text` | all | JSON only | Author/reviewer initials or cipher printed apart from a full name on the opening page (e.g. “J. N.”, “-ek-”). | Aᵛ |
| `email.text` | all | JSON only | E-mail associated with an agent. | — |
| `articleGenre.text` | article | `<genre type="…">article</genre>` | `review`, `interview`, `cover` or `tableOfContents`. | Aᵛ |
| `dateIssued.text` | article | `<extension>` only | Date read on the article’s page; no `originInfo` is written for an internal part. | — |
| `language.text` | all | `<language>` › `<languageTerm type="code" authority="iso639-2b">` | Language or languages of the part. | — |
| `abstract.text` | all | `<abstract>` | Abstract on the opening page. | — |
| `keywords.text` | all | `<subject>` › `<topic>` | Keywords printed with the part. | — |
| `reviewedWorkTitle.text` | article (review) | `<relatedItem type="reviewOf">` › `<titleInfo>` › `<title>` | Title of the reviewed work read on the opening page. Plain text value; no `translated`. | Aᵛ |
| `reviewedWorkAuthor.text` | article (review) | `<relatedItem type="reviewOf">` › `<name>` › `<namePart>`, role `aut` | Author of the reviewed work read on the opening page. Plain text value; no agent `type`. | Aᵛ |
| `reviewedWorkImprint.text` | article (review) | `<relatedItem type="reviewOf">` › `<originInfo>` › `<publisher>` | Reviewed work’s place, publisher and date as one printed string on the opening page. | Aᵛ |
| `reviewedWorkCitation.text` | article (review) | JSON only | Full unparsed review header/citation line as printed on the opening page. | Aᵛ |
| `pageIndexTocPage` | all | JSON only | Scan carrying the TOC entry; 1-based within its document. | C, Aᵛ |
| `entryKindTocPage.text` | all | JSON only | TOC entry kind: `heading` grouping entries below it, or `item`. | Cᵛ, Aᵛ |
| `titleTocPage.text`;<br>`titleTocPage.translated` | all | `<titleInfo>` › `<title>`;<br>`<titleInfo type="translated">` | Title read in the TOC entry.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. Exported with the TOC title in its alternative container when an opening-page title exists; otherwise primary. | C, Aᵛ;<br>Cᵛ, Aᵛ |
| `subTitleTocPage.text`;<br>`subTitleTocPage.translated` | all | `<titleInfo>` › `<subTitle>`;<br>`<titleInfo type="translated">` | Subtitle in the TOC entry.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. Exported with the TOC title in its alternative container when an opening-page title exists; otherwise primary. | C, Aᵛ;<br>Cᵛ, Aᵛ |
| `partNumberTocPage.text` | all | `<titleInfo>` › `<partNumber>` | Chapter/part number in the TOC. Exported with the TOC title in its alternative container when an opening-page title exists; otherwise primary. | C, Aᵛ |
| `designationTocPage.text` | all | JSON only | Whole printed TOC marker, e.g. “Kapitola VIII.”; separate from its number. | Cᵛ, Aᵛ |
| `authorTocPage.text`;<br>`authorTocPage.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Author, read in the TOC entry. MODS role `aut`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `illustratorTocPage.text`;<br>`illustratorTocPage.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Illustrator, read in the TOC entry. MODS role `ill`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `photographerTocPage.text`;<br>`photographerTocPage.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Photographer, read in the TOC entry. MODS role `pht`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `translatorTocPage.text`;<br>`translatorTocPage.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Translator, read in the TOC entry. MODS role `trl`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `editorTocPage.text`;<br>`editorTocPage.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Editor, read in the TOC entry. MODS role `edt`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `composerTocPage.text`;<br>`composerTocPage.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Composer, read in the TOC entry. MODS role `cmp`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `reviewerTocPage.text`;<br>`reviewerTocPage.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Reviewer, read in the TOC entry. MODS role `rev`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `issuingBodyTocPage.text`;<br>`issuingBodyTocPage.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Issuing organisation, read in the TOC entry. MODS role `isb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `contributorTocPage.text`;<br>`contributorTocPage.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Contributor, read in the TOC entry. MODS role `ctb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `otherTocPage.text`;<br>`otherTocPage.type` | all | `<name>` › `<namePart>`;<br>`<name type="…">` | Agent in another role, read in the TOC entry. MODS role `oth`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| `termsOfAddressTocPage.text` | all | `<name>` › `<namePart type="termsOfAddress">` | TOC agent’s academic title or rank. | Cᵛ, Aᵛ |
| `nameDateTocPage.text` | all | `<name>` › `<namePart type="date">` | TOC agent’s printed life dates. | Cᵛ, Aᵛ |
| `nameDescriptionTocPage.text` | all | `<name>` › `<description>` | Printed description of the TOC agent. | Cᵛ, Aᵛ |
| `affiliationTocPage.text` | all | `<name>` › `<affiliation>` | TOC agent’s affiliation. | Cᵛ, Aᵛ |
| `etalTocPage.text` | all | `<name>` › `<etal>` | TOC phrase indicating further unnamed agents. | Cᵛ, Aᵛ |
| `authorCipherTocPage.text` | all | JSON only | Author/reviewer initials or cipher printed in the TOC entry (e.g. “Č. P.”). | Cᵛ, Aᵛ |
| `abstractTocPage.text` | all | `<abstract>` | Synopsis printed with the TOC entry. | Cᵛ, Aᵛ |
| `reviewedWorkTitleTocPage.text` | article (review) | `<relatedItem type="reviewOf">` › `<titleInfo>` › `<title>` | Title of the reviewed work read in the TOC entry; exported to MODS when no opening-page `reviewedWorkTitle` exists. | Aᵛ |
| `reviewedWorkAuthorTocPage.text` | article (review) | `<relatedItem type="reviewOf">` › `<name>` › `<namePart>`, role `aut` | Author of the reviewed work read in the TOC entry; exported to MODS when no opening-page `reviewedWorkAuthor` exists. | Aᵛ |
| `reviewedWorkCitationTocPage.text` | article (review) | JSON only | Full unparsed review citation line as printed in the TOC entry. | Aᵛ |
| `pageReferenceTocPage.text` | all | JSON only | Unparsed reference as printed in the TOC, e.g. “125., 138., 286”. | C, Aᵛ |
| `pageNumberStartTocPage.text` | all | `<part type="pageNumber">` › `<extent>` › `<start>` | Start of each printed page reference or range in the TOC. | C, Aᵛ |
| `pageNumberEndTocPage.text` | all | `<part type="pageNumber">` › `<extent>` › `<end>` | End of each printed range in the TOC. | C, Aᵛ |
| `groups` | all | Shared MODS container | Links title readings, agents, reviewed works and page ranges. | C, Aᵛ |

## Pages

There is one page record per input image. Its printed page number, position in the scan, page type and document
boundary are separate facts. A title page need not begin a new document, and a document can begin without one. The fields of a page:

| JSON field | Used by | MODS | Meaning | Engines |
|---|---|---|---|---|
| `type` | page | `<genre>page</genre>` or<br>`<genre>reprePage</genre>` | Always `page` in JSON; MODS also reflects `representative`. | M, P, C |
| `id` | page | `<identifier type="uuid">` | Page UUID; also the MODS filename. | M, P, C |
| `batch_id` | page | JSON only | UUID of the processed batch. | M, P, C |
| `batch_index` | page | JSON only | Position among all images in the batch, starting at **0**. | M, P, C |
| `parent_id` | page | JSON only | UUID of the issue, book volume or supplement containing the page. | M, P, C |
| `pageIndex` | page | `<part>` › `<detail type="pageIndex">` › `<number>` | Position within the containing document, starting at **1**. | M, P, C |
| `representative` | page | `<genre>reprePage</genre>` when true,<br>otherwise `<genre>page</genre>` | Marks the page representing its document, usually a title page. | M, P, C |
| `pageNumber.text` | page | `<part>` › `<detail type="pageNumber">` › `<number>` and<br>`<part>` › `<extent>` › `<start>` | Printed or inferred page number; brackets such as `[12]` indicate an inferred number. | M, P, C |
| `pageType.text` | page | `<genre type="…">`;<br>also `<part type="…">` of the page number | Page label, e.g. `titlePage`, `tableOfContents`, `normalPage`, `frontCover`, `backCover`. | M, P, C |
| `side.text` | page | `<note>` | `left`, `right` or `singlePage`; supplied by the context page-type engine. | M, P, C |
| `startsDocument.val` | page | JSON only | `val: true` starts a bottom-level document, e.g. a periodical issue. | M, P, C |
| `imageDim` | page | JSON only | Image dimensions: `width` and `height`. | M, P, C |
| `altoDim` | page | JSON only | ALTO dimensions: `width` and `height`. | M, P, C |

<!-- /pdf:appendix -->

## Reading MODS with the JSON hierarchy

The MODS records are standard MODS 3.8 in NDK DMF element order, so any MODS tool reads them; the
[field tables](#bibliographic-records-title-volume-issue-supplement) give each value's destination. Each file
`mods/<id>.xml` describes one element, and its `identifier[@type="uuid"]` is the element ID used in JSON. The records
do not link to their parents: the hierarchy is in `metakat.json`, through each element's `id`, `type` and
`parent_id`, so an integration rebuilds it from `elements[]` and opens the MODS record of each element. The one
MetaKat-specific part of a record is its provenance extension, which an ordinary MODS reader can ignore. JSON also
keeps what has no MODS equivalent, such as `startsDocument`, unparsed TOC page references and processing reports.

### MetaKat provenance

Every value MetaKat writes into a MODS record was read from a page, chosen by a classifier, taken from a catalogue or
set by a person. The provenance extension says, for each such value, where it came from: the page and the image
region it was read from, how confident MetaKat was, and which software produced it. It sits in one `mods:extension`
at the end of the record, so a reader that does not need it skips it. The format is MetaKat's own, not a PREMIS
record, in the namespace `https://github.com/DCGM/MetaKat/ns/provenance/1.0`, written with the prefix `mkp` here. A record with no such value has no extension, and
standalone MODS export leaves it out with `--no-provenance`.

As an example, take a chapter whose title, “Kytice”, MetaKat read on the chapter's first page. Its MODS record,
shortened to just that title, holds the title as usual and adds the extension recording where it came from:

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

The `assertion` points at one value of the record. `target` names its container by the container's `ID`,
`property` the element inside it, and `index` which occurrence, counting from 1; here that is the first
`mods:title` in `TITLE_INFO_1`. Each `event` inside the assertion is one reading of that value, and `selectedEvent`
names the one the record holds. The event says what happened, `action="extract"` for text read from a page, and
`field` names the MetaKat field it was read as. `observedValue` is what was read, with `lang` when known, and
`confidence` is a number from 0 to 1, meant for ranking and review rather than as a calibrated probability.

`evidence` says where the reading came from. `page` is the page's ID, the same as its `id` in JSON, as
`urn:uuid:…`. `xywh` is the region of the page image in pixels, `pixel:x,y,width,height` from its top-left corner,
widened to whole pixels. Each `altoRef` names one OCR element the text came from, by its `ID` in that page's ALTO
file: text blocks first, then lines, then words, each in reading order. The JSON page-to-file maps lead from the
page ID to its image and ALTO files. Any part of the evidence can be missing, and a reading without it is still
valid. `source` says who produced the reading. A MetaKat run gives two: the application, whose `version` is the
release of the worker image that ran, such as `1.0.0`, or `local` for any other run, and the engine, when known. An
event whose source is unknown has none.

A value chosen by a classifier instead of read has `action="classify"`, the chosen label as its reading, and
evidence that names only the page. Its event ID joins the record ID, the field and the label. A title page gives:

```xml
<mods:genre ID="GENRE_1" type="titlePage">page</mods:genre>
…
<mkp:assertion target="#GENRE_1" property="type" index="1" selectedEvent="…-pageType-titlePage">
  <mkp:event id="…-pageType-titlePage" action="classify" field="pageType">
    <mkp:observedValue>titlePage</mkp:observedValue>
    <mkp:confidence>0.88</mkp:confidence>
    <mkp:evidence page="urn:uuid:…" />
    <mkp:source type="software" role="application" name="MetaKat" version="1.0.0" />
  </mkp:event>
</mkp:assertion>
```

A value taken from a catalogue is the one the record holds, and what MetaKat read for the same field follows as
further events of the same assertion. The catalogue's event has `action="import"`, no confidence, and a source
naming the catalogue record, for ProArc its `pid`. A title supplied by ProArc and also read on the title page gives:

```xml
<mkp:assertion target="#TITLE_INFO_1" property="title" index="1" selectedEvent="e1…">
  <mkp:event id="e1…" action="import" field="title">
    <mkp:observedValue>Kytice z pověstí národních</mkp:observedValue>
    <mkp:source type="software" role="catalogue" name="ProArc" identifier="uuid:…" />
  </mkp:event>
  <mkp:event id="e2…" action="extract" field="title">
    <mkp:observedValue>Kytice</mkp:observedValue>
    <mkp:confidence>0.94</mkp:confidence>
    …
  </mkp:event>
</mkp:assertion>
```

A value a person supplied in the job's MetaKat JSON, naming the person or team as its
[source](Preparing-input#metakat-json), has `action="annotate"` and a source with the role `annotator`; a supplied
value that names no source is still recorded as `extract` ([#52](https://github.com/DCGM/MetaKat/issues/52)). Two readings of the same
value, such as an opening-page abstract and the same-language synopsis in the table of contents, are two events of
one assertion. An opening-page title and a TOC title are different values instead, a primary and an alternative
`titleInfo`, each with its own assertion. An internal part's `dateIssued` has no place in its MODS record, so its
assertion has no `target` and the date is kept only in provenance. Fields marked “JSON only” in the tables stay in
JSON, and no event has an `eventDateTime`, because MetaKat keeps no time of reading; a record's `recordCreationDate`
is its export time.

The namespace carries the major version of the format: a breaking change gets a new namespace, while an addition
keeps it and raises `provenance@version`, so readers should accept optional elements and attributes they do not
know. The current namespace is 1.0 and the version 1.1, which added the `import` and `annotate` actions, the
`catalogue` and `annotator` roles, `identifier` on a source, and events without `confidence`. The `version` of a
`source` is that of the software, not of the format.

### Choices within standard MODS

Where MODS leaves a choice, MetaKat takes the following ones. A chapter's or article's opening-page title is its
primary `titleInfo`, and its TOC title, with the TOC subtitle and part number, follows as `titleInfo
type="alternative"`; without an opening-page title the TOC title is primary, as agreed in
[issue #10](https://github.com/DCGM/MetaKat/issues/10#issuecomment-6039699177). Among other repeated values,
opening-page agents take precedence by role. Values read as one statement share a container, so one imprint becomes
one `originInfo`, and a page-range end is written only together with its start, always with `unit="pages"`. When a
publisher or printer statement is a phrase such as “nákladem vlastním”, the phrase is the agent's name and the
resolved name goes into a `note` beginning `Skutečný nakladatel:` or `Skutečný tiskař:`. Series editors are written
without `name@type`.

## How JSON stores values

The MODS records and their provenance are both exported from `metakat.json`, MetaKat's own format, so whatever a
MODS record holds is kept there too. Each MODS value is a JSON value, and a provenance event's `id` is that value's
`id`; the evidence comes from the JSON's page maps, and a MODS container comes from a JSON group. JSON keeps more:
every reading of a field, not only the selected one, and the fields marked “JSON only” in the tables. Records are
listed in `elements` and linked by `parent_id`, not by their position in the list, and pages keep the scan order in
`batch_index`.

Nearly every field is stored the same way: as a list with one object for each reading, even when there is a single
reading. A book's date of issue and its language are stored as:

```json
"dateIssued": [
  {"text": "1853", "confidence": 0.91, "lang": null, "id": "…"}
],
"language": [
  {"text": "cze", "confidence": 0.98, "lang": null, "id": "…"}
]
```

`text` is what was read or, for a field with a fixed list of codes such as `language`, the chosen code; the field
tables give each list, and page types are listed in [[Dataset - Page types]]. `confidence` is a number from 0 to 1,
`lang` the language of the reading or `null`, and `id` the value's UUID, which is also the `id` of its event in the
MODS provenance. A value supplied as authoritative also carries `"annotated": true`.

A few fields differ from this pattern:

- Titles (`title`, `subTitle`, `titleTocPage`, `subTitleTocPage`, `seriesName`) add `translated`: `false` for the
  main title, `true` for a parallel title printed in another language, `null` when unknown.
- Names (`author`, `translator` and the other agent fields) add `type`, the kind of person or body: `personal`,
  `corporate`, `conference`, `family` or `null`. The role is given by the field the name is in.
- A page's own values have one reading each, so `pageNumber`, `pageType`, `side` and `startsDocument` are single
  objects, not lists. `startsDocument`, whether the page starts a new document, holds a JSON boolean in `val`
  instead of `text`.
- `pageIndexStart` and `pageIndexEnd` give the scans of a chapter or article as pairs of a page index, counted from 1
  within the document, and an ID a page-range group can refer to; several pairs describe an interrupted run.
- `imageDim` and `altoDim` hold the page's image and ALTO sizes as plain numbers, and the record's `id`,
  `parent_id`, `type`, `hierarchy`, indices and `representative` are plain values, not objects.
- `groups` links values read together, as described [below](#json-groups).

A chapter on scans 11 to 30 that has a parallel English title shows these exceptions together. Its title list holds
both readings, the main title and the parallel one, and its author carries the kind of name:

```json
"title": [
  {"text": "Kytice", "translated": false, "confidence": 0.94, "lang": "cze", "id": "…"},
  {"text": "A Bouquet", "translated": true, "confidence": 0.90, "lang": "eng", "id": "…"}
],
"author": [
  {"text": "Karel Jaromír Erben", "type": "personal", "confidence": 0.93, "lang": null, "id": "…"}
],
"pageIndexStart": [[11, "…"]], "pageIndexEnd": [[30, "…"]]
```

### JSON groups

`groups` links values that were read together: one title, imprint, person or series. A group has `id`, `type` and
`members`; members are value IDs or nested group IDs on the same record. This preserves, for example, which place,
publisher and date belong to one imprint. The exporter writes a group into one corresponding MODS container;
ungrouped values get separate containers. A `pageRange` group pairs a run's start and end, and MODS writes an end only
when grouped with a start.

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

### Conventions of MetaKat JSON

Unknown field names are rejected when JSON is supplied as input, not silently ignored, and a supplied code or
yes-or-no value without an `id` gets one. A missing value is `null`,
and `annotated` is left out unless set. The extra members of a title or agent can be `null` when its translation
status or kind is unknown, with any engine; the engine marks in the tables say which engines recognise them, not
whether the keys appear. Confidence is for ranking and review, not a calibrated probability. `lang` is the language
of one reading and `language` that of the document, both as ISO 639-2/B codes such as `cze`, `ger` and `eng`. Only
an explicit `"annotated": true` protects supplied page numbers, page types, document starts and the values of
supplied titles, volumes and issues (see [[Preparing input]]); a missing, `null` or `false` flag does not. The flag
marks an externally authoritative value, not necessarily one a person checked. A document-start decision that
could not be made is `null`, and the first page is not forced to it.

A page number is a string, so Roman numerals and archival notation are preserved. An unprinted number in a
supported running sequence can be supplied as a plain number (`12`); the lack of brackets does not prove it was
physically printed. Missing counted pages before the first printed number can be `[1]`–`[4]` before page 5.
Unnumbered front matter before page 1 can be `[1a]`, `[1b]`; inserted leaves can have letter suffixes such as
`[12a]`, and supported trailing pages continue in brackets. Exact inference depends on the page-number engine.
Inferred labels have no observed OCR region and lower confidence; unresolved pages have `pageNumber: null`. See
[[Page number processing]] for the current rules, supported cases and configuration.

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

<!-- pdf:skip -->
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
<!-- /pdf:skip -->
