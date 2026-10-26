Each task shows **one chapter or section destination page** and proposed JSON
derived from the book's table of contents (TOC). Check which supplied entries
appear as headings on this page and correct their printed text. The destination
page is the authority for wording; the TOC establishes the supplied entries and
their hierarchy. **Do not add entries outside the supplied candidates.**

- [Interface and hints](#interface-and-hints)
- [Which entries to keep](#which-entries-to-keep)
- [Editing the JSON](#editing-the-json)
- [Fields](#fields)
- [Titles and transcription](#titles-and-transcription)
- [Flags and notes](#flags-and-notes)
- [Final check](#final-check)

## Interface and hints

- The image shows the destination page, rather than the TOC. Inspect the entire
  page: a heading can occur below introductory text or in the middle of a page.
- The JSON editor grows with its contents up to a maximum height. Longer
  proposals scroll inside the editor; the remaining controls follow below it.
- Library links open the **destination page** and relevant **original TOC
  page(s)**. Multiple TOC links appear in ascending source-image order. Use the
  TOC to establish the identity of a shortened or substantially different title.
- Expand the original proposals to inspect supplied entries omitted from the
  current JSON. They are candidates to check, not instructions to retain them.
- Colored boxes locate designation, part number and title text matched in OCR.
  Clicking a box identifies its field path, such as
  `entries[0].titleInfo[0].title`. Indexes start at zero. Boxes describe the
  initial proposal and do not update when JSON is edited or reordered.
- Missing highlights and fuzzy-match warnings identify places to inspect.
  **Do not change correct JSON merely to agree with a box, and do not edit the
  boxes.** A missing or misplaced box does not prove a transcription error.

There are no destination-page source markers to reinterpret as TOC indexes:
each task has one destination image, while `tocPage` refers to the original
TOC attachments.

## Which entries to keep

Retain each supplied entry that is visibly printed as a relevant heading on
this page. Several supplied entries can belong on the same page. Remove a
proposed entry when it is absent or appears only as an incidental mention.
Restore an omitted entry only from the supplied original proposals and only
when its identity and heading on the page can be established.

The page title may be longer, shorter or worded differently from the TOC title.
Use numbering, the linked TOC and the complete visible heading to decide whether
it represents the same entry. Correct its text to the destination-page wording;
do not create a second entry for a changed title. A designation and its title
on separate adjacent lines still belong to one entry.

Running headers, prose mentions, lists of other chapters and photograph captions
are not automatically chapter or section openings. An isolated title or
half-title leaf can be valid even without body text. When the function or
association is uncertain, explain it in a note and use `unsure`.

If an unrelated heading is visible but is absent from all supplied candidates,
do not add it. Mention a consequential omission in the note for further review.
If no supplied entry can be confirmed, do not invent one to avoid an empty
`entries` list. Use `unsure` for an unresolved association or `unusable` when the
page clearly cannot serve this task.

## Editing the JSON

The only root key is `entries`, a list in the headings' reading order on the
destination page. Keep every required key. Use `null` for an absent single
value and `[]` for an empty list. Do not add confidence, geometry, entry indexes,
decision statuses or new field names.

The review view deliberately omits **`pageReference`, `pages` and
`titleInfo[].description`**. These remain associated with the original entries
and are restored during export. Do not add them to the editor or transcribe
destination-page folios or chapter synopses here.

Use double quotes for strings and commas between items, without trailing
commas. Escape a straight quote inside text as `\"`; Czech quotes „…“ need no
escaping. `level` and `tocPage` are integers; `partNumber` is a string or `null`.

Example of the review structure:

```json
{
  "entries": [
    {
      "designation": "Kapitola VIII.",
      "partNumber": "VIII",
      "titleInfo": [
        {"title": "Les a voda", "lang": "cze"}
      ],
      "kind": "item",
      "level": 2,
      "tocPage": 1
    }
  ]
}
```

This is a structure example, not an entry to insert into a task.

## Fields

| Field | What to check |
|---|---|
| `designation` | Full marker printed with this heading, e.g. `Kapitola VIII.` or `§ 1.`; `null` when absent. Preserve marker punctuation. |
| `partNumber` | Numbering component only, e.g. `VIII`, `3.2`, `čtvrtá`; `null` when absent. Do not convert written-out numbering into digits. |
| `titleInfo` | Visible title language versions, each containing `title` and `lang`. Keep versions belonging to the same supplied entry together. |
| `titleInfo[].title` | Complete visible title and subtitle; `null` when absent. Do not copy an absent title from the TOC. |
| `titleInfo[].lang` | Language of that visible title, using allowed ISO 639-2/B codes such as `cze`, `ger`, `eng`, `fre`; `null` when unclear. |
| `kind` | **Keep the supplied value.** `item` and `heading` describe the entry's role in the TOC. |
| `level` | **Keep the supplied value.** It describes TOC hierarchy, which this destination page may not reveal. |
| `tocPage` | **Keep the supplied value.** Zero-based original TOC image index, never the destination page number or its physical scan index. |

A page is only a subset of the TOC: its first entry may have `level: 2` or
deeper, and its first `tocPage` may be nonzero. Do not flatten the hierarchy,
insert absent parents or change `tocPage` to zero because the task has one image.
Preserve these fields when restoring an omitted supplied entry as well.

## Titles and transcription

Copy wording, spelling, case, abbreviations, historical orthography and diacritics
from the destination image. Do not modernize, translate, summarize or complete
text from the TOC. OCR capitalization is unreliable. Full-size capitals remain
uppercase; in small caps, preserve full-height initials as uppercase and read
smaller capitals as lowercase.

Read every line of a multiline heading, including small isolated connecting
words. Join typesetting-only line breaks and broken words into continuous text,
retaining real compound hyphens. In historical or Fraktur text, inspect letter
shapes carefully: do not silently replace `w` with `v`, alter `i/j/y`, or remove
doubled consonants. Transcribe long-s as ordinary `s`.

Keep the complete title and subtitle together in `title`, including internal
joining punctuation. Drop punctuation used only to finish or separate the title
value: a terminal period, comma, colon, semicolon, slash or equals sign. Keep
internal punctuation, final question/exclamation marks, enclosing quotes or
brackets, and abbreviation/initial periods.

Keep only language versions visible on this destination page. A translation in
the TOC does not establish that it is also printed here. Do not split translations
of one heading into separate entries or invent missing versions.

## Flags and notes

Choose at most one flag, only when needed:

| Flag | Meaning |
|---|---|
| `unsure` | A heading's function, association with a supplied entry or a transcription detail needs further review. Explain the specific issue in the note. |
| `reprocess` | The proposal is too confused to correct manually. Explain and set it aside for reprocessing. |
| `unusable` | The page is outside this dataset's scope or genuinely unreadable and cannot provide a usable supplied heading. |

Usually leave the flag empty. Three tasks initially have `unsure` and a note
about a possible running header, a song incipit versus its printed title, or a
photograph caption. Read that note; resolve and clear the flag if possible,
otherwise retain it and update the explanation. An empty proposal does not
establish that the page is unusable.

Missing boxes alone do not justify a flag. If the image fails to display, use the
library link and report the display problem rather than judging the page's
content from the loading failure. Flags do not launch another model.

## Final check

1. Inspect the whole destination page and every supplied heading relevant to it.
2. Use the linked TOC when the printed title differs or its identity is unclear.
3. Keep only confirmed supplied entries, in destination-page reading order;
   restore omissions only from the original proposals.
4. Check designation, part number, complete title wording and visible languages.
5. Preserve `kind`, `level` and `tocPage`; leave page references and descriptions
   out of the review JSON.
6. Keep valid JSON, resolve or explain existing flags, then submit.

Export validation checks syntax, duplicate keys, the review schema and supplied
entry metadata, then restores the hidden book-schema fields. It does not prove
the transcription or title association is correct. If several heavily edited
entries cannot be distinguished safely, their association is reported for
manual resolution rather than guessing hidden fields. Valid `unsure` JSON is
retained with its note; `reprocess` and `unusable` records are excluded from
reviewed JSON.
