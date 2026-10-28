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
integrating MetaKat should read. **MODS** is the same description as standard library records, ready for systems that
import MODS.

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

Every extracted value is an object with the `text`, its `confidence` (0 to 1) and an `id`. Through the `id`, the
mappings at the end of the file say on which page the value was found, where on the page (a box in image pixels) and
which ALTO blocks, lines and words it was read from. Values that belong together, such as the place, publisher and
date of one imprint, are tied by `groups`.

## MODS records

Every element is also written as a MODS 3.8 record, `mods/<uuid>.xml`, named by the element's `id`. Each record is
valid against the Library of Congress schema, and its elements follow the order of the NDK metadata tables (DMF).

A record describes one unit only. How the units nest is not written into MODS: that stays in the MetaKat JSON, and a
record names its unit by `<identifier type="uuid">`, the same `id` as in the JSON.

| MetaKat | MODS |
|---|---|
| element type | `<genre>`; for an article its genre (review, …) as `genre@type` |
| title, subtitle, part number and name | `<titleInfo>` |
| authors, illustrators, photographers, translators, editors | `<name>` with a MARC relator role (`aut`, `ill`, `pht`, `trl`, `edt`) |
| affiliation | `<name><affiliation>` |
| publisher, place, date of publication, edition, frequency | `<originInfo eventType="publication">` |
| copyright date | `<originInfo eventType="copyright">` |
| printer, place and date of printing | `<originInfo eventType="manufacture">` |
| series | `<relatedItem type="series">` |
| statement of responsibility | `<note type="statement of responsibility">` |
| language, physical form | `<language>`, `<physicalDescription><form>` |
| abstract, keywords of a chapter or article | `<abstract>`, `<subject><topic>` |
| reviewed work | `<relatedItem type="reviewOf">` |
| page runs of a chapter or article | `<part type="pageIndex">`, `<part type="pageNumber">` |
| page | page type as `part@type` and `genre@type`, `<detail type="pageNumber">`, `<detail type="pageIndex">`, side as `<note>`; `<genre>` is `reprePage` for the page representing its unit, otherwise `page` |

Values tied by a group in the JSON are written into one MODS container, for example one `<originInfo>` with its place,
publisher and date. A value outside any group gets a container of its own.

### Provenance

Each record ends with `<extension type="metakatProvenance">`, which says, for every value written into the record,
where it came from. It uses MetaKat's own namespace, `https://github.com/DCGM/MetaKat/ns/provenance/1.0`, and follows
the structure of a PREMIS event. For each value it gives:

- which MODS element holds the value;
- whether the value was read from the page (`extract`) or chosen by a classifier (`classify`);
- the value as observed and its confidence;
- the evidence: the page (as `urn:uuid:` of the page), the region on the page image (`pixel:x,y,w,h`), and the IDs of
  the ALTO elements it was read from;
- the sources: MetaKat itself and the engine that ran, each with name and version.

A system that does not need the provenance can ignore the extension; the rest of the record is plain MODS.
