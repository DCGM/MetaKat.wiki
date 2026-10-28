Title pages of books, each annotated with the bibliographic data printed on it.

**Annotation guide:** [[DL - knihy - titulky - VLM]] · **Status:** being annotated · **Overview:** [[Datasets]]

## What it is about

The title page is where a book states what it is: its title, who made it, who published it, where and when. It is
the main source of a catalog record. This dataset teaches and tests MetaKat's bibliographic metadata stage in reading
it: finding each piece of information on the page and assigning it to the right field.

An earlier, published dataset of book title pages is [BiblioPage](https://zenodo.org/records/15683417); see
[[Publications]].

## What a sample holds

One sample is one title page and its description:

- **Titles**: the main title and subtitle, a parallel title in another language, and for a volume of a
  multi-volume work the part number and part name, down to three levels of division.
- **Series**: the edition or collection the book belongs to, with its number, subdivision, ISSN and series editors.
- **Responsibility**: every statement naming who made the work, copied whole, and each person or body separately,
  with their role (author, editor, translator, illustrator, photographer, composer, reviewer, issuing body),
  academic titles and any description printed with the name.
- **Imprint**: place, publisher and date of publication, edition statement; the printer, and a seller on commission
  where printed; whether the publisher is only implied ("published by the author").
- **Other data**: copyright date, ISBN, statements of illustrations, the language of the text and, where printed,
  the language it was translated from.

The samples are kept in two Label Studio projects, `pub` and `priv`, which share the same annotation rules.
