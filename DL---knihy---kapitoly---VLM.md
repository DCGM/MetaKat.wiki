**Label Studio:** [DL - knihy - kapitoly - VLM - pub](https://label-studio.semant.cz/projects/141/data)

**Jazyk / Language:** [Česky](#cestina) · [English](#english)

<a name="cestina"></a>

# Česky

Každý úkol obsahuje jednu cílovou stránku kapitoly či oddílu a nadpisy, které z ní model (Luna) přečetl, ve formátu
JSON. **Opravte viditelný obsah dodaných položek tak, aby přesně odpovídal tisku na této stránce**, a úkol odešlete.
Zachovejte hierarchii a indexy původního obsahu knihy (TOC). Odesláním potvrzujete kontrolu celé stránky,
i když nebylo třeba nic měnit.

- [Úkol](#cs-the-task)
- [Úprava JSONu](#cs-editing-the-json)
- [Obecná pravidla](#cs-general-rules)
- [Rychlý přehled](#cs-quick-reference)
- [Podrobný popis polí](#cs-fields-in-detail)
- [Nejčastější chyby modelu](#cs-most-frequent-model-errors)

<a name="cs-the-task"></a>

## Úkol

- **Příznak (Flag)** – vyberte nejvýše jeden, pouze když je potřeba; obvykle jej nechte prázdný:
  - `unsure` – stránka je opravená, ale hodnota, funkce nadpisu či přiřazení k dodané položce obsahu potřebuje
    další kontrolu. Uveďte konkrétní problém v poznámce.
  - `reprocess` – návrh je příliš zmatený na ruční opravu. Vysvětlete problém a odložte jej k novému zpracování.
    Samotný příznak nespouští další model.
  - `unusable` – neplatný vzorek pro tento dataset nebo skutečně nečitelná stránka; vyřaďte z revidovaných dat.
- **Pomocné rámečky (Hint boxes)** ukazují, kde byly v OCR nalezeny označení kapitoly, číslo části a název.
  Kliknutím zobrazíte přesnou cestu, např. `entries[0].titleInfo[0].title`. Skrývejte je ikonou oka v seznamu
  oblastí, všechny či podle štítku. Jde jen o pomůcku: chybějící či chybný rámeček nedokazuje chybu a po změně
  JSONu se rámečky neaktualizují.
- **Upozornění (Warnings)** uvádějí hodnoty nenalezené v OCR nebo odlišné od něj. Ověřte obrázek: chybu může mít
  model i OCR.
- **Původní návrhy (Original proposals)** pod editorem zobrazují dodané kandidáty z obsahu, včetně položek,
  které model vynechal. Potvrdíte-li položku na stránce, zkopírujte celý dodaný objekt. Návrhy jsou kontext, ne důkaz.
- **Odkaz na cílovou stránku** otevře skutečnou stránku v digitální knihovně pro lepší zobrazení. **Odkazy na obsah**
  otevírají příslušné původní skeny obsahu ve vzestupném pořadí. Slouží k určení totožnosti položky; jejich zněním
  nepřepisujte odlišný nadpis viditelně vytištěný na cílové stránce.

Tři úkoly mají zpočátku `unsure` a poznámku: možné průběžné záhlaví, incipit písně proti jejímu tištěnému názvu
a popisek fotografie. Poznámku přečtěte, pokud lze problém vyřešit, příznak zrušte; jinak jej ponechte a poznámku
upravte pro další kontrolu. Prázdný návrh nedokazuje nepoužitelnost stránky. Chybějící rámečky samy neodůvodňují
příznak. Nenačte-li se obrázek, použijte knihovní odkaz a problém se zobrazením popište v poznámce.

<a name="cs-editing-the-json"></a>

## Úprava JSONu

- Zachovejte každý klíč v ponechaných položkách. Chybějící jednotlivá hodnota je `null` bez uvozovek, seznam `[]`.
  Nikdy nepřidávejte nové názvy polí, stavy rozhodnutí, indexy položek, spolehlivost ani geometrii.
- Text patří do dvojitých uvozovek. Položky seznamu oddělujte čárkami, bez čárky za poslední. Rovnou dvojitou
  uvozovku uvnitř hodnoty pište jako `\"`; české „…“ a »…« není třeba upravovat.
- `level` a `tocPage` jsou celá čísla bez uvozovek. `partNumber` je řetězec nebo `null`; pole `ordinal` neexistuje.
- `entries` obsahuje jen potvrzené dodané položky v pořadí čtení cílové stránky. Nepřítomné odeberte;
  vynechané obnovujte pouze zkopírováním z původních návrhů. **Zcela nové položky nejsou povoleny.**
- `kind`, `level` a `tocPage` ponechte beze změny u všech ponechaných či obnovených položek. Při změně pořadí není
  třeba opravovat žádné odkazy pomocí indexů položek.
- `pageReference`, `pages` a `titleInfo[].description` se zde nerevidují. Nepřidávejte je ani neopravujte.
  Zůstávají u příslušné položky a při exportu se obnoví.
- Export kontroluje syntaxi, duplicitní klíče, schéma revize a převzatá metadata položek. Nelze-li výrazně upravené
  položky bezpečně přiřadit, skrytá pole vyžadují ruční přiřazení, nikoli odhad. Validace nedokazuje správnost
  přepisu. Platný JSON s `unsure` se uchovává s poznámkou; `reprocess` a `unusable` se do revidovaného JSONu nezahrnují.

<a name="cs-general-rules"></a>

## Obecná pravidla

Platí pro všechna viditelná pole. Pole převzatá z obsahu jsou výslovnou výjimkou z přepisu této stránky.

1. **Pouze to, co je vytištěno na této stránce.** Obsah určuje kandidáty, cílový obrázek jejich viditelné znění.
   Nedoplňujte chybějící text z obsahu, samotného OCR, jiných stránek, katalogu či vlastních znalostí. Je-li totožnost
   položky jasná, ale jednotlivá hodnota chybí či je nečitelná, použijte `null`; nevyřazujte položku jen proto,
   že na stránce chybí označení uvedené v obsahu.
2. **Opisujte přesně podle tisku** – pravopis, velikost písmen, slovosled, zkratky, tiskové chyby i historický
   pravopis. Nemodernizujte, nepřekládejte ani neopravujte knihu. Řádky spojte mezerou, slovo rozdělené pouze
   sazbou spojte; skutečné spojovníky ponechte. Prostrkaná písmena spojte do slov.
3. **Velikost písmen čtěte z obrázku.** Plné verzálky zůstávají velké: `LES A VODA` zůstává `LES A VODA`.
   U kapitálek vysoká iniciála zůstává velká a menší kapitálky se píší malými písmeny; slovo celé v kapitálkách
   bez vysoké iniciály je malé. Nikdy nepřebírejte velikost písmen z OCR.
4. **Bez koncové interpunkce v názvech**: vynechte závěrečnou tečku, čárku, dvojtečku, středník, lomítko či rovnítko
   pouze ukončující či oddělující hodnotu. Vnitřní interpunkci, koncové otazníky/vykřičníky, ohraničující
   uvozovky/závorky a tečky zkratek/iniciál zachovejte. `designation` má úplnou interpunkci označení.
5. **Každého dodaného kandidáta kontrolujte na celé stránce.** Nadpis může být uprostřed stránky, ve sloupci či
   pod ilustrací. Nekončete po první shodě a nespoléhejte na negativní výsledek zarovnání OCR.
6. **Totožnost kandidáta se nemění.** Název v obsahu může být zkrácený či jinak formulovaný. Posuzujte společně
   znění, číslování, rozvržení nadpisu a kontext obsahu; přesná shoda názvů není nutná. Jeden tištěný nadpis
   nepotvrzuje všechny stejně nazvané kandidáty jinde v knize. Nejasné přiřazení označte `unsure`.
7. **Nadpis musí fungovat jako nadpis.** Zmínka v próze, bibliografická citace v běžném textu, průběžné záhlaví,
   folio či jiný obsah nejsou úvodním nadpisem kandidáta. Samostatný titul, patitul či podnázev na titulním listu
   může být platný i bez běžného textu. Neodmítejte jej jen proto, že připomíná titulní stranu knihy.
   Zachovejte dodanou hierarchii a druh položky.
8. **Žádné nové položky ani doplňování rodičů.** Ponechte pouze dodané kandidáty potvrzené zde. Nesouvisející
   viditelný nadpis nepřidávejte; závažné opomenutí popište v poznámce. Nelze-li potvrdit žádného kandidáta,
   ponechte `entries: []` a zvolte `unsure` pro nejasné přiřazení, nebo `unusable` pro jasně nevhodnou stránku.
   Neznamená to, že oddíl chybí v celé knize.

<a name="cs-quick-reference"></a>

## Rychlý přehled

| Pole | Stručně |
|---|---|
| [`designation`](#cs-designation) | Úplné označení skutečně vytištěné u nadpisu, včetně slov a interpunkce; jinak `null`. |
| [`partNumber`](#cs-partnumber) | Číselná/písmenná část viditelného označení, bez obecných slov a vnější interpunkce; jinak `null`. |
| [`titleInfo[]`](#cs-titleinfo-title) | Objekt na každou viditelnou jazykovou verzi, s `title` a `lang`. |
| [`titleInfo.title`](#cs-titleinfo-title) | Úplný viditelný název a podnázev, bez samostatného označení a folia. |
| [`titleInfo.lang`](#cs-titleinfolang) | Jazyk viditelného názvu v povoleném ISO 639-2/B kódu; při nejistotě `null`. |
| [`kind`](#cs-kind-level-tocpage) | Ponechte dodanou hodnotu z obsahu: `item` či `heading`. |
| [`level`](#cs-kind-level-tocpage) | Ponechte dodanou hloubku hierarchie; nezplošťujte ani nedoplňujte rodiče. |
| [`tocPage`](#cs-kind-level-tocpage) | Ponechte původní index skenu obsahu od nuly; nikdy číslo cílové stránky. |

<a name="cs-fields-in-detail"></a>

## Podrobný popis polí

<a name="cs-designation"></a>

### designation

- Úplné označení skutečně vytištěné s nadpisem: `Kapitola VIII.`, `II.`, `a)`, `§ 1.`. Zachovejte slova i interpunkci;
  vynechte název a folio. Není-li označení viditelné/čitelné, `null`.
- Označení nad názvem patří téže položce. Odlišné řádky či písma nevytvářejí další položku ani rodiče.
  Chybějící označení nedoplňujte z obsahu.
- **Známý problém**: jasný název je odmítnut, protože na stránce chybí jeho označení z obsahu. Identifikovanou
  položku ponechte, případně s `designation: null` a `partNumber: null`.

<a name="cs-partnumber"></a>

### partNumber

- Pouze číselná/písmenná část: `Kapitola VIII.` → `VIII`, `§ 1.` → `1`, `a)` → `a`, `2.3.1` → `2.3.1`,
  `Kapitola čtvrtá` → `čtvrtá`. Vynechte obecná označovací slova a ohraničující/oddělující interpunkci.
- Zachovejte římské, arabské, písmenné, složené i slovní tvary. Nepřevádějte, nepřečíslovávejte a neodvozujte
  ze sousední položky. Rok tvořící součást názvu není automaticky číslem položky.
- Pouze číslované nadpisy zachovávají viditelné designation/partNumber a `titleInfo: []`, není-li název viditelný.
  Nevymýšlejte název z obsahu, abyste zaplnili seznam.

<a name="cs-titleinfo-title"></a>

### titleInfo: title

- Úplný viditelný název a podnázev ponechte společně v `title`, včetně vnitřní spojovací interpunkce. Zalomení,
  dvojtečka ani změna písma nevytvářejí samostatné pole podnázvu či další položku.
- Vynechte samostatné označení, folio a běžný úvodní text. Synopse kapitol se zde nekontrolují; nedělejte ze
  synopse, epigrafu či popisku fotografie název jen proto, že je blízko nadpisu.
- Údaj o odpovědnosti tvořící součást nadpisu zůstává podle konvence knižních obsahů v názvu. Nevytvářejte seznam
  autorů a nekopírujte jméno pouze z obsahu.
- Čtěte každý mezilehlý řádek, i drobné osamocené `o` či `a` mezi velkými řádky názvu.
- Historické a frakturní tvary kontrolujte po písmenech. Zachovejte tištěné `w`, `i/j/y`, diakritiku a zdvojené
  souhlásky. Dlouhé s přepisujte jako běžné `s`; dvě dlouhá s dávají `ss`. Neměňte potichu `Swět` na `Svět`
  ani `wíra` na `víra`.
- Jeden objekt `titleInfo` na jazykovou verzi viditelnou zde, v tištěném pořadí. Nekopírujte překlad pouze
  z obsahu a nerozdělujte překlady do samostatných kandidátů. Nečitelný název je `null`; přepisujte jen
  viditelné čtení, chybějící slova nedoplňujte z obsahu.
- Jasnou tištěnou konvenci opakování rozepište jen tehdy, když je na dodané stránce zřejmá předloha i nahrazovaný
  úsek. Zachovejte její pravopis a velikost písmen; nevymýšlejte prefix z rodiče v obsahu.
- **Známé problémy**: zkrácené znění z obsahu místo názvu stránky, vynechaná spojovací slova, modernizovaný
  historický pravopis či odmítnutý samostatný titul/patitul, protože nemá běžný text.

<a name="cs-titleinfolang"></a>

### titleInfo.lang

- Jazyk viditelného názvu, nikoli odvozený z okolní knihy či obsahu.
- Povolené ISO 639-2/B kódy, např. `cze`, `slo`, `ger`, `eng`, `fre`, `lat`; `mis` pro určitelný jazyk mimo
  seznam schématu, `null`, nelze-li určit. Nepoužívejte `ces`, `deu` ani `cs`.

<a name="cs-kind-level-tocpage"></a>

### kind, level, tocPage

- **Všechny tři dodané hodnoty ponechte beze změny.** `kind` a `level` popisují zdrojový obsah, jehož hierarchii
  z cílové stránky nemusí být možné zjistit. Titulní list neopravňuje k překlasifikování dodané položky.
- Stránka představuje podmnožinu: může začínat na `level: 2` či hlouběji, vynechávat rodiče nebo mezi ponechanými
  položkami přeskakovat úrovně. Neuplatňujte pravidlo úplného obsahu začínat na úrovni 1 a zahrnout všechny rodiče.
- `tocPage` je index původního obrázku obsahu od nuly, na kterém položka začíná. Může být nenulový, i když úkol
  zobrazuje jedinou cílovou stránku. Při změně pořadí položek se nemění.

<a name="cs-most-frequent-model-errors"></a>

## Nejčastější chyby modelu

Prompt a místní namátkové kontroly určily tyto priority. Nejde o změřené pořadí četnosti chyb v celém datasetu.

1. **Změněný historický pravopis** – `w` změněné na `v`, zkrácené zdvojené souhlásky či modernizovaná diakritika.
   Obtížná slova nadpisu prohlédněte písmeno po písmenu.
2. **Vynechaná drobná spojovací slova** – zvlášť osamocená slova mezi velkými řádky. Čtěte celý blok i při
   vynechaném řádku OCR.
3. **Chybně odmítnuté titulní listy** – vynechaný dodaný titul, patitul či podnázev, viditelně vytištěný na
   samostatném listu, protože stránka nevypadá jako začátek kapitoly.
4. **Kopírované znění obsahu** – zkrácený název, chybějící označení či překlad doplněný z obsahu místo přepisu stránky.
5. **Záhlaví, próza či popisek přijaté jako nadpis** – ověřte jejich funkci i totožnost dodané položky.
6. **Vynechané další dodané nadpisy** – prohlédněte všechny kandidáty a celou stránku, ne jen první shodný název.
7. **Zaměněné opakující se názvy** – jeden nadpis přiřazen více stejně nazvaným položkám bez určení, o kterou jde.
   Použijte kontext obsahu a číslování; nejasné přiřazení označte příznakem.
8. **Převzatá velikost písmen z OCR** – snížené plné verzálky či kapitálky zapsané samými velkými písmeny.
9. **Změněná převzatá pole či nové položky** – ponechte `kind`, `level` a `tocPage`, obnovujte jen dodané kandidáty
   a stránkové odkazy i popisy ponechte mimo editor.

---

<a name="english"></a>

# English

[Česky ↑](#cestina)

Each task shows one chapter or section destination page and the headings a model (Luna) read from it, as JSON.
**Correct the supplied entries so that their visible content says exactly what is printed on this page**, then
submit. Keep the hierarchy and source TOC indexes. Submitting means you have checked the whole page, even if
nothing needed changing.

- [The task](#en-the-task)
- [Editing the JSON](#en-editing-the-json)
- [General rules](#en-general-rules)
- [Quick reference](#en-quick-reference)
- [Fields in detail](#en-fields-in-detail)
- [Most frequent model errors](#en-most-frequent-model-errors)

<a name="en-the-task"></a>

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

<a name="en-editing-the-json"></a>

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

<a name="en-general-rules"></a>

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

<a name="en-quick-reference"></a>

## Quick reference

| Field | In short |
|---|---|
| [`designation`](#en-designation) | Complete marker actually printed with the heading, including its label and punctuation; otherwise `null`. |
| [`partNumber`](#en-partnumber) | Number/letter component of the visible marker, without generic label or surrounding punctuation; otherwise `null`. |
| [`titleInfo[]`](#en-titleinfo-title) | One object per visible title language version, containing `title` and `lang`. |
| [`titleInfo.title`](#en-titleinfo-title) | Complete visible title and subtitle, without separate designation or folio. |
| [`titleInfo.lang`](#en-titleinfolang) | Language of that visible title, using allowed ISO 639-2/B codes; `null` if unclear. |
| [`kind`](#en-kind-level-tocpage) | Keep the supplied TOC value: `item` or `heading`. |
| [`level`](#en-kind-level-tocpage) | Keep the supplied TOC hierarchy depth; do not flatten or insert absent parents. |
| [`tocPage`](#en-kind-level-tocpage) | Keep the zero-based original TOC scan index; never the destination page number. |

<a name="en-fields-in-detail"></a>

## Fields in detail

<a name="en-designation"></a>

### designation

- The full marker actually printed with the heading: `Kapitola VIII.`, `II.`, `a)`, `§ 1.`. Keep its label and
  punctuation; exclude the title and destination folio. Use `null` if no marker is visible/readable.
- A marker above its title is part of the same entry. Different lines or typefaces do not create another entry
  or parent. Do not fill a missing marker from the TOC.
- **Known problem**: a clear title is rejected because its TOC designation is absent on this page. Keep the
  identified entry, with `designation: null` and `partNumber: null` when appropriate.

<a name="en-partnumber"></a>

### partNumber

- Only the number/letter component: `Kapitola VIII.` → `VIII`, `§ 1.` → `1`, `a)` → `a`, `2.3.1` → `2.3.1`,
  `Kapitola čtvrtá` → `čtvrtá`. Drop generic marker words and enclosing/separating punctuation.
- Preserve Roman, Arabic, alphabetic, compound and written-out forms. Do not convert, renumber or infer from a
  neighbouring entry. A year integral to a title is not automatically an entry number.
- Number-only headings retain their visible designation/partNumber and `titleInfo: []` when no title is visible.
  Do not invent a title from the TOC to fill the list.

<a name="en-titleinfo-title"></a>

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

<a name="en-titleinfolang"></a>

### titleInfo.lang

- Language of the visible title, not a language inferred from the surrounding book or the TOC.
- Use allowed ISO 639-2/B codes such as `cze`, `slo`, `ger`, `eng`, `fre`, `lat`; `mis` for an identifiable language
  outside the schema's list, `null` if unidentifiable. Do not use `ces`, `deu` or `cs`.

<a name="en-kind-level-tocpage"></a>

### kind, level, tocPage

- **Keep all three supplied values unchanged.** `kind` and `level` describe the source TOC, whose hierarchy may
  not be recoverable from a destination page. A title leaf does not justify reclassifying the supplied entry.
- The page is a subset: it may start at `level: 2` or deeper, omit parents or skip levels between retained entries.
  Do not apply the full-TOC requirement to start at level 1 or include every intermediate parent.
- `tocPage` is the zero-based source TOC attachment on which the entry starts. It can be nonzero even though this
  task shows one destination image. It does not change when entries are reordered.

<a name="en-most-frequent-model-errors"></a>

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
