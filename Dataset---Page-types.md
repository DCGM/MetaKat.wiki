Pages of digitized books and periodicals, each annotated with its page type, together with the documents they come
from.

**Overview:** [[Datasets]]

## What it is about

MetaKat's page type stage assigns every page of a batch its type (title page, table of contents, cover, blank, normal
page, and so on) and uses the types to decide where one document ends and the next begins. A page's type often
depends on its neighbours: an end sheet is recognized by where it lies in the book as much as by how it looks. The
dataset therefore keeps each annotated page inside its document, so a classifier can see the pages around it.

The pages come from the Kramerius databases of Czech digital libraries. Only pages that have both a page image and its
OCR text are included. Besides the annotated pages, every page also carries the page type the library recorded for it
in Kramerius (the **DB page type**).

The annotated pages are split into a training set (**trn**) and a test set (**tst**) **by document**: no document has
pages in both. For a class with N annotated pages, half go to tst when N ≤ 200; when N > 200, about 100 go to tst (up
to about 120, as whole documents move) and the rest to trn. The tst pages of a class are spread over as many
documents as possible, at most 6 from one document. The trn set has 24,442 annotated pages from 13,146 documents, the
tst set 2,536 annotated pages from 2,103 documents.

## Statistics

| Page type | NDK | trn | tst | DB pages |
|---|---|---:|---:|---:|
| Abstract | logical part only | 1 | 1 | 147 |
| Advertisement | page type | 107 | 100 | 353,062 |
| Appendix | page type | 3 | 3 | 78 |
| BackCover | page type | 1,668 | 100 | 135,341 |
| BackEndPaper | page type | 43 | 42 | 4,774 |
| BackEndSheet | page type | 1,646 | 105 | 133,867 |
| Bibliography | page type | 23 | 23 | 1,154 |
| Blank | page type | 986 | 114 | 283,334 |
| CalibrationTable | no | 3,228 | 100 | 3,392 |
| Colophon | page type | 10 | 9 | 3 |
| Cover | page type | 106 | 101 | 9,898 |
| CustomInclude | no | 0 | 0 | 46 |
| Dedication | page type | 11 | 10 | 1,546 |
| Edge | page type | 1 | 1 | 4,149 |
| Errata | page type | 55 | 54 | 836 |
| FlyLeaf | page type | 1,219 | 101 | 21,344 |
| FragmentsOfBookbinding | no | 5 | 5 | 52 |
| FrontCover | page type | 1,688 | 100 | 137,513 |
| FrontEndPaper | page type | 13 | 13 | 4,919 |
| FrontEndSheet | page type | 277 | 101 | 137,628 |
| Frontispiece | page type | 52 | 52 | 384 |
| FrontJacket | page type | 1,361 | 101 | 20,655 |
| Illustration | page type | 221 | 101 | 153,239 |
| Impressum | page type | 23 | 23 | 266 |
| Imprimatur | page type | 14 | 14 | 149 |
| Index | page type | 845 | 103 | 282,718 |
| Jacket | page type | 429 | 103 | 156,517 |
| ListOfIllustrations | page type | 443 | 100 | 13,372 |
| ListOfMaps | page type | 60 | 60 | 576 |
| ListOfTables | page type | 56 | 55 | 1,280 |
| Map | page type | 1,335 | 100 | 47,159 |
| NormalPage | page type | 2,669 | 100 | 39,243,261 |
| Obituary | logical part only | 0 | 0 | 3 |
| Preface | page type | 12 | 12 | 2,371 |
| SheetMusic | page type | 952 | 100 | 89,410 |
| Spine | page type | 1,267 | 100 | 4,595 |
| Table | page type | 713 | 111 | 437,761 |
| TableOfContents | page type | 1,173 | 118 | 319,318 |
| TitlePage | page type | 1,727 | 100 | 945,060 |
| **total** | | 24,442 | 2,536 | 42,951,177 |

The columns:

- **Page type**: the classes of the page type classifier: the 38 classes of MetaKat's classifier and
  **Colophon**, added from the NDK digitization standards.
- **NDK**: whether the NDK standards (monographs 2.4, periodicals 8.7, table 1.2.2) list the class as a page type,
  only as a logical part (a unit of content rather than a kind of page), or not at all.
- **trn** and **tst**: the number of annotated pages of the class in the training and the test set. The split rule
  above is why most classes have about 100 tst pages, while scarce classes are split evenly. CustomInclude and
  Obituary have no annotated pages; every other class has pages in both sets.
- **DB pages**: the number of pages that the libraries recorded in Kramerius with this page type, over the whole
  collection of 45,550,469 pages, annotated or not. These types were not checked: on the annotated pages, the DB
  type differs from the annotated one for 7.7% of trn pages and 10.3% of tst pages. The column adds up to
  42,951,177; the remaining 2,599,292 pages have no type in the DB (2,598,830) or a type outside this list (462).

The DB column shows how unbalanced a real collection is: 86% of its pages are normal pages, while classes such
as Colophon or Abstract hardly occur. The annotated sets are balanced on purpose, so that rare classes can be learned
and measured.
