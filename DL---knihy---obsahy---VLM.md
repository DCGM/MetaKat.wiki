**Label Studio:** [DL - knihy - obsahy - VLM - pub](https://label-studio.semant.cz/projects/142/data)

**Jazyk / Language:** [Česky](#cestina) · [English](#english)

<a name="cestina"></a>

# Česky

Každý úkol obsahuje **jeden úplný obsah knihy (TOC)** a navržený JSON. Několik po sobě jdoucích skenů může být
spojeno do jednoho dlouhého obrázku. Opravte JSON podle všech skenů a úkol odešlete. Úkol je hotový po kontrole
celého obsahu včetně poslední stránky, i když bylo třeba změnit jen málo.

- [Úkol](#cs-the-task)
- [Úprava JSONu](#cs-editing-the-json)
- [Obecná pravidla](#cs-general-rules)
- [Rychlý přehled](#cs-quick-reference)
- [Podrobný popis polí](#cs-fields-in-detail)
- [Nejčastější chyby modelu](#cs-most-frequent-model-errors)

<a name="cs-the-task"></a>

## Úkol

Rozhoduje obrázek. OCR a rámečky pomáhají s orientací; rámeček může chybět, být chybný nebo patřit jinému výskytu
stejného textu. **Nepřepisujte správný JSON jen kvůli shodě s rámečkem a rámečky neupravujte.**

- **Document online** otevře první zdrojovou stránku tohoto obsahu v příslušné knihovně či ČDK. Pro lepší
  zobrazení pokračujte na sousední skeny. Odkaz neopravňuje k přidávání kapitol mimo dodaný obsah.
- **Značky zdrojových stránek (Source-page markers)** jsou tenké šedé vodorovné rámečky. Kliknutím zobrazíte
  `tocPage: 0`, `tocPage: 1` atd. Označují původní skeny, nikoli tištěné cílové strany. Počítá se od nuly shora dolů.
- **Barvy názvů odpovídají úrovním hierarchie**, s legendou vedle každého obrázku. Úroveň 1 je nejvyšší;
  všechny jazykové verze položky mají barvu její úrovně. Barvy popisují původní návrh a po úpravě JSONu se nemění.
- Barevné **pomocné rámečky polí** ukazují nalezené hodnoty. Kliknutím zobrazíte přesnou cestu, např.
  `entries[12].titleInfo[0].title`. Indexy začínají od nuly. Ikonou oka v seznamu oblastí skryjete všechny rámečky
  či vybrané štítky. Patří původnímu návrhu: úpravy a změny pořadí JSONu je nezarovnávají znovu, takže jejich
  indexy mohou během oprav přestat odpovídat.
- Černé **unusedText** označují výrazný text OCR nepokrytý spárovanými slovy. Oranžové **possibleMissingEntry**
  označují nepokrytý text u odkazu podobného stránkovému číslu. Obojí je podnětem ke kontrole, ne potvrzeným
  vynecháním. Název může v JSONu již být bez rámečku. Vodítka mohou vyvolat i chyby OCR, razítka, reklamy, běžný
  text a nápisy OBSAH. Položku přidejte až po ověření tisku a toho, že v JSONu skutečně chybí.
- Rozbalte **panely upozornění** pro hodnoty bez zvýraznění, přibližné shody, možná opomenutí či rámečky mimo
  sken začátku položky. Pokračování může oprávněně přecházet na další sken; chybný rámeček sám není chybou přepisu.
- **Šablony (Templates)** pod editorem poskytují novou položku, jazykovou verzi a rozsah stran. Zkopírujte do
  příslušného seznamu a nastavte správnou stránku a úroveň.

Vyberte nejvýše jeden příznak, pouze když je potřeba:

| Příznak | Význam |
|---|---|
| `unsure` | Obsah jste opravili, ale konkrétní otázka potřebuje další kontrolu. Vysvětlete v poznámce. |
| `reprocess` | Návrh je příliš zmatený na ruční opravu. Vysvětlete a odložte k novému zpracování. |
| `unusable` | Vzorek není použitelným obsahem nebo je skutečně nečitelný; vyřaďte z revidovaných dat. |

Některé návrhy už mají `unsure` a poznámku o známých chybějících částech nebo otázce rozsahu datasetu. Přečtěte ji,
problém vyřešte a příznak zrušte, nebo jej ponechte a poznámku upravte pro další archivní kontrolu. Návrhy mohou
pocházet z kteréhokoli ze dvou extrakčních modelů; pravidla přepisu jsou stejná.

Příznak obvykle ponechte prázdný. Obtížná shoda OCR ani několik chybějících rámečků nečiní vzorek nepoužitelným.
Nenačte-li se velmi dlouhý obrázek, použijte online odkaz a problém popište v poznámce; nepovažujte obsah knihy
za nepoužitelný jen proto, že prohlížeč nezobrazí spojený obrázek.

<a name="cs-editing-the-json"></a>

## Úprava JSONu

- Jediné kořenové pole je `entries`, seznam v pořadí čtení obsahu. Zachovejte všechny povinné klíče objektů;
  chybějící jednotlivá hodnota je `null`, seznam `[]`. Nepřidávejte geometrii, spolehlivost, seznamy autorů,
  metadata knihy ani nové názvy polí.
- Text pište do dvojitých uvozovek. Položky oddělujte čárkami bez čárky za poslední. Rovná uvozovka uvnitř textu
  vyžaduje `\"`; české „…“ ne. `tocPage` a `level` jsou celá čísla bez uvozovek, tištěná čísla v `partNumber`
  a `pages` řetězce s uvozovkami. Pole `ordinal` neexistuje.
- Pro novou položku zkopírujte celou šablonu a vložte ji na skutečné místo v seznamu. Při přidání/odebrání
  seskupovacího nadpisu upravte úrovně potomků. Žádné indexové odkazy se neopravují: stránkové odkazy jsou
  samostatně u každé položky. `tocPage` odkazuje na pevné zdrojové skeny a při přesunu položek se nemění.
- Odeslání nezaručuje platnost JSONu: export kontroluje syntaxi, duplicitní klíče, schéma, indexy obrázků
  a hierarchii. Chyby se vracejí k opravě. `reprocess` a `unusable` vylučují návrh z revidovaného JSONu;
  automaticky nespouštějí další model.

<a name="cs-general-rules"></a>

## Obecná pravidla

1. **Pouze to, co je vytištěno v dodaném obsahu.** Přečtěte každý sken včetně posledního a všech přechodů.
   Přidejte chybějící a odeberte nepodložené položky. Nedoplňujte nečitelné hodnoty jen z OCR, vlastních znalostí
   či online katalogu.
2. **Opisujte přesně podle tisku** – pravopis, velikost písmen, slovosled, zkratky a starý pravopis.
   Nemodernizujte, nepřekládejte ani neopravujte tiskové chyby. Řádky spojte jednou mezerou, slova rozdělená
   pouze koncem řádku spojte; skutečné spojovníky zachovejte. Prostrkaná písmena spojte do slov.
3. **Velikost písmen čtěte z obrázku.** Plné verzálky zůstávají velké. V kapitálkách vysoké iniciály zůstávají
   velké a menší kapitálky se píší malými písmeny. Nepřebírejte velikost písmen z OCR.
4. **Bez koncové interpunkce**: vynechte závěrečnou tečku, čárku, dvojtečku, středník, lomítko či rovnítko jen
   ukončující/oddělující název. Vnitřní interpunkce, otazníky/vykřičníky, ohraničující uvozovky/závorky a tečky
   zkratek/iniciál zůstávají. `designation` zachovává úplnou interpunkci označení. V `description` a `pageReference`
   zachovejte vytištěnou koncovou interpunkci.
5. **Čtěte pouze vlastní obsah.** Ignorujte nesouvisející materiál před ním a za ním, obecné nápisy OBSAH/CONTENTS,
   popisky sloupců, průběžná záhlaví, vodicí tečky a vlastní folio skenu. Položka odkazující na rejstřík či
   bibliografii je stále položkou; samostatný rejstřík či bibliografie na stejném skenu do obsahu nepatří.
6. **Jedna položka na jednu uvedenou jednotku.** Zalomené řádky, podnázvy, autorské údaje a překlady nevytvářejí
   potomky. Seskupovací nadpisy vytvářejí úrovně. Hranice obrázku nikdy nerestartuje hierarchii ani nerozděluje položku.
7. **Rozepište jasné opakování**, pouze skutečně nahrazovaný text. Nekopírujte nesouvisející nadpis rodiče do
   názvů potomků, nepočítejte stránkové odkazy a neodvozujte chybějící hodnoty ze sousedních položek.

<a name="cs-quick-reference"></a>

## Rychlý přehled

| Pole | Stručně |
|---|---|
| [`tocPage`](#cs-tocpage) | Index skenu, kde položka začíná, od nuly; nikdy tištěná cílová strana či fyzický index skenu. |
| [`level`](#cs-level-kind) | Pozice ve viditelné hierarchii, od 1. |
| [`kind`](#cs-level-kind) | `item` pro kapitolu/jednotku obsahu; `heading` pro seskupovací nadpis. Oba se účastní hierarchie. |
| [`partNumber`](#cs-designation-partnumber) | Jen číslování: `VIII`, `3.2`, `a`, `čtvrtá`; při absenci null. |
| [`designation`](#cs-designation-partnumber) | Úplné tištěné označení: `Kapitola VIII.`, `§ 1.`, `Kapitola čtvrtá`; při absenci null. |
| [`titleInfo`](#cs-titleinfo-title-lang) | Seznam jazykových verzí, každá s `title`, `description` a `lang`. |
| [`titleInfo[].title`](#cs-titleinfo-title-lang) | Úplné znění názvu/podnázvu; při absenci null. Zachovejte jména či citace tvořící jeho součást. |
| [`titleInfo[].description`](#cs-titleinfodescription) | Úplná vysvětlující synopse kapitoly v jednom souvislém řetězci; při absenci null. |
| [`titleInfo[].lang`](#cs-titleinfo-title-lang) | Jazyk názvu/popisu v povoleném ISO 639-2/B, např. `cze`, `ger`, `eng`, `fre`, `hun`; při nejistotě null. |
| [`pageReference`](#cs-pagereference-pages) | Celý tištěný cílový odkaz bez vodicích teček a označení typu „str.“; při absenci null. |
| [`pages`](#cs-pagereference-pages) | Rozebrané odkazy ve zdrojovém pořadí: řetězce pro jednotlivé strany, start/end objekty pouze pro výslovné rozsahy. |

<a name="cs-fields-in-detail"></a>

## Podrobný popis polí

<a name="cs-tocpage"></a>

### tocPage

- Index původního skenu obsahu od nuly, na kterém položka začíná. Nikdy tištěná cílová strana ani fyzická pozice
  v databázi. Položka pokračující na dalším skenu si ponechá počáteční `tocPage`.

<a name="cs-level-kind"></a>

### level, kind

Spojené skeny čtěte jako jeden souvislý obsah. Hranice skenu nezačíná úroveň, nekončí oddíl ani nerozděluje položku.
Položka či synopse pokračující na dalším skenu zůstává jednou položkou s `tocPage` skenu, kde začala.

Ignorujte nesouvisející materiál před obsahem na prvním skenu a za ním na posledním. Nepřidávejte obecný nápis
„OBSAH“ / „CONTENTS“ jen proto, že jej označuje nepoužitý text. Zachovejte skutečné nadpisy oddílů/skupin.

Navazující sloupce čtěte v tištěném pořadí, obvykle celý levý před pravým. Souběžné překlady jsou jiný případ:
jazykové verze jedné položky patří společně do jejího `titleInfo`, nikoli do samostatných položek.

`entries` je plochý seznam: rodič, jeho potomci, další sourozenec. `level: 1` je nejvyšší úroveň. Sestup do
hloubky je vždy o jednu úroveň, návrat může být na kteroukoli předchozí. Hierarchii dokládá odsazení a typografie.
Seskupovací nadpis přidává úroveň pro položky pod ním. Nedělejte z úvodu rodiče všeho následujícího, pokud to
obsah skutečně nevyjadřuje.

Nadpis má název, ale nemusí mít cílový odkaz. `kind` určuje pravděpodobnou funkci; skutečnou hierarchii udává
`level`. Nejistota druhu neopravňuje ke smazání viditelné seskupovací úrovně.

- `item` může mít potomky nebo být bez stránky. Část či kapitola není automaticky seskupovací nadpis jen proto,
  že obsahuje další položky. Není-li rozlišení jasné, upřednostněte `item`.
- Hierarchii modelu opravujte podle obrázku. Nalezení chybějícího seskupovacího nadpisu může posunout celý oddíl
  o úroveň hlouběji; zachovejte doložené vztahy, ne chybné úrovně jen kvůli menšímu počtu úprav.
- Úplný obsah nemá pevný limit hloubky. Nevymýšlejte chybějícího rodiče.

<a name="cs-designation-partnumber"></a>

### designation, partNumber

Označovací slova zůstávají v `designation`. Pro „Kapitola čtvrtá“ použijte `partNumber: "čtvrtá"`, nikoli `4`.
Označení vytištěné nad vlastním názvem ponechte ve stejné položce; nevymýšlejte kvůli tomuto rozvržení dalšího rodiče.

- `designation` zachovává celý popisek a interpunkci: `§ 1.`, `PART V:`, `a)`. `partNumber` jen číselnou/písmennou
  část: `1`, `V`, `a`. Římské ani slovní tvary nikdy nepřevádějte na arabské číslice.
- Rok tvořící název, např. `1848 v Čechách`, není číslo položky ani cílový odkaz.
- Pouze číslovaná položka zůstává položkou: designation/partNumber a `titleInfo: []`, nemá-li název ani synopsi.
  Se synopsí bez názvu použijte objekt titleInfo s `title: null`.

<a name="cs-titleinfo-title-lang"></a>

### titleInfo: title, lang

- Objekt na každou tištěnou jazykovou verzi s `title`, `description` a `lang`. Souběžné názvy patří jedné položce.
  V `title` ponechte úplný název/podnázev i vnitřní spojovací interpunkci.
- Jména, údaje o odpovědnosti, podpisy a citace ponechte v názvu, jak vyžaduje schéma knižních obsahů.
  Neextrahujte agents. `Dr. Anna Nová: Les a voda` zůstává jedním názvem včetně jména a označení role.
- Recenze či citace uvedená v obsahu ponechává citaci a podpis recenzenta společně v názvovém textu.
- Používejte povolené ISO 639-2/B kódy jako `cze`, `slo`, `ger`, `eng`, `fre`, `lat`; `mis` pro určitelný jazyk
  mimo seznam schématu, `null` při nejistotě. Neodvozujte jazyk cílového textu.
- Identifikátor vytištěný uvnitř položky zůstává v názvu s popiskem; samostatné pole DOI neexistuje.

Opisujte pravopis, velikost písmen, zkratky, starší pravopis a diakritiku z obrázku. Velikost písmen OCR není
spolehlivá. Nemodernizujte, nepřekládejte, neshrnujte ani nerozepisujte běžné zkratky. Podnázev s vytištěnou
interpunkcí ponechte uvnitř `title`; samostatné pole podnázvu neexistuje.

Vynechte interpunkci pouze ukončující/oddělující název: koncovou tečku, čárku, dvojtečku, středník, lomítko,
rovnítko. Vnitřní interpunkci, koncové otazníky/vykřičníky, ohraničující uvozovky/závorky a tečky zkratek/iniciál
ponechte. **Zachovejte vytištěnou koncovou interpunkci v `description` a `pageReference`** i úplnou interpunkci
v `designation`. Plné verzálky zůstávají velké; u kapitálek vysoké iniciály velké a menší kapitálky malé,
podle obrázku.

<a name="cs-titleinfodescription"></a>

### titleInfo.description

Synopse je informativní text vysvětlující obsah kapitoly, nikoli seznam potomků. Úplné znění ponechte
v `description`; vložené stránkové odkazy zůstávají v popisu, nepřecházejí do `pages` kapitoly. Běžné řádky
či fragmenty skenů spojte do souvislého textu. Spojte slova rozdělená pouze sazbou, skutečné spojovníky ponechte.

- Synopse může mít `title: null`. Nevymýšlejte z ní název a nedělejte synopsi z názvů potomků.
- Vložené odkazy ponechte uvnitř synopse. Nejde o cílové `pages` kapitoly.
- Synopsi přiřaďte jen její tištěné jazykové verzi. Pokračování na jiném skenu zůstává jedním řetězcem stejné
  položky, s původním počátečním `tocPage`.

<a name="cs-pagereference-pages"></a>

### pageReference, pages

Zachovejte římské/arabské číslování i prefixy/sufixy:

```json
"pageReference": "58, 35, 81—83, vii",
"pages": ["58", "35", {"start": "81", "end": "83"}, "vii"]
```

Netřiďte, neodstraňujte duplicity, neslučujte ani nepočítejte konec rozsahu z další položky. Jednotlivá strana
je řetězec, nikdy objekt s `end: null`. Neobvyklý odkaz ponechte v `pageReference` s `pages: []`, nelze-li jej
bezpečně rozebrat. Nenahrazujte jej vlastním foliem skenu obsahu.

- Kvalifikované či nečíselné odkazy ponechte v `pageReference`; nelze-li je bezpečně vyjádřit, použijte `pages: []`.
- Stránka rodiče automaticky nepatří potomkům. Blízkost čísla sama nedokládá společný rozsah platnosti.

Jasná znaménka opakování rozepište na skutečně nahrazovaný text. Například „Pěstování smrku“ následované
„〃 borovice“ dá „Pěstování smrku“ a „Pěstování borovice“, pokud značka jasně opakuje „Pěstování“.
Může vypadat jako `〃`, `″`, `–II–` či `-|-`; nepovažujte každou pomlčku či uvozovku za opakování.

I prázdný opakovaný prefix lze doplnit, je-li jeho rozsah zřejmý z rozvržení. Nevytváří tím novou úroveň.
Samostatný seskupovací nadpis automaticky nekopírujte do všech názvů potomků.

Přiřazuje-li závorka či výslovný rozsah jeden stránkový odkaz více položkám, zopakujte odkaz i rozebrané stránky
u každé. Stejně rozepište jasná opakovací znaménka ve sloupci odkazů. Sdílení neodhadujte jen podle blízkosti.
Není-li předloha či rozsah jasný, ponechte čitelný nevyřešený text místo vymýšlení hodnoty.

<a name="cs-most-frequent-model-errors"></a>

## Nejčastější chyby modelu

Zvlášť kontrolujte případy zdůrazněné extrakčním promptem a kontrolou úplnosti. Jde o kontrolní seznam,
ne změřené pořadí četnosti chyb.

1. **Neúplné obsahy** – platný JSON přesto může vynechat sloupec, prostřední oddíl, pokračování či poslední skeny.
   Zkontrolujte celý obsah včetně všech přechodů.
2. **Zploštělá či vymyšlená hierarchie** – chybějící seskupovací nadpisy, nová úroveň na hranici skenu nebo úvod
   nesprávně jako rodič všeho následujícího.
3. **Jeden nadpis rozdělený do dvou položek** – označení nad názvem či zalomený řádek považované za rodiče/potomka.
4. **Chyby synopsí** – synopse jako název či potomci, uříznutá na hranici skenu nebo s vloženými odkazy
   přesunutými do cílových stránek kapitoly.
5. **Převzaté znění či velikost písmen OCR** – ověřte starý pravopis, plné verzálky a kapitálky.
6. **Opakování a sdílené odkazy** – nerozepsané značky, příliš rozšířený prefix či stránky převzaté k sousedním
   položkám bez tištěného společného přiřazení.
7. **Chyby stránkových odkazů** – vlastní folio obsahu použité jako cíl, odkaz u chybného řádku, dopočítaný konec
   rozsahu či přetříděný seznam stran.
8. **Nadbytečná bibliografická struktura** – seznamy autorů, samostatné pole podnázvu či objekty recenzovaných děl,
   ačkoli zde dané znění patří do `title`.

Před odesláním ověřte všechny skeny, nadpisy a úrovně, číslování, jazykové verze a souvislé synopse.
Zachovejte všechny povinné klíče a platný JSON; předvyplněné příznaky vyřešte či vysvětlete.

---

<a name="english"></a>

# English

[Česky ↑](#cestina)

Each task shows **one complete book table of contents (TOC)** and its proposed
JSON. Several consecutive scans may be joined into one long image. Correct the
JSON against all of those scans, then submit. The task is complete when you have
checked the whole TOC, including its last page, even if little needed changing.

- [The task](#en-the-task)
- [Editing the JSON](#en-editing-the-json)
- [General rules](#en-general-rules)
- [Quick reference](#en-quick-reference)
- [Fields in detail](#en-fields-in-detail)
- [Most frequent model errors](#en-most-frequent-model-errors)

<a name="en-the-task"></a>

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

<a name="en-editing-the-json"></a>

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

<a name="en-general-rules"></a>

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

<a name="en-quick-reference"></a>

## Quick reference

| Field | In short |
|---|---|
| [`tocPage`](#en-tocpage) | Zero-based scan where this entry begins; never the printed chapter page or scan's physical index. |
| [`level`](#en-level-kind) | Position in the visible hierarchy, starting at 1. |
| [`kind`](#en-level-kind) | `item` for a listed chapter/content unit; `heading` for a grouping heading. Both participate in hierarchy. |
| [`partNumber`](#en-designation-partnumber) | Numbering component only: `VIII`, `3.2`, `a`, `čtvrtá`; null if absent. |
| [`designation`](#en-designation-partnumber) | Full printed marker: `Kapitola VIII.`, `§ 1.`, `Kapitola čtvrtá`; null if absent. |
| [`titleInfo`](#en-titleinfo-title-lang) | A list of language versions, each with `title`, `description`, and `lang`. |
| [`titleInfo[].title`](#en-titleinfo-title-lang) | Complete title/subtitle wording; null if absent. Keep names or citations printed as part of it. |
| [`titleInfo[].description`](#en-titleinfodescription) | The complete explanatory chapter synopsis as one continuous string; null if absent. |
| [`titleInfo[].lang`](#en-titleinfo-title-lang) | Language of that title/description, using allowed ISO 639-2/B codes, e.g. `cze`, `ger`, `eng`, `fre`, `hun`; null if unclear. |
| [`pageReference`](#en-pagereference-pages) | Whole printed destination reference, without leaders or labels such as "str."; null if absent. |
| [`pages`](#en-pagereference-pages) | Parsed references, in source order: strings for singles and start/end objects only for explicit ranges. |

<a name="en-fields-in-detail"></a>

## Fields in detail

<a name="en-tocpage"></a>

### tocPage

- Zero-based index of the original TOC scan where the entry starts. It is never the printed destination number
  or a physical database position. An entry continuing onto the next scan retains its starting `tocPage`.

<a name="en-level-kind"></a>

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

<a name="en-designation-partnumber"></a>

### designation, partNumber

Numbering words stay in `designation`. For "Kapitola čtvrtá", use
`partNumber: "čtvrtá"`, not `4`. If a designation is printed above its own title,
keep both in one entry; do not invent an extra parent for that arrangement.

- `designation` keeps the full marker and punctuation: `§ 1.`, `PART V:`, `a)`. `partNumber` keeps only the
  numbering component: `1`, `V`, `a`. Never convert Roman or written-out forms into Arabic digits.
- A year integral to a title, such as `1848 v Čechách`, is not an entry number or destination reference.
- A number-only entry remains an entry: use its designation/partNumber and `titleInfo: []` when it has no
  title or synopsis. With a synopsis but no title, use a titleInfo object with `title: null`.

<a name="en-titleinfo-title-lang"></a>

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

<a name="en-titleinfodescription"></a>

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

<a name="en-pagereference-pages"></a>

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

<a name="en-most-frequent-model-errors"></a>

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
