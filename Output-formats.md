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

## Bibliographic records: title, volume, issue, supplement

These records describe the work and its publication. A periodical's shared title and ISSN belong to `title`, its
volume number and year to `volume`, and its issue number and date to `issue`. A book's bibliographic description
belongs to `volume`; a multipart `title` holds the description shared across volumes. A publishing series is
recorded in the `series…` fields, separately from that parent hierarchy.

| JSON field | Used by | MODS | Meaning | VLM only? |
|---|---|---|---|---|
| `type` | all | `genre`;<br>a periodical supplement also has `genre@type=`<br>`"issue_supplement"` or `"volume_supplement"` | Record kind: `title`, `volume`, `issue`, `supplement`; supplement kind follows its parent. | No |
| `id` | all | `identifier[@type="uuid"]` | Record UUID; also the MODS filename. | No |
| `parent_id` | volume, issue, supplement | JSON only | UUID of the parent record; `null` for a root. | No |
| `hierarchy` | title, volume | JSON only | `monograph`, `multipart` or `periodical`; a `title` is multipart or periodical. | No |
| `title` | all | `titleInfo/title` | Title of the work, book, named issue or supplement. A periodical volume normally has only a number and year. | No |
| `subTitle` | all | `titleInfo/subTitle` | Subtitle. | No |
| `partNumber` | all | `titleInfo/partNumber` | Part, volume or issue designation. | No |
| `partName` | all | `titleInfo/partName` | Name of a part, such as a named book volume or special issue. | No |
| `author` | all | `name/namePart`;<br>role `aut` | Author. | No |
| `illustrator` | all | `name/namePart`;<br>role `ill` | Illustrator. | No |
| `photographer` | all | `name/namePart`;<br>role `pht` | Photographer; non-VLM extraction is available for books. | No |
| `translator` | all | `name/namePart`;<br>role `trl` | Translator; non-VLM extraction is available for books. | No |
| `editor` | all | `name/namePart`;<br>role `edt` | Editor. | No |
| `redaktor` | all | `name/namePart`;<br>role `edt` | Periodical editor; distinguished from `editor` in JSON. | No |
| `composer` | all | `name/namePart`;<br>role `cmp` | Composer. | Yes |
| `reviewer` | all | `name/namePart`;<br>role `rev` | Reviewer. | Yes |
| `issuingBody` | all | `name/namePart`;<br>role `isb` | Issuing organisation. | Yes |
| `contributor` | all | `name/namePart`;<br>role `ctb` | Contributor. | Yes |
| `other` | all | `name/namePart`;<br>role `oth` | Person or organisation in another role. | Yes |
| `termsOfAddress` | all | `name/namePart`<br>`[@type="termsOfAddress"]` | Academic title or rank, grouped with its name. | Yes |
| `affiliation` | all | `name/affiliation` | Institution or description printed with a name, grouped with that name. | Yes |
| `etal` | all | `name/etal` | Phrase indicating additional unnamed agents, e.g. “a kol.”; a separate `name`. | Yes |
| `email` | all | JSON only | E-mail associated with a name. | — |
| `placeTerm` | all | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/place/placeTerm`<br>`[@type="text"]` | Place of publication. | No |
| `publisher` | all | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/agent/namePart` | Publisher; agent role `publisher`. See the statement rule below. | No |
| `publisherStatement` | all | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/agent/namePart` | Printed phrase standing for the publisher, e.g. “nákladem vlastním”. | Yes |
| `dateIssued` | all | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/dateIssued` | Publication date; on a periodical volume, its year or years. | No |
| `edition` | title, volume | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/edition` | Edition statement; non-VLM extraction is available for books. | No |
| `frequency` | title, supplement | `originInfo`<br>`[@eventType=`<br>`"publication"]`<br>`/frequency` | Frequency of a periodical or independently issued supplement. | Yes |
| `distributionPlaceTerm` | all | `originInfo`<br>`[@eventType=`<br>`"distribution"]`<br>`/place/placeTerm`<br>`[@type="text"]` | Place of distribution. | Yes |
| `distributor` | all | `originInfo`<br>`[@eventType=`<br>`"distribution"]`<br>`/agent/namePart` | Distributor; agent role `distributor`. | Yes |
| `distributionDate` | all | `originInfo`<br>`[@eventType=`<br>`"distribution"]`<br>`/dateOther`<br>`[@type="distribution"]` | Distribution date. | Yes |
| `manufacturePlaceTerm` | all | `originInfo`<br>`[@eventType=`<br>`"manufacture"]`<br>`/place/placeTerm`<br>`[@type="text"]` | Place of printing. | No |
| `manufacturePublisher` | all | `originInfo`<br>`[@eventType=`<br>`"manufacture"]`<br>`/agent/namePart` | Printer; agent role `manufacturer`. See the statement rule below. | No |
| `manufacturePublisherStatement` | all | `originInfo`<br>`[@eventType=`<br>`"manufacture"]`<br>`/agent/namePart` | Printed phrase standing for the printer. | Yes |
| `manufactureDate` | all | `originInfo`<br>`[@eventType=`<br>`"manufacture"]`<br>`/dateOther`<br>`[@type="manufacture"]` | Printing date. | Yes |
| `copyrightDate` | all | `originInfo`<br>`[@eventType="copyright"]`<br>`/copyrightDate` | Copyright date printed in the document. | Yes |
| `language` | all | `language/languageTerm`<br>`[@type="code"]`<br>`[@authority="iso639-2b"]` | Language or languages of the document. | Yes |
| `originalLanguage` | all | `language`<br>`[@objectPart=`<br>`"translation"]`<br>`/languageTerm`<br>`[@type="code"]`<br>`[@authority="iso639-2b"]` | Language or languages the document was translated from. | Yes |
| `form` | all | `physicalDescription/form`<br>`[@authority="marcform"]` | Physical form; the currently defined value is `print`. | — |
| `illustrativeContent` | volume, supplement | `physicalDescription/note`<br>`[@type="physical `<br>`details"]` | Printed statement about illustrations, maps, etc.; book VLM engine. | Yes |
| `statementOfResponsibility` | all | `note`<br>`[@type="statement of `<br>`responsibility"]` | Responsibility statement transcribed as printed. | Yes |
| `seriesName` | volume | `relatedItem`<br>`[@type="series"]`<br>`/titleInfo/title` | Publishing-series title, distinct from the parent work. | No |
| `seriesPartNumber` | volume | `relatedItem`<br>`[@type="series"]`<br>`/titleInfo/partNumber` | Number within the series. | No |
| `seriesPartName` | volume | `relatedItem`<br>`[@type="series"]`<br>`/titleInfo/partName` | Series part name. | Yes |
| `seriesIssn` | volume | `relatedItem`<br>`[@type="series"]`<br>`/identifier`<br>`[@type="issn"]` | ISSN of the publishing series. | Yes |
| `seriesEditor` | volume | `relatedItem`<br>`[@type="series"]/name`<br>`/namePart`;<br>role `edt` | Editor of the publishing series. | Yes |
| `seriesEditorTermsOfAddress` | volume | JSON only | Series editor’s academic title or rank. | Yes |
| `seriesEditorAffiliation` | volume | JSON only | Series editor’s affiliation. | Yes |
| `isbn` | all | `identifier[@type="isbn"]` | ISBN as printed, including qualifiers; a multipart set’s ISBN belongs to its `title`. | Yes |
| `issn` | title | `identifier[@type="issn"]` | ISSN of the periodical; a series’ ISSN is `seriesIssn`. | Yes |
| `groups` | all | Shared MODS<br>container | Links values that belong to one title, imprint, name or series. | No |

## Internal parts: chapter, article

An internal part has two possible sources: its own opening page and the TOC entry pointing to it. Unsuffixed text
fields hold readings from the **opening page**; fields ending in **`TocPage`** hold readings from the **TOC**. JSON
keeps both. Current engines extract book chapters; article/review fields are included below so the supported format
is explicit, but article extraction is not yet implemented.

| JSON field | Used by | MODS | Meaning | VLM only? |
|---|---|---|---|---|
| `type` | all | `genre` | `chapter` or `article`. | No |
| `id` | all | `identifier[@type="uuid"]` | Record UUID; also the MODS filename. | No |
| `parent_id` | all | JSON only | Containing volume or issue, or parent chapter for a nested part. | No |
| `pageIndexStart` | all | `part[@type="pageIndex"]`<br>`/extent/start` | Resolved start scan of each run; 1-based within its document. | No |
| `pageIndexEnd` | all | `part[@type="pageIndex"]`<br>`/extent/end` | Resolved or inferred end scan of each run. | No |
| `title` | all | `titleInfo/title` | Title read on the part’s own opening page. | No |
| `subTitle` | all | `titleInfo/subTitle` | Subtitle on the opening page; may be an article’s introductory summary. | — |
| `partNumber` | all | `titleInfo/partNumber` | Chapter/part number on the opening page. | — |
| `author` | all | `name/namePart`;<br>role `aut` | Author, read on the opening page. | — |
| `illustrator` | all | `name/namePart`;<br>role `ill` | Illustrator, read on the opening page. | — |
| `photographer` | all | `name/namePart`;<br>role `pht` | Photographer, read on the opening page. | — |
| `translator` | all | `name/namePart`;<br>role `trl` | Translator, read on the opening page. | — |
| `editor` | all | `name/namePart`;<br>role `edt` | Editor, read on the opening page. | — |
| `redaktor` | all | `name/namePart`;<br>role `edt` | Periodical editor, read on the opening page. | — |
| `composer` | all | `name/namePart`;<br>role `cmp` | Composer, read on the opening page. | — |
| `reviewer` | all | `name/namePart`;<br>role `rev` | Reviewer, read on the opening page. | — |
| `issuingBody` | all | `name/namePart`;<br>role `isb` | Issuing organisation, read on the opening page. | — |
| `contributor` | all | `name/namePart`;<br>role `ctb` | Contributor, read on the opening page. | — |
| `other` | all | `name/namePart`;<br>role `oth` | Agent in another role, read on the opening page. | — |
| `termsOfAddress` | all | `name/namePart`<br>`[@type="termsOfAddress"]` | Opening-page agent’s academic title or rank. | — |
| `affiliation` | all | `name/affiliation` | Opening-page agent’s affiliation. | — |
| `etal` | all | `name/etal` | Opening-page phrase indicating further unnamed agents. | — |
| `email` | all | JSON only | E-mail associated with an agent. | — |
| `articleGenre` | article | `genre@type` (with `genre` = `article`) | `review`, `interview`, `cover` or `tableOfContents`. | — |
| `dateIssued` | article | Provenance<br>extension only | Date read on the article’s page; no `originInfo` is written for an internal part. | — |
| `language` | all | `language/languageTerm`<br>`[@type="code"]`<br>`[@authority="iso639-2b"]` | Language or languages of the part. | — |
| `abstract` | all | `abstract` | Abstract on the opening page. | — |
| `keywords` | all | `subject/topic` | Keywords printed with the part. | — |
| `reviewedWorkTitle` | article (review) | `relatedItem`<br>`[@type="reviewOf"]`<br>`/titleInfo/title` | Title of the reviewed work. | — |
| `reviewedWorkAuthor` | article (review) | `relatedItem`<br>`[@type="reviewOf"]/name`<br>`/namePart`;<br>role `aut` | Author of the reviewed work. | — |
| `reviewedWorkImprint` | article (review) | `relatedItem`<br>`[@type="reviewOf"]`<br>`/originInfo/publisher` | Reviewed work’s place, publisher and date as one printed string. | — |
| `pageIndexTocPage` | all | JSON only | Scan carrying the TOC entry; 1-based within its document. | No |
| `entryKindTocPage` | all | JSON only | TOC entry kind: `heading` grouping entries below it, or `item`. | Yes |
| `titleTocPage` | all | `titleInfo/title` | Title read in the TOC entry. | No |
| `subTitleTocPage` | all | `titleInfo/subTitle` | Subtitle in the TOC entry. | No |
| `partNumberTocPage` | all | `titleInfo/partNumber` | Chapter/part number in the TOC. | No |
| `designationTocPage` | all | JSON only | Whole printed TOC marker, e.g. “Kapitola VIII.”; separate from its number. | Yes |
| `authorTocPage` | all | `name/namePart`;<br>role `aut` | Author, read in the TOC entry. | Yes |
| `illustratorTocPage` | all | `name/namePart`;<br>role `ill` | Illustrator, read in the TOC entry. | Yes |
| `photographerTocPage` | all | `name/namePart`;<br>role `pht` | Photographer, read in the TOC entry. | Yes |
| `translatorTocPage` | all | `name/namePart`;<br>role `trl` | Translator, read in the TOC entry. | Yes |
| `editorTocPage` | all | `name/namePart`;<br>role `edt` | Editor, read in the TOC entry. | Yes |
| `composerTocPage` | all | `name/namePart`;<br>role `cmp` | Composer, read in the TOC entry. | Yes |
| `reviewerTocPage` | all | `name/namePart`;<br>role `rev` | Reviewer, read in the TOC entry. | Yes |
| `issuingBodyTocPage` | all | `name/namePart`;<br>role `isb` | Issuing organisation, read in the TOC entry. | Yes |
| `contributorTocPage` | all | `name/namePart`;<br>role `ctb` | Contributor, read in the TOC entry. | Yes |
| `otherTocPage` | all | `name/namePart`;<br>role `oth` | Agent in another role, read in the TOC entry. | Yes |
| `termsOfAddressTocPage` | all | `name/namePart`<br>`[@type="termsOfAddress"]` | TOC agent’s academic title or rank. | Yes |
| `affiliationTocPage` | all | `name/affiliation` | TOC agent’s affiliation. | Yes |
| `etalTocPage` | all | `name/etal` | TOC phrase indicating further unnamed agents. | Yes |
| `abstractTocPage` | all | `abstract` | Synopsis printed with the TOC entry. | Yes |
| `pageReferenceTocPage` | all | JSON only | Unparsed reference as printed in the TOC, e.g. “125., 138., 286”. | No |
| `pageNumberStartTocPage` | all | `part[@type="pageNumber"]`<br>`/extent/start` | Start of each printed page reference or range in the TOC. | No |
| `pageNumberEndTocPage` | all | `part[@type="pageNumber"]`<br>`/extent/end` | End of each printed range in the TOC. | No |
| `groups` | all | Shared MODS<br>container | Links title readings, agents and page ranges. | No |

## Pages

There is one page record per input image. Its printed page number, position in the scan, page type and document
boundary are separate facts. A title page need not begin a new document, and a document can begin without one.

| JSON field | Used by | MODS | Meaning | VLM only? |
|---|---|---|---|---|
| `type` | page | `genre` = `page` or `reprePage` | Always `page` in JSON; MODS also reflects `representative`. | No |
| `id` | page | `identifier[@type="uuid"]` | Page UUID; also the MODS filename. | No |
| `batch_id` | page | JSON only | UUID of the processed batch. | No |
| `batch_index` | page | JSON only | Position among all images in the batch, starting at **0**. | No |
| `parent_id` | page | JSON only | UUID of the issue, book volume or supplement containing the page. | No |
| `pageIndex` | page | `part/detail`<br>`[@type="pageIndex"]`<br>`/number` | Position within the containing document, starting at **1**. | No |
| `representative` | page | `genre` = `reprePage` when true,<br>otherwise `page` | Marks the page representing its document, usually a title page. | No |
| `pageNumber` | page | `part/detail`<br>`[@type="pageNumber"]`<br>`/number` and<br>`part/extent/start` | Printed or inferred page number; brackets such as `[12]` indicate an inferred number. | No |
| `pageType` | page | `genre@type`;<br>also `part@type`<br>on the page-number part | Page label, e.g. `titlePage`, `tableOfContents`, `normalPage`, `frontCover`, `backCover`. | No |
| `side` | page | `note` | `left`, `right` or `singlePage`; supplied by the context page-type engine. | No |
| `startsDocument` | page | JSON only | `val: true` starts a bottom-level document, e.g. a periodical issue. | No |
| `imageDim` | page | JSON only | Image dimensions: `width` and `height`. | No |
| `altoDim` | page | JSON only | ALTO dimensions: `width` and `height`. | No |

## How JSON stores values

Most descriptive fields are **lists of value objects**, even when there is only one reading. For example, the
`title` field on a volume might contain:

```json
{
  "title": [
    {"text": "Kytice", "confidence": 0.94, "lang": "cze", "id": "f3b9e87a-3691-4944-bc1b-b0132f2275a7"}
  ]
}
```

The text is at `elements[n].title[0].text`. `confidence` ranges from 0 to 1; `lang` is the reading's language when
known; `id` identifies that reading and links it to its source page and region. Missing fields are normally `null`.
`language` describes the document's language, whereas a value's `lang` describes the language of that particular
reading. Languages use ISO 639-2/B codes such as `cze`, `ger` and `eng`.

Page fields `pageNumber`, `pageType`, `side` and `startsDocument` are single objects, as are `form`, `articleGenre`
and `entryKindTocPage`. Labels use `text`; the boolean `startsDocument` uses **`val`**, with confidence in that
selected true/false decision. Titles can additionally carry `translated` (a parallel title); names can carry `type`
(`personal`, `corporate`, `conference`, `family`). These enrichments are supplied by VLM engines when known.
Optional `annotated: true` protects externally supplied page numbers, page types and document starts.

Record IDs, parent links, positions and the `representative` flag are plain values.
`pageIndexStart`/`pageIndexEnd` instead hold lists of `[pageIndex, entry_id]` pairs. The index is **1-based within the
containing document**, and the UUID identifies the range entry, not the page. Several pairs allow discontinuous
runs; a missing alignment stays unset.

## Grouping and MODS export

`groups` links values that were read together: one title, imprint, person or series. A group has `id`, `type` and
`members`; members are value IDs or nested group IDs on the same record. This preserves, for example, which place,
publisher and date belong to one imprint. The exporter writes a group into one corresponding MODS container;
ungrouped values get separate containers. A `pageRange` group pairs a run's start and end. MODS writes an end only
when grouped with a start. All MODS page-range extents use `unit="pages"`.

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
`engine` identifies the chosen engine when known. `elements` contains all the records described above.

The remaining fields connect readings to their evidence: `detection_to_page_mapping` maps a value ID to its page;
`detection_to_bbox` gives its `[x, y, width, height]` region; `detection_to_alto` gives source block, line and word IDs.
`bbox_coordinates` specifies image pixels measured from the top-left corner. `page_to_image_mapping`,
`page_to_alto_mapping` and `page_to_xml_mapping` link page IDs to their source files.

VLM runs can also include `vlm_processing_reports`: the calls made, affected elements, model, prompt/schema
references, image sizes, attempts, timings, tokens and cost. An unknown cost is `null`, not zero. These reports stay
in JSON and are separate from the per-value provenance in MODS. See [[MetaKatIO reference]] for the detailed JSON
reference.
