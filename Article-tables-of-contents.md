Each task shows **one complete article table of contents (TOC)** from a journal issue or volume, together with proposed JSON. Consecutive scans are joined into one image. Check the entire TOC, including the final scan, correct the JSON, and submit.

## Interface and hints

The image is the authority. OCR and colored boxes are navigation aids. **Do not change correct JSON merely to agree with a box, and do not edit the boxes.**

- **Document online** opens the first original TOC scan in the library or ČDK. Continue to adjacent scans there if a clearer view is needed. Do not add articles outside the supplied TOC.
- Grey **sourcePage** markers identify source-image indexes: `tocPage: 0`, `tocPage: 1`, etc., top to bottom. These are not printed destination pages.
- Colored field boxes identify paths such as `entries[12].agents[0].name`. Indexes start at zero. Boxes refer to the initial proposal and do not update when JSON entries move. Hide boxes with the region list's eye controls.
- Orange **possibleMissingEntry** boxes mark uncovered OCR text near page-like references. Black **unusedText** boxes mark prominent uncovered OCR text. Neither proves an omission. The text may already be in JSON without a matching highlight; banners, advertisements, stamps and unrelated text can also trigger hints.
- Expand warnings to inspect missing highlights, fuzzy matches, possible omissions, or hints on a different scan from the entry's start. Continuations may legitimately cross a scan boundary.
- Templates under the editor provide complete entry, title, agent and reviewed-work objects. Copy them into the correct list, then fill in the actual values.

The proposal may come from either extraction model. Review it by the same rules.

### Flags and notes

Choose at most one flag:

| Flag | Meaning |
|---|---|
| `unsure` | The TOC or a specific decision needs further review. Explain in the note. |
| `reprocess` | The proposal is too confused to correct manually. Explain and set it aside. |
| `unusable` | The sample is not a usable TOC or is genuinely unreadable. |

Usually leave the flag empty. Four unusual samples already have `unsure` and a note explaining the issue. Check that note; resolve and clear the flag if possible, otherwise update the note and retain it for archive review. A visible **Archive review requested** panel retains the initial concern even if the editable note changes.

Missing boxes alone do not make a sample unusable. If the joined image fails to display, use the online scan links and report the display problem in the note. The flags do not launch inference or alter the dataset automatically.

## Editing the JSON

The only root key is `entries`. Keep every required key in each object. Use `null` for an absent single value and `[]` for an empty list. Do not add metadata about the journal, geometry, confidence, descriptions, DOI, abstracts, keywords or new fields.

Use double quotes for strings and commas between items, without trailing commas. Escape a straight quote inside a string as `\"`. Czech quotes „…“ require no escaping. `tocPage` and `level` are integers; printed numbers in `partNumber` and `pages` are strings.

The proposed JSON has no geometry. Boxes are stored separately. Reordering entries requires no index-pointer repairs. `tocPage` refers to the fixed source images and changes only when the actual entry start was assigned incorrectly.

## Reading order, hierarchy and language versions

Interpret all scans together as one continuous TOC. An image boundary does not introduce a heading or change levels. An entry continuing onto another image remains one entry with the starting scan's `tocPage`.

Ignore unrelated text before/after the actual TOC and the overall OBSAH/CONTENTS banner. Keep real grouping headings. Preserve distinct listed articles, notices, reports and other TOC items supported by the layout; do not exclude them merely because they are short or lack an author. Do not invent separate nodes from a descriptive synopsis or every clause in a paragraph.

`entries` is a flat list in preorder: parent, children, then next sibling. `level: 1` is outermost. A deeper level increases by one at a time; returning to any earlier level is allowed. Both grouping headings and items participate in this hierarchy. Separate lines, wraps or fonts within one entry are not new levels.

Read sequential columns in their printed order, normally the entire left column before the right. **Translations are different:** the same article in two or more languages is one entry with multiple `titleInfo` objects. This applies to parallel columns, facing pages, successive full-language TOCs and interleaved translations. Merge translated section headings and cited-work titles in the same way. Preserve every printed version; do not translate or invent absent versions.

Use titles, authors, numbering, references and neighbouring entries to establish matches. A later translated listing may omit headings or add distinct items. Keep additional/unmatchable items in the supported section between securely matched neighbours where possible; do not force uncertain matches. This can legitimately make `tocPage` move backwards in the merged list, so an ordering warning needs interpretation rather than mechanical sorting. Keep genuine repeated same-language entries and cross-references.

Where the TOC is repeated in genuinely different brief/detailed listings rather than translations, follow the first logical listing. If it is unclear whether the scans contain one TOC, explain the issue in a note and use `unsure`.

## Entry fields

| Field | Meaning |
|---|---|
| `tocPage` | Zero-based source scan where the entry first starts. |
| `level` | Hierarchy depth, starting at 1. |
| `kind` | `heading` for a grouping heading; `item` for a listed content unit. |
| `partNumber` | Numbering component only: `VIII`, `3.2`, `a`, `čtvrtá`; otherwise null. |
| `designation` | Complete printed entry marker, such as `Oddíl VIII.` or `§ 1.`; otherwise null. |
| `titleInfo` | Printed title language versions, each with `title` and `lang` only. |
| `pageReference` | Whole printed destination reference, excluding leaders and labels such as str.; null if absent. |
| `pages` | Parsed page references, preserving printed order. |
| `agents` | Responsible persons/bodies for this entry, in printed order. |
| `etal` | Printed phrase indicating additional unnamed agents, e.g. `a kol.`; otherwise null. |
| `authorCipher` | Entry author's initials-only signature/cipher, e.g. `J. N.` or `-ek-`; otherwise null. |
| `reviewedWorks` | Explicitly reviewed works, or an empty list. |

A marker above its own title remains part of the same entry; it is not an independent parent. Keep written-out numbering as printed, without converting it to digits. An independently printed grouping heading still creates a level.

### Titles and transcription

Keep the complete title and subtitle together in `title`, including internal joining punctuation. There are no separate subtitle, description or part-name fields. Preserve instalment wording such as `(Pokračování.)` in the title unless it is a distinct entry marker.

Copy spelling, capitalization, initials, abbreviations, old orthography and diacritics from the image. OCR capitalization is unreliable. Full-size capitals stay uppercase; for small caps, preserve full-height initials as uppercase and read the smaller capitals as lowercase. Join typesetting-only broken words and wraps into a natural continuous string, retaining real compound hyphens. Do not modernize, summarize, translate or expand ordinary abbreviations.

Drop punctuation serving only to finish/separate a title value: terminal period, comma, colon, semicolon, slash or equals sign. Keep internal punctuation, question/exclamation marks, enclosing quotes/brackets and abbreviation/initial periods. Preserve meaningful/printed punctuation in `designation`, `pageReference`, signatures and full reviewed-work citations.

Use ISO 639-2/B language codes for the printed title, such as `cze`, `slo`, `ger`, `eng`, `fre`, `lat`; null if uncertain. The title language does not establish the language of the article itself. Use `titleInfo: []` when the entry has no own title, including an author-only listing or a review listed solely through its cited work. Do not fabricate a title from an author name.

### Authors, other agents and signatures

Each agent has `role`, `type`, `name`.

Roles: `author`, `editor`, `translator`, `illustrator`, `photographer`, `composer`, `issuingBody`. Use a role only when the printed statement supports it; an ordinary clear byline is `author`. Types: `personal`, `corporate`, `conference`. An affiliation, publisher, journal staff name or conference mentioned only in a title does not establish an agent.

Preserve name spelling, case, order, grammatical case and initials. Remove role words, titles/degrees/honorifics, affiliation markers and separator punctuation. Do not invert names or expand initials. Separate names from titles only when byline layout and context support that decision. A colon or parentheses alone is insufficient. A name integral to the title stays there: *Vzpomínka na Jana Nováka* does not make Jan Novák the author.

`J. Novák` is a name. An initials-only signature `J. N.` belongs in `authorCipher`, without a second agent for it. Never expand a cipher. For a cipher belonging to a cited work's creator, retain it in that work's agent name instead. `etal` belongs to the corresponding entry or cited work and does not replace individually named agents.

### Reviews and reviewed works

The reviewer wrote the review and therefore belongs in **entry.agents with role `author`** in this schema. The reviewed work's creators belong in **reviewedWorks[].agents**. The reviewer can occur before the citation or in parentheses after it; use the section, layout and neighbouring pattern. Original annotation role labels can be reversed.

Each reviewed work has exactly `citation`, `titleInfo`, `agents`, `etal`:

- `citation`: full printed citation as continuous text, including publication details and terminal punctuation; exclude the reviewer, a separate review title, leaders and the TOC destination reference.
- `titleInfo`: cited work's titles, including subtitle or volume wording belonging to the title, without a separately identified author/publication statement. One object per printed language version, each with `title` and `lang`.
- `agents`: creators of the reviewed work, with the same role/type/name conventions.
- `etal`: that work's printed unnamed-creator phrase, if any.

A review with its own title keeps it in entry.titleInfo. A citation-only review has entry.titleInfo `[]`; the cited title belongs only in reviewedWorks. Ordinary article titles mentioning books do not establish reviewed works. If the responsibility/citation split cannot be established, preserve readable wording in the title and avoid invented agents or works.

Example: under Recenze, **Petr Malý: Dějiny lesa (Eva Černá) ... 81** means reviewer Eva Černá in entry.agents (`author`), entry.titleInfo `[]`, one reviewed work titled Dějiny lesa with creator Petr Malý, and destination page 81. If the reviewer is `-eč-`, use entry.authorCipher instead of an agent.

## Pages, repetition and shared references

```json
"pageReference": "58, 35, 81—83, vii",
"pages": ["58", "35", {"start": "81", "end": "83"}, "vii"]
```

Singles are strings; start/end objects are only for explicit ranges. Preserve Roman/Arabic forms, prefixes/suffixes and source order. Do not sort, deduplicate, infer end pages from the next entry or use the TOC scan's own folio. For a locator that cannot be safely parsed, preserve pageReference with pages `[]`.

Expand clear ditto/repetition marks and omitted prefixes to their actual antecedent. Possible forms include `〃`, `″`, `–II–`, `-|-`, a dash, and Týž/Táž/Derselbe/ditto. Establish the scope from the column and row pattern; ordinary range dashes and quotation marks are not repetition. Expand only the repeated text; do not copy unrelated headings into titles. Carry repetition across scans only when continuity is clear. A common author heading can supply agents to its items only where layout explicitly assigns that byline.

When a bracket, explicit scope or clear repetition assigns one printed page reference to several entries, repeat it and its parsed pages on each affected entry. There are no entry-index pointers. Do not guess sharing merely from proximity. Leave unresolved readable marks without inventing missing values.

## Final check

1. Check the entire TOC and transitions between source scans.
2. Check real headings, item boundaries and all descendant levels.
3. Keep translated titles together, including later translated blocks and parallel columns.
4. Check author/reviewer/cited-work separation and repetition marks.
5. Inspect possible omission hints without adding text already represented in JSON.
6. Keep all required keys and valid JSON. Resolve or explain prefilled review flags, then submit.

Export validation checks JSON syntax, duplicate keys, the frozen schema, source-image indexes, hierarchy and the requirement that parsed pages have a pageReference. It does not prove transcription accuracy. `reprocess`/`unusable` records are excluded from reviewed JSON; valid `unsure` records remain available with their review status and note.

Title boxes use the same colors for hierarchy levels as the book TOC interface.
The legend beside each image shows its levels; level 1 is the top level. All
language variants share their entry’s color. Reviewed-work titles have a separate
field color and do not create hierarchy levels. Box colors reflect the initial
prediction and do not update when JSON is edited.
