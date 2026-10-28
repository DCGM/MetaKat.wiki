Complete tables of contents of books, each annotated with its full hierarchy and printed text.

**Annotation guide:** [[DL - knihy - obsahy - VLM]] · **Status:** being annotated · **Overview:** [[Datasets]]

## What it is about

A book's table of contents (TOC) is a map of its internal structure: its parts, chapters and sections and the
pages they begin on. This dataset teaches and tests MetaKat in reading that map completely, so that the chapters can
then be found in the book and described.

A TOC often spans several pages. A sample therefore holds the whole TOC: consecutive scans are joined into one long
image and annotated together.

## What a sample holds

One sample is one complete TOC, described as an ordered list of its entries. Each entry records:

- **Place in the hierarchy**: its level, and whether it is a listed content unit or only a grouping heading.
- **Marker**: the complete printed designation ("Kapitola VIII.", "§ 1.") and its numbering component alone
  ("VIII").
- **Titles**: the title in each language it is printed in, with any explanatory synopsis of the chapter.
- **Page reference**: the printed destination reference as a whole, and parsed into single pages and explicit
  ranges.
- **Source scan**: which of the joined scans the entry begins on.
