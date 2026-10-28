Pages on which a chapter or section of a book begins, each annotated with the headings printed there and linked to
the table-of-contents entries that point to it.

**Annotation guide:** [[DL - knihy - kapitoly - VLM]] · **Status:** being annotated · **Overview:** [[Datasets]]

## What it is about

A table of contents says where each chapter should begin; the book itself shows where it actually does, and how its
heading is printed there. The two can differ: a title may be shortened in the TOC, or a number printed only in the
heading. This dataset teaches and tests MetaKat in reading chapter
headings on their destination pages and in matching them to the TOC entries, so that each chapter is placed on the
right page with its title as printed in the text.

Each page comes with the entries of the book's TOC that point to it; the TOCs themselves are the subject of
[[Dataset - Book tables of contents]].

## What a sample holds

One sample is one destination page. For each TOC entry supplied with it, the sample records the heading as it
appears **on this page**:

- **Marker**: the complete designation printed with the heading ("Kapitola VIII.") and its numbering component
  ("VIII").
- **Titles**: the visible title, including its subtitle, in each language it is printed in.

The entry's place in the TOC is kept unchanged from the source TOC: its level, whether it is an item or a grouping
heading, and the TOC scan it comes from. The sample therefore joins the two views of one chapter, the TOC entry and
the printed heading.
