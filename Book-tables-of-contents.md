Each task shows **one complete book table of contents (TOC)** and its proposed
JSON. Several consecutive scans may be joined into one long image. Correct the
JSON against all of those scans, then submit. The task is complete when you have
checked the whole TOC, including its last page, even if little needed changing.

- [Interface and hints](#interface-and-hints)
- [Editing the JSON](#editing-the-json)
- [Page order and hierarchy](#page-order-and-hierarchy)
- [Fields](#fields)
- [Repetition and shared references](#repetition-and-shared-references)
- [Final check](#final-check)

## Interface and hints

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

The only root field is `entries`, a list in TOC reading order. Keep every required
key in each object; absence is `null` for a single value or `[]` for a list. Do
not add geometry, confidence, author arrays, book metadata or new field names.

Use double quotes for text. Separate list items with commas and avoid trailing
commas. A straight quote inside text needs `\"`; Czech quotes „…“ need no escaping.
Numbers `tocPage` and `level` are integers without quotes. Printed numbers in
`partNumber` and `pages` are strings with quotes. No field is named `ordinal`.

For a new entry, copy the whole entry template and insert it at its actual place
in the list. Correct the levels of its descendants when adding/removing a grouping
heading. There are no entry-index pointers to repair; page references are stored
independently on each entry. `tocPage` refers to fixed source scans and does not
change when entries move within the list.

Submission is not a guarantee the JSON is valid: the export checks syntax,
duplicate keys, the schema, image indexes and hierarchy. Errors are returned for
correction. The `reprocess` and `unusable` flags exclude the proposal from reviewed
JSON; they do not automatically call another model.

## Page order and hierarchy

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

## Fields

| Field | What to record |
|---|---|
| `tocPage` | Zero-based scan where this entry begins; never the printed chapter page or scan's physical index. |
| `level` | Position in the visible hierarchy, starting at 1. |
| `kind` | `item` for a listed chapter/content unit; `heading` for a grouping heading. Both participate in hierarchy. |
| `partNumber` | Numbering component only: `VIII`, `3.2`, `a`, `čtvrtá`; null if absent. |
| `designation` | Full printed marker: `Kapitola VIII.`, `§ 1.`, `Kapitola čtvrtá`; null if absent. |
| `titleInfo` | A list of language versions, each with `title`, `description`, and `lang`. |
| `titleInfo[].title` | Complete title/subtitle wording; null if absent. Keep names or citations printed as part of it. |
| `titleInfo[].description` | The complete explanatory chapter synopsis as one continuous string; null if absent. |
| `titleInfo[].lang` | Language of that title/description, using allowed ISO 639-2/B codes, e.g. `cze`, `ger`, `eng`, `fre`, `hun`; null if unclear. |
| `pageReference` | Whole printed destination reference, without leaders or labels such as "str."; null if absent. |
| `pages` | Parsed references, in source order: strings for singles and start/end objects only for explicit ranges. |

Numbering words stay in `designation`. For "Kapitola čtvrtá", use
`partNumber: "čtvrtá"`, not `4`. If a designation is printed above its own title,
keep both in one entry; do not invent an extra parent for that arrangement.

A heading has a title but may have no destination reference. `kind` indicates
its probable function; `level` supplies the actual hierarchy. An uncertain kind
does not justify deleting a visible grouping level.

A synopsis is informative text explaining a chapter's contents, not a list of
child entries. Preserve its complete wording in `description`; inline page
references stay in the description rather than becoming the chapter's `pages`.
Several ordinary lines or scan fragments should form one natural continuous
string. Join typesetting-only word breaks, retaining real compound hyphens.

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

For page references, preserve Roman/Arabic numbering and any prefixes/suffixes:

```json
"pageReference": "58, 35, 81—83, vii",
"pages": ["58", "35", {"start": "81", "end": "83"}, "vii"]
```

Do not sort, deduplicate, merge or calculate missing end pages from the following
entry. A single page is just a string, never an object with `end: null`. Keep an
unusual printed locator in `pageReference` with `pages: []` when it cannot be
parsed safely. Do not substitute the TOC scan's own folio.

## Repetition and shared references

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

## Final check

1. Check the entire joined TOC, including the last scan and transitions between scans.
2. Check all grouping headings and levels, especially when a heading was added.
3. Check chapter numbering separately from destination pages.
4. Check repeated titles/references against their own entry, not the hint location.
5. Check possible omission hints without adding text already present in JSON.
6. Check multilingual versions and continuous descriptions are grouped correctly.
7. Keep all required keys and valid JSON, then submit; use a flag/note only when needed.
