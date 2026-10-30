MetaKat returns a hierarchy of documents, their internal parts and their pages. The result archive contains
`metakat.json` for the whole scan batch and a `mods/` directory with one MODS 3.8 record per element, named
`<id>.xml`. JSON retains the complete structure and evidence; MODS contains the fields that map to library records.

## Document hierarchy

There are three main arrangements. A single book is a `volume`; a multipart monograph has a shared `title` above
its volumes; a periodical has a `title`, volumes (years) and issues. Arrows below mean “contains”.

```mermaid
flowchart LR
    subgraph Periodical
        direction TB
        T1[title<br/>periodical] --> V1[volume<br/>year] --> I1[issue]
        I1 --> C1[articles / chapters]
        I1 --> P1[pages]
    end
    subgraph Multipart[Multipart monograph]
        direction TB
        T2[title<br/>multipart work] --> V2[volume<br/>individual part]
        V2 --> C2[chapters]
        V2 --> P2[pages]
    end
    subgraph Monograph[Single monograph]
        direction TB
        V3[volume<br/>book] --> C3[chapters]
        V3 --> P3[pages]
    end
```

A `supplement` attaches to a volume or issue and has its own pages. Chapters can contain subchapters. Pages belong
to their containing document; chapter/article page ranges identify which of those pages an internal part occupies.
In JSON, all records are objects in `elements[]`, and `parent_id` links each one to its parent.

The three tables follow this hierarchy. **Used by** identifies the record types a field describes; **all** means
all types in that table. These are shared field sets, so a particular record or engine will leave many fields
empty. **JSON field** is relative to one object in `elements[]`. **MODS** is relative to that object's `<mods>` record;
“JSON only” means the field is not exported to MODS. Long MODS paths continue on the next line within their cell.

**VLM only?** refers to current automatic extraction: **Yes** requires the appropriate VLM engine; **No** is also
available without a VLM or is set by the pipeline; **—** means the format supports the field but current engines do
not extract it. None of these marks guarantees that a value will be found on a particular scan.

The **bold shape** at the start of each meaning specifies the JSON representation. `[]` means a list;
**Text**, **Title**, **Agent**, **Label** and **Boolean** are the object shapes defined under
[How JSON stores values](#how-json-stores-values). Extra title/agent members are described in the same row as their
owning field. Semicolon-separated JSON fields and MODS locations correspond **in the same order**:
`title; title.translated` maps to `titleInfo/title; titleInfo@type`. The VLM marks follow the same order.
A dotted member such as `author.type` means the `type` of each author object (`author[0].type`), not the record's
own `type`.
All optional fields can be `null`.

## Bibliographic records: title, volume, issue, supplement

These records describe the work and its publication. A periodical's shared title and ISSN belong to `title`, its
volume number and year to `volume`, and its issue number and date to `issue`. A book's bibliographic description
belongs to `volume`; a multipart `title` holds the description shared across volumes. A publishing series is
recorded in the `series…` fields, separately from that parent hierarchy.

| JSON field | Used by | MODS | Meaning | VLM only? |
|---|---|---|---|---|
| `type` | all | `genre`;<br>a periodical supplement also has `genre@type=`<br>`"issue_supplement"` or `"volume_supplement"` | **string** — Record kind: `title`, `volume`, `issue`, `supplement`; supplement kind follows its parent. | No |
| `id` | all | `identifier[@type="uuid"]` | **UUID** — Record UUID; also the MODS filename. | No |
| `parent_id` | volume, issue, supplement | JSON only | **UUID** — UUID of the parent record; `null` for a root. | No |
| `hierarchy` | title, volume | JSON only | **string** — `monograph`, `multipart` or `periodical`; a `title` is multipart or periodical. | No |
| `title`;<br>`title.translated` | all | `titleInfo/title`;<br>`titleInfo`<br>`@type="translated"` | **Title[]** — Title of the work, book, named issue or supplement. A periodical volume normally has only a number and year.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | No;<br>Yes |
| `subTitle`;<br>`subTitle.translated` | all | `titleInfo/subTitle`;<br>`titleInfo`<br>`@type="translated"` | **Title[]** — Subtitle.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | No;<br>Yes |
| `partNumber` | all | `titleInfo/partNumber` | **Text[]** — Part, volume or issue designation. | No |
| `partName` | all | `titleInfo/partName` | **Text[]** — Name of a part, such as a named book volume or special issue. | No |
| `author`;<br>`author.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Author. MODS role `aut`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | No;<br>Yes |
| `illustrator`;<br>`illustrator.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Illustrator. MODS role `ill`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | No;<br>Yes |
| `photographer`;<br>`photographer.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Photographer; non-VLM extraction is available for books. MODS role `pht`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | No;<br>Yes |
| `translator`;<br>`translator.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Translator; non-VLM extraction is available for books. MODS role `trl`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | No;<br>Yes |
| `editor`;<br>`editor.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Editor. MODS role `edt`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | No;<br>Yes |
| `redaktor`;<br>`redaktor.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Periodical editor; distinguished from `editor` in JSON. MODS role `edt`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | No;<br>Yes |
| `composer`;<br>`composer.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Composer. MODS role `cmp`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Yes;<br>Yes |
| `reviewer`;<br>`reviewer.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Reviewer. MODS role `rev`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Yes;<br>Yes |
| `issuingBody`;<br>`issuingBody.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Issuing organisation. MODS role `isb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Yes;<br>Yes |
| `contributor`;<br>`contributor.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Contributor. MODS role `ctb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Yes;<br>Yes |
| `other`;<br>`other.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Person or organisation in another role. MODS role `oth`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Yes;<br>Yes |
| `termsOfAddress` | all | `name/namePart`<br>`[@type="termsOfAddress"]` | **Text[]** — Academic title or rank, grouped with its name. | Yes |
| `nameDate` | all | `name/namePart`<br>`[@type="date"]` | **Text[]** — Life dates printed with a name. | Yes |
| `nameDescription` | all | `name/description` | **Text[]** — Printed description of the person, position or profession. | Yes |
| `affiliation` | all | `name/affiliation` | **Text[]** — Institution named as an agent’s affiliation, grouped with that name. | Yes |
| `etal` | all | `name/etal` | **Text[]** — Phrase indicating additional unnamed agents, e.g. “a kol.”; a separate `name`. | Yes |
| `email` | all | JSON only | **Text[]** — E-mail associated with a name. | — |
| `placeTerm` | all | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/place/placeTerm`<br>`[@type="text"]` | **Text[]** — Place of publication. | No |
| `publisher` | all | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/agent/namePart` | **Text[]** — Publisher; agent role `publisher`. See the statement rule below. | No |
| `publisherStatement` | all | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/agent/namePart` | **Text[]** — Printed phrase standing for the publisher, e.g. “nákladem vlastním”. | Yes |
| `dateIssued` | all | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/dateIssued` | **Text[]** — Publication date; on a periodical volume, its year or years. | No |
| `edition` | title, volume | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/edition` | **Text[]** — Edition statement; non-VLM extraction is available for books. | No |
| `frequency` | title, supplement | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/frequency` | **Text[]** — Frequency of a periodical or independently issued supplement. | Yes |
| `distributionPlaceTerm` | all | `originInfo`<br>`[@eventType=`<br>`"distribution"]`<br>`/place/placeTerm`<br>`[@type="text"]` | **Text[]** — Place of distribution. | Yes |
| `distributor` | all | `originInfo`<br>`[@eventType=`<br>`"distribution"]`<br>`/agent/namePart` | **Text[]** — Distributor; agent role `distributor`. | Yes |
| `distributionDate` | all | `originInfo`<br>`[@eventType=`<br>`"distribution"]`<br>`/dateOther`<br>`[@type="distribution"]` | **Text[]** — Distribution date. | Yes |
| `manufacturePlaceTerm` | all | `originInfo`<br>`[@eventType=`<br>`"manufacture"]`<br>`/place/placeTerm`<br>`[@type="text"]` | **Text[]** — Place of printing. | No |
| `manufacturePublisher` | all | `originInfo`<br>`[@eventType=`<br>`"manufacture"]`<br>`/agent/namePart` | **Text[]** — Printer; agent role `manufacturer`. See the statement rule below. | No |
| `manufacturePublisherStatement` | all | `originInfo`<br>`[@eventType=`<br>`"manufacture"]`<br>`/agent/namePart` | **Text[]** — Printed phrase standing for the printer. | Yes |
| `manufactureDate` | all | `originInfo`<br>`[@eventType=`<br>`"manufacture"]`<br>`/dateOther`<br>`[@type="manufacture"]` | **Text[]** — Printing date. | Yes |
| `copyrightDate` | all | `originInfo`<br>`[@eventType="copyright"]`<br>`/copyrightDate` | **Text[]** — Copyright date printed in the document. | Yes |
| `language` | all | `language/languageTerm`<br>`[@type="code"]`<br>`[@authority="iso639-2b"]` | **Label[]** — Language or languages of the document. | Yes |
| `originalLanguage` | all | `language`<br>`[@objectPart=`<br>`"translation"]`<br>`/languageTerm`<br>`[@type="code"]`<br>`[@authority="iso639-2b"]` | **Label[]** — Language or languages the document was translated from. | Yes |
| `form` | all | `physicalDescription/form`<br>`[@authority="marcform"]` | **Label** — Physical form; the currently defined value is `print`. | — |
| `illustrativeContent` | volume, supplement | `physicalDescription/note`<br>`[@type="physical `<br>`details"]` | **Text[]** — Printed statement about illustrations, maps, etc.; book VLM engine. | Yes |
| `statementOfResponsibility` | all | `note`<br>`[@type="statement of `<br>`responsibility"]` | **Text[]** — Responsibility statement transcribed as printed. | Yes |
| `seriesName`;<br>`seriesName.translated` | volume | `relatedItem`<br>`[@type="series"]`<br>`/titleInfo/title`;<br>`relatedItem`<br>`[@type="series"]`<br>`/titleInfo`<br>`@type="translated"` | **Title[]** — Publishing-series title, distinct from the parent work.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | No;<br>Yes |
| `seriesPartNumber` | volume | `relatedItem`<br>`[@type="series"]`<br>`/titleInfo/partNumber` | **Text[]** — Number within the series. | No |
| `seriesPartName` | volume | `relatedItem`<br>`[@type="series"]`<br>`/titleInfo/partName` | **Text[]** — Series part name. | Yes |
| `seriesIssn` | volume | `relatedItem`<br>`[@type="series"]`<br>`/identifier`<br>`[@type="issn"]` | **Text[]** — ISSN of the publishing series. | Yes |
| `seriesEditor`;<br>`seriesEditor.type` | volume | `relatedItem`<br>`[@type="series"]/name`<br>`/namePart`;<br>JSON only | **Agent[]** — Editor of the publishing series. MODS role `edt`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Yes;<br>Yes |
| `seriesEditorTermsOfAddress` | volume | JSON only | **Text[]** — Series editor’s academic title or rank. | Yes |
| `seriesEditorDate` | volume | JSON only | **Text[]** — Series editor’s printed life dates. | Yes |
| `seriesEditorDescription` | volume | JSON only | **Text[]** — Printed description of the series editor. | Yes |
| `seriesEditorAffiliation` | volume | JSON only | **Text[]** — Series editor’s affiliation. | Yes |
| `isbn` | all | `identifier[@type="isbn"]` | **Text[]** — ISBN as printed, including qualifiers; a multipart set’s ISBN belongs to its `title`. | Yes |
| `issn` | title | `identifier[@type="issn"]` | **Text[]** — ISSN of the periodical; a series’ ISSN is `seriesIssn`. | Yes |
| `groups` | all | Shared MODS<br>container | **Group[]** — Links values that belong to one title, imprint, name or series. | No |

## Internal parts: chapter, article

An internal part has two possible sources: its own opening page and the TOC entry pointing to it. Unsuffixed text
fields hold readings from the **opening page**; fields ending in **`TocPage`** hold readings from the **TOC**. JSON
keeps both. Current engines extract book chapters; article/review fields are included below so the supported format
is explicit, but article extraction is not yet implemented.

| JSON field | Used by | MODS | Meaning | VLM only? |
|---|---|---|---|---|
| `type` | all | `genre` | **string** — `chapter` or `article`. | No |
| `id` | all | `identifier[@type="uuid"]` | **UUID** — Record UUID; also the MODS filename. | No |
| `parent_id` | all | JSON only | **UUID** — Containing volume or issue, or parent chapter for a nested part. | No |
| `pageIndexStart` | all | `part[@type="pageIndex"]`<br>`/extent/start` | **Range[]** — Resolved start scan of each run; 1-based within its document. | No |
| `pageIndexEnd` | all | `part[@type="pageIndex"]`<br>`/extent/end` | **Range[]** — Resolved or inferred end scan of each run. | No |
| `title`;<br>`title.translated` | all | `titleInfo/title`;<br>`titleInfo`<br>`@type="translated"` | **Title[]** — Title read on the part’s own opening page.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | No;<br>Yes |
| `subTitle`;<br>`subTitle.translated` | all | `titleInfo/subTitle`;<br>`titleInfo`<br>`@type="translated"` | **Title[]** — Subtitle on the opening page; may be an article’s introductory summary.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | —;<br>— |
| `partNumber` | all | `titleInfo/partNumber` | **Text[]** — Chapter/part number on the opening page. | — |
| `author`;<br>`author.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Author, read on the opening page. MODS role `aut`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | —;<br>— |
| `illustrator`;<br>`illustrator.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Illustrator, read on the opening page. MODS role `ill`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | —;<br>— |
| `photographer`;<br>`photographer.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Photographer, read on the opening page. MODS role `pht`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | —;<br>— |
| `translator`;<br>`translator.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Translator, read on the opening page. MODS role `trl`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | —;<br>— |
| `editor`;<br>`editor.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Editor, read on the opening page. MODS role `edt`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | —;<br>— |
| `redaktor`;<br>`redaktor.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Periodical editor, read on the opening page. MODS role `edt`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | —;<br>— |
| `composer`;<br>`composer.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Composer, read on the opening page. MODS role `cmp`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | —;<br>— |
| `reviewer`;<br>`reviewer.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Reviewer, read on the opening page. MODS role `rev`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | —;<br>— |
| `issuingBody`;<br>`issuingBody.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Issuing organisation, read on the opening page. MODS role `isb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | —;<br>— |
| `contributor`;<br>`contributor.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Contributor, read on the opening page. MODS role `ctb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | —;<br>— |
| `other`;<br>`other.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Agent in another role, read on the opening page. MODS role `oth`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | —;<br>— |
| `termsOfAddress` | all | `name/namePart`<br>`[@type="termsOfAddress"]` | **Text[]** — Opening-page agent’s academic title or rank. | — |
| `nameDate` | all | `name/namePart`<br>`[@type="date"]` | **Text[]** — Opening-page agent’s printed life dates. | — |
| `nameDescription` | all | `name/description` | **Text[]** — Opening-page description of the agent. | — |
| `affiliation` | all | `name/affiliation` | **Text[]** — Opening-page agent’s affiliation. | — |
| `etal` | all | `name/etal` | **Text[]** — Opening-page phrase indicating further unnamed agents. | — |
| `email` | all | JSON only | **Text[]** — E-mail associated with an agent. | — |
| `articleGenre` | article | `genre@type` (with `genre` = `article`) | **Label** — `review`, `interview`, `cover` or `tableOfContents`. | — |
| `dateIssued` | article | Provenance<br>extension only | **Text[]** — Date read on the article’s page; no `originInfo` is written for an internal part. | — |
| `language` | all | `language/languageTerm`<br>`[@type="code"]`<br>`[@authority="iso639-2b"]` | **Label[]** — Language or languages of the part. | — |
| `abstract` | all | `abstract` | **Text[]** — Abstract on the opening page. | — |
| `keywords` | all | `subject/topic` | **Text[]** — Keywords printed with the part. | — |
| `reviewedWorkTitle` | article (review) | `relatedItem`<br>`[@type="reviewOf"]`<br>`/titleInfo/title` | **Text[]** — Title of the reviewed work. Plain text value; no `translated`. | — |
| `reviewedWorkAuthor` | article (review) | `relatedItem`<br>`[@type="reviewOf"]/name`<br>`/namePart`;<br>role `aut` | **Text[]** — Author of the reviewed work. Plain text value; no agent `type`. | — |
| `reviewedWorkImprint` | article (review) | `relatedItem`<br>`[@type="reviewOf"]`<br>`/originInfo/publisher` | **Text[]** — Reviewed work’s place, publisher and date as one printed string. | — |
| `pageIndexTocPage` | all | JSON only | **integer** — Scan carrying the TOC entry; 1-based within its document. | No |
| `entryKindTocPage` | all | JSON only | **Label** — TOC entry kind: `heading` grouping entries below it, or `item`. | Yes |
| `titleTocPage`;<br>`titleTocPage.translated` | all | `titleInfo/title`;<br>`titleInfo`<br>`@type="translated"` | **Title[]** — Title read in the TOC entry.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | No;<br>Yes |
| `subTitleTocPage`;<br>`subTitleTocPage.translated` | all | `titleInfo/subTitle`;<br>`titleInfo`<br>`@type="translated"` | **Title[]** — Subtitle in the TOC entry.<br>Each item also has `translated`: `true`: parallel title; `false`: main title; `null`: unknown. | No;<br>Yes |
| `partNumberTocPage` | all | `titleInfo/partNumber` | **Text[]** — Chapter/part number in the TOC. | No |
| `designationTocPage` | all | JSON only | **Text[]** — Whole printed TOC marker, e.g. “Kapitola VIII.”; separate from its number. | Yes |
| `authorTocPage`;<br>`authorTocPage.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Author, read in the TOC entry. MODS role `aut`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Yes;<br>Yes |
| `illustratorTocPage`;<br>`illustratorTocPage.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Illustrator, read in the TOC entry. MODS role `ill`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Yes;<br>Yes |
| `photographerTocPage`;<br>`photographerTocPage.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Photographer, read in the TOC entry. MODS role `pht`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Yes;<br>Yes |
| `translatorTocPage`;<br>`translatorTocPage.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Translator, read in the TOC entry. MODS role `trl`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Yes;<br>Yes |
| `editorTocPage`;<br>`editorTocPage.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Editor, read in the TOC entry. MODS role `edt`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Yes;<br>Yes |
| `composerTocPage`;<br>`composerTocPage.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Composer, read in the TOC entry. MODS role `cmp`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Yes;<br>Yes |
| `reviewerTocPage`;<br>`reviewerTocPage.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Reviewer, read in the TOC entry. MODS role `rev`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Yes;<br>Yes |
| `issuingBodyTocPage`;<br>`issuingBodyTocPage.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Issuing organisation, read in the TOC entry. MODS role `isb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Yes;<br>Yes |
| `contributorTocPage`;<br>`contributorTocPage.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Contributor, read in the TOC entry. MODS role `ctb`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Yes;<br>Yes |
| `otherTocPage`;<br>`otherTocPage.type` | all | `name/namePart`;<br>`name@type` | **Agent[]** — Agent in another role, read in the TOC entry. MODS role `oth`.<br>Each item also has `type`: `personal`, `corporate`, `conference`, `family`, or `null` when unknown. | Yes;<br>Yes |
| `termsOfAddressTocPage` | all | `name/namePart`<br>`[@type="termsOfAddress"]` | **Text[]** — TOC agent’s academic title or rank. | Yes |
| `nameDateTocPage` | all | `name/namePart`<br>`[@type="date"]` | **Text[]** — TOC agent’s printed life dates. | Yes |
| `nameDescriptionTocPage` | all | `name/description` | **Text[]** — Printed description of the TOC agent. | Yes |
| `affiliationTocPage` | all | `name/affiliation` | **Text[]** — TOC agent’s affiliation. | Yes |
| `etalTocPage` | all | `name/etal` | **Text[]** — TOC phrase indicating further unnamed agents. | Yes |
| `abstractTocPage` | all | `abstract` | **Text[]** — Synopsis printed with the TOC entry. | Yes |
| `pageReferenceTocPage` | all | JSON only | **Text[]** — Unparsed reference as printed in the TOC, e.g. “125., 138., 286”. | No |
| `pageNumberStartTocPage` | all | `part[@type="pageNumber"]`<br>`/extent/start` | **Text[]** — Start of each printed page reference or range in the TOC. | No |
| `pageNumberEndTocPage` | all | `part[@type="pageNumber"]`<br>`/extent/end` | **Text[]** — End of each printed range in the TOC. | No |
| `groups` | all | Shared MODS<br>container | **Group[]** — Links title readings, agents and page ranges. | No |

## Pages

There is one page record per input image. Its printed page number, position in the scan, page type and document
boundary are separate facts. A title page need not begin a new document, and a document can begin without one.

| JSON field | Used by | MODS | Meaning | VLM only? |
|---|---|---|---|---|
| `type` | page | `genre` = `page` or `reprePage` | **string** — Always `page` in JSON; MODS also reflects `representative`. | No |
| `id` | page | `identifier[@type="uuid"]` | **UUID** — Page UUID; also the MODS filename. | No |
| `batch_id` | page | JSON only | **UUID** — UUID of the processed batch. | No |
| `batch_index` | page | JSON only | **integer** — Position among all images in the batch, starting at **0**. | No |
| `parent_id` | page | JSON only | **UUID** — UUID of the issue, book volume or supplement containing the page. | No |
| `pageIndex` | page | `part/detail`<br>`[@type="pageIndex"]`<br>`/number` | **integer** — Position within the containing document, starting at **1**. | No |
| `representative` | page | `genre` = `reprePage` when true,<br>otherwise `page` | **boolean** — Marks the page representing its document, usually a title page. | No |
| `pageNumber` | page | `part/detail`<br>`[@type="pageNumber"]`<br>`/number` and<br>`part/extent/start` | **Text** — Printed or inferred page number; brackets such as `[12]` indicate an inferred number. | No |
| `pageType` | page | `genre@type`;<br>also `part@type`<br>on the page-number part | **Label** — Page label, e.g. `titlePage`, `tableOfContents`, `normalPage`, `frontCover`, `backCover`. | No |
| `side` | page | `note` | **Label** — `left`, `right` or `singlePage`; supplied by the context page-type engine. | No |
| `startsDocument` | page | JSON only | **Boolean** — `val: true` starts a bottom-level document, e.g. a periodical issue. | No |
| `imageDim` | page | JSON only | **Dimensions** — Image dimensions: `width` and `height`. | No |
| `altoDim` | page | JSON only | **Dimensions** — ALTO dimensions: `width` and `height`. | No |

## How JSON stores values

Every record and value has a UUID `id`. Unknown field names are rejected when JSON is supplied as input; they are
not silently ignored. Record relationships come from `parent_id`, not their position in `elements`. Pages retain
the scan order through `batch_index`; other records can appear between them.

The table shapes have these exact members:

- **Text**: `text` (string), `confidence` (number from 0 to 1), `lang` (language code or `null`), `id` (UUID),
  optional `annotated` (boolean). Most descriptive fields are **Text[]**, even for a single reading.
- **Title**: all Text members **plus `translated`** (boolean or `null`). `true` means a parallel title printed in
  another language; `false` means the main title; `null` means unknown. It does not say that the whole work is a
  translation. Applies only to the Title fields marked in the tables, including subtitles and series names.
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
- **Group[]**: objects with `id`, `type`, `members`; see [Grouping and MODS export](#grouping-and-mods-export).
  These are containers of value/group IDs, not readings with a confidence.

`id`, `parent_id`, `batch_id`, record `type`, `hierarchy`, indices and `representative` are plain values, not wrapped
objects. Missing values are normally `null`; `annotated` is omitted when unset. Extra Title/Agent members can be
returned as `null` when their type or translation status is unknown, including with non-VLM engines. The VLM-only
marks describe automatic recognition of these extra properties, not whether their keys can appear.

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

Only explicit `annotated: true` protects externally supplied page numbers, page types and document starts (see
[[Preparing input]]). Missing, `null` or `false` does not. The flag marks an externally authoritative value,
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

## Grouping and MODS export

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
- `agent`: one name with its terms of address, life dates, description, affiliation or e-mail.
- `series`: one series, its titles, ISSNs and editors.
- `seriesTitleInfo`: one series title in one language, with its number and part name; nested in `series`.
- `reviewedWork`: one reviewed work's title, author and imprint.
- `pageRange`: one run's printed page endpoints and/or resolved scan endpoints.

A member belongs to at most one group, and a group may itself belong to at most one parent group. Grouping adds
precision; it is not required for a valid record. A copyright date, for example, has no dedicated group type.

Three export details matter when comparing JSON with MODS:

- **Opening-page and TOC readings:** MODS normally uses the opening-page value when one exists and retains the TOC
  reading in its provenance. Otherwise it uses the TOC reading. Parallel TOC titles and synopses in another language
  can be exported separately. For names, the opening-page preference is by role. JSON retains both sources.
- **Publisher/printer statements:** when a phrase such as “nákladem vlastním” and the resolved name share a group,
  MODS writes the phrase as the publication/manufacture agent's name. The resolved name goes into a `note` beginning
  `Skutečný nakladatel:` or `Skutečný tiskař:`. Without a phrase, the name itself is exported as the agent.
- **Names and classifications:** name roles use `role/roleTerm` with `type="code"` and `authority="marcrelator"`.
  Main names can carry `name@type`, but the current series-editor export omits it. A parallel title uses
  `titleInfo@type="translated"`; a known language uses `lang` on supported containers.

MODS does not reproduce the parent hierarchy; use JSON `parent_id` for that. Records with exported readings or
classifications also contain an `extension[@type="metakatProvenance"]`: the value's confidence, extraction or
classification source, and available evidence (page, image region and ALTO IDs). The extension uses the namespace
`https://github.com/DCGM/MetaKat/ns/provenance/1.0`; systems needing only ordinary MODS can ignore it.

## Batch and processing information

At the top of `metakat.json`, `batch_id` identifies the scan batch, `application` identifies the software, and
`engine` identifies the chosen engine when known. Both identity objects have `name` and `version`;
`engine` and its `version` can be `null`. `elements` contains all the records described above.

The evidence fields are maps keyed by UUID strings:

- `page_to_image_mapping`, `page_to_alto_mapping`, `page_to_xml_mapping`: page ID → source filename. PAGE XML is
  present when available; ALTO is the OCR source used by the engines.
- `detection_to_page_mapping`: extracted-value ID → page ID.
- `detection_to_bbox`: extracted-value ID → `[x, y, width, height]`. `bbox_coordinates` fixes `unit: "px"`,
  `origin: "top-left"`, `format: "xywh"`, `reference: "image"`: pixels of that page's image.
- `detection_to_alto`: extracted-value ID → `blocks`, `lines`, `words`, containing the source ALTO IDs in reading
  order. These correspond to `TextBlock/@ID`, `TextLine/@ID` and `String/@ID`. IDs are local to the page's ALTO file;
  a detection has an entry only when the OCR provides at least one ID. Empty levels are `[]`.

VLM runs can also include `vlm_processing_reports`: the calls made, affected elements, model, prompt/schema
references, image sizes, attempts, timings, tokens and cost. Reports are omitted when unavailable. An unknown
`cost.amount` is `null`, not zero. These reports stay in JSON, separately from per-value provenance in MODS.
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
    "version": "v1.7.0"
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
