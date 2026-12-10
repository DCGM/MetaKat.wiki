MetaKat learns from, and is evaluated on, pages annotated by people. Each dataset covers one kind of page and one
kind of information: the bibliographic data on a title page, the structure of a table of contents, or the headings on
the pages a table of contents points to.

## Datasets in preparation

Each page below describes what the dataset is about and what a sample holds; how to annotate it is in the linked
annotation guide, where there is one. The datasets being prepared:

| Dataset | One sample | Used by | Annotation guide |
|---|---|---|---|
| [[Dataset - Page types]] | A page with its page type, kept inside its document | Page types and document boundaries | — |
| [[Dataset - Book title pages]] | A title page of a book, with its bibliographic data | Bibliographic metadata | [[DL - knihy - titulky - VLM]] |
| [[Dataset - Periodical title pages]] | The first page of a periodical issue, or the title page of a volume or annual publication | Bibliographic metadata | [[DL - perio - titulky - VLM]] |
| [[Dataset - Article title pages]] | The first page of a journal article or review, with the metadata of each item on it | Articles and reviews | [[DL - články - titulky - VLM]] |
| [[Dataset - Book tables of contents]] | The complete table of contents of a book | Table of contents | [[DL - knihy - obsahy - VLM]] |
| [[Dataset - Article tables of contents]] | The complete table of contents of a journal issue or volume | Table of contents | [[DL - články - obsahy - VLM]] |
| [[Dataset - Book chapters]] | A page on which a chapter or section of a book begins, with its headings | Table of contents and chapters | [[DL - knihy - kapitoly - VLM]] |

## Published datasets

The datasets published so far:

| Dataset | Contents | Where |
|---|---|---|
| BiblioPage | 2,118 scanned book title pages from 14 Czech libraries (1485 to the 21st century), with 16 bibliographic attributes and their positions on the page | [Zenodo](https://zenodo.org/records/15683417), [evaluation scripts](https://github.com/DCGM/biblio-dataset), paper in [[Publications]] |

## How the datasets are made

Pages come from Czech digital libraries and, for journal articles, also from journal websites. They are sampled
across many publishers, periods and layouts, so that a dataset reflects the variety of real collections rather than
one typographic style.

Annotators do not start from an empty form. A vision-language model first reads each page and proposes the
annotation as JSON; the annotator checks it against the page image and corrects it in
[Label Studio](https://label-studio.semant.cz). The page image always decides: the OCR text and the highlighted
regions shown beside it are only aids. Submitting a task confirms that the whole sample has been checked, whether or
not anything had to change, and the changes are recorded automatically.

An annotator can flag a sample instead of, or in addition to, correcting it:

- `unsure`: corrected, but a value needs a second look;
- `reprocess`: the proposal is too confused to correct by hand and should be produced again;
- `unusable`: not a valid sample for the dataset, or unreadable; it is excluded.

All datasets record values **as printed**: in the spelling, case and inflection of the page, without normalizing
them to catalog form.
