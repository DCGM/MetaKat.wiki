**Label Studio:** [DL - články - titulky - VLM - pub](https://label-studio.semant.cz/projects/138/data)

**Jazyk / Language:** [Česky](#cestina) · [English](#english)

<a name="cestina"></a>

# Česky

Každý úkol obsahuje první stránku časopiseckého článku či recenze a metadata, která z ní model (Luna) přečetl,
ve formátu JSON. **Opravte JSON tak, aby přesně odpovídal tomu, co je na stránce vytištěno**, podle pravidel níže,
a úkol odešlete. Odesláním potvrzujete kontrolu stránky; případné změny se zaznamenávají automaticky.

- [Úkol](#cs-the-task)
- [Úprava JSONu](#cs-editing-the-json)
- [Položky: co se extrahuje](#cs-items-what-is-extracted)
- [Obecná pravidla](#cs-general-rules)
- [Rychlý přehled](#cs-quick-reference)
- [Podrobný popis polí](#cs-fields-in-detail)
- [Nejčastější chyby modelu](#cs-most-frequent-model-errors)

<a name="cs-the-task"></a>

## Úkol

- **Příznak (Flag)** – vyberte nejvýše jeden, pouze když je potřeba; obvykle jej nechte prázdný:
  - `unsure` – stránka je opravená, ale měl by ji ještě někdo zkontrolovat: nejste si jistí některou hodnotou
    (uveďte kterou v poznámce).
  - `reprocess` – výstup je natolik neuspořádaný či zmatený, že by ruční oprava trvala příliš dlouho. Odešlete
    bez oprav; stránku znovu přečte větší model a vrátí se ke kontrole.
  - `unusable` – neplatný vzorek (nejde o první stránku článku či recenze, nečitelné); stránka se vyřadí z datasetu.
    JSON neopravujte. Platná stránka, na níž nezačíná studie ani recenze, není nepoužitelná: opravte ji na `{"items": []}`.
- **Pomocné rámečky (Hint boxes)** ukazují, kde byla hodnota nalezena v OCR. Štítek označuje pole; kliknutím
  zobrazíte cestu a hodnotu (`items[1].agents[0].name = …`). Jde jen o pomůcku: skrývejte je ikonou oka v seznamu
  oblastí, všechny nebo podle štítku.
  - Černé **`unusedText`** označují výrazné tištěné řádky bez převzaté hodnoty. Ověřte, zda někam nepatří
    (vynechaný název, podnázev, autor či celá položka). Průběžná záhlaví a názvy časopisů jsou nepoužité správně.
- **Upozornění (Warnings)** uvádějí hodnoty **nenalezené v OCR** (ověřte tisk i čtení), hodnoty **odlišné od OCR**
  (nepřečetl je model chybně nebo je „neopravil“?) a **výrazný nepoužitý text**.
- **Šablony (Templates)** pod editorem: pro novou položku, původce, název či recenzované dílo zkopírujte celý objekt.
- **Article online** otevře článek (DOI, stránku článku nebo PDF) pro další stránku či lepší obrázek.
  **Picked as** uvádí, zda byla stránka vybrána jako článek či recenze – jen vodítko, rozhoduje stránka.

<a name="cs-editing-the-json"></a>

## Úprava JSONu

- JSON má podobu `{"items": [ … ]}` – jeden objekt na studii či recenzi začínající na stránce.
- Zachovejte všechny klíče na místě. Chybějící jednotlivá hodnota je `null` (bez uvozovek), chybějící seznam `[]`.
  Klíče nikdy nemažte ani nepřidávejte. Celé položky (nebo původce, recenzovaná díla…) přidávejte či mažte jen
  jako úplné objekty.
- Text patří do dvojitých uvozovek. Položky seznamu oddělujte čárkami, bez čárky za poslední; objekty oddělujte `}, {`.
- Rovnou dvojitou uvozovku v hodnotě pište jako `\"`; české „…“ není třeba upravovat.
- `startPage` je číslo `0` bez uvozovek (index stránky, ne tištěné číslo strany).
- Export JSON kontroluje. Neplatná stránka se vrátí s chybou a číslem řádku.

<a name="cs-items-what-is-extracted"></a>

## Položky: co se extrahuje

- **Jedna položka pro každou studii a recenzi, která na stránce ZAČÍNÁ**, v pořadí čtení (po sloupcích).
  - `"genre": "study"` – odborný či vědecký článek, také diskusní příspěvek nebo polemika s vlastní argumentací.
  - `"genre": "review"` – kritický rozbor konkrétního díla či děl (knihy, sborníku, výstavy…). Text v rozsahu
    odstavce či více o konkrétním díle, obvykle podepsaný, je recenzí, i když dílo převážně popisuje.
- **Nejsou položkami** (vynechte): zprávy o událostech, konferencích či institucích (zpráva, kronika), nekrology,
  medailony a jubilejní texty, několik řádků pouze oznamujících knihu (anotace), rozhovory, úvodníky, obsahy,
  bibliografie a reklamy.
- Text, který **začal na předchozí stránce** a zde jen pokračuje či končí, nikdy není položkou – ani pokud je zde
  jeho podpis, abstrakt či klíčová slova. Text s názvem, nadpisem nebo citací **nahoře** na stránce zde začíná.
- Více recenzí pod nadpisem „Recenze“ tvoří více položek. Nadpis pouze uvádějící recenze pod ním
  („Z knižní produkce nakladatelství …“) není názvem a neextrahuje se.
- Žádná položka → `{"items": []}`.

<a name="cs-general-rules"></a>

## Obecná pravidla

1. **Pouze to, co je vytištěno na této stránce.** Žádné hodnoty z jiných stránek, vlastních znalostí či online
   záznamu. Není vytištěno = `null` / `[]`.
2. **Opisujte přesně podle tisku** – hodnotu ze stránky přebíráte, nepřeformulováváte: stejný pravopis, slovosled,
   zkratky, tiskové chyby a písmo (cyrilice i řečtina zůstávají). Řádky spojujte mezerou, slovo rozdělené jen
   koncem řádku spojte, skutečné spojovníky zachovejte. Prostrkaný text pište normálně („JAN NOVÁK“).
   - **Velikost písmen podle obrázku, nikdy OCR.** Plné verzálky zůstávají velké („JANA SKALOVÁ“). Kapitálky podle
     tvaru písmen: vysoká iniciála velká, menší kapitálka malá („Fei Liao“, „Ivan Foletti“, jsou-li tak vysázeny).
   - Částečně nejasný text: nejpravděpodobnější viditelné čtení. Nečitelné: `null` nebo vynechat ze seznamu.
3. **Bez koncové interpunkce**: vynechte závěrečné `.` `,` `:` `;` `/` `=` jen ukončující hodnotu
   („Kritika v denním tisku.“ → „Kritika v denním tisku“). Tečka zkratky či iniciály („s.“, „pp.“, „a kol.“,
   „Cutler, D.F.“), „?“ a „!“, uzavírací závorky a uvozovky zůstávají. **Výjimka:** abstrakty, copyright, licence
   a financování zachovávají koncovou interpunkci.
4. **Každé pole obsahuje jen vlastní text.** Tištěná čísla stran, název časopisu, čísla ročníků a čísel,
   telefony a webové adresy nikam nepatří (výjimkou je rubrika v průběžném záhlaví, datum čísla a webová adresa
   uvnitř licence).

<a name="cs-quick-reference"></a>

## Rychlý přehled

| Pole | Stručně |
|---|---|
| `startPage` | Zde vždy `0` (jedna stránka na úkol). |
| `language` | Kód jazyka hlavního textu (`["cze"]`; český článek s anglickým abstraktem má `["cze"]`). |
| `genre` | `study` nebo `review`. |
| `peerReviewStatement` | „Recenzovaný článek“, „Peer-reviewed article“ … podle tisku; nikoli slovo „Recenze“. |
| `section` | Rubrika nad položkou, jinak nad předchozím textem, jinak v průběžném záhlaví. |
| `titleInfo[]` | Jeden objekt na jazykovou verzi názvu; `[]` u recenze uvedené pouze citací. |
| `titleInfo.title` / `subTitle` | Hlavní název / podnázev (za dvojtečkou či oddělený menším písmem). |
| `titleInfo.partNumber` / `partName` | Jen u článku na pokračování: „Část 2. Výsledky“ → „2“, „Výsledky“. |
| `agents[]` | Autoři a další původci položky, objekt na osobu/instituci a roli. Recenzent = autor recenze. |
| `agents.name` | Jméno podle tisku, bez akademických titulů, horních indexů a označení rolí. |
| `agents.termsOfAddress` | Tituly a hodnosti u jména: `["doc.", "PhDr.", "CSc."]`. |
| `agents.affiliation` | Celé instituce přiřazené osobě (indexy, rozvržení); bez e-mailu, ORCID a telefonu. |
| `agents.email` / `orcid` | E-mail / ORCID přiřazené osobě (ORCID bez „https://orcid.org/“). |
| `etal` | „a kol.“, „et al.“ vytištěné s autory položky. |
| `authorCipher` | Autor jen iniciálami či šifrou („J. N.“, „-ek-“); pak pro něj nevytvářejte agent. |
| `abstracts[]` | Každý abstrakt, jeden na jazyk, bez popisku. |
| `keywords[]` | Každý seznam klíčových slov, jeden na jazyk, rozdělený podle tištěných oddělovačů. |
| `classification[]` | Kódy MSC, JEL, UDC/MDT… s klasifikačním systémem. |
| `reviewedWorks[]` | U recenze objekt na recenzované dílo; u studie `[]`. |
| `reviewedWorks.citation` | Celá citace díla podle tisku až k začátku recenzního textu. |
| `reviewedWorks.*` | Rozebraná citace: název, původci, etal, publication (místo, nakladatel, rok, vydání), edice, ISBN, rozsah, původní jazyk. |
| `dateIssued` | Datum čísla časopisu („2/2025“ → „2025“); stejné pro všechny položky na stránce. |
| `dateReceived` / `dateRevised` / `dateAccepted` / `datePublished` | Označená data podle tisku, bez označení. |
| `doi` | Vlastní DOI položky od „10.“ dál. |
| `copyrightStatement` / `licenceStatement` | „© 2023 The Author(s)“ / celá licenční věta. |
| `fundingStatement` | Celá poznámka s grantem či projektem, bez „Acknowledgements:“. |

<a name="cs-fields-in-detail"></a>

## Podrobný popis polí

<a name="cs-titleinfo"></a>

### titleInfo

- Jeden objekt na jazykovou verzi názvu, v tištěném pořadí, každý s `lang`. Nejde o název časopisu, čísla,
  rubriky ani edice.
- **Podnázev** určujte v tomto pořadí: (1) začíná první dvojtečkou za názvem (ne dvojtečkou uvnitř citátu či
  jména); (2) odděleně vytištěný text menším, slabším či jiným písmem je podnázev; (3) vše ostatní zůstává
  v názvu – i fráze pokračující za čárkou.
- **Části** jen u pokračování: „Část 2“, „Part IV“, samotné „IV.“ → `partNumber` bez slova; `partName` jen je-li
  vytištěn přímo za označením části. „(Pokračování.)“, „(Dokončení.)“ se neextrahují.
- Recenze s vlastním nadpisem jej má jako název; recenze uvedená jen citací knihy má `"titleInfo": []`.

<a name="cs-agents"></a>

### agents

- Role: `author` (bez označení role; u recenze RECENZENT), `editor` („ed.“, „uspořádal“, „sestavil“, „herausgegeben
  von“…), `translator`, `illustrator`, `photographer`, `composer`, `issuingBody` (vzácně) a `other` (jen pro anotaci,
  model ji nepoužívá): příspěvek neodpovídající rolím, např. pomoc či spolupráce („za spolupracovnictví …“,
  „za spolupráce …“, „unter Mitwirkung von …“).
  - **Role, kterou seznam neobsahuje**, ale měla by zůstat (komentátor, sestavovatel rejstříku…): použijte `other`,
    příznak `unsure` a zapište roli do poznámky („role: …“), abychom mohli rozhodnout o jejím doplnění.
- Typy: `personal`, `corporate` (instituce, rada, pracovní skupina na místě autora), `conference`.
- Osoba ve dvou rolích = dva objekty. Redaktoři a pracovníci časopisu nikdy nejsou původci; autor předmluvy či
  sponzor není původcem; instituce pouze jako afiliace není původcem.
- Jméno recenzenta bývá až v podpisu na KONCI recenze – počítá se, jen když uzavírá TUTO recenzi na této stránce.
  Podpis nad začátkem recenze patří předchozímu textu. Není vidět → žádný autor.
- `affiliation`: celý vytištěný údaj (katedra, fakulta, instituce, adresa je-li součástí) u každé přiřazené osoby;
  instituce nepřiřazená osobě → u všech `[]`.
- `email`, `orcid`: jen pokud jsou přiřazeny právě jedné osobě; nikdy kontaktní adresa časopisu.

<a name="cs-reviewedworks"></a>

### reviewedWorks

- `citation`: celá citace knihy podle tisku – osoby s rolemi, název, vydání, místo, nakladatel, rok, strany,
  edice, ISBN, cena, poznámky – až k začátku recenzního textu; bez vlastního názvu recenze a recenzenta.
  Více svazků rozdělených do objektů dostává každý celou citaci. Kniha jmenovaná pouze v textu recenze → `null`.
- Rozebraná pole přebírají hodnoty **jen z citace**, nikdy z recenzního textu, bez oddělující interpunkce
  a úvodních slov („Edice“, „přeložil“, „ISBN“):
  - `titleInfo` – název a podnázev (v citaci za dvojtečkou nebo za tečkou, pokud stále popisuje dílo);
    svazek vícesvazkového díla → `partNumber` / `partName`. Svazky s vlastním číslem, rokem či stránkami →
    jedno recenzované dílo na svazek.
  - `agents` – autoři, editoři, překladatelé… KNIHY (jména podle tisku, i v genitivu), `etal`.
  - `publication` – JEDEN objekt: `placeTerm` s vytištěnou předložkou („v Praze“), prvek na místo
    („Berlin-Stuttgart“ je jedno); `publisher` prvek na nakladatele („Argo/Dokořán“ → dva), místo v názvu
    nakladatele není místem vydání; `dateIssued`; celé `edition` („2. vyd.“).
  - `series` – název bez „Edice“; `seriesPartNumber` VČETNĚ slova („sv. 12“).
  - `isbn` (se spojovníky), `extent` se zkratkou i tečkou („249 s.“), `originalLanguage` jen pokud citace
    uvádí „z angličtiny přeložil“…
  - Cena se samostatně neextrahuje.

<a name="cs-section-dates-doi-copyright-licence-funding"></a>

### section, data, DOI, copyright, licence, financování

- `section`: podle tisku; nikdy název časopisu ani žánr („Recenze“ jen je-li vytištěna jako rubrika).
- `dateIssued`: „č. 2/2025“ → „2025“ (nikdy měsíc); ne rok copyrightu ani datum v DOI.
- Označená data bez popisku a závorek; samotné „Přijato“ = received, „Přijato k publikaci“ = accepted.
- `doi`: vytištěné u TÉTO položky (záhlaví, průběžné záhlaví, za posledním odstavcem); ne z literatury či
  recenzované knihy.
- Copyright a licence uvedené společně se rozdělí: „© …“ do `copyrightStatement`, licenční věta do `licenceStatement`.

<a name="cs-most-frequent-model-errors"></a>

## Nejčastější chyby modelu

Ze srovnání modelu se silnějším modelem na 100 stránkách:

- **Velikost písmen**: jména a názvy ve verzálkách či kapitálkách zapsané nesprávně (OCR ztrácí velká písmena).
- **Vynechané údaje**: druhá afiliace, akademické tituly, podpis recenzenta na konci recenze, konec dlouhého názvu,
  abstrakt či licence – kontrolujte upozornění a nepoužité rámečky.
- **„Opravování“ tiskových chyb** v citaci knihy (vytištěné „Volsklieder“ → ponechat).
- **Drobné normalizace**: vynechání tečky v „296 str.“, přidávání spojovníků do ISBN, zápis „1“ místo vytištěného „I“.
- **Vynechaná recenze nahoře na stránce**, jako by pokračovala z předchozí.
- **Hodnoty převzaté z recenzního textu** místo citace (edice či podnázev zmíněné jen v textu).
- **Hranice položek**: sloučené či vynechané krátké recenze, zprávy a oznámení vrácené jako recenze.

---

<a name="english"></a>

# English

[Česky ↑](#cestina)

Each task shows the first page of a journal article or review and the metadata a model (Luna) read from it, as
JSON. **Correct the JSON so that it says exactly what is printed on the page**, following the field rules below, then
submit. Submitting means you have checked the page; whether you changed anything is recorded automatically.

- [The task](#en-the-task)
- [Editing the JSON](#en-editing-the-json)
- [Items: what is extracted](#en-items-what-is-extracted)
- [General rules](#en-general-rules)
- [Quick reference](#en-quick-reference)
- [Fields in detail](#en-fields-in-detail)
- [Most frequent model errors](#en-most-frequent-model-errors)

<a name="en-the-task"></a>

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

<a name="en-editing-the-json"></a>

## Editing the JSON

- The JSON is `{"items": [ … ]}` – one object per study or review that begins on the page.
- Keep every key, in place. A missing single value is `null` (no quotes), a missing list is `[]`. Never delete a key,
  never add a new one. Delete or add whole items (or agents, reviewed works …) only as complete objects.
- Text goes in double quotes. Items of a list are separated by commas, with no comma after the last one; objects in a
  list are separated by `}, {`.
- A straight double quote inside a value is written as `\"`; Czech quotes „…“ need nothing.
- `startPage` is the number `0` (the page index, not the printed page number) without quotes.
- The export checks the JSON. An invalid page comes back to you with the error and its line.

<a name="en-items-what-is-extracted"></a>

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

<a name="en-general-rules"></a>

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

<a name="en-quick-reference"></a>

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

<a name="en-fields-in-detail"></a>

## Fields in detail

<a name="en-titleinfo"></a>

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

<a name="en-agents"></a>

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

<a name="en-reviewedworks"></a>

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

<a name="en-section-dates-doi-copyright-licence-funding"></a>

### section, dates, DOI, copyright, licence, funding
- `section`: copied as printed; never the journal title or the genre ("Recenze" only when printed as the section).
- `dateIssued`: "č. 2/2025" → "2025" (never a month); not a copyright year or a date in a DOI.
- Labelled dates without their label and brackets; "Přijato" alone = received, "Přijato k publikaci" = accepted.
- `doi`: printed with THIS item (header, running head, after its last paragraph); not from references or the
  reviewed book.
- Copyright and licence printed together are split: "© …" to `copyrightStatement`, the licence sentence to
  `licenceStatement`.

<a name="en-most-frequent-model-errors"></a>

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
