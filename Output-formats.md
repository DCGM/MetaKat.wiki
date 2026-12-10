MetaKat returns its result as a ZIP archive of two parts:

- `metakat.json`, the whole batch in one file: the hierarchy of its records, every value read with its confidence and
  evidence, and information on the processing.
- `mods/<id>.xml`, one MODS 3.8 record for each record of the hierarchy, with the fields that map to library records.

<!-- pdf:skip -->
**On this page**

- [Document hierarchy](#document-hierarchy)
- [Bibliographic fields: title, volume, issue, supplement](#bibliographic-records-title-volume-issue-supplement)
- [Internal-part fields: chapter, article](#internal-parts-chapter-article)
- [Internal-part TOC readings](#internal-parts-toc-readings)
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
The three tables follow the [document hierarchy](#document-hierarchy) and list shared field sets, so a particular
record or engine leaves many fields empty. **Used by** names the record types that have a field; **all** means every
type in that table. **MODS** is where the value goes in the record's `<mods>`; each `›` steps
into the element that follows it, and “not in MODS” means the field is not exported; the paragraph after each table says why. **JSON** is the field in one
object of `elements[]`.

**Engines** lists which complete engine can produce each value: **M** = `monograph`, **P** = `periodical`,
**C** = `chapter` / `chapter.vlm`, **A** = `article.vlm`. The marks reflect the engine configurations, `chapter.vlm`
v1.11.0, `article.vlm` v1.10.0 and the others v1.9.0, and current processing code. C includes the monograph
bibliographic stage as well as chapter extraction; A includes the periodical bibliographic stage as well as
article/review extraction. A superscript **ᵛ** means **only a VLM variant reads the value** (for bibliographic values
`chapter.vlm`, `article.vlm` and the `*.openai.gpt-6-luna.medium` engines, for TOC values `chapter.vlm`,
`chapter.openai.gpt-6-luna.medium` and `article.vlm`); an unmarked letter means both standard (YOLO) and VLM variants
support it. A has only a VLM variant, so it is always Aᵛ. For example, `M, Pᵛ, C, Aᵛ` means photographer names are
read by both book-engine modes but only by the VLM periodical engines. **—** means no current engine reads the value; the schema can still hold it.
Structural fields are set by the listed engines' pipelines rather than read from the page. Availability means
implemented support, not that every scan or every record type will yield a value; it also depends on the configured
models. These marks describe automatic extraction, not externally supplied annotations or null-valued extra keys.

The JSON column names the value to read, such as `title.text`; for a list this means each item, `title[0].text` and
so on, as [How JSON stores values](#how-json-stores-values) describes. Fields joined by a semicolon share a row, and
their MODS locations and engine lists follow the same order. A title's `translated` is `true` for a parallel title,
`false` for the main title and `null` when unknown; an agent's `type` is `personal`, `corporate`, `conference`,
`family` or `null`, and is separate from the record's own `type`. All optional fields can be `null`.

## Bibliographic records: title, volume, issue, supplement

These records describe the work and its publication. A periodical's shared title and ISSN belong to `title`, its
volume number and year to `volume`, and its issue number and date to `issue`. A book's bibliographic description
belongs to `volume`; a multipart `title` holds the description shared across volumes. A publishing series is
recorded in the `series…` fields, separately from that parent hierarchy. Their fields:

| Name | Meaning | MODS | JSON | Used by | Engines |
|---|---|---|---|---|---|
| **Titles** | Title, subtitle and part of the work. | **`<titleInfo>`** | | | |
| Title | Title of the work, book, named issue or supplement. | `<title>`;<br>`type="translated"` | `title.text`;<br>`title.translated` | all | M, P, C, Aᵛ;<br>Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Subtitle | Subtitle of the title. | `<subTitle>`;<br>`type="translated"` | `subTitle.text`;<br>`subTitle.translated` | all | M, P, C, Aᵛ;<br>Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Part number | Number of a part, volume or issue. | `<partNumber>` | `partNumber.text` | all | M, P, C, Aᵛ |
| Part name | Name of a part, e.g. a named volume or special issue. | `<partName>` | `partName.text` | all | M, Pᵛ, C, Aᵛ |
| **Names** | People and organisations, each with its role. | **`<name>`** | | | |
| Author | Writer of the text. | `<namePart>`, role `aut`;<br>`type="…"` | `author.text`;<br>`author.type` | all | M, P, C, Aᵛ;<br>Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Illustrator | Creator of the illustrations. | `<namePart>`, role `ill`;<br>`type="…"` | `illustrator.text`;<br>`illustrator.type` | all | M, P, C, Aᵛ;<br>Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Photographer | Creator of the photographs. | `<namePart>`, role `pht`;<br>`type="…"` | `photographer.text`;<br>`photographer.type` | all | M, Pᵛ, C, Aᵛ;<br>Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Translator | Translator of the text. | `<namePart>`, role `trl`;<br>`type="…"` | `translator.text`;<br>`translator.type` | all | M, Pᵛ, C, Aᵛ;<br>Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Editor | Editor of the work. | `<namePart>`, role `edt`;<br>`type="…"` | `editor.text`;<br>`editor.type` | all | M, P, C, Aᵛ;<br>Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Composer | Creator of the music. | `<namePart>`, role `cmp`;<br>`type="…"` | `composer.text`;<br>`composer.type` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ;<br>Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Reviewer | Reviewer of the work. | `<namePart>`, role `rev`;<br>`type="…"` | `reviewer.text`;<br>`reviewer.type` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ;<br>Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Issuing body | Organisation issuing the work. | `<namePart>`, role `isb`;<br>`type="…"` | `issuingBody.text`;<br>`issuingBody.type` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ;<br>Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Contributor | Agent with another contribution. | `<namePart>`, role `ctb`;<br>`type="…"` | `contributor.text`;<br>`contributor.type` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ;<br>Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Other agent | Agent in an unlisted role. | `<namePart>`, role `oth`;<br>`type="…"` | `other.text`;<br>`other.type` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ;<br>Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Name title | Academic title or rank printed with a name, e.g. “prof.”. | `<namePart type="termsOfAddress">` | `termsOfAddress.text` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Life dates | Dates printed with a name, e.g. “1811–1870”. | `<namePart type="date">` | `nameDate.text` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Name description | Position or profession printed with a name. | `<description>` | `nameDescription.text` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Affiliation | Institution printed with a name. | `<affiliation>` | `affiliation.text` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Et al. | Phrase for further unnamed agents, e.g. “a kol.”. | `<etal>` | `etal.text` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| **Genre** | Kind of record. | **`<genre>`** | | | |
| Record type | `title`, `volume`, `issue` or `supplement`. | text;<br>a periodical supplement also has<br>`type="issue_supplement"` or<br>`type="volume_supplement"` | `type` | all | M, P, C, Aᵛ |
| **Publication** | Where, by whom and when the work was published. | **`<originInfo eventType="publication">`** | | | |
| Place of publication | Where the work was published. | `<place>` › `<placeTerm type="text">` | `placeTerm.text` | all | M, P, C, Aᵛ |
| Publisher | Name of the publisher. | `<agent>` › `<namePart>`, role `publisher`;<br>a `<note>` when a statement replaces it | `publisher.text` | all | M, P, C, Aᵛ |
| Publisher statement | Phrase printed instead of a publisher, e.g. “nákladem vlastním”. | `<agent>` › `<namePart>`, role `publisher` | `publisherStatement.text` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Date of publication | When it was published; for a periodical volume, its years. | `<dateIssued>` | `dateIssued.text` | all | M, P, C, Aᵛ |
| Edition | Edition statement, e.g. “2. vydání”. | `<edition>` | `edition.text` | title, volume | M, C |
| Frequency | How often a periodical comes out. | `<frequency>` | `frequency.text` | title, supplement | Pᵛ, Aᵛ |
| **Distribution** | Where, by whom and when the work was distributed. | **`<originInfo eventType="distribution">`** | | | |
| Place of distribution | Where the work was distributed. | `<place>` › `<placeTerm type="text">` | `distributionPlaceTerm.text` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Distributor | Name of the distributor. | `<agent>` › `<namePart>`, role `distributor` | `distributor.text` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Date of distribution | When it was distributed. | `<dateOther type="distribution">` | `distributionDate.text` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| **Printing** | Where, by whom and when the work was printed. | **`<originInfo eventType="manufacture">`** | | | |
| Place of printing | Where the work was printed. | `<place>` › `<placeTerm type="text">` | `manufacturePlaceTerm.text` | all | M, P, C, Aᵛ |
| Printer | Name of the printer. | `<agent>` › `<namePart>`, role `manufacturer`;<br>a `<note>` when a statement replaces it | `manufacturePublisher.text` | all | M, P, C, Aᵛ |
| Printer statement | Phrase printed instead of a printer. | `<agent>` › `<namePart>`, role `manufacturer` | `manufacturePublisherStatement`<br>`.text` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Date of printing | When it was printed. | `<dateOther type="manufacture">` | `manufactureDate.text` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| **Copyright** | Copyright date. | **`<originInfo eventType="copyright">`** | | | |
| Copyright date | Copyright year, e.g. “© 1998”. | `<copyrightDate>` | `copyrightDate.text` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| **Languages** | Languages of the text. | **`<language>`** | | | |
| Language | Language of the text. | `<languageTerm type="code" authority="iso639-2b">` | `language.text` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| Original language | Language the text was translated from. | `objectPart="translation"` › `<languageTerm type="code" authority="iso639-2b">` | `originalLanguage.text` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| **Physical description** | Form and illustrations. | **`<physicalDescription>`** | | | |
| Form | Physical form; currently always `print`. | `<form authority="marcform">` | `form.text` | all | — |
| Illustrations | Statement of illustrations, maps etc. | `<note type="physical details">` | `illustrativeContent.text` | volume, supplement | Mᵛ, Cᵛ |
| **Notes** | Statements transcribed as printed. | **`<note>`** | | | |
| Statement of responsibility | Who is responsible, as printed. | `type="statement of responsibility"` | `statementOfResponsibility`<br>`.text` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| **Series** | Publishing series the volume belongs to. | **`<relatedItem type="series">`** | | | |
| Series title | Title of the publishing series. | `<titleInfo>` › `<title>`;<br>`<titleInfo type="translated">` | `seriesName.text`;<br>`seriesName.translated` | volume | M, C;<br>Mᵛ, Cᵛ |
| Series number | Number within the series. | `<titleInfo>` › `<partNumber>` | `seriesPartNumber.text` | volume | M, C |
| Series part name | Name of the part within the series. | `<titleInfo>` › `<partName>` | `seriesPartName.text` | volume | Mᵛ, Cᵛ |
| Series ISSN | ISSN of the series. | `<identifier type="issn">` | `seriesIssn.text` | volume | Mᵛ, Cᵛ |
| Series editor | Editor of the series. | `<name>` › `<namePart>`, role `edt`;<br>not in MODS | `seriesEditor.text`;<br>`seriesEditor.type` | volume | Mᵛ, Cᵛ;<br>Mᵛ, Cᵛ |
| **Identifiers** | Record UUID and printed standard numbers. | **`<identifier>`** | | | |
| Record ID | UUID; also the MODS file name. | `type="uuid"` | `id` | all | M, P, C, Aᵛ |
| ISBN | ISBN as printed; a multipart set’s is on its title. | `type="isbn"` | `isbn.text` | all | Mᵛ, Pᵛ, Cᵛ, Aᵛ |
| ISSN | ISSN of a periodical. | `type="issn"` | `issn.text` | title | Pᵛ, Aᵛ |
| **JSON only** | Fields not exported to MODS. | **not in MODS** | | | |
| Parent | UUID of the parent record; `null` for a root. | not in MODS | `parent_id` | volume, issue, supplement | M, P, C, Aᵛ |
| Hierarchy | `monograph`, `multipart` or `periodical`. | not in MODS | `hierarchy` | title, volume | M, P, C, Aᵛ |
| E-mail | E-mail printed with a name. | not in MODS | `email.text` | all | — |
| Series editor title | Academic title or rank of the series editor. | not in MODS | `seriesEditorTermsOfAddress`<br>`.text` | volume | Mᵛ, Cᵛ |
| Series editor life dates | Dates printed with the series editor. | not in MODS | `seriesEditorDate.text` | volume | Mᵛ, Cᵛ |
| Series editor description | Position or profession of the series editor. | not in MODS | `seriesEditorDescription.text` | volume | Mᵛ, Cᵛ |
| Series editor affiliation | Institution of the series editor. | not in MODS | `seriesEditorAffiliation.text` | volume | Mᵛ, Cᵛ |
| Groups | Links the values of one title, imprint, name or series. | shapes the shared elements | `groups` | all | M, P, C, Aᵛ |

The fields not in MODS are left out for different reasons. `parent_id` and `hierarchy` describe the structure, which
the MODS records do not carry: it is in `metakat.json`, and an NDK package keeps it in METS; `groups` decide which
values share one MODS element. MODS has no element for an e-mail address. The details of a series editor, and whether
the editor is a person or a body, could be written inside the series' `<relatedItem>`, but the NDK DMF maps only the
titles of a series, so MetaKat leaves them out.

## Internal parts: chapter, article

A chapter or an article is described by what is printed on its own opening page; what its TOC entry says is in the
[next table](#internal-parts-toc-readings). The fields of an internal part:

| Name | Meaning | MODS | JSON | Used by | Engines |
|---|---|---|---|---|---|
| **Titles** | Title, subtitle and number on the opening page. | **`<titleInfo>`** | | | |
| Title | Title on the opening page. | `<title>`;<br>`type="translated"` | `title.text`;<br>`title.translated` | all | C, Aᵛ;<br>Cᵛ, Aᵛ |
| Subtitle | Subtitle on the opening page; can be an article’s lead. | `<subTitle>`;<br>`type="translated"` | `subTitle.text`;<br>`subTitle.translated` | all | Aᵛ;<br>Aᵛ |
| Part number | Chapter or part number on the opening page. | `<partNumber>` | `partNumber.text` | all | Cᵛ, Aᵛ |
| **Names** | People and organisations on the opening page, each with its role. | **`<name>`** | | | |
| Author | Author on the opening page. | `<namePart>`, role `aut`;<br>`type="…"` | `author.text`;<br>`author.type` | all | Aᵛ;<br>Aᵛ |
| Illustrator | Illustrator on the opening page. | `<namePart>`, role `ill`;<br>`type="…"` | `illustrator.text`;<br>`illustrator.type` | all | Aᵛ;<br>Aᵛ |
| Photographer | Photographer on the opening page. | `<namePart>`, role `pht`;<br>`type="…"` | `photographer.text`;<br>`photographer.type` | all | Aᵛ;<br>Aᵛ |
| Translator | Translator on the opening page. | `<namePart>`, role `trl`;<br>`type="…"` | `translator.text`;<br>`translator.type` | all | Aᵛ;<br>Aᵛ |
| Editor | Editor on the opening page. | `<namePart>`, role `edt`;<br>`type="…"` | `editor.text`;<br>`editor.type` | all | Aᵛ;<br>Aᵛ |
| Composer | Composer on the opening page. | `<namePart>`, role `cmp`;<br>`type="…"` | `composer.text`;<br>`composer.type` | all | Aᵛ;<br>Aᵛ |
| Reviewer | Reviewer on the opening page. | `<namePart>`, role `rev`;<br>`type="…"` | `reviewer.text`;<br>`reviewer.type` | all | Aᵛ;<br>Aᵛ |
| Issuing body | Issuing body on the opening page. | `<namePart>`, role `isb`;<br>`type="…"` | `issuingBody.text`;<br>`issuingBody.type` | all | Aᵛ;<br>Aᵛ |
| Contributor | Contributor on the opening page. | `<namePart>`, role `ctb`;<br>`type="…"` | `contributor.text`;<br>`contributor.type` | all | Aᵛ;<br>Aᵛ |
| Other agent | Other agent on the opening page. | `<namePart>`, role `oth`;<br>`type="…"` | `other.text`;<br>`other.type` | all | Aᵛ;<br>Aᵛ |
| Name title | Academic title or rank of a name on the opening page. | `<namePart type="termsOfAddress">` | `termsOfAddress.text` | all | Aᵛ |
| Life dates | Dates printed with a name on the opening page. | `<namePart type="date">` | `nameDate.text` | all | Aᵛ |
| Name description | Position or profession printed with a name on the opening page. | `<description>` | `nameDescription.text` | all | Aᵛ |
| Affiliation | Institution printed with a name on the opening page. | `<affiliation>` | `affiliation.text` | all | Aᵛ |
| Et al. | Phrase for further unnamed agents on the opening page. | `<etal>` | `etal.text` | all | Aᵛ |
| **Genre** | Kind of part. | **`<genre>`** | | | |
| Record type | `chapter` or `article`. | text | `type` | all | C, Aᵛ |
| Article genre | `review`, `interview`, `cover` or `tableOfContents`. | `type="…"`, with the text `article` | `articleGenre.text` | article | Aᵛ |
| **Languages** | Languages of the text. | **`<language>`** | | | |
| Language | Language of the part. | `<languageTerm type="code" authority="iso639-2b">` | `language.text` | all | — |
| **Abstract** | Summary of the part. | **`<abstract>`** | | | |
| Abstract | Abstract on the opening page. | text | `abstract.text` | all | — |
| **Subject** | Keywords. | **`<subject>`** | | | |
| Keywords | Keywords printed with the part. | `<topic>` | `keywords.text` | all | — |
| **Reviewed work** | Work a review discusses. | **`<relatedItem type="reviewOf">`** | | | |
| Reviewed title | Title of the reviewed work on the opening page. | `<titleInfo>` › `<title>` | `reviewedWorkTitle.text` | article | Aᵛ |
| Reviewed author | Author of the reviewed work on the opening page. | `<name>` › `<namePart>`, role `aut` | `reviewedWorkAuthor.text` | article | Aᵛ |
| Reviewed imprint | Place, publisher and date of the reviewed work, as one string. | `<originInfo>` › `<publisher>` | `reviewedWorkImprint.text` | article | Aᵛ |
| **Identifiers** | Record UUID. | **`<identifier>`** | | | |
| Record ID | UUID; also the MODS file name. | `type="uuid"` | `id` | all | C, Aᵛ |
| **Scans** | Scans the part takes up. | **`<part type="pageIndex">`** | | | |
| First scan | Where each run of the part starts, counted from 1 in its document. | `<extent>` › `<start>` | `pageIndexStart` | all | C, Aᵛ |
| Last scan | Where each run ends. | `<extent>` › `<end>` | `pageIndexEnd` | all | C, Aᵛ |
| **JSON only** | Fields not exported to MODS. | **not in MODS** | | | |
| Parent | UUID of the containing document or enclosing part. | not in MODS | `parent_id` | all | C, Aᵛ |
| Date | Date printed on the article’s page. | not in MODS | `dateIssued.text` | article | — |
| Author cipher | Initials or cipher on the opening page, e.g. “J. N.”, “-ek-”. | not in MODS | `authorCipher.text` | all | Aᵛ |
| E-mail | E-mail printed with a name. | not in MODS | `email.text` | all | — |
| Review citation | Whole review header as printed on the opening page. | not in MODS | `reviewedWorkCitation.text` | article | Aᵛ |
| Groups | Links title readings, names, reviewed works and page ranges. | shapes the shared elements | `groups` | all | C, Aᵛ |

Here too `parent_id` and `groups` are structure, and MODS has no element for an e-mail address. A chapter or article
has no `<originInfo>`, so a date printed on an article's page is kept only in its provenance; no current engine reads
it. A cipher such as “-ek-” is not a resolved name, so it is not written as one, and the whole review citation is
exported in its parts, the reviewed work's title, author and imprint.

## Internal parts: TOC readings

The TOC entry of a chapter or article gives a second reading of many of its fields. A field ending in `TocPage`
holds what the TOC says, and the same field without the suffix what the part's own opening page says; JSON keeps
both, so neither reading is lost. MODS writes one reading of each field: the opening-page value where there is one,
with the TOC reading backing it in the provenance, and the TOC reading where the opening page gives none. Titles are
the exception, as a TOC title is written beside an opening-page title, in `<titleInfo type="alternative">`. The
printed page range comes only from the TOC. The TOC readings of an internal part:

| Name | Meaning | MODS | JSON | Used by | Engines |
|---|---|---|---|---|---|
| **Titles** | Title, subtitle and number in the TOC entry. | **`<titleInfo>`** | | | |
| Title | Title in the TOC entry. | `type="alternative"` › `<title>`;<br>`type="translated"` | `titleTocPage.text`;<br>`titleTocPage.translated` | all | C, Aᵛ;<br>Cᵛ, Aᵛ |
| Subtitle | Subtitle in the TOC entry. | `type="alternative"` › `<subTitle>`;<br>`type="translated"` | `subTitleTocPage.text`;<br>`subTitleTocPage.translated` | all | C, Aᵛ;<br>Cᵛ, Aᵛ |
| Part number | Chapter or part number in the TOC entry. | `type="alternative"` › `<partNumber>` | `partNumberTocPage.text` | all | C, Aᵛ |
| **Names** | People and organisations named in the TOC entry. | **`<name>`** | | | |
| Author | Author in the TOC entry. | `<namePart>`, role `aut`;<br>`type="…"` | `authorTocPage.text`;<br>`authorTocPage.type` | all | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| Illustrator | Illustrator in the TOC entry. | `<namePart>`, role `ill`;<br>`type="…"` | `illustratorTocPage.text`;<br>`illustratorTocPage.type` | all | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| Photographer | Photographer in the TOC entry. | `<namePart>`, role `pht`;<br>`type="…"` | `photographerTocPage.text`;<br>`photographerTocPage.type` | all | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| Translator | Translator in the TOC entry. | `<namePart>`, role `trl`;<br>`type="…"` | `translatorTocPage.text`;<br>`translatorTocPage.type` | all | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| Editor | Editor in the TOC entry. | `<namePart>`, role `edt`;<br>`type="…"` | `editorTocPage.text`;<br>`editorTocPage.type` | all | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| Composer | Composer in the TOC entry. | `<namePart>`, role `cmp`;<br>`type="…"` | `composerTocPage.text`;<br>`composerTocPage.type` | all | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| Reviewer | Reviewer in the TOC entry. | `<namePart>`, role `rev`;<br>`type="…"` | `reviewerTocPage.text`;<br>`reviewerTocPage.type` | all | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| Issuing body | Issuing body in the TOC entry. | `<namePart>`, role `isb`;<br>`type="…"` | `issuingBodyTocPage.text`;<br>`issuingBodyTocPage.type` | all | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| Contributor | Contributor in the TOC entry. | `<namePart>`, role `ctb`;<br>`type="…"` | `contributorTocPage.text`;<br>`contributorTocPage.type` | all | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| Other agent | Other agent in the TOC entry. | `<namePart>`, role `oth`;<br>`type="…"` | `otherTocPage.text`;<br>`otherTocPage.type` | all | Cᵛ, Aᵛ;<br>Cᵛ, Aᵛ |
| Name title | Academic title or rank of a name in the TOC. | `<namePart type="termsOfAddress">` | `termsOfAddressTocPage.text` | all | Cᵛ, Aᵛ |
| Life dates | Dates printed with a name in the TOC. | `<namePart type="date">` | `nameDateTocPage.text` | all | Cᵛ, Aᵛ |
| Name description | Position or profession printed with a name in the TOC. | `<description>` | `nameDescriptionTocPage.text` | all | Cᵛ, Aᵛ |
| Affiliation | Institution printed with a name in the TOC. | `<affiliation>` | `affiliationTocPage.text` | all | Cᵛ, Aᵛ |
| Et al. | Phrase for further unnamed agents in the TOC. | `<etal>` | `etalTocPage.text` | all | Cᵛ, Aᵛ |
| **Abstract** | Summary of the part. | **`<abstract>`** | | | |
| Abstract | Synopsis printed with the TOC entry. | text | `abstractTocPage.text` | all | Cᵛ, Aᵛ |
| **Reviewed work** | Work the review discusses, as the TOC names it. | **`<relatedItem type="reviewOf">`** | | | |
| Reviewed title | Title of the reviewed work in the TOC. | `<titleInfo>` › `<title>` | `reviewedWorkTitleTocPage.text` | article | Aᵛ |
| Reviewed author | Author of the reviewed work in the TOC. | `<name>` › `<namePart>`, role `aut` | `reviewedWorkAuthorTocPage.text` | article | Aᵛ |
| **Printed pages** | Pages the TOC gives for the part. | **`<part type="pageNumber">`** | | | |
| First page | Start of each printed page or range. | `<extent>` › `<start>` | `pageNumberStartTocPage.text` | all | C, Aᵛ |
| Last page | End of each printed range. | `<extent>` › `<end>` | `pageNumberEndTocPage.text` | all | C, Aᵛ |
| **JSON only** | Fields not exported to MODS. | **not in MODS** | | | |
| TOC scan | Scan with the TOC entry, counted from 1. | not in MODS | `pageIndexTocPage` | all | C, Aᵛ |
| TOC entry kind | `heading` over other entries, or `item`. | not in MODS | `entryKindTocPage.text` | all | Cᵛ, Aᵛ |
| Designation | Whole printed marker, e.g. “Kapitola VIII.”. | not in MODS | `designationTocPage.text` | all | Cᵛ, Aᵛ |
| Author cipher | Initials or cipher in the TOC, e.g. “Č. P.”. | not in MODS | `authorCipherTocPage.text` | all | Cᵛ, Aᵛ |
| Review citation | Whole review citation as printed in the TOC. | not in MODS | `reviewedWorkCitationTocPage.text` | article | Aᵛ |
| Page reference | Page reference as printed, e.g. “125., 138., 286”. | not in MODS | `pageReferenceTocPage.text` | all | C, Aᵛ |

The cipher and the review citation stay in JSON for the same reasons as on the opening page, and the unparsed page
reference is exported as the printed pages it gives. The TOC marker, such as “Kapitola VIII.”, has no place of its
own in MODS, and its number is exported as the part number. The scan with the TOC entry and the entry kind are
working data of the TOC, with no use in a library record.

## Pages

There is one page record per input image. Its printed page number, position in the scan, page type and document
boundary are separate facts. A title page need not begin a new document, and a document can begin without one.
Some page fields are not in MODS: `parent_id` and `startsDocument` are structure, which the JSON hierarchy carries
and an NDK package keeps in METS, the batch fields describe the processing run, and the image and ALTO sizes are
technical metadata, which an NDK package keeps in MIX and ALTO. The fields of a page:

| Name | Meaning | MODS | JSON | Used by | Engines |
|---|---|---|---|---|---|
| **Genre** | Kind of page. | **`<genre>`** | | | |
| Record type | Always `page`. | text `page` or `reprePage` | `type` | page | M, P, C, Aᵛ |
| Representative | Marks the page shown for its document, usually the title page. | text `reprePage` when true,<br>otherwise `page` | `representative` | page | M, P, C, Aᵛ |
| Page type | E.g. `titlePage`, `tableOfContents`, `normalPage`, `frontCover`. | `type="…"`;<br>also `<part type="…">` of the page number | `pageType.text` | page | M, P, C, Aᵛ |
| **Notes** | Facts about the page. | **`<note>`** | | | |
| Side | `left`, `right` or `singlePage`. | text | `side.text` | page | M, P, C, Aᵛ |
| **Identifiers** | Record UUID. | **`<identifier>`** | | | |
| Record ID | UUID; also the MODS file name. | `type="uuid"` | `id` | page | M, P, C, Aᵛ |
| **Page position** | Page number and position in the document. | **`<part>`** | | | |
| Scan | Position in its document, counted from 1. | `<detail type="pageIndex">` › `<number>` | `pageIndex` | page | M, P, C, Aᵛ |
| Page number | Printed number; in brackets, e.g. `[12]`, when inferred. | `<detail type="pageNumber">` › `<number>` and<br>`<extent>` › `<start>` | `pageNumber.text` | page | M, P, C, Aᵛ |
| **JSON only** | Fields not exported to MODS. | **not in MODS** | | | |
| Batch | UUID of the batch. | not in MODS | `batch_id` | page | M, P, C, Aᵛ |
| Batch position | Position in the batch, counted from 0. | not in MODS | `batch_index` | page | M, P, C, Aᵛ |
| Parent | UUID of the containing document. | not in MODS | `parent_id` | page | M, P, C, Aᵛ |
| Document start | `true` when a new document, e.g. an issue, starts here. | not in MODS | `startsDocument.val` | page | M, P, C, Aᵛ |
| Image size | `width` and `height` of the image. | not in MODS | `imageDim` | page | M, P, C, Aᵛ |
| ALTO size | `width` and `height` in the ALTO. | not in MODS | `altoDim` | page | M, P, C, Aᵛ |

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
[source](Preparing-input#metakat-json), has `action="annotate"` and a source with the role `annotator`. A supplied annotated value that names no source is
still recorded as `annotate`, without a source, and the worker's log counts such values; a supplied value that is
neither annotated nor names a source, as in a MetaKat JSON written before sources existed, is recorded as `extract`. Two readings of the same
value, such as an opening-page abstract and the same-language synopsis in the table of contents, are two events of
one assertion. An opening-page title and a TOC title are different values instead, a primary and an alternative
`titleInfo`, each with its own assertion. An internal part's `dateIssued` has no place in its MODS record, so its
assertion has no `target` and the date is kept only in provenance. Fields marked “not in MODS” in the tables stay in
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
every reading of a field, not only the selected one, and the fields marked “not in MODS” in the tables. Records are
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
without one has an unknown producer, as in a file written before sources existed, though an annotated one is still
exported as annotated. Values a run created name the run's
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
