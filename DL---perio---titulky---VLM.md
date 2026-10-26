**Label Studio:** [DL - perio - titulky - VLM - pub](https://label-studio.semant.cz/projects/140/data)

Each task shows one page of a periodical – usually the first page of an issue with its masthead, or the title page
of a volume or of an annual publication (yearbook, annual report, calendar) – and the metadata a model (Luna) read from
it, as JSON. **Correct the JSON so that it says exactly what is printed on the page**, following the field rules
below, then submit. Submitting means you have checked the page; whether you changed anything is recorded automatically.

The interface and the JSON are the same as in [[DL - knihy - titulky - VLM]]; the fields shared with books (statement of
responsibility, agents, imprint, printer, languages) follow the same rules, with the differences given below.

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
  - `unusable` – not a valid sample for this dataset (not a page of a periodical with its masthead or title page, no
    metadata, unreadable); the page is left out of the dataset. Do not correct the JSON.
- **Hint boxes** on the image show where each value was found in the OCR. The label is the field; click a box to see
  the exact path and value. They are only a help: hide them in the region list (eye icon), all or per label.
  - Black **`unusedText`** boxes are large printed lines that no value came from. Check whether they belong somewhere
    (often a missed subtitle, issue name or statement). On the first page of a newspaper most of them are **headlines
    of articles** – ignore those; also a stamp, handwriting or an ornament.
- **Warnings** above the editor list
  - values **not found in the OCR** – check they are really printed and read right (the OCR often misses a decorative
    masthead title or the small line with the number and date),
  - values that **differ from the OCR** – misread or "corrected" by the model?,
  - **large unused text** (as above).
- **Templates** under the editor: copy a whole item when you need a new title, agent, imprint …
- **Document online** opens the issue in the digital library, when you need a better image or the next pages.
  (A few pages have no link.)

## Editing the JSON

- Keep every key, in place. A missing single value is `null` (no quotes), a missing list is `[]`. Never delete a key,
  never add a new one.
- Text goes in double quotes: `"V PRAZE"`. Items of a list are separated by commas, with no comma after the last one:
  `["V PRAZE", "VE VÍDNI"]`. The same for objects in a list: `}, {` between them.
- A straight double quote inside a value is written as `\"`; Czech quotes „…“ and »…« need nothing.
- `supplement` and `publisherInferred` are `true` or `false` without quotes.
- `volume` and `issue` are single objects (`{…}`), never lists and never `null`: when nothing is printed, their values
  are `null`.
- The export checks the JSON. An invalid page comes back to you with the error and its line.

## General rules

These apply to every field.

1. **Only what is printed on this page.** No values from other pages or issues, from your knowledge or from the
   online catalogue. Not printed = `null` / `[]`. Every number and date of the volume and the issue that is printed is
   filled, whatever the kind of page; one that is not printed is never added.
2. **Copy exactly as printed** – same spelling, word order, abbreviations, old orthography. Do not correct,
   modernize, expand or translate. Join line breaks with a single space; join a word hyphenated only by the line
   break, but keep hyphens that belong to the word. Text printed s p a c e d out is written normally ("JAN NOVÁK").
   - The image decides, not the OCR: read every printed line, also one the OCR missed. Partly unclear text: the most
     likely visible reading, nothing invented. Unreadable: `null`, or leave it out of a list.
3. **Letter case from the image**, never from the OCR (which often turns large or decorative capitals into lowercase):
   - full-size capitals stay capitals ("NÁRODNÍ LISTY", "V PRAZE") – never turned into title or sentence case;
   - **small capitals** keep the case of their letter shapes: a word whose first letter is taller than the rest is
     written with only that letter capital ("Prof. Dr. František Pastrnek", not "PROF. DR. FRANTIŠEK PASTRNEK"), a word
     set wholly in small capitals is lowercase ("univ. prof.", not "UNIV. PROF."). Compare the letters with the
     capitals and the small letters near them.
4. **No end punctuation**: drop a final `.` `,` `:` `;` `/` `=` or dash that only ends the value or separates it from
   the next text ("V PRAZE." → "V PRAZE", "1897." → "1897", "Ročník XII." → "XII"). Keep the dot of an abbreviation
   ("spol. s r. o.", "Dr.", "Hradci Král."), "?" and "!", and closing brackets and quotes that enclose a text
   ("»UNIE«", "XI. (XII.)"). Punctuation inside a value always stays. Only a number or date of the volume or issue
   printed whole in brackets loses them: "(1700—1754.)" → "1700—1754".
5. **Role words are not part of a value**, wherever they are printed: "vydává", "rediguje", "nákladem", "tiskem",
   "v komisi", "dne", "roku", "Verlag von", "Druck von", labels like "Redaktor:", "Vydavatel:", trade or rank words
   added to a name ("knihkupec", "c. k. dvorní knihkupec"), and the **numbering words** of a volume or issue number
   ("Ročník", "Roč.", "Jahrgang", "Číslo", "Čís.", "Nr.", "Heft", "Sešit", "Svazek", "Band", "Díl").
   - Exceptions: whole statements (`statementOfResponsibility`, a printed `frequency` statement, `etal`) keep them;
     a second numbering printed with a number keeps its words ("5. (Běžné číslo 245.)").
   - Words of an **official name** stay ("LIDOVÉ NAKLADATELSTVÍ", "ROLNICKÁ TISKÁRNA", "Učitelské noviny"); a word for
     the kind of firm at the start of a name is dropped only when it repeats the role ("KNIHTISKÁRNA „TYPUS“" →
     printer "„TYPUS“") – the same rules as for books, see [[DL - knihy - titulky - VLM]], General rules 4. When in doubt,
     keep the word.
   - Academic titles are left out of `agents` names (they go to `termsOfAddress`); in a firm's name they stay
     ("Dr. ED. GRÉGRA").
6. **Ignore copy marks**: stamps and pasted labels (always, whatever they say), and added handwriting – signatures,
   notes, shelf marks, the subscriber's name and address, and also a volume or issue number or a date written by hand
   on the masthead. Read the print under them. Handwriting that is part of the publication itself is read normally.
7. **Not extracted at all**:
   - **the contents of the issue** – articles, reports, stories, notices, advertisements, their titles, headings,
     authors and signatures, section headings ("Politický přehled", "Feuilleton"), the table of contents; their
     persons are never agents;
   - running heads ("Obecné listy č. 5. 1861." over an article);
   - prices and subscription terms, places where issues are sold ("Jednotlivá čísla k dostání v administraci"),
     advertising terms; the editorial office, administration and expedition – address, hours, staff (only their town
     can be the place of publication, see [publication](#publication-imprint));
   - phone numbers, accounts, e-mail and web addresses; notes on manuscripts, letters, reprinting, postage;
   - offprint, approval and censorship notes ("Konfiskováno") and censored blanks;
   - **series and sections** the periodical is published in ("Knihovna Matice české, sv. 12", "Řada A", "Nová řada",
     "Neue Folge") – but a "Svazek", "Díl", "Band" that numbers the periodical itself is its volume;
   - a title of one issue of its own printed besides the title of the periodical (rare);
   - notes that the issue has supplements ("S přílohou …", "Mit der Beilage …");
   - the **founder**, the year of founding, dedicatees ("Založil Julius Grégr", "Begründet von …", "založen roku
     1873"); sponsors and patrons ("Pod protektorátem …"); mottoes and quotations in the masthead;
   - the owner, when another publisher is printed (see [publication](#publication-imprint));
   - statements of illustrations apart from the title, © notices, life dates and real names, circulation, number of
     pages, and any other note that fits no field.
8. **One value, one place** – unless it plays several roles: a firm that published and printed → `publisher` and
   `manufacturePublisher` (and its place in both); a person in two roles ("Vydavatel a odpovědný redaktor Josef
   Hnilička") → the publisher and an editor agent; a body whose report, bulletin or organ the periodical is → in the
   title or subtitle and as an `issuingBody` agent; a frequency word in the subtitle → there and in `frequency`; a
   description printed with a name → in the statement and in the person's `description`. Never repeat a value in the
   same role.
9. **One object per printed statement**: each object of `periodical`, `publication`, `manufacture`, `distribution` is
   one statement on the page; `agents` has one object per person or body. A typical page has one title, one imprint
   and at most one printer statement. The same statement printed twice (in another language, or in the masthead and
   the imprint) is still ONE statement – only a title in another language gives a second `periodical` object. When you
   cannot tell which statement a value belongs to, keep the values in ONE object.

## Quick reference

| Field | In short |
|---|---|
| [`periodical[]`](#periodicalperiodicaltitle) | One object per title; a second one only for a parallel title in another language. |
| [`periodical.periodicalTitle`](#periodicalperiodicaltitle) | Title of the periodical from the masthead or title page, without numbers and dates that change per issue. |
| [`periodical.periodicalSubTitle`](#periodicalperiodicalsubtitle) | Other title information: kind, scope, audience, "Orgán …"; parts joined in printed order. |
| [`periodical.lang`](#language-originallanguage-lang) | Language code of the title (cze, ger, slo …). |
| [`supplement`](#supplement) | `true` only on a page of a supplement (příloha, Beilage). |
| [`volume.volumePartNumber`](#volume) | Number of the volume without "Ročník / Jahrgang / Svazek": "Ročník XII." → "XII". |
| [`volume.volumeDateIssued`](#volume) | Year or period of the volume; on an annual publication the year it is for: "ZA ŠKOLNÍ ROK 1908-1909" → "1908-1909". |
| [`issue.issuePartNumber`](#issue) | Number of the issue without "Číslo / Nr. / Heft": "Čís. 12" → "12"; also the ordinal of a yearbook or report: "XXIV. VÝROČNÍ ZPRÁVA" → "XXIV". |
| [`issue.issueDateIssued`](#issue) | Date of the issue, without weekday and "dne": "1. března 1861". |
| [`issue.issuePartName`](#issue) | Special issue or edition: "Vánoční číslo", "Ranní vydání", a variant mark "*". |
| [`frequency`](#frequency) | Frequency statement whole ("Vychází každou sobotu"), else the frequency word of the subtitle ("týdeník"). |
| [`statementOfResponsibility`](#statementofresponsibility) | Every statement naming who edits, writes, contributes to or issues the periodical, copied WHOLE. |
| [`agents[]`](#agents) | One object per person or body responsible for the periodical. |
| [`agents.role`](#agents) | editor, contributor, author, translator, illustrator, photographer, composer, reviewer, issuingBody, other. |
| [`agents.type`](#agents) | personal, corporate, conference, family. |
| [`agents.name`](#agents) | Name as printed (same case and inflection), without role words and academic titles. |
| [`agents.termsOfAddress`](#agents) | Academic titles and honorifics printed with the name: "Dr.", "Prof.", "P." |
| [`agents.description`](#agents) | Position, profession or affiliation printed with the name, whole. |
| [`etal`](#etal) | "a kol.", "a jiní", "u. a." as printed. |
| [`publication[]`](#publication-imprint) | The imprint: one object per publisher's statement. |
| [`publication.placeTerm`](#publication-imprint) | Place of publication as printed, also from the dateline: "V Praze", "Wien". |
| [`publication.publisher`](#publication-imprint) | Publisher or issuer without "vydává / nákladem / Verlag von". |
| [`publication.publisherInferred`](#publication-imprint) | `true` only when the publisher is derived ("nákladem vlastním", an owner), not printed as publisher. |
| [`publication.dateIssued`](#publication-imprint) | Date in the imprint (title pages of volumes and annual publications), never the issue date. |
| [`manufacture[]`](#manufacture-printer) | Printer's statement: `manufacturePublisher`, `manufacturePlaceTerm`, `manufactureDate`. |
| [`distribution[]`](#distribution) | Seller on commission ("V komisi …"): `distributor`, `distributionPlaceTerm`, `distributionDate`. |
| [`issn`, `isbn`](#issn-isbn) | Every ISSN / ISBN printed, without the label, with its qualifier. |
| [`language`](#language-originallanguage-lang) | Language(s) of the text = language of the title; more only when the page says so. |
| [`originalLanguage`](#language-originallanguage-lang) | Language the whole publication was translated from, only when printed. |

## Fields in detail

### periodical.periodicalTitle

- The title as printed in the masthead or on the title page ("Národní listy", "LUMÍR", "Obecné listy naučně a
  zábavné", "Jahresbericht des k. k. Staats-Obergymnasiums zu Landskron in Böhmen").
- **Read a decorative masthead title from the image, letter by letter.** The OCR often misreads or misses it, and the
  model sometimes puts in a different title (see [errors](#most-frequent-model-errors)).
- **A number or date that changes from issue to issue is not part of the title**: the ordinal of a report or yearbook
  ("XXIV. VÝROČNÍ ZPRÁVA …"), the year it is for ("… ZA ŠKOLNÍ ROK 1908-1909", "Kalendář … na rok 1893"), a volume or
  issue number. Leave them out with the words joining them, and put them into `issue` / `volume`: "XXIV. VÝROČNÍ ZPRÁVA
  C. K. STÁTNÍHO GYMNASIA V JINDŘICHOVĚ HRADCI ZA ŠKOLNÍ ROK 1908-1909" → title "VÝROČNÍ ZPRÁVA C. K. STÁTNÍHO GYMNASIA
  V JINDŘICHOVĚ HRADCI", `issuePartNumber` "XXIV", `volumeDateIssued` "1908-1909". A number that is part of the name
  stays ("Revue XX. století", "Věstník Jubilejní výstavy 1891").
- A body grammatically joined to the title stays in it ("Věstník Ústřední jednoty českých hospodářských
  společenstev"); when it is the body whose report, bulletin or journal it is, it is also an `issuingBody` agent, named
  as printed in the title.
- A phrase that grammatically continues the title stays in it ("Časopis pro pěstování mathematiky a fysiky"), unless
  set apart by a colon or printed as a separate block.
- A title printed in two languages (bilingual masthead) → one `periodical` object per language, in printed order.
- The title of a supplement is the title printed on it, whole ("Zábavná příloha Národních listů").

### periodical.periodicalSubTitle

- Other title information printed with the title, joined in printed order into one text: kind and scope, audience,
  program ("Politický týdeník", "Časopis věnovaný zájmům učitelstva", "Nezávislý list pro kraj …"), and the organ
  statement ("Orgán sociálně demokratické strany" – the body is also an `issuingBody` agent).
- Not a subtitle: a frequency statement ("Vychází každou sobotu" → only `frequency`), a statement of responsibility,
  notes on supplements, prices, addresses.
- When the boundary between title and subtitle is unclear, keep everything in `periodicalTitle`.

### supplement

`true` when the page belongs to a supplement (příloha, Beilage) – a separately titled or numbered addition printed as
such ("Příloha „Mlynářských Novin“ k číslu 1.", "Beilage zum Prager Tagblatt", "Literární příloha"). The number and
date of the issue it belongs to ("k číslu 1.", "zu Nr. 45 vom 3. März 1910") go to `issue`. A note "S přílohou …" in
the masthead of an issue does not make the page a supplement.

### volume

- **Fill everything printed.** Most pages print both the volume and the issue numbering, often in different places
  ("Ročník XII." in one corner, "Číslo 9." in the other, the date under the title or at the foot) – look over the whole
  page. Never leave out a printed value because the page "looks like" a volume title page or an annual publication.
- `volumePartNumber` without the numbering words: "Ročník XII." → "XII", "Roč. 40." → "40", "Ročník prvý" → "prvý",
  "SVAZEK PRVNÍ." → "PRVNÍ", "Erster Band." → "Erster", "Ročník 1895" → "1895".
  - A parallel numbering stays with it ("XI. (XII.)"); both numbers of a double volume too ("Ročník XI. a XII." →
    "XI. a XII"). The same number printed in two languages is given once.
- `volumeDateIssued`: the year or period of the volume, without "za rok", "na rok", "roku", "für das Jahr": "Ročník
  XII. 1912" → "1912", "ZA ŠKOLNÍ ROK 1908-1909" → "1908-1909", "für das Schuljahr 1907/8" → "1907/8".
  - On a **yearbook or annual report** the year or period it is for is always the `volumeDateIssued`, also when
    printed with the ordinal. The year in its imprint ("V PRAZE 1909.") is `publication.dateIssued`.
  - "Ročník 1895" – a year as the designation of the volume – is its `volumePartNumber`, not its date.

### issue

- `issuePartNumber` without the numbering words: "Číslo 5." → "5", "Čís. 12" → "12", "Nr. 45" → "45", "Číslo čtvrté"
  → "čtvrté".
  - **The ordinal of a yearbook, annual report, calendar or proceedings is the issue number** ("XXIV. VÝROČNÍ ZPRÁVA"
    → "XXIV", "Sechsunddreißigster Jahresbericht" → "Sechsunddreißigster") – the national standard (NDK) numbers
    annual publications as issues. Only when printed as the number of a volume ("Ročník XII." on a yearbook) is it
    the `volumePartNumber`.
  - A double issue is one number ("5—6", "Číslo 11. a 12." → "11. a 12"); a parallel or running number stays with it
    ("6 (18)", "5. (Běžné číslo 245.)"). The same number in two languages is given once ("Čís. 1." and "Nr. 1." → "1").
  - A bare number without "Ročník" or "Číslo" is the issue number – unless another number on the page is printed as
    the issue number; then the bare one is the volume number.
- `issueDateIssued`: the date of the issue, printed with its number or in the dateline, day, month and year as
  printed, without the weekday and "dne / am / vom": "V Praze, v pátek dne 1. března 1861." → "1. března 1861" (the
  place goes to `placeTerm`), "KVĚTEN 1887." → "KVĚTEN 1887". A day and month printed apart from the year are one date.
  A date printed in two languages is given once, in the language of the first title.
- `issuePartName`, as printed: the name of a special issue ("Vánoční číslo", "Jubilejní číslo", "Festnummer"), the
  edition ("Ranní vydání", "Abendblatt", "Zvláštní vydání", "Vydání pro Moravu") and a variant mark ("*", "**")
  beside the number or title; several joined in printed order with a space.
- **Which date goes where**: with the issue number or in the dateline → `issueDateIssued`; with the volume number, or
  the year an annual publication is for → `volumeDateIssued`; in the imprint with place and publisher →
  `publication.dateIssued`. One date goes into one field only.

### frequency

1. A frequency statement, copied whole: "Vychází každou sobotu", "Vychází 1. a 15. každého měsíce", "Erscheint
   wöchentlich zweimal" – only the sentence about the frequency, not the prices and addresses printed with it.
2. Otherwise the frequency word of the subtitle or title, the word alone: "Politický týdeník" → "týdeník", "Měsíčník pro
   literaturu a umění" → "Měsíčník", "Deutsches politisches Wochenblatt" → "Wochenblatt" (the subtitle stays whole).
3. Otherwise `null`. "list", "časopis", "noviny", "Zeitschrift" are not frequencies; never derive it from the dates.

### statementOfResponsibility

- Every statement naming those who edit, write, contribute to, assist with or issue the periodical, copied WHOLE with
  role words and descriptions, one element per statement, in printed order: "Odpovědný redaktor Ludvík Frank v Táboře",
  "Rediguje Karel Kadlec, professor gymnasia", "Majitel, vydavatel a odpovědný redaktor Fr. Hruška", "Za spolupůsobení
  předních odborníků rediguje Prof. Dr. K. Preis", "Podává ředitel Jan Novák", a body printed as a heading at the top
  of the page.
- A body issuing the periodical, printed in the title area ("HERAUSGEGEBEN VON DER GESELLSCHAFT FÜR …" under the
  title) is a statement too; the body is also the `publisher`.
- Not statements: the imprint ("Vydává Hospodářský spolek …", "Nákladem vlastním" among the publication notes), the
  printer statement, the title or subtitle naming the body whose organ it is, the authors of the contents.
- **Check both ways**: every agent printed outside the title, subtitle, imprint and printer statement is in a
  statement; every person or body a statement names as responsible is in `agents` (unless excluded below).

### agents

- One object per person, family or body responsible for the periodical, in printed order. Several editors of one
  statement → one object each. A person in two roles → two objects.
- `role`:

  | role | typical wording |
  |---|---|
  | `editor` | "redaktor", "odpovědný redaktor", "zodpovídá", "šéfredaktor", "rediguje", "řídí", "vede", "za redakce", "redakční rada" (a body), "Schriftleiter", "verantwortlicher Redakteur", "redigiert von", "pořádá", "upravil", "herausgegeben von" a person printed with the title, "uspořádal" / "sestavil" an annual publication |
  | `contributor` | a regular contributor to the whole periodical: "spolupracovník", "za spolupůsobení", "hlavní účastníci", "za přispění", "s přispěním" ("S přispěním sboru profesorského podává …" → contributor "sboru profesorského"), "unter Mitwirkung von", "Mitarbeiter" |
  | `author` | the author of a whole annual publication: "podává", "napsal", "sepsal", "erstattet von", or a name with no role word under the title of an annual report |
  | `translator`, `illustrator`, `photographer` | of the whole publication: "přeložil", "Ilustruje", "Kreslil", "Kreslí", "Vyobrazení:", "Illustrationen von" |
  | `composer` | the music of a music periodical or supplement: "hudbu složil", "Musik von" |
  | `reviewer` | rare: "recenzent", "lektoroval", "odborný lektor" |
  | `issuingBody` | the body responsible for the periodical: a heading at the top of the page, the body named in the title as the one whose report or journal it is, the body of an organ statement ("Orgán sociálně demokratické strany" → "sociálně demokratické strany", as printed, without "orgán") |
  | `other` | last resort, an unusual role printed with a role word: "za pomoci", "s asistencí", "unter Beihilfe von" |

  - A body printed only as the one who issues or publishes the periodical ("Vydává …", "Nákladem …", "Herausgegeben
    von der …") is the **publisher**, not an agent; when it is also the heading, title body or organ body, it is both.
  - A name without a role word: on the title page of an annual publication, a person is an `author` and an
    institution an `issuingBody`; in the masthead of a newspaper, a person printed with no role is not extracted.
  - A role the list does not have: use `other`, choose the `unsure` flag and write the role into the note.
- `type`: `personal` (a person, also initials, a pseudonym or a cipher), `corporate` (an institution, society, party,
  school, firm, editorial board, committee, cooperative), `conference` (a congress or assembly responsible for the
  periodical, with its number, place and date), `family` ("rodina …", "Familie …").
- `name` as printed, keeping order, case and inflection ("za redakce Karla Kadlece" → "Karla Kadlece"), without role
  words and academic titles; pseudonyms and ciphers are not expanded.
- `termsOfAddress`: academic titles and honorifics, each as printed ("Prof. Dr. K. Preis" → `["Prof.", "Dr."]`,
  "P." for a priest). `description`: position, office, profession, workplace printed with the name, each statement
  whole ("professor gymnasia v Táboře", "c. k. gymn. ředitel"). A title stating a position ("c. k. professor",
  "ředitel ústavu") is a description. Both always `[]` when the type is not `personal`.
- **Not agents**: the authors and persons of the contents; the persons of advertisements; the administration and
  expedition staff ("administrátor"); the owner (unless also the editor; as publisher → `publisher`); founders,
  patrons, sponsors, dedicatees; persons of a series; a person printed only by an office, with no name ("podává ředitel
  ústavu" – the statement keeps the words); the place where an editor lives.

### etal

When the page says there are more editors or contributors than it names: "a kol.", "a jiní", "u. a." as printed;
otherwise `null`. A phrase naming no one ("Za spolupůsobení předních odborníků") stays in its statement.

### publication (imprint)

- `placeTerm`: the town as printed, with its district when part of it ("V PRAZE II"), one element per place. It is
  often in the **dateline** of the issue ("V Praze, v pátek dne 1. března 1861" → "V Praze").
  - The preposition stays when the name is inflected after it ("V Praze", "Ve Vídni", "Na Smíchově"); it is dropped
    when the name is in its basic form ("in Leipzig" → "Leipzig", "zu Wien" → "Wien").
  - No street, house number or postal code. The address of the editorial office or administration gives no place –
    unless no other place of publication is printed; then its town is the place ("Redakce a administrace v Táboře,
    Palackého tř. 12" → "v Táboře").
  - The same place printed twice → once. The printer's place goes to `manufacturePlaceTerm`; places of persons are not
    extracted.
- `publisher`: the one who publishes ("nákladem", "Verlag von", "Verlag:") or issues the periodical ("vydává",
  "vydavatel", "Herausgeber", "herausgegeben von" a body) – both are publishers; one element per publisher, without
  role words and trade words ("Vydává Hospodářský spolek pro okres Jičínský" → "Hospodářský spolek pro okres
  Jičínský").
  - **The owner** ("majitel", "Eigentümer"): printed also as publisher ("Majitel a vydavatel …") → the publisher,
    `false`; printed only as owner → the publisher only when no other publisher is printed, `true`; otherwise not
    extracted ("Majitel: Eduard Ruffer. — Vydavatel a redaktor: Hynek Lang." → publisher "Hynek Lang").
  - The editorial office and administration are not publishers.
  - One publisher printed several times (two languages, heading and imprint) → ONE publisher in ONE form: the one in
    the language of the title, else the one in the imprint, else the first printed.
  - **"Nákladem vlastním", "Im Selbstverlage", "nákladem redakce"** – never copy the phrase. The publisher is: the one
    the same statement names (`false`); else the one the phrase names by role ("Selbstverlag der Schule" under the title
    "Jahresbericht der k. k. Staats-Realschule in Pilsen" → "k. k. Staats-Realschule in Pilsen"; "nákladem redakce" →
    the editors) (`true`); else the `issuingBody` (`true`); else the editors or authors of an annual publication
    (`true`); else none. "Nákladem Dra Zdeňka Tobolky" names the publisher: `false`.
- `publisherInferred`: `true` only for a publisher derived as above; never type square brackets.
- `dateIssued`: the date in the imprint – typically at the foot of the title page of a volume or of an annual
  publication ("V PRAZE 1908.", "NÁKLADEM … 1897.") – without "roku". **Never the date of the issue or the year of the
  volume**; on the first page of a newspaper it is usually `null`.

### manufacture (printer)

- Only when the page says who printed the periodical – with a role word ("tiskem", "tiskl", "tiskne", "Druck von",
  "Tisk:") or as a printing house printed on its own, usually at the foot of the page or of the last column.
- `manufacturePublisher` without role words, rank words and a firm word repeating the role: "Tiskem knihtiskárny
  Birguse a Riedla" → "Birguse a Riedla", "Knih- a kamenotiskárna Karla Habichta" → "Karla Habichta", "Druck von Heinr.
  Mercy in Prag" → "Heinr. Mercy" + place "Prag". Official names stay ("ROLNICKÁ TISKÁRNA", "Družstevní
  knihtiskárna"). "Tiskne a vydává …", "Druck und Verlag von …" → printer and publisher.
- `manufacturePlaceTerm` follows the `placeTerm` rules; `manufactureDate` only when the printer statement has its own
  date.

### distribution

A firm named as the one selling the periodical on commission, apart from the publisher ("V komissi Fr. Řivnáče,
knihkupce v Praze" → distributor `["Fr. Řivnáče"]`, place `["v Praze"]`; "In Kommission bei …", "zu haben bei …").
The administration and the places where single issues are sold are not distributors.

### issn, isbn

- `issn`: every ISSN of the periodical, without "ISSN" and brackets, with a qualifier ("0862-5832 (print)"). An ISSN
  printed with a series is left out.
- `isbn`: every ISBN (usually on a yearbook or special issue), without "ISBN", with its qualifier ("80-7004-015-2
  (brož.)").

### language, originalLanguage, lang

- `language` = the language of the first title. Add more only when the page says the text is in more languages, or the
  whole masthead or title page – title, statements and imprint – is printed in two languages side by side. A parallel
  title alone adds nothing.
- `originalLanguage` only when the page says the whole publication is translated ("Z ruštiny přeložil …" on a
  translated yearbook); `[]` otherwise.
- `lang` of a title: the language of its text; `null` for a proper name or a number only.
- Codes are ISO 639-2/B: `cze`, `slo`, `ger`, `eng`, `fre`, `ita`, `lat`, `pol`, `rus`, `hun`, `hrv`, `slv`, `heb`,
  `yid` …; a language without its own code is `mis`. Not `ces`, `deu`, `cs`.

## Most frequent model errors

From a comparison of the model with a larger one on 100 pages:

1. **Decorative masthead titles misread or replaced** – the model sometimes gives a different title than printed
   ("VĚSTNÍK" for "NA STRÁŽ", "PŘÍTEL LIDU" for "DIVADELNÍ MÁJE"). Always compare the title letter by letter with the
   image.
2. **Letter case of small capitals** – names, offices and imprints set in small capitals written all in capitals
   ("FRANTIŠEK PASTRNEK", "UNIV. PROF."), or capitals turned into sentence case (General rules 3).
3. **Values left out or added**: a German subtitle, a frequency statement, an agent or its type missing; a line that is
   not a subtitle ("Veröffentlicht am Schlusse des Schuljahres") taken as one.
4. **Where a value starts and ends**: a statement of responsibility cut short or merged with the next one, an agent
   name extended over a list of other bodies, a title cut to one word of it.
5. **Title / subtitle split**, a frequency statement left in the subtitle.
6. **Numbering of annual publications**: the ordinal as the volume number instead of the issue number, the year it is
   for as the issue date, the imprint year as the volume date.
7. **Contents taken as data**: an article's author as an agent, a headline as the title or subtitle.
8. A stamp or handwritten number or date taken as a value.
