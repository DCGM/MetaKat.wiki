**Label Studio:** [DL - články - titulky - VLM - pub](https://label-studio.semant.cz/projects/138/data)

Each task shows the first page of a journal article or review and the metadata a model (Luna) read from it, as
JSON. **Correct the JSON so that it says exactly what is printed on the page**, following the field rules below, then
submit. Submitting means you have checked the page; whether you changed anything is recorded automatically.

- [The task](#the-task)
- [Editing the JSON](#editing-the-json)
- [Items: what is extracted](#items-what-is-extracted)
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
  - `unusable` – not a valid sample for this dataset (not the first page of an article or review, unreadable); the
    page is left out of the dataset. Do not correct the JSON. A page that is valid but has no study or review
    beginning on it is not unusable: correct it to `{"items": []}`.
- **Hint boxes** on the image show where each value was found in the OCR. The label is the field; click a box to see
  the exact path and value (`items[1].agents[0].name = …`). They are only a help: hide them in the region list (eye
  icon), all or per label.
  - Black **`unusedText`** boxes are large printed lines no value came from. Check whether they belong somewhere
    (a missed title, subtitle, author, or a whole item). Running heads and journal titles are rightly unused.
- **Warnings** above the editor list values **not found in the OCR** (check they are printed and read right), values
  that **differ from the OCR** (misread or "corrected" by the model?) and **large unused text**.
- **Templates** under the editor: copy a whole object when you need a new item, agent, title, reviewed work …
- **Article online** opens the article (DOI, article page or PDF) when you need the next page or a better image.
  **Picked as** says whether the page was chosen as an article or a review – only a hint, the page decides.

## Editing the JSON

- The JSON is `{"items": [ … ]}` – one object per study or review that begins on the page.
- Keep every key, in place. A missing single value is `null` (no quotes), a missing list is `[]`. Never delete a key,
  never add a new one. Delete or add whole items (or agents, reviewed works …) only as complete objects.
- Text goes in double quotes. Items of a list are separated by commas, with no comma after the last one; objects in a
  list are separated by `}, {`.
- A straight double quote inside a value is written as `\"`; Czech quotes „…“ need nothing.
- `startPage` is the number `0` (the page index, not the printed page number) without quotes.
- The export checks the JSON. An invalid page comes back to you with the error and its line.

## Items: what is extracted

- **One item for every study and every review that BEGINS on this page**, in reading order (column by column).
  - `"genre": "study"` – a scholarly or professional article, also a discussion paper or polemic with its own
    argument.
  - `"genre": "review"` – a critical analysis of one or more specific works (books, proceedings, exhibitions …). A
    piece of a paragraph or more about a specific work – usually signed – is a review even when it mostly describes
    the work.
- **Not items** (leave them out): reports on events, conferences or institutions (zpráva, kronika), obituaries,
  portraits and jubilee notes, a notice of a few lines that only announces a book (anotace), interviews, editorials,
  tables of contents, bibliographies, advertisements.
- A part that **began on an earlier page** and only continues or ends here is never an item – even with its
  signature, abstract or keywords here. A part whose title, heading or citation is at the **top** of the page begins
  here.
- Several reviews under one heading "Recenze" are several items. A heading that only introduces the reviews below it
  ("Z knižní produkce nakladatelství …") is not a title and is not extracted.
- No item at all → `{"items": []}`.

## General rules

1. **Only what is printed on this page.** No values from other pages, from your knowledge or from the online
   record. Not printed = `null` / `[]`.
2. **Copy exactly as printed** – the value is cut out of the page, never rewritten: same spelling, word order,
   abbreviations, misprints, script (Cyrillic, Greek stay). Join line breaks with one space; join a word hyphenated
   only by the line break, keep hyphens that belong to the word. Spaced-out text is written normally ("JAN NOVÁK").
   - **Letter case from the image, never from the OCR.** Full-size capitals stay capitals ("JANA SKALOVÁ"). Small
     capitals keep the case of their letter shapes: a tall capital stays a capital, a small capital is lowercase
     ("Fei Liao", "Ivan Foletti" when printed as Fei Liao / Ivan Foletti in small caps).
   - Partly unclear text: the most likely visible reading. Unreadable: `null`, or leave it out of a list.
3. **No end punctuation**: drop a final `.` `,` `:` `;` `/` `=` that only ends the value ("Kritika v denním tisku." →
   "Kritika v denním tisku"). Keep the dot of an abbreviation or initial ("s.", "pp.", "a kol.", "Cutler, D.F."), "?"
   and "!", closing brackets and quotes. **Exception:** abstracts, copyright, licence and funding keep their final
   punctuation.
4. **Each field only its own text.** Printed page numbers, the journal's title, volume and issue numbers, phone
   numbers and web addresses belong to no field (except the section in a running head, the issue date, a web address
   inside a licence).

## Quick reference

| Field | In short |
|---|---|
| `startPage` | Always `0` here (one page per task). |
| `language` | Language code(s) of the item's main text (`["cze"]`; a Czech article with an English abstract is `["cze"]`). |
| `genre` | `study` or `review`. |
| `peerReviewStatement` | "Recenzovaný článek", "Peer-reviewed article" … as printed; not the word "Recenze". |
| `section` | Section (rubrika) heading above the item, else above a preceding part, else in the running head. |
| `titleInfo[]` | One object per language version of the title; `[]` for a review headed only by the citation. |
| `titleInfo.title` / `subTitle` | Main title / subtitle (after a colon, or set apart in smaller type). |
| `titleInfo.partNumber` / `partName` | Only for an article published in parts: "Část 2. Výsledky" → "2", "Výsledky". |
| `agents[]` | Authors (and other roles) of the item, one object per person/body and role. Reviewer = author of a review. |
| `agents.name` | Name as printed, without academic titles, superscripts and role words. |
| `agents.termsOfAddress` | Academic titles and degrees printed with the name: `["doc.", "PhDr.", "CSc."]`. |
| `agents.affiliation` | Institutions linked to the person (superscripts, layout), whole; no e-mail, ORCID, phone. |
| `agents.email` / `orcid` | E-mail / ORCID linked to this person (ORCID without "https://orcid.org/"). |
| `etal` | "a kol.", "et al." printed with the item's authors. |
| `authorCipher` | Author given only by initials or a cipher ("J. N.", "-ek-"); then no agent for it. |
| `abstracts[]` | Each abstract, one per language, without its label. |
| `keywords[]` | Each keyword list, one per language, split by the printed separators. |
| `classification[]` | MSC, JEL, UDC/MDT … codes with their scheme. |
| `reviewedWorks[]` | For a review: one object per reviewed work. `[]` for a study. |
| `reviewedWorks.citation` | The whole citation of the work, as printed, up to where the review text begins. |
| `reviewedWorks.*` | The citation split: title, agents, etal, publication (place, publisher, year, edition), series, ISBN, extent, original language. |
| `dateIssued` | Date of the journal issue ("2/2025" → "2025"); same for every item on the page. |
| `dateReceived` / `dateRevised` / `dateAccepted` / `datePublished` | Labelled dates, as printed, without the label. |
| `doi` | The item's own DOI, from "10." on. |
| `copyrightStatement` / `licenceStatement` | "© 2023 The Author(s)" / the licence sentence, whole. |
| `fundingStatement` | The note naming the grant or project, whole, without "Acknowledgements:". |

## Fields in detail

### titleInfo
- One object per language version of the title, in the printed order, each with its `lang`. Not the journal's,
  issue's, section's or series' title.
- **Subtitle**, in this order: (1) a colon after the title starts the subtitle (the first such colon; not a colon in
  a quotation or a name); (2) text printed apart in smaller, lighter or other type is the subtitle; (3) everything else
  stays in the title – also a phrase continuing the title after a comma.
- **Parts** only for instalments: "Část 2", "Part IV", "IV." alone → `partNumber` without the word; `partName` only
  when printed right after the part marker. "(Pokračování.)", "(Dokončení.)" are not extracted.
- A review with its own heading gets that heading as its title; a review headed only by the citation of the book has
  `"titleInfo": []`.

### agents
- Roles: `author` (no role word; for a review the REVIEWER), `editor` ("ed.", "uspořádal", "sestavil", "herausgegeben
  von" …), `translator`, `illustrator`, `photographer`, `composer`, `issuingBody` (rare), and `other` (annotation
  only – the model never uses it): a contribution that fits none of the roles, e.g. help or assistance with the work
  ("za spolupracovnictví …", "za spolupráce …", "unter Mitwirkung von …").
  - **A role the list does not have** and you think should be kept (a commentator, a compiler of an index …): use
    `other`, choose the `unsure` flag and write the role into the note ("role: …"), so we can decide whether to add
    it to the roles used in annotation.
- Types: `personal`, `corporate` (an institution, board, working group in the author's place), `conference`.
- A person in two roles = two objects. The journal's editors and staff are never agents; an author of a preface or a
  sponsor is not an agent; an institution printed only as an affiliation is not an agent.
- The reviewer's name is often only the signature at the END of the review – it counts only when it closes THIS
  review on this page. A signature above a review's beginning belongs to the previous part. Not visible → no author.
- `affiliation`: the whole affiliation statement as printed (department, faculty, institution, address when part of
  it) for each linked person; an institution not linked to a person → `[]` for everyone.
- `email`, `orcid`: only when linked to exactly one person; never a journal's contact address.

### reviewedWorks
- `citation`: the whole citation of the book as printed – persons with role words, title, edition, place, publisher,
  year, pages, series, ISBN, price, notes – up to where the review text begins; without the review's own title and
  the reviewer. Several volumes split into separate objects each get the whole citation. A book only named in the
  review's text → `null`.
- The split fields take their values **only from the citation**, never from the review's text, without the
  punctuation and introducing words ("Edice", "přeložil", "ISBN"):
  - `titleInfo` – title and subtitle (in a citation: after a colon, or after a full stop when it still describes the
    work); a volume of a multi-volume work → `partNumber` / `partName`. Several volumes with their own number, year
    or pages → one reviewed work per volume.
  - `agents` – authors, editors, translators … of the BOOK (names as printed, also in the genitive), `etal`.
  - `publication` – ONE object: `placeTerm` with its preposition when printed ("v Praze"), one element per place
    ("Berlin-Stuttgart" is one); `publisher` one element per publisher ("Argo/Dokořán" → two), a place inside the
    publisher's name is not a place; `dateIssued`; `edition` whole ("2. vyd.").
  - `series` – name without "Edice"; `seriesPartNumber` WITH its word ("sv. 12").
  - `isbn` (with hyphens), `extent` with its abbreviation and its dot ("249 s."), `originalLanguage` only when the
    citation says "z angličtiny přeložil" …
  - The price is not extracted.

### section, dates, DOI, copyright, licence, funding
- `section`: copied as printed; never the journal title or the genre ("Recenze" only when printed as the section).
- `dateIssued`: "č. 2/2025" → "2025" (never a month); not a copyright year or a date in a DOI.
- Labelled dates without their label and brackets; "Přijato" alone = received, "Přijato k publikaci" = accepted.
- `doi`: printed with THIS item (header, running head, after its last paragraph); not from references or the
  reviewed book.
- Copyright and licence printed together are split: "© …" to `copyrightStatement`, the licence sentence to
  `licenceStatement`.

## Most frequent model errors

From comparing the model with a stronger model on 100 pages:

- **Letter case**: names and titles in capitals or small capitals given in the wrong case (the OCR loses capitals).
- **Leaving things out**: a second affiliation, academic titles, the reviewer's signature at the end of a review,
  the end of a long title, an abstract or a licence – check the warnings and the unused boxes.
- **"Correcting" misprints** in the citation of a book ("Volsklieder" printed → keep it).
- **Small normalisations**: dropping the dot of "296 str.", adding hyphens to an ISBN, writing "1" for a printed "I".
- **A review at the top of the page missed** as if it continued from the previous page.
- **Values taken from the review's text** instead of the citation (a series or subtitle mentioned only in the text).
- **Item boundaries**: short book reviews merged or missed; reports or notices returned as reviews.
