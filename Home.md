MetaKat reads digitized books and periodicals and describes them: it finds where each document begins and
ends, what every page is, what is printed on the title pages, and how the table of contents maps onto the
pages. Its output is structured, catalog-ready metadata, so that people describing a scanned collection
can check and correct a proposal instead of typing everything by hand.

## What MetaKat is

Digitization produces long, ordered runs of page images, usually with OCR text in ALTO XML beside them.
Turning such a run into catalog records is mostly manual work: someone has to page through the scans,
mark where each volume or issue starts, assign page numbers and page types, copy the title, authors,
publisher and dates from the title page, and transcribe the table of contents.

MetaKat does this first pass automatically. You give it a **batch**: the page images of one scanning run, in
order, with their ALTO files. A batch may contain several documents, for example a bound year of a journal
holding many issues, or several volumes of a multipart work. MetaKat:

- splits the batch into its individual documents (books, periodical issues);
- describes every document and links it to the larger work it belongs to: a periodical title and its
  volume, or the shared title of a multipart monograph;
- describes the parts inside a document, such as the chapters of a book.

Every value MetaKat produces, such as a title, an author or a page number, comes with two pieces of
information. A **confidence** says how sure MetaKat is about the value. A **source** says on which page it was
found and exactly which printed words it was read from. A cataloguer can therefore check any value against the
scan, and tell values read directly from the page from those MetaKat inferred.

## What it recognizes

MetaKat works in stages. Each stage builds on the results of the one before it:

```mermaid
flowchart LR
    Batch[Ordered page images + OCR] --> Numbers[Page numbers]
    Numbers --> Types[Page types and document boundaries]
    Types --> Biblio[Bibliographic metadata]
    Biblio --> TOC[Table of contents and chapters]
    TOC --> Out[Described documents]
```

1. **Page numbers.** MetaKat reads the page number printed on each page and works out the pagination of
   the whole document, including pages that carry no number. A number MetaKat supplies follows the NDK
   pagination notation a cataloguer would use, for example:
   - a page whose number is missing within a running sequence (between 11 and 13) gets its ordinary number,
     `12`, without brackets;
   - when the first printed number is 5, the four pages before it get the numbers they would have had, in
     brackets: `[1]` to `[4]`;
   - unnumbered pages before page 1 get letter labels in brackets: `[1a]`, `[1b]`, …;
   - extra unnumbered leaves inserted between two numbered pages take the number before them with a letter
     suffix: after page 12, `[12a]`, `[12b]`, ….

   Supplied numbers carry a lower confidence than printed ones, so they stand out for review.
2. **Page types and document boundaries.** Each page gets a type from the NDK description rules: title
   page, table of contents, cover, blank, index, normal page and so on, plus its side (left, right or single)
   where possible. From the types, MetaKat decides where one document ends and the next begins.
3. **Bibliographic metadata.** From a document's title pages, MetaKat reads the title and subtitle, part
   number and name, authors and other contributors with their roles, publisher, place and date of
   publication, edition, series, and for periodicals the volume and issue numbering. It then assembles the
   hierarchy: a periodical title with its volumes and issues, or a multipart work with its parts.
4. **Table of contents and chapters.** MetaKat reads the table of contents, finds the page each entry points
   to, and checks the entry against the heading actually printed there. The result is the document's
   chapter structure with page ranges. This currently covers book chapters; journal articles and reviews,
   whose first pages are richer title pages of their own, are being added within the same stage.

## Using existing catalog data

MetaKat does not have to start from nothing. Two kinds of existing information can be sent with a batch:

- **ProArc data.** When a batch is prepared in [ProArc](https://github.com/proarc/proarc), its exported
  catalog record (`packageInfo.json`) can be supplied. MetaKat compares what it reads on the pages with the
  catalog record and uses it to complete or confirm the description.
- **Values that are already known.** Page numbers or page types that a person has already checked can be
  passed in and marked as annotated. MetaKat keeps them as they are and builds the rest of the description
  around them.

## What you get back

For each batch, MetaKat returns:

- **MetaKat JSON**: one file describing the whole batch, with every page, every document, the hierarchy
  connecting them, and the confidence and origin of each value. This is the complete result, meant to be
  read by other software.
- **MODS records**: one MODS 3.8 record for every title, volume, issue, chapter and page, following the NDK
  (Czech National Digital Library) metadata rules, ready to be imported into library systems.

## How MetaKat is used

MetaKat runs as a web service. A client application, or a script, sends the batch to the MetaKat API,
waits until processing finishes, and downloads the result. Using it requires an API key. The service and
its API documentation are at <https://metakat.smart.lib.cas.cz/docs>.

The rest of this wiki is organized by what you want to do:

| Section | For whom |
|---|---|
| **[[User guide]]** | Anyone sending batches to MetaKat or integrating it into another product: what to send, how to send it, what comes back. |
| **Deployment guide** | Administrators running their own MetaKat service. |
| **Technical description** | Readers who want to know how each stage works inside. |
| **[[Datasets]]** | The annotated data MetaKat is trained and evaluated on. |
| **[[Publications]]** | Papers connected to the project. |
| **[[Annotation instructions]]** | Annotators working on the MetaKat datasets in Label Studio. |

The source code is at <https://github.com/DCGM/MetaKat>.
