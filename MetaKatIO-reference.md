The MetaKat JSON (`metakat.json` in the result, and the `metakat_json` you may supply as input) field by field.
For what the result contains in general, see [[Output formats]].

## Conventions

- **Identifiers** are UUIDs. Every element, and every value, has its own `id`.
- **Missing values** are written as `null`. The example below leaves `null` fields out for brevity.
- **Unknown fields are an error.** A supplied MetaKat JSON with a field the format does not define is rejected.
- **Languages** are ISO 639-2/B codes (`cze`, `ger`, `eng`, …).
- **Element order.** `elements` holds the pages in batch order; the other elements are listed alongside them. The
  hierarchy is given by `parent_id`, never by position in the list.

## Top level

| Field | Type | Meaning |
|---|---|---|
| `batch_id` | UUID | Identifier of the processed batch. |
| `application` | object | The software that produced the file: `name` (`MetaKat`) and `version`. |
| `engine` | object or null | The engine the job ran: `name` and `version`. |
| `elements` | list | Every unit of the batch: titles, volumes, issues, supplements, pages, chapters, articles. |
| `detection_to_page_mapping` | map | Value `id` → `id` of the page the value was read on. |
| `page_to_image_mapping` | map | Page `id` → name of the page's image. |
| `page_to_alto_mapping` | map | Page `id` → name of the page's ALTO file. |
| `page_to_xml_mapping` | map | Page `id` → name of the page's PAGE XML file, when one was supplied. |
| `bbox_coordinates` | object | How the boxes in `detection_to_bbox` are to be read; always pixels of the page image, origin top-left, `[x, y, width, height]`. |
| `detection_to_bbox` | map | Value `id` → box of the value on its page. |
| `detection_to_alto` | map | Value `id` → the ALTO elements it was read from: `blocks` (`TextBlock/@ID`), `lines` (`TextLine/@ID`), `words` (`String/@ID`), each in reading order. Present only where the ALTO provides IDs. |

## Values

An **extracted value**, read as text from a page:

| Field | Meaning |
|---|---|
| `text` | The value as printed. |
| `confidence` | How sure the producer is, from 0 to 1. Confidences are meant for ranking and review, not as calibrated probabilities. |
| `lang` | Language of the text, when known. |
| `id` | Identifier of this value; the key into the mappings above and the member of a group. |
| `annotated` | Optional. `true` marks a value supplied from outside that must be preserved (see [[Preparing input]]). Written only when set. |

A **classified value** (`pageType`, `side`, `startsDocument`, `language`, `form`, `articleGenre`) has the same fields,
but `text` is a label from a fixed list (or a boolean for `startsDocument`), and it has no position on a page. An `id`
is generated when a supplied one has none.

Most fields hold a **list** of values, because a page can print several: two authors, a title in two languages. A
field holding at most one value per element (`pageNumber`, `pageType`, `side`, `startsDocument`, `form`,
`articleGenre`) holds a single value.

### Groups

`groups` on an element ties together values that make one statement:

```json
{"type": "originInfoPublication", "members": ["<id of place>", "<id of publisher>", "<id of date>"]}
```

| Group `type` | Members |
|---|---|
| `titleInfo` | title, subtitle, part number, part name of one title |
| `originInfoPublication` | place, publisher, date, edition of one imprint |
| `originInfoManufacture` | place, printer, date of one printer's statement |
| `agent` | one person or body: the name, affiliation, e-mail |
| `series` | name, part number, part name of one series |
| `reviewedWork` | title, author, imprint of one reviewed work |
| `pageRange` | the start and end of one run of pages of a chapter or article |

Members are value `id`s of the same element. Grouping adds precision but is never required: values outside any group
are each a statement of their own.

## Elements

### Page (`"type": "page"`)

| Field | Meaning |
|---|---|
| `id`, `batch_id` | The page, and its batch. |
| `batch_index` | Position of the page in the batch, from 0, in the order of the job's images. |
| `parent_id` | The issue or volume the page belongs to. |
| `pageIndex` | Position of the page within that issue or volume, from 1. |
| `representative` | `true` for the page representing its issue or volume, usually its title page. |
| `pageNumber` | The page number in NDK notation. A number not printed on the page is supplied as a cataloguer would: a gap in a running sequence as a plain number (`12`), missing numbers before the first printed one in brackets (`[1]`–`[4]` before page 5), unnumbered pages before page 1 as `[1a]`, `[1b]`, and inserted leaves with a letter suffix (`[12a]`). Supplied numbers have a lower confidence and no position. |
| `pageType` | The page type, a word of the NDK description rules: `titlePage`, `tableOfContents`, `normalPage`, `frontCover`, `blank`, … (the full list is on [[Dataset - Page types]]). |
| `side` | `left`, `right` or `singlePage`. |
| `startsDocument` | Whether a new document (a book, an issue) begins on this page. `null` where not decided, including the first page. |
| `imageDim`, `altoDim` | `width` and `height` of the image and of the ALTO page. |

### Title, volume, issue, supplement

The four bibliographic levels share one set of fields. Not every field is meaningful at every level: a periodical
volume rarely has more than a number and a date, and `frequency` belongs to a periodical title.

| Field | Meaning |
|---|---|
| `type` | `title`, `volume`, `issue` or `supplement`. |
| `id`, `parent_id` | The element, and the element above it. |
| `hierarchy` | What kind of work the element belongs to: `monograph`, `multipart` or `periodical`. A title is `multipart` or `periodical`. |
| `title`, `subTitle`, `partNumber`, `partName` | The title and the number and name of the part. For a volume or issue of a periodical, `partNumber` and `dateIssued` carry its number and date. |
| `author`, `illustrator`, `photographer`, `translator`, `editor`, `redaktor` | People and bodies by role. |
| `affiliation`, `email` | Institutions and e-mail addresses printed with the names. E-mail has no place in MODS. |
| `placeTerm`, `publisher`, `dateIssued`, `edition`, `frequency` | The imprint. |
| `manufacturePlaceTerm`, `manufacturePublisher`, `manufactureDate` | The printer's statement. |
| `copyrightDate` | Year of the © notice. |
| `language` | Languages of the text (classified). |
| `form` | Physical form (classified); currently `print`. |
| `statementOfResponsibility` | Statements naming who made the work, whole. |
| `seriesName`, `seriesPartNumber`, `seriesPartName` | The series. |
| `groups` | See [Groups](#groups). |

### Chapter, article

An internal part of a volume or issue. It is described from two places: its entry in the table of contents, and the
page on which it begins. Fields with the suffix `TocPage` were read in the table of contents; fields without it were
read on the part's own first page. The same title can therefore appear twice, and the two readings need not agree.

| Field | Meaning |
|---|---|
| `type` | `chapter` or `article`. |
| `id`, `parent_id` | The part, and the issue or volume containing it. |
| `title` / `titleTocPage`, `subTitle` / `subTitleTocPage` | The title and subtitle, from the first page / from the TOC. |
| `partNumber` / `partNumberTocPage` | The number of the part ("I.", "5."), from the first page / from the TOC. |
| `author` … `redaktor`, `affiliation`, `email` | As for the bibliographic levels. |
| `articleGenre` | For an article: `review`, `interview`, `cover`, `tableOfContents` (classified). |
| `dateIssued` | A date printed on the part's first page. |
| `language` | Languages of the text (classified). |
| `abstract`, `keywords` | Abstracts and keywords. |
| `reviewedWorkTitle`, `reviewedWorkAuthor`, `reviewedWorkImprint` | For a review: the reviewed work. |
| `pageNumberStartTocPage`, `pageNumberEndTocPage` | The printed page numbers given in the TOC entry. |
| `pageIndexStart`, `pageIndexEnd` | The pages the part occupies, as pairs `[pageIndex, id]`: the `pageIndex` of the page within the issue or volume (see Page), and an identifier of the pair itself. A part printed in several runs has several pairs. |
| `pageIndexTocPage` | The `pageIndex` of the page carrying the TOC entry. |
| `groups` | See [Groups](#groups). |

## Example

A one-volume book of three pages with one chapter, shortened:

```json
{
  "batch_id": "5a7c9f0e-1b2d-4e3f-8a9b-0c1d2e3f4a5b",
  "application": {
    "name": "MetaKat",
    "version": "1.0.0"
  },
  "engine": {
    "name": "chapter",
    "version": "v1.6.0"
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
          "id": "c1a2b3c4-d5e6-4f70-8a9b-1c2d3e4f5a6b"
        }
      ],
      "author": [
        {
          "text": "Jan Novák",
          "confidence": 0.93,
          "id": "c2a2b3c4-d5e6-4f70-8a9b-1c2d3e4f5a6b"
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
          ]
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
        "text": true,
        "confidence": 0.99,
        "id": "f1000000-0000-4000-8000-000000000001"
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
          "id": "9d000000-0000-4000-8000-000000000001"
        }
      ],
      "titleTocPage": [
        {
          "text": "Počátky osídlení",
          "confidence": 0.92,
          "lang": "cze",
          "id": "9d000000-0000-4000-8000-000000000002"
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
      "pageIndexTocPage": 2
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
