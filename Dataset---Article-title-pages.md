First pages of journal articles and reviews, each annotated with the metadata of every article or review that begins
on the page.

**Annotation guide:** [[DL - články - titulky - VLM]] · **Status:** being annotated · **Overview:** [[Datasets]]

## What it is about

Inside a journal issue, the units a reader looks for are its articles and reviews. Each begins on a page that works
as a small title page: title, authors, their institutions, an abstract and keywords, and for a review the
citation of the reviewed book. This dataset prepares MetaKat to describe these internal parts of periodicals, the
article and review processing planned within its table-of-contents stage.

The pages are collected from Czech digital libraries and journal websites, both scanned and born-digital. Each
journal is sampled across its whole run, because journals change the layout of their first pages over time.

## What a sample holds

One sample is one page. A page may hold more than one item (a study, or a review), and each is described
separately:

- **Kind and placement**: whether the item is a study or a review, the journal section it appears in, and a
  printed peer-review statement.
- **Titles**: the title and subtitle in every language they are printed in; part number and name for an article
  published in parts.
- **Authors**: each person or body with their role, academic titles, affiliation, e-mail and ORCID; "et al."
  phrases and authors given only by initials or a cipher.
- **Content description**: abstracts and keyword lists, one per language, and classification codes (MSC, JEL, UDC)
  with their scheme.
- **Reviewed works**: for a review, the whole citation of each reviewed work and its parts: title, authors,
  publication, series, ISBN, extent.
- **Dates and identifiers**: the issue date; the dates received, revised, accepted and published; the DOI.
- **Statements**: copyright, licence and funding statements.
