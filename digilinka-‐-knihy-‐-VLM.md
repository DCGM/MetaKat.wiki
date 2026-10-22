# Reviewing title-page metadata

label-studio project: [https://label-studio.semant.cz/projects/136/](https://label-studio.semant.cz/projects/136/)

Each task shows a title page and the metadata a model (Luna) read from it, as JSON. **Correct the JSON so that it
says exactly what is printed on the page**, following the field rules below, then set the page status and submit.

- [The task](#the-task)
- [Editing the JSON](#editing-the-json)
- [General rules](#general-rules)
- [Quick reference](#quick-reference)
- [Fields in detail](#fields-in-detail)
- [Most frequent model errors](#most-frequent-model-errors)

## The task

- **Page status** (required)
  - `ok` – nothing changed
  - `corrected` – you changed something
  - `unsure` – you are not sure about some value (say which in the note)
  - `unusable` – not a title page, no metadata, or unreadable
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
   catalogue. Not printed = `null` / `[]`.
2. **Copy exactly as printed** – same spelling, casing, word order, abbreviations, old orthography. Do not correct,
   modernize, expand or translate. Join line breaks with a single space; join a word hyphenated only by the line
   break. Text printed s p a c e d out is written normally ("JAN NOVÁK").
3. **No end punctuation**: drop a final `.` `,` `:` `;` `/` `=` that only ends the value ("V PRAZE." → "V PRAZE",
   "1897." → "1897"). Keep the dot of an abbreviation ("spol. s r. o.", "Dr.", "Král."), "?" and "!", closing
   brackets and quotes.
4. **Role words are not part of a value**: "napsal", "přeložil", "nákladem", "tiskem", "v komisi", "roku", "von",
   "Verlag von", "Druck von", labels like "Nakladatel:", trade or rank words like "knihkupec", "c. k. dvorní
   knihkupec", and the numbering words of a part number ("Díl", "Svazek", "sv.").
   - Exceptions: whole statements (`statementOfResponsibility`, `edition`, `illustrativeContent`, `etal`,
     `description`) keep them; a series number keeps them; words of an official name stay
     ("LIDOVÉ NAKLADATELSTVÍ").
5. **Ignore copy marks**: stamps and pasted labels (always, whatever they say) and added handwriting (signatures,
   notes, shelf marks). Read the print under them. Handwriting that is part of the publication itself (a lithographed
   handwritten title page, a script typeface) is read normally.
6. **Not extracted at all**: prices, addresses and contacts, offprint notes ("Zvláštní otisk z …"), approvals
   ("Schváleno …", "Imprimatur"), notes on summaries in other languages, original titles ("Název originálu: …"),
   life dates and real names, sponsorship ("Za podpory …"), dedications and mottos, notes on binding, paper or number
   of copies, reservation of rights, frequency of a series, the publisher's staff ("odpovědný redaktor").
7. **One value, one place** – unless it plays several roles (a firm that published and printed → `publisher` and
   `manufacturePublisher`; a person in two roles → two agents).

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
| [`agents.role`](#agents) | author, editor, translator, illustrator, photographer, composer, reviewer, issuingBody. |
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
- Equal parts joined by a dash or a full stop and printed alike are one title ("CVIČENÍ POŘADOVÁ. — SIGNÁLY").
- A title printed in several languages gives one `titleInfo` object per language; parts never give a further
  `titleInfo`.
- **Collections**: a volume with its own title in a numbered collection ("SPISY …", "SEBRANÉ SPISY",
  "HASIČSKÁ KNIHOVNA", "SVĚTOVÁ KNIHOVNA") → its own title is the `title`, the collection with the volume number is a
  `series`. Only when the volume has no title of its own is the collection the title and the volume a part.
- **Known problems**: the model sometimes cuts a continuing phrase off into `subTitle`, or merges a real subtitle into
  the title; takes a collection as the title; "corrects" spelling or casing. When the boundary between title and
  subtitle is unclear, keep everything in `title`.

### titleInfo.subTitle

- Clearly secondary text: genre or form of the work ("POVÍDKY", "Román v osmi částech", "HRA O TŘECH DĚJSTVÍCH"),
  other title information ("JEHO ŽIVOT A SMRT"), a sentence about the contents, audience or scope printed with the
  title ("Pro česká gymnasia a četbu soukromou").
- Not a subtitle:
  - a phrase joined to "napsal / sepsal / přeložil" ("Podle výkladů svých … sepsal …", "Z ruštiny přeložil …") –
    that is a statement of responsibility;
  - text printed after a part number – that belongs to the part.
- **Known problems**: subtitle vs `partName` is the most frequent error. Rule of thumb: text after
  "Díl / Svazek / Část / Band …" belongs to that part's `partName`; text about the whole work, printed with its
  title, is `subTitle`.

### titleInfo.parts

- One object per printed part designation, in printed order.
  "Díl II. Zeměpis rakouskouherský. Pro IV. třídu." →
  `{"level": 1, "partNumber": "II", "partName": "Zeměpis rakouskouherský. Pro IV. třídu"}`.
- `partNumber` drops the numbering word and the punctuation ("SVAZEK PRVNÍ" → "PRVNÍ"). A numbering of mixed kinds
  keeps its words ("DÍL I. (ZPĚV I.—XII.)"). Several parts under one word are one part ("Díl III. a IV." →
  "III. a IV").
- `partName`: all text after the number down to the next statement, lines joined. A designation word without a number
  stays in the name ("ČÁST PRAKTICKÁ", number `null`). A part may have a name and no number.
- `level`: siblings (Díl I. … Díl II. in one volume) share a level; a nested division (díl → část, Band → Heft,
  svazek → sešit) takes the next level.
- A number in a series ("SVĚTOVÁ KNIHOVNA, sv. 312") is never a part – it is `seriesPartNumber`.

### series

- `seriesName` whole, including an author's name in it ("SPISY Hraběte Lva Nikolajeviče Tolstého"; the author is
  also an agent).
- `seriesPartNumber` WITH its words and year or date: "Sv. 12", "SEŠIT TŘETÍ", "Ročník 1949 — Svazek 121". Only the
  separating punctuation is dropped ("…, sv. 312" → "sv. 312"). Several numbers are joined by "; ".
- A series and a sub-series, each with its own number → two objects (the sub-series' designation, e.g. "ŘADA XVI",
  in `seriesPartName`).
- Statements printed with the series ("Řídí …", "Rediguje …", "Pořádá …") belong to the series: the names go to
  `seriesEditor`, NOT to `statementOfResponsibility` or `agents`. A body that "vydává" the series is the publisher
  only when no other publisher is printed (then `publisherInferred: true`).
- `seriesIssn` without "ISSN" and brackets. An ISSN is never the book's ISBN.
- A series title page (series name, no title of a work) → a `series` object and `"titleInfo": []`.

### statementOfResponsibility

- Every statement naming those responsible, copied WHOLE: "NAPSAL JOS. ROSICKÝ, prof. c. k. ústavu učitelského v
  Jičíně", "Z ruštiny přeložil Ing. Jan Valíček"; one element per statement, in printed order.
- A name printed alone (above the title, before a colon) is a statement too – **the most often forgotten one** –
  unless the name is grammatically part of the title.
- A body printed as a heading at the top, or "VYDALA … / HERAUSGEGEBEN VON …" in the title area, is a statement too.
- Not statements: the imprint, the printer statement, statements printed with the series.
- **Check both ways**: every responsible name in a statement is in `agents`; every agent printed outside the title,
  series and imprint is in a statement.

### agents

- One object per person or body, in printed order; co-authors are separate objects. A person in two roles → two
  objects.
- `role`:

  | role | typical wording |
  |---|---|
  | `author` | no role word, "napsal", "sepsal", "von", "par", "by" |
  | `editor` | "uspořádal", "sestavil", "redigoval", "k vydání připravil", "upravil", "herausgegeben von" a person |
  | `translator` | "přeložil", "překlad", "übersetzt von" |
  | `illustrator` | "ilustroval", "kreslil", "obrázky", "illustriert von" |
  | `photographer` | "fotografie", "snímky" |
  | `composer` | "hudbu složil", "nápěvy", "Musik von" |
  | `reviewer` | "recenzent", "lektoroval", "odborný lektor" |
  | `issuingBody` | an institution printed as a heading, without a role word |

  A name without a role word outside the imprint: a person is an `author`, an institution an `issuingBody`.
- `name` as printed, keeping the inflection ("od Karla Kadlece" → "Karla Kadlece"), without academic titles;
  pseudonyms and ciphers are not expanded.
- `termsOfAddress`: "Doc. MVDr. Jan Novák, CSc." → `["Doc.", "MVDr.", "CSc."]`; always `[]` for a body.
- `description`: "profesor Komenského university v Bratislavě", "c. k. gymn. ředitel" – whole. A title stating a
  position ("prof. c. k. ústavu učitelského") is a description, not a term of address.
- Not agents: series editors (→ `seriesEditor`), the publisher's staff, sponsors, dedicatees, persons a title is about
  ("Život Jana Husa"), persons on whose suggestion the work was made, the preparer of a source edition.
- **Known problems**: misread or "normalized" names – always compare letter by letter with the image; a role guessed
  instead of the one printed.

### etal

"a kol.", "a kolektiv", "et al.", "u. a." as printed; otherwise `null`.

### publication (imprint)

- `placeTerm`: the town as printed, with its district ("V PRAZE II"). The preposition is kept for an inflected form
  ("V Praze", "Na Smíchově") and dropped for the basic form ("in Leipzig" → "Leipzig"). No street or postal code. The
  same place printed twice is given once.
- `publisher`: the name without role words ("Nákladem J. Otty" → "J. Otty", "NAKLADATELSTVÍ J. OTTO" → "J. OTTO",
  "Nakladatel FR. A. URBÁNEK, český knihkupec" → "FR. A. URBÁNEK"). Official names stay ("Státní nakladatelství
  dětské knihy", "Národní knihtiskárna"), and so do legal forms ("spol. s r. o."). One publisher printed in two
  languages → ONE form (the language of the title, else the imprint's).
- **"Nákladem vlastním" / "Im Selbstverlage"**: never copy the phrase. The publisher is the author(s) as printed
  (else the editor or compiler, else the issuing body), with `publisherInferred: true`. "Nákladem X" with a name is an
  ordinary publisher (`false`).
- `dateIssued`: "roku 1904" → "1904"; never from the title, the printer statement, a © notice or a source edition.
- `edition`: whole ("Třetí, opravené a rozmnožené vydání", "5. vyd."). A reviser named in it goes to the statement of
  responsibility and agents, not to `edition`. The edition a translation was made from is not this book's edition.
- Two imprints of different publishers, each with its own place → two objects. When the pairing is unclear, keep all
  values in one object.

### manufacture (printer)

- Only when the page says who printed the book: "Tiskem knihtiskárny Birguse a Riedla" → "Birguse a Riedla",
  "Druck von Ambr. Opitz" → "Ambr. Opitz", or a printing house printed on its own at the foot of the page.
- A firm that published and printed → both `publisher` and `manufacturePublisher`, the place in both.
- A list of trades around a publisher ("KNIHKUPECTVÍ * JOS. R. VILÍMEK * KNIHTISKÁRNA") is not a printer statement.
- `manufactureDate` only when the printer statement has its own date.

### distribution

A seller named apart from the publisher: "V kommissi knihkupectví Frant. Řivnáče" → `distributor`
`["Frant. Řivnáče"]`; "zu haben bei …". "Nákladem a v komisi X" → only the publisher.

### copyrightDate, isbn

- "© 1965 by Jan Novák" → "1965".
- "ISBN 80-7004-057-2 /tento svazek/" → "80-7004-057-2 /tento svazek/". An ISSN goes to `seriesIssn`.

### illustrativeContent

Statements of illustrations, maps, tables, music …, whole, without enclosing brackets ("Se 14 vyobrazeními v textu",
"S nápěvy"). When the statement names the illustrator ("S 95 obrazy L. BENETTA") it is also a statement of
responsibility and the person an `illustrator`. "Ilustroval X" alone is only a statement of responsibility.

### language, originalLanguage, lang

- `language` = the language of the (first) title. Add more only when the page says the text is in more languages, or
  the whole page is bilingual. A parallel title alone adds nothing.
- `originalLanguage` only when printed ("Z ruštiny přeložil" → `["rus"]`); a bare "přeložil" → `[]`.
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
