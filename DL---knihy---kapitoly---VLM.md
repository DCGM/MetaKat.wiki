**Label Studio:** [DL - knihy - kapitoly - VLM - pub](https://label-studio.semant.cz/projects/141/data)

Each task shows one chapter or section destination page and the headings a model (Luna) read from it, as JSON.
**Correct the supplied entries so that their visible content says exactly what is printed on this page**, then
submit. Keep the hierarchy and source TOC indexes. Submitting means you have checked the whole page, even if
nothing needed changing.

- [The task](#the-task)
- [Editing the JSON](#editing-the-json)
- [General rules](#general-rules)
- [Quick reference](#quick-reference)
- [Fields in detail](#fields-in-detail)
- [Most frequent model errors](#most-frequent-model-errors)

## The task

- **Flag** – choose at most one, and only when needed; usually leave it empty:
  - `unsure` – the page is corrected, but a value, heading's function or association with the supplied TOC entry
    needs another check. Say which in the note.
  - `reprocess` – the proposal is too messy or confused to correct by hand. Explain and set it aside for
    reprocessing. The flag does not itself launch another model.
  - `unusable` – not a valid sample for this dataset, or genuinely unreadable; leave it out of reviewed data.
- **Hint boxes** show where designation, part number and title values were found in OCR. Click one to see the
  exact path, such as `entries[0].titleInfo[0].title`. Hide them using the region list's eye controls, all or per
  label. They are only a help: missing or misplaced boxes do not prove an error, and do not update as JSON changes.
- **Warnings** list values not found in OCR or differing from it. Check the image: the model or OCR may be wrong.
- **Original proposals** under the editor show the supplied TOC candidates, including entries the model omitted.
  Copy a whole supplied object if you confirm it belongs on this page. These proposals are context, not proof.
- The **destination-page link** opens the actual page in the digital library for a clearer view. **TOC-page links**
  open the relevant original TOC scans, in ascending source-image order. Use them to establish entry identity;
  do not copy their wording over a different heading visibly printed on the destination page.

Three tasks initially have `unsure` and a note: a possible running header, a song incipit versus its printed title,
and a photograph caption. Read the note, resolve and clear the flag if possible, or retain/update it for further
review. An empty proposal is not proof the page is unusable. Missing boxes alone do not justify a flag. If the image
fails to load, use the library link and report the display problem in the note.

## Editing the JSON

- Keep every key in each retained entry. A missing single value is `null` without quotes, a missing list is `[]`.
  Never add new field names, decision statuses, entry indexes, confidence or geometry.
- Text goes in double quotes. List items are separated by commas, without a comma after the last one.
  A straight double quote inside a value is written as `\"`; Czech quotes „…“ and »…« need nothing.
- `level` and `tocPage` are integers without quotes. `partNumber` is a string or `null`; there is no `ordinal` field.
- `entries` contains only confirmed supplied entries, in destination-page reading order. Remove absent entries;
  restore omissions only by copying an entry from the original proposals. **Strictly new entries are not allowed.**
- Keep `kind`, `level` and `tocPage` unchanged for every retained or restored entry. Reordering requires no
  entry-index pointer repairs.
- `pageReference`, `pages` and `titleInfo[].description` are omitted from this review. Do not add or correct them
  here. They remain stored with their associated entry and are restored on export.
- The export checks syntax, duplicate keys, the review schema and inherited entry metadata. If heavily edited
  entries cannot be associated safely, their hidden fields require manual association rather than guessing.
  Validation does not prove transcription accuracy. Valid `unsure` JSON is retained with its note;
  `reprocess` and `unusable` records are excluded from reviewed JSON.

## General rules

These apply to every visible field. The inherited TOC fields are the explicit exception to transcription from this page.

1. **Only what is printed on this page.** The TOC identifies candidates; the destination image determines their
   visible wording. Do not fill absent text from the TOC, OCR alone, other pages, the catalogue or your knowledge.
   If the entry's identity is established but a single value is absent or unreadable, use `null`; do not discard
   the entry solely because its TOC designation is missing here.
2. **Copy exactly as printed** – spelling, casing, word order, abbreviations, misprints and historical orthography.
   Do not modernize, translate or correct the book. Join wrapped lines with a space and layout-only hyphenation
   within a word; keep real compound hyphens. Join letterspaced letters into words.
3. **Read letter case from the image.** Full-size capitals stay uppercase: `LES A VODA` stays `LES A VODA`.
   In small caps, full-height initials stay uppercase and smaller capitals become lowercase; a word entirely in
   small caps without a full-height initial is lowercase. Never take casing from OCR.
4. **No end punctuation in title values**: drop a terminal period, comma, colon, semicolon, slash or equals sign
   used only to end/separate the value. Keep internal punctuation, final question/exclamation marks, enclosing
   quotes/brackets and abbreviation/initial periods. `designation` keeps its complete marker punctuation.
5. **Check every supplied candidate across the whole page.** Headings can occur in the middle of a page, within
   a column or below an illustration. Do not stop after the first match or trust a negative OCR alignment.
6. **Keep candidate identity fixed.** A TOC title can be shortened or worded differently. Use wording, numbering,
   heading layout and TOC context together; exact title equality is not required. A single printed heading does
   not establish every repeated same-title candidate elsewhere in the book. If identity is unresolved, use `unsure`.
7. **A heading must function as a heading.** A prose mention, bibliographic citation in body text, running header,
   page folio or another contents listing is not the candidate's opening heading. A standalone title, half-title
   or subtitle on a title leaf can be valid even without body text. Do not reject it merely because it resembles
   a book title page. Keep its supplied hierarchy and kind.
8. **No new entries or missing parents.** Retain only supplied candidates confirmed here. If an unrelated heading
   is visible, do not insert it; explain a consequential omission in the note. If no supplied candidate can be
   confirmed, keep `entries: []` and use `unsure` for an unresolved association or `unusable` for a clearly unsuitable
   page. This does not assert the section is absent from the whole book.

## Quick reference

| Field | In short |
|---|---|
| [`designation`](#designation) | Complete marker actually printed with the heading, including its label and punctuation; otherwise `null`. |
| [`partNumber`](#partnumber) | Number/letter component of the visible marker, without generic label or surrounding punctuation; otherwise `null`. |
| [`titleInfo[]`](#titleinfo-title) | One object per visible title language version, containing `title` and `lang`. |
| [`titleInfo.title`](#titleinfo-title) | Complete visible title and subtitle, without separate designation or folio. |
| [`titleInfo.lang`](#titleinfolang) | Language of that visible title, using allowed ISO 639-2/B codes; `null` if unclear. |
| [`kind`](#kind-level-tocpage) | Keep the supplied TOC value: `item` or `heading`. |
| [`level`](#kind-level-tocpage) | Keep the supplied TOC hierarchy depth; do not flatten or insert absent parents. |
| [`tocPage`](#kind-level-tocpage) | Keep the zero-based original TOC scan index; never the destination page number. |

## Fields in detail

### designation

- The full marker actually printed with the heading: `Kapitola VIII.`, `II.`, `a)`, `§ 1.`. Keep its label and
  punctuation; exclude the title and destination folio. Use `null` if no marker is visible/readable.
- A marker above its title is part of the same entry. Different lines or typefaces do not create another entry
  or parent. Do not fill a missing marker from the TOC.
- **Known problem**: a clear title is rejected because its TOC designation is absent on this page. Keep the
  identified entry, with `designation: null` and `partNumber: null` when appropriate.

### partNumber

- Only the number/letter component: `Kapitola VIII.` → `VIII`, `§ 1.` → `1`, `a)` → `a`, `2.3.1` → `2.3.1`,
  `Kapitola čtvrtá` → `čtvrtá`. Drop generic marker words and enclosing/separating punctuation.
- Preserve Roman, Arabic, alphabetic, compound and written-out forms. Do not convert, renumber or infer from a
  neighbouring entry. A year integral to a title is not automatically an entry number.
- Number-only headings retain their visible designation/partNumber and `titleInfo: []` when no title is visible.
  Do not invent a title from the TOC to fill the list.

### titleInfo: title

- Keep the complete visible title and subtitle together in `title`, including internal joining punctuation.
  A line break, colon or change of typeface does not introduce a separate subtitle field or another entry.
- Exclude a separate designation, page folio and ordinary opening prose. Chapter synopses are outside this review;
  do not turn a synopsis, epigraph or photograph caption into a title merely because it is near the heading.
- Responsibility wording printed as part of the heading stays in title under the book-TOC convention. Do not
  create an author array or copy a name present only in the TOC.
- Read every intervening line, including a tiny isolated `o` or `a` between large title lines.
- Check historical and Fraktur letters individually. Preserve printed `w`, `i/j/y`, accents and doubled consonants.
  Transcribe long-s as ordinary `s`; two long-s letters yield `ss`. Do not silently change `Swět` to `Svět` or `wíra`
  to `víra`.
- Keep one `titleInfo` object per language version visible here, in printed order. Do not copy a translation found
  only in the TOC or split translations into separate candidates. Use `null` for an unreadable title value;
  retain only the visible reading, without completing missing words from the TOC.
- Expand a clear printed repetition convention only when its antecedent and replaced span are established on
  the supplied page. Preserve the antecedent's spelling and case; do not invent a prefix from a TOC parent.
- **Known problems**: shortened TOC wording copied instead of the page title, omitted connecting words, historical
  spelling modernized, or an isolated title/half-title wrongly rejected because it has no body text.

### titleInfo.lang

- Language of the visible title, not a language inferred from the surrounding book or the TOC.
- Use allowed ISO 639-2/B codes such as `cze`, `slo`, `ger`, `eng`, `fre`, `lat`; `mis` for an identifiable language
  outside the schema's list, `null` if unidentifiable. Do not use `ces`, `deu` or `cs`.

### kind, level, tocPage

- **Keep all three supplied values unchanged.** `kind` and `level` describe the source TOC, whose hierarchy may
  not be recoverable from a destination page. A title leaf does not justify reclassifying the supplied entry.
- The page is a subset: it may start at `level: 2` or deeper, omit parents or skip levels between retained entries.
  Do not apply the full-TOC requirement to start at level 1 or include every intermediate parent.
- `tocPage` is the zero-based source TOC attachment on which the entry starts. It can be nonzero even though this
  task shows one destination image. It does not change when entries are reordered.

## Most frequent model errors

The prompt and local spot checks identified these review priorities. They are not a measured frequency ranking
for the whole dataset.

1. **Historical spelling changed** – `w` turned into `v`, doubled consonants shortened, or accents modernized.
   Inspect difficult heading words letter by letter.
2. **Small connecting words omitted** – especially isolated words between large title lines. Read the full heading
   block even when OCR skips a line.
3. **Title leaves wrongly rejected** – a supplied title, half-title or subtitle visibly printed on an isolated leaf
   omitted because the page does not look like a chapter opening.
4. **TOC wording copied** – a shortened title, absent designation or missing translation filled from the TOC instead
   of transcribing the destination page.
5. **Running headers, prose or captions accepted as headings** – check their function and supplied entry identity.
6. **Additional supplied headings missed** – inspect all candidates and the whole page, rather than only the first
   matched title.
7. **Repeated titles confused** – one visible heading assigned to several same-title TOC entries without establishing
   which section it represents. Use TOC context and numbering; flag unresolved associations.
8. **OCR capitalization copied** – full-size capitals lowered or small caps transcribed all uppercase.
9. **Inherited fields changed or new entries added** – keep `kind`, `level` and `tocPage`, restore only supplied
   candidates, and leave page references and descriptions outside the editor.
