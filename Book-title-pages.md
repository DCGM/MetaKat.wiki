label-studio project: [digilinka - knihy - VLM](https://label-studio.semant.cz/projects/136)<br>
label-studio project: [digilinka - knihy - private - VLM](https://label-studio.semant.cz/projects/137)


Each task shows a title page and the metadata a model (Luna) read from it, as JSON. **Correct the JSON so that it
says exactly what is printed on the page**, following the field rules below, then submit. Submitting means you have
checked the page; whether you changed anything is recorded automatically.

- [The task](#the-task)
- [Editing the JSON](#editing-the-json)
- [General rules](#general-rules)
- [Quick reference](#quick-reference)
- [Fields in detail](#fields-in-detail)
- [Most frequent model errors](#most-frequent-model-errors)

## The task

- **Flag** – choose at most one, and only when needed; usually leave it empty:
  - `unsure` – the page is corrected, but someone should rather check it: you are not sure about some value (say
    which in the note).
  - `reprocess` – the model output is so messy or confused that correcting it by hand would take too long. Submit
    without correcting; the page will be read again by a larger model and come back for review.
  - `unusable` – not a valid sample for this dataset (not a title page, no metadata, unreadable); the page is left
    out of the dataset. Do not correct the JSON.
- **Hint boxes** on the image show where each value was found in the OCR. The label is the field; click a box to see
  the exact path and value. They are only a help: hide them in the region list (eye icon), all or per label.
  - Black **`unusedText`** boxes are large printed lines that no value came from. Check whether they belong somewhere
    (often a missed subtitle, part or series). Sometimes they are a stamp, handwriting or an ornament – then ignore them.
- **Warnings** above the editor list
  - values **not found in the OCR** – check they are really printed and read right (or the OCR missed the line),
  - values that **differ from the OCR** – misread or "corrected" by the model?,
  - **large unused text** (as above).
- **Templates** under the editor: copy a whole item when you need a new agent, part, series, imprint …
- **Document online** opens the whole book in the digital library, when you need the next pages or a better image.

## Editing the JSON

- Keep every key, in place. A missing single value is `null` (no quotes), a missing list is `[]`. Never delete a key,
  never add a new one.
- Text goes in double quotes: `"V PRAZE"`. Items of a list are separated by commas, with no comma after the last one:
  `["V PRAZE", "VE VÍDNI"]`. The same for objects in a list: `}, {` between them.
- A straight double quote inside a value is written as `\"`; Czech quotes „…“ and »…« need nothing.
- `publisherInferred` is `true` or `false` without quotes; `level` is a number `1`, `2` or `3` without quotes.
- The export checks the JSON. An invalid page comes back to you with the error and its line.

## General rules

These apply to every field.

1. **Only what is printed on this page.** No values from other pages, from your knowledge or from the online
   catalogue. Not printed = `null` / `[]`. (The library record is used only to check the role of a printed agent,
   see [agents](#agents).)
2. **Copy exactly as printed** – same spelling, casing, word order, abbreviations, old orthography. Do not correct,
   modernize, expand or translate. Join line breaks with a single space; join a word hyphenated only by the line
   break, but keep hyphens that belong to the word. Text printed s p a c e d out is written normally ("JAN NOVÁK").
   - The image decides, not the OCR: read every printed line, also one the OCR missed. Partly unclear text: the most
     likely visible reading, nothing invented. Unreadable: `null`, or leave it out of a list.
3. **No end punctuation**: drop a final `.` `,` `:` `;` `/` `=` that only ends the value or separates it from the
   next text ("V PRAZE." → "V PRAZE", "1897." → "1897", "PŘELOŽIL JAR. PEKAŘ." → "PŘELOŽIL JAR. PEKAŘ"). Keep the dot
   of an abbreviation ("spol. s r. o.", "Dr.", "5. vyd.", "Hradci Král."), "?" and "!", and closing brackets, quotes
   and slashes that enclose a text ("»UNIE«", "/celý soubor/", "(Pro třetí školní rok.)" keeps its dot). Punctuation
   inside a value always stays.
4. **Role words are not part of a value**, wherever they are printed – before, after or around it: "napsal",
   "přeložil", "nákladem", "tiskem", "v komisi", "roku", "von", "Verlag von", "Druck von", labels like
   "Nakladatel:", trade or rank words added to a name like "knihkupec", "c. k. dvorní knihkupec", and the numbering
   words of a part number ("Díl", "Svazek", "sv.", "č.", "Band").
   - Exceptions: whole statements (`statementOfResponsibility`, `edition`, `illustrativeContent`, `etal`,
     `description`) keep them; a series number keeps them.
   - A word of an **official name** is not a role word and stays, even when it names the kind of institution
     ("LIDOVÉ NAKLADATELSTVÍ", "TISKÁRNY MINISTERSTVA NÁR. OBRANY", "SVĚTOVÁ KNIHOVNA"). A role word stands apart
     from the name: as a verb or preposition before it, as a label on its own line or before a colon, or as an
     apposition after a comma ("F. TOPIČ, KNIHKUPEC"). When in doubt, keep the word in the name.
   - A **word for the kind of firm** at the start of a name ("knihtiskárna", "tiskárna", "nakladatelství",
     "knihkupectví", "Verlag", "Buchdruckerei") is dropped only when it repeats the role of the statement and is
     followed by the firm's own name: "KNIHTISKÁRNA „TYPUS“" → printer "„TYPUS“", "NAKLADATELSTVÍ J. OTTO" →
     publisher "J. OTTO". It stays when it names another business than the role ("Nákladem knihtiskárny V. Nejedlého"
     → publisher "knihtiskárny V. Nejedlého"), when the name would name another body without it ("Nakladatelství
     Pražské akciové tiskárny"), with an adjective ("Národní knihtiskárna", "ROLNICKÁ TISKÁRNA"), and anywhere else
     than at the start ("A. Dreslers Buchdruckerei" stays whole).
   - Academic titles are left out of `agents` names and `seriesEditor` (they go to `termsOfAddress`); in a firm's
     name they stay ("Dr. ED. GRÉGRA").
5. **Ignore copy marks**: stamps and pasted labels (always, whatever they say – also one naming a publisher, body
   or person; recognised by another ink, a foreign typeface, a crooked impression, a frame or oval, an inventory
   number) and added handwriting (signatures, dedications, notes, shelf marks, handwritten names and dates). Read the
   print under them. Handwriting that is part of the publication itself (a page written or lithographed by hand, a
   printed facsimile, a script typeface) is read normally.
6. **Not extracted at all**: prices, addresses and contacts, offprint notes ("Zvláštní otisk z …", "Sonderabdruck
   aus …"), approvals ("Schváleno …", "Imprimatur", "Nihil obstat"), notes on summaries in other languages, original
   titles ("Název originálu: …"), notes like "Jako rukopis", "Neprodejné", the purpose of the edition ("Dar
   ministerstva … pro knihovnu"), life dates and real names ("(1792—1860)", "vlastním jménem …"), sponsorship
   ("Za podpory …"), dedications and mottos, notes on binding, paper or number of copies, reservation of rights,
   frequency of a series, any other note that says nothing about the work (prizes, "S pozdravem podává autor"), and
   the publisher's staff ("odpovědný redaktor", "technická redaktorka").
   - **Source edition** of a translation or new edition ("přeloženo dle třetího vydání …", "nach der 5. Auflage"):
     its edition and date are not this book's, and the person who prepared the source is not an agent. A statement of
     responsibility mentioning it is still copied whole, and everyone who worked on this book is extracted. When it
     is unclear who worked on which, extract the person.
7. **One value, one place** – unless it plays several roles: a firm that published and printed → `publisher` and
   `manufacturePublisher` (and its place in both place fields); an author named as the publisher; a person in two
   roles → two agents; an author named inside a title or series name → also an agent; a description printed with a
   name → in the statement of responsibility and in the person's `description`. Never repeat a value in the same
   role.
8. **One object per printed statement**: each object of `titleInfo`, `series`, `publication`, `manufacture`,
   `distribution` is one statement on the page; `agents` has one object per person or body. A typical page has at
   most one title, one imprint and one printer statement. The same statement printed twice (in another language, or
   in a heading and the imprint) is still ONE statement. When you cannot tell which statement a value belongs to,
   keep the values in ONE object – never split by guessing.

## Quick reference

| Field | In short |
|---|---|
| [`titleInfo[]`](#titleinfotitle) | One object per title; a second one only for a parallel title in another language. |
| [`titleInfo.title`](#titleinfotitle) | Main title of the work (for a volume of a multi-volume work: the whole work's title). |
| [`titleInfo.subTitle`](#titleinfosubtitle) | Secondary title text: genre ("Román"), other title information, contents or audience under the title. |
| [`titleInfo.parts[]`](#titleinfoparts) | The part(s) of the work this volume is: one object per printed part designation. |
| [`titleInfo.parts.level`](#titleinfoparts) | 1 = part, 2 = division of the part before it, 3 = division of that. |
| [`titleInfo.parts.partNumber`](#titleinfoparts) | Number of the part without "Díl / Svazek": "Díl II." → "II". |
| [`titleInfo.parts.partName`](#titleinfoparts) | Name or text printed after the part number. |
| [`titleInfo.lang`, `series.lang`](#language-originallanguage-lang) | Language code of the title / series name (cze, ger, lat …). |
| [`series[]`](#series) | Edition, library, collection or collected works the book belongs to; one object per series. |
| [`series.seriesName`](#series) | Name of the series, whole. |
| [`series.seriesPartNumber`](#series) | Number in the series WITH its words: "Sv. 12", "Číslo 340". |
| [`series.seriesPartName`](#series) | Subdivision of the series: "Řada přírodovědecká". |
| [`series.seriesIssn`](#series) | ISSN printed with the series, without "ISSN". |
| [`series.seriesEditor`](#series) | Persons who edit or direct the series ("Řídí …", "Rediguje …"), names only. |
| [`statementOfResponsibility`](#statementofresponsibility) | Every statement naming who made the work, copied WHOLE (role words, titles, descriptions included). |
| [`agents[]`](#agents) | One object per person or body responsible for the book. |
| [`agents.role`](#agents) | author, editor, translator, illustrator, photographer, composer, reviewer, issuingBody, other; check against the library record. |
| [`agents.name`](#agents) | Name as printed (same case and inflection), without role words and academic titles. |
| [`agents.termsOfAddress`](#agents) | Academic titles and honorifics printed with the name: "Dr.", "Prof.", "CSc." |
| [`agents.description`](#agents) | Position, profession or affiliation printed with the name, whole. |
| [`etal`](#etal) | "a kol.", "et al." … as printed. |
| [`publication[]`](#publication-imprint) | The imprint: one object per publisher's statement. |
| [`publication.placeTerm`](#publication-imprint) | Town of publication as printed, preposition kept when the name is inflected: "V PRAZE", "Wien". |
| [`publication.publisher`](#publication-imprint) | Publisher's name without "nákladem / Verlag von / knihkupec". |
| [`publication.publisherInferred`](#publication-imprint) | `true` only when the publisher is derived ("nákladem vlastním" → the author), not printed. |
| [`publication.dateIssued`](#publication-imprint) | Year or date of publication as printed, without "roku". |
| [`publication.edition`](#publication-imprint) | Edition statement, whole: "Druhé, opravené vydání". |
| [`manufacture[]`](#manufacture-printer) | Printer's statement: `manufacturePublisher` (the printer), `manufacturePlaceTerm`, `manufactureDate`. |
| [`distribution[]`](#distribution) | Seller on commission ("V komisi …"): `distributor`, `distributionPlaceTerm`, `distributionDate`. |
| [`copyrightDate`](#copyrightdate-isbn) | Year of the © notice, without © and the holder. |
| [`isbn`](#copyrightdate-isbn) | Every ISBN, without "ISBN", with its qualifier ("/tento svazek/"). |
| [`illustrativeContent`](#illustrativecontent) | Statements of illustrations, maps, tables …, whole: "Se 14 vyobrazeními v textu". |
| [`language`](#language-originallanguage-lang) | Language(s) of the text = language of the title; more only when the page says so. |
| [`originalLanguage`](#language-originallanguage-lang) | Language translated from, only when printed ("Z ruštiny přeložil"). |

## Fields in detail

### titleInfo.title

- Everything grammatically part of the title stays in it, also on further lines or in smaller type:
  "NAUKA O POLNÍM HOSPODÁŘSTVÍ PRO ÚSTAVY UČITELSKÉ", "ZEMĚPIS PRO ŠKOLY MĚŠŤANSKÉ", an author's name inside the
  title ("KREJČÍHO ZEMĚPIS" – the author is also an agent), an alternative title
  ("FIDLOVAČKA aneb Žádný hněv a žádná rvačka").
- Equal parts joined by a dash or a full stop and printed alike are one title ("CVIČENÍ POŘADOVÁ. — SIGNÁLY") – do
  not split them into title and subtitle.
- A congress or meeting named in the title ("Valný sjezd národní strany svobodomyslné konaný …") stays in the title;
  it is not an agent.
- A title printed in several languages gives one `titleInfo` object per language, in printed order; parts never give
  a further `titleInfo`.
- **Collections**: tell a collection of separate works from one work published in parts.
  - A volume with its own title in a numbered collection – collected writings ("SPISY …", "SEBRANÉ SPISY",
    "Goethes Werke") or a publisher's library ("HASIČSKÁ KNIHOVNA", "RUSKÁ KNIHOVNA") → its own title is the
    `title`, the collection with the volume number is a `series`, not a part.
  - Only when the volume prints no title of its own is the collection the title and the volume a part ("JOSEFA KAJ.
    TYLA SEBRANÉ SPISY. SVAZEK PÁTÝ." + list of the works it contains as `partName`).
  - One work published in parts keeps its title with `parts`: "ANNA KARENINA. II.", "STAVITELSTVÍ MOSTNÍ. DÍL
    DRUHÝ.", "PRSTEN NIBELUNGŮV … RÝNSKÉ ZLATO."
- **Known problems**: the model sometimes cuts a continuing phrase off into `subTitle`, or merges a real subtitle into
  the title; takes a collection as the title; "corrects" spelling or casing. When the boundary between title and
  subtitle is unclear, keep everything in `title`.

#### Text in the title area – where does it go?

Nothing printed between the title and the imprint is dropped, except what [General rules](#general-rules) 6 lists.
Decide in this order:

1. A **statement of responsibility** → `statementOfResponsibility` and its names → `agents`. This includes every
   phrase grammatically joined to its role word, saying how, from what or for what the work was written, compiled or
   translated – also when printed apart above the name ("Podle výkladů svých při c. k. české vysoké škole technické /
   sepsal …", "Dle přednášek …", "Se svolením autora", "Z ruštiny přeložil …"). Such a phrase is never a subtitle.
2. An edition statement → `edition`; a statement of illustrations → `illustrativeContent`; a series with the
   statements printed with it → `series`; the imprint → `publication`.
3. A phrase that grammatically continues the title → `title`.
4. A designation of the genre or form of the whole work ("Román v osmi částech", "POVÍDKY", "Veselohra v pěti
   jednáních"), wherever printed → `subTitle`.
5. **All text after the number or name of a part**, down to the next statement – also a list of contents, an
   audience or a scope – goes to that part: numbering ("ZPĚV I.—XII.", "Sešit 1–3") to `partNumber`, everything else
   to `partName`, lines joined in printed order.
6. Everything else describing the work itself, printed with the title of the whole work (contents, audience as a
   sentence of its own, scope) → `subTitle`. In doubt → `subTitle`.

### titleInfo.subTitle

- Clearly secondary text: genre or form of the work ("POVÍDKY", "Román v osmi částech", "HRA O TŘECH DĚJSTVÍCH"),
  other title information ("JEHO ŽIVOT A SMRT", "MORAVSKÝ ROMÁN Z LET 1890—1900"), a sentence about the contents,
  audience or scope printed with the title ("Pro česká gymnasia a četbu soukromou"). It may be printed before, after,
  above or beside the title, or after a colon; typography and layout decide.
- Not a subtitle:
  - a phrase joined to "napsal / sepsal / přeložil" ("Podle výkladů svých … sepsal …", "Z ruštiny přeložil …") –
    that is a statement of responsibility;
  - text printed after a part number – that belongs to the part.
- **Known problems**: subtitle vs `partName` is the most frequent error. Rule of thumb: text after
  "Díl / Svazek / Část / Band …" belongs to that part's `partName`; text about the whole work, printed with its
  title, is `subTitle` (steps 5 and 6 above).

### titleInfo.parts

- One object per printed part designation, in printed order; `[]` when no part is printed.
  "Svazek II. Zeměpis rakouskouherský. Pro IV. třídu." →
  `{"level": 1, "partNumber": "II", "partName": "Zeměpis rakouskouherský. Pro IV. třídu"}`.
- `partNumber` drops the numbering word and the punctuation around the number ("Díl II." → "II", "SVAZEK PRVNÍ" →
  "PRVNÍ"). A numbering of mixed kinds keeps its words ("DÍL I. (ZPĚV I.—XII.)"). Several parts of one kind under one
  word are one part ("Díl III. a IV." → "III. a IV", "Svazek 1–3" → "1–3"); parts each printed with their own word
  are separate parts.
- `partName`: all text after the number down to the next statement, lines joined. A designation word without a number
  stays in the name ("ČÁST PRAKTICKÁ" → `partName` "ČÁST PRAKTICKÁ", `partNumber` `null`). A part may have a name and
  no number ("RÝNSKÉ ZLATO").
- `level`: 1 = a part of the work; siblings contained together share a level ("Díl I. Ódy a epódy. Díl II. Satiry a
  listy." → two parts of level 1). A nested division, usually with another word (díl → část, Theil → Abtheilung,
  Band → Heft, svazek → sešit), takes the next level: "DÍL I. PŮDA A HOSPODÁŘSKÉ ZVÍŘECTVO / ČÁST 4. ČECHY …" →
  level 1 "I" + level 2 "4".
- A number in a series ("SVĚTOVÁ KNIHOVNA, sv. 312") is never a part – it is `seriesPartNumber`.

### series

- One object per series the work belongs to: edition (edice), library (knihovna), collection (sbírka) or collected
  writings ([Collections](#titleinfotitle)).
- `seriesName` whole ("KNIHOVNIČKA „KRAJE“", "„DĚDICTVÍ KOMENSKÉHO“"), including an author's name in it ("SPISY
  Hraběte Lva Nikolajeviče Tolstého"; the author is also an agent).
- `seriesPartNumber` WITH its words and a year or date printed as part of it: "Sv. 12", "Číslo 340", "SEŠIT TŘETÍ",
  "Ročník 1949 — Svazek 121", "Říjen 1937. Čís. 67". Only the punctuation separating it from the name is dropped
  ("…, sv. 312" → "sv. 312"). Several numbers (issued in instalments) → all, in printed order, joined by "; ",
  never as a range.
- `seriesPartName`: a part of a divided series ("Řada přírodovědecká", "Oddíl historický", "ŘADA XVI").
- A series and its sub-series, each with its own name and number → two objects: "ČESKOSLOVENSKÁ STATISTIKA - SVAZEK
  87 / ŘADA XVI. (SČÍTÁNÍ ZEMĚDĚLSKÝCH ZÁVODŮ, SEŠIT 4)" → `{"seriesName": "ČESKOSLOVENSKÁ STATISTIKA",
  "seriesPartNumber": "SVAZEK 87"}` and `{"seriesName": "SČÍTÁNÍ ZEMĚDĚLSKÝCH ZÁVODŮ", "seriesPartNumber": "SEŠIT 4",
  "seriesPartName": "ŘADA XVI"}`. Likewise collected writings numbered within a publisher's library ("RUSKÁ KNIHOVNA
  III. … SPISY … Svazek 3.") → two objects, each with its own number.
- A series name printed in several languages → one object per language; a number printed once is repeated in each.
- **A statement printed with the series** belongs to the series: one directly following the series name, before any
  statement about the book, with a role word about the series or its editing ("řídí", "rediguje", "pořádá",
  "redaktor edice", "Překlad rediguje", "vydává"). Its persons go to `seriesEditor` (names only, without role words and
  academic titles: "Řídí univ. prof. Dr. Otokar Chlup" → `["Otokar Chlup"]`), NOT to `statementOfResponsibility` or
  `agents`. A body that issues the series ("HASIČSKÁ KNIHOVNA. VYDÁVÁ ZEMSKÁ ÚSTŘEDNÍ HASIČSKÁ JEDNOTA …") is the
  book's publisher only when no other publisher is printed (then `publisherInferred: true`).
  - A name printed after the series without such a word ("SVĚTOVÁ KNIHOVNA / JULES VERNE / …"), and a statement with
    a role word about the book ("Napsal …"), belong to the book.
- `seriesIssn` without "ISSN" and brackets ("(ISSN 1211-3298)" → "1211-3298"). An ISSN is never the book's ISBN.
- A series title page (series name, perhaps editors and publisher, but no title of a work and no volume number) → a
  `series` object and `"titleInfo": []`.

### statementOfResponsibility

- Every statement naming those responsible, copied WHOLE: "NAPSAL JOS. ROSICKÝ, prof. c. k. ústavu učitelského v
  Jičíně", "Z ruštiny přeložil Ing. Jan Valíček"; one element per statement, in printed order.
- A name printed alone (above the title, before a colon) is a statement too – **the most often forgotten one**:
  "JULES VERNE", "PROF. Dr. JAN KRČMÁŘ:" → "PROF. Dr. JAN KRČMÁŘ", "NEERA: LYDIA" → statement "NEERA", title
  "LYDIA". Not when the name is grammatically part of the title ("JOSEFA KAJ. TYLA SEBRANÉ SPISY").
- A statement begins with the first word grammatically joined to its role word ("K užitku hospodářské praxe … napsal
  Dr. techn. RUDOLF TRNKA, …") and includes the descriptions printed with the names, after a comma or on the
  following lines; each description also goes to that person's `description`.
- A body printed as a heading at the top of the page (not with a series), or as the one who issued or published the
  work in the title area ("VYDALA INFORMAČNÍ A PUBLIKAČNÍ KOMISE", "HERAUSGEGEBEN VON DER … KOMMISSION …"), is a
  statement too, copied whole. Such an issuing/publishing body is also the `publisher`.
- Not statements: the imprint, the printer statement, statements printed with the series, a statement of
  illustrations naming no one, approval notes and dedications.
- **Check both ways**: every person or body a statement names as responsible is in `agents` (except those excluded,
  e.g. the preparer of a source edition, or a body named only in a person's description); every agent printed outside
  the title, series, imprint and printer statement is in a statement.

### agents

- One object per person, family or body responsible for this book, in printed order, taken from the statements of
  responsibility and the rest of the page. One statement naming several persons ("Napsali Karel Kadlec a Ladislav
  Novák") → one object per person. A person in two roles → two objects.
- Only persons, families and bodies: a periodical or series named as the one who prepared the book ("… uchystal
  časopis MALÝ ČTENÁŘ") is not an agent (its statement is still kept). A body may hold any role it is printed in
  ("Uspořádala redakce …" → `editor`).
- `role`:

  | role | typical wording |
  |---|---|
  | `author` | no role word, "napsal", "sepsal", "napsali", "von", "par", "by"; co-authors ("Společnou prací: …") are each an author |
  | `editor` | "uspořádal", "sestavil", "připravil", "k vydání připravil", "redigoval" / "za redakce" (of the book), "upravil", "nově zpracoval", "přepracoval", "herausgegeben von" a person, "(ed.)", "vydal" with a person's name in the title area (in the imprint "vydal" names the publisher) |
  | `translator` | "přeložil", "přeložila", "překlad", "übersetzt von", "traduit par" |
  | `illustrator` | "ilustroval", "ilustrace", "kreslil", "obrázky", "obrázky přispěli", "illustriert von" |
  | `photographer` | "fotografie", "fotografoval", "snímky", "photographs by" |
  | `composer` | "hudbu složil", "hudba", "nápěvy složil", "komponoval", "Musik von", "vertont von" |
  | `reviewer` | "recenzent", "recenzovali", "lektoroval", "odborný lektor", "posudek" – not an administrative approval |
  | `issuingBody` | an institution responsible for the work, printed as such, usually as a heading without a role word |
  | `other` | a contribution that fits none of the roles above, e.g. help or assistance with the work ("vydal za pomoci …", "za spolupráce …", "unter Mitwirkung von …") |

  - **Check the role against the library record.** Open the book via *Document online* and compare the person's role
    in the library's catalogue record (MODS / role, e.g. "other", "contributor") with the one in the JSON; prefer
    the catalogue's role when the page supports it. The record only helps decide the role of a person printed on
    the page – it never adds a person or a value that is not printed.
  - **A role the list does not have** (in the record or on the page – e.g. a commentator, a compiler of an index, a
    proofreader): use `other`, choose the `unsure` flag and write the role into the note ("role in record: …"), so we
    can decide whether to add it to the roles used in annotation.
  - A name without a role word outside the imprint: a person is an `author`, an institution an `issuingBody`. A name
    without a role word in the imprint is the publisher.
  - `issuingBody`: the body with its subordinate units is one name, line breaks merged ("UNIVERZITA KARLOVA V PRAZE
    FAKULTA PEDAGOGICKÁ"); separate bodies are separate objects, without connecting words ("ve spolupráci s"). A body
    printed as the one who issued or published the work ("VYDALA …", "Nákladem Ústavu …", "HERAUSGEGEBEN VON …") is a
    `publisher`, not an `issuingBody` or `editor`; a body printed both as the heading and as the publisher is both.
    Never an `issuingBody`: a body named only in a person's description (also a line like "Z ústavu pro zemědělskou
    politiku při ČAZ." under the name), a library or owner of the copy, a body seen only in a stamp.
- `name` as printed, keeping order, casing, initials and inflection ("od Karla Kadlece" → "Karla Kadlece"), without
  role words and academic titles; pseudonyms and ciphers ("INDIGNUS", "J. N.", "-ek-") are not expanded.
- An author named inside a title or series name ("SPISY Hraběte Lva Nikolajeviče Tolstého", "KREJČÍHO ZEMĚPIS") is
  also an `author`, with the name as printed ("Lva Nikolajeviče Tolstého", `termsOfAddress` `["Hraběte"]`).
- `termsOfAddress`: academic titles, degrees and honorifics, each as printed, without separating commas and "et":
  "Doc. MVDr. Jan Novák, CSc." → `["Doc.", "MVDr.", "CSc."]`, "PhDr. et PhDr. Jana Malá" → `["PhDr.", "PhDr."]`;
  also "univ. prof.", "Dr. techn.", "Sir", "P." (priest), "Hraběte". Always `[]` for a body.
- `description`: position, office, profession, membership or affiliation printed with the name, each statement whole:
  "profesor Komenského university v Bratislavě", "c. k. gymn. ředitel", "zvěrolékař". A title stating a position –
  written out ("c. k. professor") or with its institution ("prof. c. k. ústavu učitelského v Jičíně") – is a
  description, not a term of address. A description shared by several persons ("PROFESSOŘI ČESKÉ UNIVERSITY." under
  three names) goes to each.
- Not agents: series editors (→ `seriesEditor`), the publisher's staff, a body that only funded the work, dedicatees,
  persons a title is about ("Život Jana Husa"), persons on whose suggestion the work was made ("z podnětu …"), the
  preparer of a source edition.
- **Known problems**: misread or "normalized" names – always compare letter by letter with the image; a role guessed
  instead of the one printed.

### etal

When the page says there are more authors or contributors than it names: "a kol.", "a kolektiv", "et al.", "u. a.",
"and others" as printed; otherwise `null`. The persons named before it are extracted as usual.

### publication (imprint)

- `placeTerm`: the town as printed, with its district when printed as part of it ("V PRAZE II"), one element per
  place.
  - The preposition stays when the name is inflected after it ("V Praze", "Ve Vídni", "Na Smíchově", "V Pardubicích");
    it is dropped when the name is in its basic form ("in Leipzig" → "Leipzig", "A UTRECHT" → "UTRECHT", "zu Wien" →
    "Wien").
  - No street, house number or postal code ("V PRAZE II., JERUSALEMSKÁ 11." → "V PRAZE II", "656 91 BRNO, Pekařská 53"
    → "BRNO"); an address without a town gives no place.
  - The same place printed twice (other language, heading and imprint) → once, in the form chosen as for the
    publisher ("V PRAZE 1949. … NAKLADATELSTVÍ BRÁZDA, PRAHA" → `["V PRAZE"]`).
  - Only the publisher's place: the printer's goes to `manufacturePlaceTerm`, a distributor's to
    `distributionPlaceTerm`; places of persons and libraries are not extracted.
- `publisher`: the one who published (nakladatel: "nákladem", "Verlag von") or issued the work (vydavatel: "vydal",
  "vydává", "herausgegeben von" a society or institution) – both are publishers. Often printed without a role word
  ("V PRAZE / J. OTTO / 1900"). One element per publisher.
  - Without role words: "Nákladem J. Otty" → "J. Otty", "NAKLADATELSTVÍ J. OTTO" → "J. OTTO", "Nakladatel FR. A.
    URBÁNEK, český knihkupec" → "FR. A. URBÁNEK", "Knihkupectví A. REINWART, nakladatelství." → "Knihkupectví A.
    REINWART" (other role words: "auf Kosten", "aux frais de", "sumptibus", "k. k. Hofbuchhändler").
  - Kept: official names ("Státní nakladatelství dětské knihy"), legal forms ("NAKLADATELSKÉ DRUŽSTVO MÁJE, česká
    akciová společnost", "„LOUTKÁŘE“, spol. s r. o."), a place in the name of a society ("SPOLKU „PRÁVNÍK“ V BRNĚ").
  - A list of the firm's trades around the name, separated by ornaments or commas ("KNIHKUPECTVÍ * JOS. R. VILÍMEK
    v PRAZE * KNIHTISKÁRNA", "J. Gusek, nakladatelství v Kroměříži, knihkupectví a knihtiskárna") is role words: the
    publisher is "JOS. R. VILÍMEK", "J. Gusek".
  - **One publisher printed several times** (in two languages, or in a heading and the imprint) → ONE publisher in
    ONE form: the form in the language of the title; when there are several or none, the form in the imprint; else
    the first printed. Never two forms of one name in the list. Place and date come from the imprint.
  - A seller named apart ("V kommissi …", "zu haben bei …") is not a publisher (→ `distribution`); "Nákladem a v
    komisi X" → only the publisher.
- **"Nákladem vlastním" / "vlastním nákladem" / "nákladem autora" / "Im Selbstverlage"**: never copy the phrase.
  1. The same statement also names the publisher ("Vlastním nákladem nakladatelství Jan Novák") → that publisher,
     `publisherInferred: false`.
  2. The phrase names the payer by another role ("nákladem pořadatelovým", "nákladem vydavatele") → the person printed
     in that role, `true`.
  3. Otherwise the printed author(s), each as printed, one element each (and each an `author` agent), `true`; with no
     author, the person(s) a statement names as responsible (compiler, editor), keeping their own role in agents.
     A handwritten name does not count.
  4. Otherwise the issuing body (issuingBody, heading or the body issuing the series), `true`.
  5. Otherwise no publisher.

  A cost phrase followed by a name ("nákladem X", "auf Kosten der X") is not indirect: an ordinary publisher, `false`.
- `publisherInferred`: `true` only for a publisher derived as above or a body issuing the series; otherwise `false`.
  Never type square brackets – the catalogue adds them.
- `dateIssued`: without role words ("roku 1904" → "1904", "V dubnu 1920", "M. DC. LXXXVII"). Never from the title,
  subtitle, part or series name, the printer statement (→ `manufactureDate`), a © notice (→ `copyrightDate`), a
  dedication or a source edition.
- `edition`: whole, with its word for edition ("Třetí, opravené a rozmnožené vydání", "DRUHÉ VYDÁNÍ", "5. vyd.",
  "Zweite, verbesserte Auflage", "Vydání B" – a version for a type of school, not a part). A reviser named in it
  goes to the statement of responsibility and agents: "Druhé vydání. Upravil Jan Novák." → `edition` "Druhé vydání",
  statement "Upravil Jan Novák", editor "Jan Novák". The edition a translation was made from is not this book's.
- Two imprints of different publishers, each with its own place ("PRAHA / NAKLADATELSTVÍ ČSAV" and "BERLIN /
  AKADEMIE-VERLAG") → two objects; a date or edition printed once for both goes to the object it is printed in, or
  to the first. When the pairing is unclear, keep all values in one object.

### manufacture (printer)

- Only when the page says who printed the book – with a printer's role word, or as a printing house printed on its
  own, usually at the foot of the page or on its back ("KNIHTISKÁRNA „TYPUS“ PRAHA-SMÍCHOV.").
- `manufacturePublisher` without role words ("tiskem", "tiskl", "vytiskla", "Druck von", "gedruckt bei", "typis",
  labels "Tisk:", "Tiskárna:", rank "c. k. dvorní", a firm word repeating the role): "Tiskem knihtiskárny Birguse a
  Riedla" → "Birguse a Riedla", "Druck von Ambr. Opitz" → "Ambr. Opitz", "c. k. dvorní knihtiskárny Hynka Fuchse" →
  "Hynka Fuchse". Official names stay ("TISKÁRNY MINISTERSTVA NÁR. OBRANY", "ROLNICKÁ TISKÁRNA").
- A firm that published and printed ("Tiskem a nákladem knihtiskárny Bratří Peřinů") → "Bratří Peřinů" as both
  `publisher` and `manufacturePublisher`, its place in both place fields.
- A publisher's list of trades that includes printing ("KNIHKUPECTVÍ * JOS. R. VILÍMEK * KNIHTISKÁRNA") is not a
  printer statement.
- `manufacturePlaceTerm` follows the `placeTerm` rules ("V Hradci Král.", "PRAHA-SMÍCHOV").
- `manufactureDate` only when the printer statement has its own date ("V září 1910", "roku 1923" → "1923").

### distribution

- One object per distributor statement – a firm selling the book on commission, named apart from the publisher
  ("V kommissi knihkupectví Frant. Řivnáče", "In Kommission bei …", "zu haben bei …", "k dostání u …", "Hlavní sklad:
  …"). "Nákladem a v komisi X" → only the publisher.
- `distributor` without role words: "V kommissi knihkupectví Frant. Řivnáče" → `["Frant. Řivnáče"]`.
- `distributionPlaceTerm`: the place printed with the distributor (`placeTerm` rules), `[]` if none of its own;
  `distributionDate` only when printed in the distributor statement itself.

### copyrightDate, isbn

- `copyrightDate`: the date of the © notice, without © and the holder: "© 1965 by Jan Novák" → "1965", "Copyright
  1931 by …" → "1931", "© Nakladatelství Orbis, 1958" → "1958". The holder is not extracted.
- `isbn`: every ISBN, in printed order, without "ISBN" but with its qualifier: "ISBN 80-7004-057-2 /tento svazek/" →
  "80-7004-057-2 /tento svazek/", "ISBN 978-80-200-1234-5 (váz.)" → "978-80-200-1234-5 (váz.)". An ISSN goes to
  `seriesIssn`.

### illustrativeContent

- Every statement of non-text content – illustrations, pictures, drawings, photographs, portraits, maps, plans,
  graphs, tables, music, facsimiles, plates – whole, with its "Se / S / Mit / With" and numbers, without enclosing
  brackets: "Se 14 vyobrazeními v textu", "(Se 17 výkresy.)" → "Se 17 výkresy", "S nápěvy".
- Extract it whether or not the page shows a picture, and whole even when the sentence names other things ("Se 34
  pomocnými tabulkami a 19 praktickými příklady").
- A note only about binding or paper ("Na křídovém papíře") is not illustrative content.
- When the statement names the illustrator ("S 95 obrazy L. BENETTA", "Se 16 barevnými obr. od Josefa Lady") it is
  also a statement of responsibility and the person an `illustrator`. "Ilustroval X" / "Obrázky přispěli: …" alone
  is only a statement of responsibility; "Se 14 vyobrazeními" naming no one is only illustrative content.

### language, originalLanguage, lang

- `language` = the language of the (first) title. Add more only when the page says the text is in more languages
  ("Text česky a německy", "Mit deutschem und tschechischem Text"), or the whole page – title, statements and imprint
  – is printed in two languages side by side. A parallel title alone adds nothing. `[]` when the page carries no
  text.
- `originalLanguage` only when printed ("Z ruštiny přeložil" → `["rus"]`, "aus dem Französischen übersetzt" →
  `["fre"]`); a bare "přeložil" → `[]`. Never from the author's nationality or your knowledge of the work.
- `lang` of a title or series: the language of its text; `null` for a proper name or a number only.
- Codes are ISO 639-2/B: `cze`, `slo`, `ger`, `eng`, `fre`, `ita`, `lat`, `pol`, `rus`, `hun`, `grc`, `gre`, `dut`,
  `spa` …; a language without its own code is `mis`. Not `ces`, `deu`, `cs`.

## Most frequent model errors

1. The split of title / subTitle / partName.
2. Misread or silently corrected names and titles (case, diacritics, old spelling).
3. A stamp or handwriting taken as a value (issuingBody, subtitle, author).
4. A name printed alone missing from `statementOfResponsibility` or `agents`.
5. A collection taken as the title, a series number taken as a part number.
6. Values from the unused-text warnings left out.
