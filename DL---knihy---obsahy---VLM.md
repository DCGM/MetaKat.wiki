**Label Studio:** [DL - knihy - obsahy - VLM - pub](https://label-studio.semant.cz/projects/142/data)

Each task shows **one complete book table of contents (TOC)** and its proposed
JSON. Several consecutive scans may be joined into one long image. Correct the
JSON against all of those scans, then submit. The task is complete when you have
checked the whole TOC, including its last page, even if little needed changing.

- [The task](#the-task)
- [Editing the JSON](#editing-the-json)
- [General rules](#general-rules)
- [Quick reference](#quick-reference)
- [Fields in detail](#fields-in-detail)
- [Most frequent model errors](#most-frequent-model-errors)

## The task

The image is the authority. OCR and boxes help navigation; a box can be missing,
wrong or attached to another occurrence of the same text. **Do not rewrite the
JSON just to agree with a box, and do not edit the boxes.**

- **Document online** opens the first source page of this TOC in the owning
  library or ČDK. Continue to neighboring scans there when a clearer view is
  needed. Links are not permission to add chapters outside the supplied TOC.
- **Source-page markers** are thin grey horizontal boxes. Click one to see
  `tocPage: 0`, `tocPage: 1`, etc. These identify the original scans, not printed
  destination pages. Count from zero, top to bottom.
- **Title colors represent hierarchy levels**, with a legend beside each image.
  Level 1 is the top level; all language variants of an entry have its level color.
  Colors describe the initial prediction and do not update when JSON is edited.
- Colored **field hints** show where values were matched. Clicking one identifies
  its exact path, such as `entries[12].titleInfo[0].title`. Entry indexes start at
  zero. Hide all boxes or selected labels using the region list's eye controls.
  These boxes describe the initial proposal: editing or reordering the JSON does
  not realign them, so their entry indexes can become outdated during correction.
- Black **unusedText** hints identify prominent OCR text not covered by matched
  words. Orange **possibleMissingEntry** hints identify uncovered text beside a
  page-like reference. Both are suggestions to inspect, not confirmed omissions.
  A title can already be in the JSON but have no matching box. OCR mistakes,
  stamps, advertisements, body text and TOC banners can also trigger hints.
  Add an entry only after confirming the printed TOC and checking it is absent.
- Expand the **warning panels** for values without highlights, fuzzy matches,
  possible omissions, or boxes outside an entry's starting scan. A continuation
  can legitimately extend onto the next scan; a misplaced box alone is not a
  transcription error.
- **Templates** under the editor provide a new entry, language version and page
  range. Copy into the appropriate list and set the correct page and level.

Choose at most one flag, only when needed:

| Flag | Meaning |
|---|---|
| `unsure` | You corrected the TOC but a particular issue needs another review. Explain in the note. |
| `reprocess` | The proposal is too confused to correct manually. Explain and set it aside for reprocessing. |
| `unusable` | The sample is not a usable TOC or is genuinely unreadable; exclude it from reviewed data. |

Some proposals already have `unsure` and a note identifying known missing content or a dataset-scope question. Read that note, correct and clear the flag when resolved, or retain/update it for further archive review. Proposals may come from either extraction model; use the same transcription rules.

Usually leave the flag empty. A difficult OCR match or a few missing boxes does
not make the sample unusable. If a very long image cannot load, use the online
link and report the display problem in the note; do not judge the book's contents
unusable merely because the browser cannot display the composite.

## Editing the JSON

- The only root field is `entries`, a list in TOC reading order. Keep every required
  key in each object; absence is `null` for a single value or `[]` for a list. Do
  not add geometry, confidence, author arrays, book metadata or new field names.
- Use double quotes for text. Separate list items with commas and avoid trailing
  commas. A straight quote inside text needs `\"`; Czech quotes „…“ need no escaping.
  Numbers `tocPage` and `level` are integers without quotes. Printed numbers in
  `partNumber` and `pages` are strings with quotes. No field is named `ordinal`.
- For a new entry, copy the whole entry template and insert it at its actual place
  in the list. Correct the levels of its descendants when adding/removing a grouping
  heading. There are no entry-index pointers to repair; page references are stored
  independently on each entry. `tocPage` refers to fixed source scans and does not
  change when entries move within the list.
- Submission is not a guarantee the JSON is valid: the export checks syntax,
  duplicate keys, the schema, image indexes and hierarchy. Errors are returned for
  correction. The `reprocess` and `unusable` flags exclude the proposal from reviewed
  JSON; they do not automatically call another model.

## General rules

1. **Only what is printed in the supplied TOC.** Read every supplied scan, including the last one and all
   transitions between scans. Add missing entries and remove unsupported ones. Do not complete unreadable values
   from OCR alone, outside knowledge or the online catalogue.
2. **Copy exactly as printed** – same spelling, casing, word order, abbreviations and old orthography. Do not
   modernize, translate or correct misprints. Join line breaks with a single space and join words hyphenated only
   by a line break; keep real compound hyphens. Join letterspaced letters into words.
3. **Read letter case from the image.** Full-size capitals stay uppercase. In small caps, full-height initials
   stay uppercase and smaller capitals become lowercase. Do not copy the OCR's capitalization.
4. **No end punctuation**: drop a final period, comma, colon, semicolon, slash or equals sign used only to end or
   separate a title value. Keep internal punctuation, question/exclamation marks, enclosing quotes/brackets and
   abbreviation/initial periods. Keep the complete marker punctuation in `designation`.
   Preserve printed ending punctuation in `description` and `pageReference`.
5. **Read the contents listing only.** Ignore unrelated material before or after it, generic OBSAH/CONTENTS
   banners, column labels, running headers, leaders and the TOC scan's own folio. A listed entry pointing to an
   index or bibliography is still an entry; a separate index or bibliography on the same scan is outside the TOC.
6. **One entry per listed unit.** Wrapped lines, subtitles, bylines and translations do not create children.
   Grouping headings do create levels. An image boundary never resets the hierarchy or splits an entry.
7. **Expand clear repetition**, using only the text actually replaced. Do not copy an unrelated parent heading
   into its children's titles, calculate page references or infer missing values from nearby entries.

## Quick reference

| Field | In short |
|---|---|
| [`tocPage`](#tocpage) | Zero-based scan where this entry begins; never the printed chapter page or scan's physical index. |
| [`level`](#level-kind) | Position in the visible hierarchy, starting at 1. |
| [`kind`](#level-kind) | `item` for a listed chapter/content unit; `heading` for a grouping heading. Both participate in hierarchy. |
| [`partNumber`](#designation-partnumber) | Numbering component only: `VIII`, `3.2`, `a`, `čtvrtá`; null if absent. |
| [`designation`](#designation-partnumber) | Full printed marker: `Kapitola VIII.`, `§ 1.`, `Kapitola čtvrtá`; null if absent. |
| [`titleInfo`](#titleinfo-title-lang) | A list of language versions, each with `title`, `description`, and `lang`. |
| [`titleInfo[].title`](#titleinfo-title-lang) | Complete title/subtitle wording; null if absent. Keep names or citations printed as part of it. |
| [`titleInfo[].description`](#titleinfodescription) | The complete explanatory chapter synopsis as one continuous string; null if absent. |
| [`titleInfo[].lang`](#titleinfo-title-lang) | Language of that title/description, using allowed ISO 639-2/B codes, e.g. `cze`, `ger`, `eng`, `fre`, `hun`; null if unclear. |
| [`pageReference`](#pagereference-pages) | Whole printed destination reference, without leaders or labels such as "str."; null if absent. |
| [`pages`](#pagereference-pages) | Parsed references, in source order: strings for singles and start/end objects only for explicit ranges. |

## Fields in detail

### tocPage

- Zero-based index of the original TOC scan where the entry starts. It is never the printed destination number
  or a physical database position. An entry continuing onto the next scan retains its starting `tocPage`.

### level, kind

Interpret the joined scans as one continuous TOC. A scan boundary does not start
a new level, end a section or split an entry. An entry or synopsis continuing on
the next scan remains one entry, with `tocPage` set to the scan where it starts.

Ignore unrelated material before the TOC on the first scan and after it on the
last scan. Do not add the overall banner "OBSAH" / "CONTENTS" as an entry merely
because an unused-text hint marks it. Keep real section/group headings.

Read sequential columns in the printed order, normally the entire left column
before the right. Side-by-side translations are different: language versions of
one entry belong together in its `titleInfo` list, not as separate TOC entries.

`entries` is a flat list: a parent is followed by its children, then the next
sibling. `level: 1` is the outermost level. A deeper level increases by one at a
time; returning to any earlier level is allowed. Indentation and typography are
evidence for hierarchy. A grouping heading adds a level for the items beneath it.
Do not make an introduction the parent of everything after it unless the TOC
actually groups those entries under it.

A heading has a title but may have no destination reference. `kind` indicates
its probable function; `level` supplies the actual hierarchy. An uncertain kind
does not justify deleting a visible grouping level.

- `item` can have children or no printed page reference. A part or chapter is not automatically a grouping
  heading merely because it contains other entries. When the distinction is unclear, prefer `item`.
- Correct the model's hierarchy from the image. Finding a missing grouping heading can move a whole section
  one level deeper; keep supported relationships rather than preserving mistaken levels to minimize edits.
- A full TOC has no fixed maximum depth. Do not invent an absent parent.

### designation, partNumber

Numbering words stay in `designation`. For "Kapitola čtvrtá", use
`partNumber: "čtvrtá"`, not `4`. If a designation is printed above its own title,
keep both in one entry; do not invent an extra parent for that arrangement.

- `designation` keeps the full marker and punctuation: `§ 1.`, `PART V:`, `a)`. `partNumber` keeps only the
  numbering component: `1`, `V`, `a`. Never convert Roman or written-out forms into Arabic digits.
- A year integral to a title, such as `1848 v Čechách`, is not an entry number or destination reference.
- A number-only entry remains an entry: use its designation/partNumber and `titleInfo: []` when it has no
  title or synopsis. With a synopsis but no title, use a titleInfo object with `title: null`.

### titleInfo: title, lang

- One object per printed language version, containing `title`, `description` and `lang`. Parallel titles belong
  to one entry. Keep complete title/subtitle wording and its internal joining punctuation in `title`.
- Keep names, responsibility wording, signatures and citations within title text, as required by this book-TOC
  schema. Do not extract agents. `Dr. Anna Nová: Les a voda` remains one title including the name and role wording.
- A review or citation listed in the TOC retains its citation and reviewer signature together as title text.
- Use allowed ISO 639-2/B codes such as `cze`, `slo`, `ger`, `eng`, `fre`, `lat`; `mis` for an identifiable
  language outside the schema's list, `null` when unclear. Do not infer the destination text's language.
- An identifier printed within an entry stays in its title with the printed label; there is no separate DOI field.

Copy spelling, case, abbreviations, old orthography and diacritics from the image.
OCR capitalization is unreliable. Do not modernize, translate, summarize or
expand ordinary abbreviations. Keep subtitle wording and its printed punctuation
within `title`; there is no separate subtitle field.

Drop punctuation used only to finish/separate a title value: a terminal period,
comma, colon, semicolon, slash or equals sign. Keep internal punctuation, final
question/exclamation marks, enclosing quotes/brackets and abbreviation/initial
periods. **Preserve the printed ending punctuation in `description` and
`pageReference`**, and keep the complete marker punctuation in `designation`.
Full-size capitals stay uppercase. In small-cap text, full-height initials stay
uppercase and smaller capitals become lowercase; judge this from the image.

### titleInfo.description

A synopsis is informative text explaining a chapter's contents, not a list of
child entries. Preserve its complete wording in `description`; inline page
references stay in the description rather than becoming the chapter's `pages`.
Several ordinary lines or scan fragments should form one natural continuous
string. Join typesetting-only word breaks, retaining real compound hyphens.

- A synopsis can exist with `title: null`. Do not invent a title from it or turn child titles into a synopsis.
- Keep inline page references inside the synopsis. They are not this chapter's destination `pages`.
- Attach a synopsis only to its printed language version. A continuation on another scan remains one string
  on the same entry, retaining the entry's starting `tocPage`.

### pageReference, pages

For page references, preserve Roman/Arabic numbering and any prefixes/suffixes:

```json
"pageReference": "58, 35, 81—83, vii",
"pages": ["58", "35", {"start": "81", "end": "83"}, "vii"]
```

Do not sort, deduplicate, merge or calculate missing end pages from the following
entry. A single page is just a string, never an object with `end: null`. Keep an
unusual printed locator in `pageReference` with `pages: []` when it cannot be
parsed safely. Do not substitute the TOC scan's own folio.

- Keep qualified or nonnumeric locators in `pageReference`; use `pages: []` when they cannot be represented safely.
- A parent's page is not automatically its children's page. A nearby number alone does not establish shared scope.

Expand clear repetition marks to the text they actually replace. For example,
"Pěstování smrku" followed by "〃 borovice" becomes "Pěstování smrku" and
"Pěstování borovice" when the mark clearly repeats "Pěstování". Marks can resemble
`〃`, `″`, `–II–` or `-|-`; do not treat every dash or quote as a repetition mark.

A blank repeated prefix can also be expanded when alignment/layout makes its
scope clear. This does not add a hierarchy level. Do not automatically copy a
standalone grouping heading into all its children's titles.

When a bracket or explicit scope assigns one printed page reference to several
entries, repeat that reference and its parsed pages on each entry. Likewise
expand clear ditto marks in the reference column. Do not guess sharing merely
because a number is nearby. If the antecedent or scope is unclear, retain the
readable unresolved text rather than inventing a value.

## Most frequent model errors

Check especially the cases emphasized by the extraction prompt and the coverage review. This is a review
checklist, not a measured ranking of error frequencies.

1. **Incomplete TOCs** – valid JSON can still omit a column, an intermediate section, a continuation or the final
   scans. Check the entire listing, including every page transition.
2. **Flattened or invented hierarchy** – missing grouping headings, a new level at a scan boundary, or an
   introduction incorrectly made parent of everything after it.
3. **One heading split into two entries** – a designation above its title or a wrapped line taken as a parent/child.
4. **Synopsis errors** – a synopsis treated as a title or child entries, cut short at a scan boundary, or its inline
   page references moved into the chapter's destination pages.
5. **Copied OCR wording or capitalization** – check historical spelling, full-size capitals and small caps.
6. **Repetition and shared references** – unresolved ditto marks, a repeated prefix expanded too far, or pages copied
   to neighbouring entries without printed shared scope.
7. **Page-reference errors** – the TOC scan's own folio used as a destination, references attached to the wrong row,
   or inferred range ends and reordered page lists.
8. **Extra bibliographic structure** – author arrays, a separate subtitle field or reviewed-work objects added even
   though this schema keeps that wording in `title`.

Before submitting, check all scans, headings and levels, numbering, language versions and continuous synopses.
Keep every required key and valid JSON; resolve or explain prefilled flags.
