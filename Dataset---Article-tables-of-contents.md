Complete tables of contents of journal issues and volumes, each annotated with its full hierarchy, authors and
printed text.

**Annotation guide:** [[DL - články - obsahy - VLM]] · **Status:** being annotated · **Overview:** [[Datasets]]

## What it is about

A journal's table of contents (TOC) lists the articles, reviews and other contributions of an issue or volume, often
grouped under section headings, with their authors and pages. It is the main key to the articles inside a scanned
periodical. This dataset teaches and tests MetaKat in reading such a TOC completely, as the starting point for
locating and describing the articles.

As with [[Dataset - Book tables of contents]], a TOC spanning several pages is one sample: its consecutive scans are
joined into one image.

## What a sample holds

One sample is one complete TOC, described as an ordered list of its entries. Each entry records the same structure
as a book TOC entry:

- **Place in the hierarchy**: its level, and whether it is a listed contribution or a grouping heading.
- **Marker**: the complete printed designation and its numbering component.
- **Titles**: the title in each language it is printed in.
- **Page reference**: as printed, and parsed into pages and ranges.
- **Source scan**: which of the joined scans the entry begins on.

and in addition:

- **Authors**: each person or body responsible for the entry, in printed order; "et al." phrases; authors given
  only by initials or a cipher.
- **Reviewed works**: for a review, the works it reviews.
