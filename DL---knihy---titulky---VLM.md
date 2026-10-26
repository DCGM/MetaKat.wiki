**Label Studio:** [DL - knihy - titulky - VLM - pub](https://label-studio.semant.cz/projects/136/data) · [DL - knihy - titulky - VLM - priv](https://label-studio.semant.cz/projects/137/data)

**Jazyk / Language:** [Česky](#cestina) · [English](#english)

<a name="cestina"></a>

# Česky

Každý úkol obsahuje titulní stranu a metadata, která z ní model (Luna) přečetl, ve formátu JSON.
**Opravte JSON tak, aby přesně odpovídal tomu, co je na stránce vytištěno**, podle pravidel pro jednotlivá pole níže,
a poté úkol odešlete. Odesláním potvrzujete, že jste stránku zkontrolovali; případné změny se zaznamenávají automaticky.

- [Úkol](#cs-the-task)
- [Úprava JSONu](#cs-editing-the-json)
- [Obecná pravidla](#cs-general-rules)
- [Rychlý přehled](#cs-quick-reference)
- [Podrobný popis polí](#cs-fields-in-detail)
- [Nejčastější chyby modelu](#cs-most-frequent-model-errors)

<a name="cs-the-task"></a>

## Úkol

- **Příznak (Flag)** – vyberte nejvýše jeden, pouze když je potřeba; obvykle jej nechte prázdný:
  - `unsure` – stránka je opravená, ale měl by ji ještě někdo zkontrolovat: nejste si jistí některou hodnotou
    (uveďte kterou v poznámce).
  - `reprocess` – výstup modelu je natolik neuspořádaný nebo zmatený, že by ruční oprava trvala příliš dlouho.
    Odešlete bez oprav; stránku znovu přečte větší model a vrátí se ke kontrole.
  - `unusable` – neplatný vzorek pro tento dataset (není to titulní strana, neobsahuje metadata, je nečitelný).
    Stránka se vyřadí z datasetu. JSON neopravujte.
- **Pomocné rámečky (Hint boxes)** v obrázku ukazují, kde byla hodnota nalezena v OCR. Štítek označuje pole;
  kliknutím zobrazíte přesnou cestu a hodnotu. Jsou pouze pomůckou: v seznamu oblastí je můžete skrýt ikonou oka,
  všechny najednou nebo podle štítku.
  - Černé rámečky **`unusedText`** označují výrazné tištěné řádky, ze kterých nebyla převzata žádná hodnota.
    Zkontrolujte, zda někam nepatří (často jde o vynechaný podnázev, část nebo edici). Razítka, rukopisné poznámky
    a ornamenty ignorujte.
- **Upozornění (Warnings)** nad editorem uvádějí:
  - hodnoty **nenalezené v OCR** – ověřte, že jsou skutečně vytištěné a správně přečtené (nebo OCR řádek vynechalo),
  - hodnoty, které se **liší od OCR** – nepřečetl je model chybně nebo je „neopravil“?,
  - **výrazný nepoužitý text** (viz výše).
- **Šablony (Templates)** pod editorem: pokud potřebujete přidat původce, část, edici, nakladatelský údaj apod.,
  zkopírujte celý objekt.
- **Document online** otevře celou knihu v digitální knihovně, když potřebujete další stránky nebo lepší obrázek.

<a name="cs-editing-the-json"></a>

## Úprava JSONu

- Zachovejte všechny klíče na jejich místě. Chybějící jednotlivá hodnota je `null` (bez uvozovek), chybějící seznam
  je `[]`. Klíče nikdy nemažte ani nepřidávejte nové.
- Text patří do dvojitých uvozovek: `"V PRAZE"`. Položky seznamu oddělujte čárkou, za poslední čárka není:
  `["V PRAZE", "VE VÍDNI"]`. Totéž platí pro objekty v seznamu: mezi nimi je `}, {`.
- Rovná dvojitá uvozovka uvnitř hodnoty se zapisuje jako `\"`; české uvozovky „…“ a »…« není třeba upravovat.
- `publisherInferred` je `true` nebo `false` bez uvozovek; `level` je číslo `1`, `2` nebo `3` bez uvozovek.
- Při exportu se JSON kontroluje. Neplatná stránka se vám vrátí s popisem chyby a číslem řádku.

<a name="cs-general-rules"></a>

## Obecná pravidla

Platí pro všechna pole.

1. **Pouze to, co je vytištěno na této stránce.** Žádné hodnoty z jiných stránek, z vlastních znalostí ani
   z online katalogu. Není vytištěno = `null` / `[]`. (Knihovní záznam slouží pouze k ověření role vytištěného
   původce, viz [agents](#cs-agents).)
2. **Opisujte přesně podle tisku** – stejný pravopis, velikost písmen, slovosled, zkratky i starší pravopis.
   Neopravujte, nemodernizujte, nerozepisujte ani nepřekládejte. Zalomení řádků spojte jednou mezerou; slovo rozdělené
   pouze na konci řádku spojte, ale spojovníky patřící ke slovu zachovejte. Prostrkaný text pište normálně („JAN NOVÁK“).
   - Rozhoduje obrázek, ne OCR: přečtěte každý tištěný řádek, i ten, který OCR vynechalo. U částečně nejasného textu
     zvolte nejpravděpodobnější viditelné čtení, nic nedomýšlejte. Nečitelné: `null`, případně vynechat ze seznamu.
3. **Bez koncové interpunkce**: vynechte závěrečné `.` `,` `:` `;` `/` `=`, které pouze ukončují hodnotu nebo ji
   oddělují od dalšího textu („V PRAZE.“ → „V PRAZE“, „1897.“ → „1897“, „PŘELOŽIL JAR. PEKAŘ.“ → „PŘELOŽIL JAR. PEKAŘ“).
   Zachovejte tečku zkratky („spol. s r. o.“, „Dr.“, „5. vyd.“, „Hradci Král.“), „?“ a „!“, uzavírací závorky,
   uvozovky a lomítka ohraničující text („»UNIE«“, „/celý soubor/“, „(Pro třetí školní rok.)“ zachovává tečku).
   Interpunkce uvnitř hodnoty vždy zůstává.
4. **Slova označující roli nejsou součástí hodnoty**, ať jsou vytištěna před ní, za ní nebo kolem ní: „napsal“,
   „přeložil“, „nákladem“, „tiskem“, „v komisi“, „roku“, „von“, „Verlag von“, „Druck von“, popisky jako „Nakladatel:“,
   označení oboru či hodnosti připojená ke jménu („knihkupec“, „c. k. dvorní knihkupec“) a slova u čísla části
   („Díl“, „Svazek“, „sv.“, „č.“, „Band“).
   - Výjimky: celé údaje (`statementOfResponsibility`, `edition`, `illustrativeContent`, `etal`, `description`)
     je zachovávají; číslo edice je také zachovává.
   - Slovo v **oficiálním názvu** není označením role a zůstává, i když označuje druh instituce („LIDOVÉ
     NAKLADATELSTVÍ“, „TISKÁRNY MINISTERSTVA NÁR. OBRANY“, „SVĚTOVÁ KNIHOVNA“). Označení role stojí mimo název:
     jako sloveso nebo předložka před ním, jako popisek na samostatném řádku či před dvojtečkou nebo jako přístavek
     za čárkou („F. TOPIČ, KNIHKUPEC“). V pochybnostech slovo v názvu ponechte.
   - **Označení druhu firmy** na začátku názvu („knihtiskárna“, „tiskárna“, „nakladatelství“, „knihkupectví“, „Verlag“,
     „Buchdruckerei“) se vynechává pouze tehdy, když opakuje roli daného údaje a následuje vlastní název firmy:
     „KNIHTISKÁRNA „TYPUS““ → tiskař „„TYPUS““, „NAKLADATELSTVÍ J. OTTO“ → nakladatel „J. OTTO“.
     Zůstává, označuje-li jinou činnost než roli údaje („Nákladem knihtiskárny V. Nejedlého“ → nakladatel
     „knihtiskárny V. Nejedlého“), pokud by bez něj název označoval jiný subjekt („Nakladatelství Pražské akciové
     tiskárny“), s přídavným jménem („Národní knihtiskárna“, „ROLNICKÁ TISKÁRNA“) a jinde než na začátku
     („A. Dreslers Buchdruckerei“ zůstává celé).
   - Akademické tituly vynechejte ze jmen v `agents` a `seriesEditor` (patří do `termsOfAddress`); v názvu firmy
     zůstávají („Dr. ED. GRÉGRA“).
5. **Ignorujte exemplářové zásahy**: razítka a nalepené štítky (vždy, bez ohledu na obsah – i s nakladatelem,
   institucí nebo osobou; poznáte je podle jiného inkoustu, odlišného písma, křivého otisku, rámečku či oválu,
   inventárního čísla) a dodatečný rukopis (podpisy, věnování, poznámky, signatury, rukopisná jména a data).
   Čtěte tisk pod nimi. Rukopis, který je součástí samotné publikace (ručně psaná či litografovaná stránka,
   tištěné faksimile, psací písmo), se čte běžně.
6. **Vůbec se neextrahují**: ceny, adresy a kontakty, poznámky o zvláštním otisku („Zvláštní otisk z …“,
   „Sonderabdruck aus …“), schválení („Schváleno …“, „Imprimatur“, „Nihil obstat“), poznámky o cizojazyčných resumé,
   původní názvy („Název originálu: …“), poznámky „Jako rukopis“, „Neprodejné“, účel vydání („Dar ministerstva …
   pro knihovnu“), životní data a skutečná jména („(1792—1860)“, „vlastním jménem …“), podpora („Za podpory …“),
   věnování a motta, poznámky o vazbě, papíru či počtu výtisků, výhrada práv, periodicita edice, další poznámky
   nevypovídající o díle (ceny, „S pozdravem podává autor“) a pracovníci nakladatelství („odpovědný redaktor“,
   „technická redaktorka“).
   - **Předloha překladu či nového vydání** („přeloženo dle třetího vydání …“, „nach der 5. Auflage“): její vydání
     a datum nepatří této knize a osoba, která předlohu připravila, není původcem. Údaj o odpovědnosti, který ji
     zmiňuje, se přesto opisuje celý a všichni, kdo pracovali na této knize, se zaznamenávají. Pokud není jasné,
     kdo pracoval na které verzi, osobu zaznamenejte.
7. **Jedna hodnota na jednom místě**, pokud nemá více rolí: firma, která vydala i vytiskla → `publisher`
   i `manufacturePublisher` (a místo v obou polích); autor uvedený jako nakladatel; osoba ve dvou rolích → dva
   původci; autor jmenovaný v názvu díla či edice → také původce; popis u jména → do údaje o odpovědnosti i do
   `description` dané osoby. Nikdy neopakujte hodnotu ve stejné roli.
8. **Jeden objekt na jeden tištěný údaj**: každý objekt v `titleInfo`, `series`, `publication`, `manufacture`,
   `distribution` je jeden údaj na stránce; v `agents` je jeden objekt na osobu či instituci. Obvyklá stránka má
   nejvýše jeden název, jeden nakladatelský údaj a jeden tiskařský údaj. Tentýž údaj vytištěný dvakrát (v jiném
   jazyce nebo v záhlaví a impresu) je stále JEDEN údaj. Nelze-li určit, ke kterému údaji hodnota patří,
   ponechte hodnoty v JEDNOM objektu – nikdy je nerozdělujte odhadem.

<a name="cs-quick-reference"></a>

## Rychlý přehled

| Pole | Stručně |
|---|---|
| [`titleInfo[]`](#cs-titleinfotitle) | Jeden objekt na název; další jen pro souběžný název v jiném jazyce. |
| [`titleInfo.title`](#cs-titleinfotitle) | Hlavní název díla (u svazku vícesvazkového díla název celého díla). |
| [`titleInfo.subTitle`](#cs-titleinfosubtitle) | Vedlejší názvový text: žánr („Román“), další názvové údaje, obsah nebo určení pod názvem. |
| [`titleInfo.parts[]`](#cs-titleinfoparts) | Části díla představované tímto svazkem: jeden objekt na tištěné označení části. |
| [`titleInfo.parts.level`](#cs-titleinfoparts) | 1 = část, 2 = oddíl předchozí části, 3 = další podřízené členění. |
| [`titleInfo.parts.partNumber`](#cs-titleinfoparts) | Číslo části bez „Díl / Svazek“: „Díl II.“ → „II“. |
| [`titleInfo.parts.partName`](#cs-titleinfoparts) | Název nebo text za číslem části. |
| [`titleInfo.lang`, `series.lang`](#cs-language-originallanguage-lang) | Jazykový kód názvu díla / edice (cze, ger, lat …). |
| [`series[]`](#cs-series) | Edice, knihovna, sbírka či sebrané spisy, do kterých kniha patří; jeden objekt na edici. |
| [`series.seriesName`](#cs-series) | Celý název edice. |
| [`series.seriesPartNumber`](#cs-series) | Číslo edice VČETNĚ slov: „Sv. 12“, „Číslo 340“. |
| [`series.seriesPartName`](#cs-series) | Podřada edice: „Řada přírodovědecká“. |
| [`series.seriesIssn`](#cs-series) | ISSN uvedené u edice, bez „ISSN“. |
| [`series.seriesEditor`](#cs-series) | Osoby, které edici redigují či řídí („Řídí …“, „Rediguje …“), pouze jména. |
| [`statementOfResponsibility`](#cs-statementofresponsibility) | Každý údaj o tom, kdo dílo vytvořil, opsaný CELÝ (včetně rolí, titulů a popisů). |
| [`agents[]`](#cs-agents) | Jeden objekt na osobu či instituci odpovědnou za knihu. |
| [`agents.role`](#cs-agents) | author, editor, translator, illustrator, photographer, composer, reviewer, issuingBody, other; ověřte v knihovním záznamu. |
| [`agents.name`](#cs-agents) | Jméno podle tisku (stejná velikost písmen a pád), bez rolí a akademických titulů. |
| [`agents.termsOfAddress`](#cs-agents) | Akademické tituly a oslovení u jména: „Dr.“, „Prof.“, „CSc.“ |
| [`agents.description`](#cs-agents) | Celé vytištěné postavení, povolání či afiliace u jména. |
| [`etal`](#cs-etal) | „a kol.“, „et al.“ … podle tisku. |
| [`publication[]`](#cs-publication-imprint) | Impresum: jeden objekt na nakladatelský údaj. |
| [`publication.placeTerm`](#cs-publication-imprint) | Místo vydání podle tisku, předložku ponechte u skloňovaného názvu: „V PRAZE“, „Wien“. |
| [`publication.publisher`](#cs-publication-imprint) | Jméno nakladatele bez „nákladem / Verlag von / knihkupec“. |
| [`publication.publisherInferred`](#cs-publication-imprint) | `true` pouze u odvozeného nakladatele („nákladem vlastním“ → autor), nikoli přímo vytištěného. |
| [`publication.dateIssued`](#cs-publication-imprint) | Rok či datum vydání podle tisku, bez „roku“. |
| [`publication.edition`](#cs-publication-imprint) | Celý údaj o vydání: „Druhé, opravené vydání“. |
| [`manufacture[]`](#cs-manufacture-printer) | Tiskařský údaj: `manufacturePublisher` (tiskař), `manufacturePlaceTerm`, `manufactureDate`. |
| [`distribution[]`](#cs-distribution) | Prodejce v komisi („V komisi …“): `distributor`, `distributionPlaceTerm`, `distributionDate`. |
| [`copyrightDate`](#cs-copyrightdate-isbn) | Rok v údaji ©, bez © a držitele práv. |
| [`isbn`](#cs-copyrightdate-isbn) | Každé ISBN, bez „ISBN“, s upřesněním („/tento svazek/“). |
| [`illustrativeContent`](#cs-illustrativecontent) | Celé údaje o ilustracích, mapách, tabulkách apod.: „Se 14 vyobrazeními v textu“. |
| [`language`](#cs-language-originallanguage-lang) | Jazyk textu = jazyk názvu; více jen tehdy, pokud to stránka uvádí. |
| [`originalLanguage`](#cs-language-originallanguage-lang) | Jazyk, ze kterého se překládalo, pouze je-li vytištěn („Z ruštiny přeložil“). |

<a name="cs-fields-in-detail"></a>

## Podrobný popis polí

<a name="cs-titleinfotitle"></a>

### titleInfo.title

- Vše, co je gramaticky součástí názvu, v něm zůstává, i na dalších řádcích nebo menším písmem:
  „NAUKA O POLNÍM HOSPODÁŘSTVÍ PRO ÚSTAVY UČITELSKÉ“, „ZEMĚPIS PRO ŠKOLY MĚŠŤANSKÉ“, jméno autora uvnitř názvu
  („KREJČÍHO ZEMĚPIS“ – autor je také původcem), alternativní název („FIDLOVAČKA aneb Žádný hněv a žádná rvačka“).
- Rovnocenné části spojené pomlčkou či tečkou a tištěné stejně tvoří jeden název („CVIČENÍ POŘADOVÁ. — SIGNÁLY“);
  nerozdělujte je na název a podnázev.
- Sjezd či setkání uvedené v názvu („Valný sjezd národní strany svobodomyslné konaný …“) zůstává v názvu; není původcem.
- Název v několika jazycích → jeden objekt `titleInfo` na jazyk, v pořadí tisku; části nikdy nevytvářejí další `titleInfo`.
- **Soubory**: rozlišujte sbírku samostatných děl od jednoho díla vydaného po částech.
  - Svazek s vlastním názvem v číslovaném souboru – sebrané spisy („SPISY …“, „SEBRANÉ SPISY“, „Goethes Werke“)
    nebo nakladatelská knihovna („HASIČSKÁ KNIHOVNA“, „RUSKÁ KNIHOVNA“) → jeho vlastní název je `title`,
    soubor s číslem svazku je `series`, nikoli část.
  - Jen pokud svazek nemá vlastní název, je názvem soubor a svazek částí („JOSEFA KAJ. TYLA SEBRANÉ SPISY.
    SVAZEK PÁTÝ.“ + seznam obsažených děl jako `partName`).
  - Jedno dílo po částech zachovává svůj název s `parts`: „ANNA KARENINA. II.“, „STAVITELSTVÍ MOSTNÍ.
    DÍL DRUHÝ.“, „PRSTEN NIBELUNGŮV … RÝNSKÉ ZLATO.“
- **Známé problémy**: model někdy odřízne pokračující větu do `subTitle`, nebo naopak sloučí skutečný podnázev
  s názvem; zamění soubor za název; „opraví“ pravopis či velikost písmen. Není-li hranice názvu a podnázvu jasná,
  ponechte vše v `title`.

<a name="cs-text-in-the-title-area--where-does-it-go"></a>

#### Text v názvové oblasti – kam patří?

Nic vytištěného mezi názvem a impresem se nevynechává, kromě výjimek v bodě 6 [Obecných pravidel](#cs-general-rules).
Rozhodujte v tomto pořadí:

1. **Údaj o odpovědnosti** → `statementOfResponsibility` a jména z něj → `agents`. Patří sem každá fráze gramaticky
   spojená se slovy označujícími roli, která říká jak, z čeho či pro co bylo dílo napsáno, sestaveno či přeloženo –
   i když je zvlášť nad jménem („Podle výkladů svých při c. k. české vysoké škole technické / sepsal …“,
   „Dle přednášek …“, „Se svolením autora“, „Z ruštiny přeložil …“). Taková fráze nikdy není podnázvem.
2. Údaj o vydání → `edition`; údaj o ilustracích → `illustrativeContent`; edice s připojenými údaji → `series`;
   impresum → `publication`.
3. Fráze gramaticky pokračující v názvu → `title`.
4. Označení žánru či formy celého díla („Román v osmi částech“, „POVÍDKY“, „Veselohra v pěti jednáních“),
   ať je vytištěno kdekoli → `subTitle`.
5. **Veškerý text za číslem či názvem části**, až k dalšímu údaji – také obsah, určení či rozsah – patří části:
   číslování („ZPĚV I.—XII.“, „Sešit 1–3“) do `partNumber`, zbytek do `partName`, řádky spojit v tištěném pořadí.
6. Vše ostatní popisující samotné dílo, vytištěné s názvem celého díla (obsah, určení jako samostatná věta,
   rozsah) → `subTitle`. V pochybnostech → `subTitle`.

<a name="cs-titleinfosubtitle"></a>

### titleInfo.subTitle

- Jasně vedlejší text: žánr či forma díla („POVÍDKY“, „Román v osmi částech“, „HRA O TŘECH DĚJSTVÍCH“), další
  názvové údaje („JEHO ŽIVOT A SMRT“, „MORAVSKÝ ROMÁN Z LET 1890—1900“), věta o obsahu, určení či rozsahu u názvu
  („Pro česká gymnasia a četbu soukromou“). Může být před názvem, za ním, nad ním, vedle něj nebo za dvojtečkou;
  rozhoduje typografie a rozvržení.
- Podnázev není:
  - fráze navazující na „napsal / sepsal / přeložil“ („Podle výkladů svých … sepsal …“, „Z ruštiny přeložil …“) –
    jde o údaj o odpovědnosti;
  - text za číslem části – patří této části.
- **Známé problémy**: záměna podnázvu a `partName` je nejčastější chybou. Pomůcka: text za „Díl / Svazek / Část /
  Band …“ patří do `partName` části; text o celém díle vytištěný u jeho názvu je `subTitle` (body 5 a 6 výše).

<a name="cs-titleinfoparts"></a>

### titleInfo.parts

- Jeden objekt na tištěné označení části, v pořadí tisku; `[]`, není-li část uvedena.
  „Svazek II. Zeměpis rakouskouherský. Pro IV. třídu.“ →
  `{"level": 1, "partNumber": "II", "partName": "Zeměpis rakouskouherský. Pro IV. třídu"}`.
- `partNumber` bez označovacího slova a interpunkce kolem čísla („Díl II.“ → „II“, „SVAZEK PRVNÍ“ → „PRVNÍ“).
  Číslování různých druhů zachovává slova („DÍL I. (ZPĚV I.—XII.)“). Více částí stejného druhu pod jedním slovem
  tvoří jednu část („Díl III. a IV.“ → „III. a IV“, „Svazek 1–3“ → „1–3“); každá s vlastním označením je samostatná.
- `partName`: veškerý text za číslem až po další údaj, řádky spojené. Označení bez čísla zůstává v názvu
  („ČÁST PRAKTICKÁ“ → `partName` „ČÁST PRAKTICKÁ“, `partNumber` `null`). Část může mít název bez čísla („RÝNSKÉ ZLATO“).
- `level`: 1 = část díla; sourozenecké části mají stejnou úroveň („Díl I. Ódy a epódy. Díl II. Satiry a listy.“ →
  dvě části na úrovni 1). Vnořené členění, obvykle s jiným označením (díl → část, Theil → Abtheilung, Band → Heft,
  svazek → sešit), má další úroveň: „DÍL I. PŮDA A HOSPODÁŘSKÉ ZVÍŘECTVO / ČÁST 4. ČECHY …“ → úroveň 1 „I“ a úroveň 2 „4“.
- Číslo edice („SVĚTOVÁ KNIHOVNA, sv. 312“) nikdy není část; patří do `seriesPartNumber`.

<a name="cs-series"></a>

### series

- Jeden objekt na edici, do které dílo patří: edice, knihovna, sbírka či sebrané spisy ([Soubory](#cs-titleinfotitle)).
- Celé `seriesName` („KNIHOVNIČKA „KRAJE““, „„DĚDICTVÍ KOMENSKÉHO““), včetně jména autora („SPISY Hraběte Lva
  Nikolajeviče Tolstého“; autor je také původcem).
- `seriesPartNumber` VČETNĚ slov a případného roku či data, které k němu patří: „Sv. 12“, „Číslo 340“, „SEŠIT TŘETÍ“,
  „Ročník 1949 — Svazek 121“, „Říjen 1937. Čís. 67“. Vynechává se jen interpunkce oddělující jej od názvu
  („…, sv. 312“ → „sv. 312“). Více čísel (vydáno po sešitech) → všechna v tištěném pořadí, spojená „; “, nikdy rozsah.
- `seriesPartName`: podřada členěné edice („Řada přírodovědecká“, „Oddíl historický“, „ŘADA XVI“).
- Edice a podedice, každá s vlastním názvem a číslem → dva objekty: „ČESKOSLOVENSKÁ STATISTIKA - SVAZEK 87 /
  ŘADA XVI. (SČÍTÁNÍ ZEMĚDĚLSKÝCH ZÁVODŮ, SEŠIT 4)“ → `{"seriesName": "ČESKOSLOVENSKÁ STATISTIKA",
  "seriesPartNumber": "SVAZEK 87"}` a `{"seriesName": "SČÍTÁNÍ ZEMĚDĚLSKÝCH ZÁVODŮ", "seriesPartNumber": "SEŠIT 4",
  "seriesPartName": "ŘADA XVI"}`. Stejně tak sebrané spisy číslované v nakladatelské knihovně („RUSKÁ KNIHOVNA
  III. … SPISY … Svazek 3.“) → dva objekty, každý s vlastním číslem.
- Název edice v několika jazycích → jeden objekt na jazyk; číslo vytištěné jednou se zopakuje v každém.
- **Údaj vytištěný u edice** patří edici: přímo za názvem edice, před údaji o knize, se slovy o vydávání či řízení
  edice („řídí“, „rediguje“, „pořádá“, „redaktor edice“, „Překlad rediguje“, „vydává“). Osoby patří do `seriesEditor`
  (jen jména, bez rolí a titulů: „Řídí univ. prof. Dr. Otokar Chlup“ → `["Otokar Chlup"]`), NE do
  `statementOfResponsibility` ani `agents`. Instituce vydávající edici („HASIČSKÁ KNIHOVNA. VYDÁVÁ ZEMSKÁ ÚSTŘEDNÍ
  HASIČSKÁ JEDNOTA …“) je nakladatelem knihy pouze tehdy, není-li jiný vytištěn (`publisherInferred: true`).
  - Jméno za edicí bez takového slova („SVĚTOVÁ KNIHOVNA / JULES VERNE / …“) a údaj s rolí vztahující se ke knize
    („Napsal …“) patří knize.
- `seriesIssn` bez „ISSN“ a závorek („(ISSN 1211-3298)“ → „1211-3298“). ISSN nikdy není ISBN knihy.
- Titulní strana edice (název edice, případně redaktoři a nakladatel, ale bez názvu díla a čísla svazku) → objekt
  `series` a `"titleInfo": []`.

<a name="cs-statementofresponsibility"></a>

### statementOfResponsibility

- Každý údaj o odpovědných osobách opsaný CELÝ: „NAPSAL JOS. ROSICKÝ, prof. c. k. ústavu učitelského v Jičíně“,
  „Z ruštiny přeložil Ing. Jan Valíček“; jeden prvek na údaj, v pořadí tisku.
- I samostatně vytištěné jméno (nad názvem, před dvojtečkou) je údajem – **nejčastěji vynechávaným**:
  „JULES VERNE“, „PROF. Dr. JAN KRČMÁŘ:“ → „PROF. Dr. JAN KRČMÁŘ“, „NEERA: LYDIA“ → údaj „NEERA“, název „LYDIA“.
  Neplatí, je-li jméno gramatickou součástí názvu („JOSEFA KAJ. TYLA SEBRANÉ SPISY“).
- Údaj začíná prvním slovem gramaticky spojeným s označením role („K užitku hospodářské praxe … napsal Dr. techn.
  RUDOLF TRNKA, …“) a zahrnuje popisy u jmen, za čárkou či na dalších řádcích; každý popis patří také do
  `description` příslušné osoby.
- I instituce uvedená jako záhlaví stránky (nikoli u edice) nebo jako vydávající subjekt v názvové oblasti
  („VYDALA INFORMAČNÍ A PUBLIKAČNÍ KOMISE“, „HERAUSGEGEBEN VON DER … KOMMISSION …“) je celým opisovaným údajem.
  Taková vydávající instituce je současně `publisher`.
- Nepatří sem impresum, tiskařský údaj, údaje u edice, údaj o ilustracích bez jména, schvalovací doložky a věnování.
- **Kontrolujte oběma směry**: každá odpovědná osoba či instituce z údaje je v `agents` (kromě výjimek, např.
  zpracovatele předlohy nebo instituce jen v popisu osoby); každý původce mimo název, edici, impresum a tiskařský
  údaj je zahrnut v údaji o odpovědnosti.

<a name="cs-agents"></a>

### agents

- Jeden objekt na osobu, rodinu či instituci odpovědnou za tuto knihu, v tištěném pořadí, podle údajů o odpovědnosti
  i zbytku stránky. Jeden údaj s více osobami („Napsali Karel Kadlec a Ladislav Novák“) → objekt pro každou osobu.
  Osoba ve dvou rolích → dva objekty.
- Pouze osoby, rodiny a instituce: časopis či edice označené za původce („… uchystal časopis MALÝ ČTENÁŘ“) nejsou
  původcem (údaj se přesto zachovává). Instituce může mít kteroukoli vytištěnou roli („Uspořádala redakce …“ → `editor`).
- `role`:

  | role | typické znění |
  |---|---|
  | `author` | bez označení role, „napsal“, „sepsal“, „napsali“, „von“, „par“, „by“; spoluautoři („Společnou prací: …“) jsou každý author |
  | `editor` | „uspořádal“, „sestavil“, „připravil“, „k vydání připravil“, „redigoval“ / „za redakce“ (knihy), „upravil“, „nově zpracoval“, „přepracoval“, „herausgegeben von“ u osoby, „(ed.)“, „vydal“ se jménem osoby v názvové oblasti (v impresu označuje nakladatele) |
  | `translator` | „přeložil“, „přeložila“, „překlad“, „übersetzt von“, „traduit par“ |
  | `illustrator` | „ilustroval“, „ilustrace“, „kreslil“, „obrázky“, „obrázky přispěli“, „illustriert von“ |
  | `photographer` | „fotografie“, „fotografoval“, „snímky“, „photographs by“ |
  | `composer` | „hudbu složil“, „hudba“, „nápěvy složil“, „komponoval“, „Musik von“, „vertont von“ |
  | `reviewer` | „recenzent“, „recenzovali“, „lektoroval“, „odborný lektor“, „posudek“ – ne administrativní schválení |
  | `issuingBody` | instituce odpovědná za dílo, takto uvedená, obvykle v záhlaví bez označení role |
  | `other` | příspěvek neodpovídající výše uvedeným rolím, např. pomoc či spolupráce („vydal za pomoci …“, „za spolupráce …“, „unter Mitwirkung von …“) |

  - **Ověřte roli v knihovním záznamu.** Přes *Document online* otevřete knihu a porovnejte roli osoby v katalogovém
    záznamu knihovny (MODS / role, např. „other“, „contributor“) s JSONem; odpovídá-li stránce, upřednostněte roli
    z katalogu. Záznam pomáhá pouze určit roli osoby vytištěné na stránce – nikdy nepřidává osobu či hodnotu, která
    vytištěna není.
  - **Role, kterou seznam neobsahuje** (v záznamu či na stránce, např. komentátor, sestavovatel rejstříku, korektor):
    použijte `other`, příznak `unsure` a zapište roli do poznámky („role in record: …“), abychom mohli rozhodnout
    o rozšíření používaných rolí.
  - Jméno bez role mimo impresum: osoba je `author`, instituce `issuingBody`. Jméno bez role v impresu je nakladatel.
  - `issuingBody`: instituce s podřízenými útvary tvoří jeden název, řádky spojte („UNIVERZITA KARLOVA V PRAZE
    FAKULTA PEDAGOGICKÁ“); samostatné instituce mají samostatné objekty bez spojení typu „ve spolupráci s“.
    Instituce uvedená jako vydavatel („VYDALA …“, „Nákladem Ústavu …“, „HERAUSGEGEBEN VON …“) je `publisher`,
    nikoli `issuingBody` či `editor`; instituce uvedená v záhlaví i jako nakladatel má obě role.
    Nikdy `issuingBody`: instituce pouze v popisu osoby (i řádek „Z ústavu pro zemědělskou politiku při ČAZ.“ pod
    jménem), knihovna či vlastník exempláře, instituce pouze v razítku.
- `name` podle tisku: pořadí, velikost písmen, iniciály a pád („od Karla Kadlece“ → „Karla Kadlece“), bez rolí
  a akademických titulů; pseudonymy a šifry („INDIGNUS“, „J. N.“, „-ek-“) nerozepisujte.
- Autor uvedený uvnitř názvu díla či edice („SPISY Hraběte Lva Nikolajeviče Tolstého“, „KREJČÍHO ZEMĚPIS“) je také
  `author`, se jménem podle tisku („Lva Nikolajeviče Tolstého“, `termsOfAddress` `["Hraběte"]`).
- `termsOfAddress`: akademické tituly, hodnosti a oslovení podle tisku, bez oddělujících čárek a „et“:
  „Doc. MVDr. Jan Novák, CSc.“ → `["Doc.", "MVDr.", "CSc."]`, „PhDr. et PhDr. Jana Malá“ → `["PhDr.", "PhDr."]`;
  také „univ. prof.“, „Dr. techn.“, „Sir“, „P.“ (kněz), „Hraběte“. U instituce vždy `[]`.
- `description`: celé údaje o postavení, funkci, povolání, členství či afiliaci u jména: „profesor Komenského
  university v Bratislavě“, „c. k. gymn. ředitel“, „zvěrolékař“. Titul označující postavení – rozepsaný („c. k.
  professor“) nebo s institucí („prof. c. k. ústavu učitelského v Jičíně“) – je popis, ne oslovení. Společný popis
  více osob („PROFESSOŘI ČESKÉ UNIVERSITY.“ pod třemi jmény) patří každé.
- Původci nejsou: redaktoři edice (→ `seriesEditor`), pracovníci nakladatelství, subjekt pouze financující dílo,
  adresáti věnování, osoby, o nichž název pojednává („Život Jana Husa“), osoby dávající podnět („z podnětu …“),
  zpracovatel předlohy vydání.
- **Známé problémy**: chybně přečtená či „normalizovaná“ jména – vždy porovnejte s obrázkem písmeno po písmenu;
  role odhadnutá místo vytištěné.

<a name="cs-etal"></a>

### etal

Když stránka uvádí další nejmenované autory či spolupracovníky: „a kol.“, „a kolektiv“, „et al.“, „u. a.“,
„and others“ podle tisku; jinak `null`. Předcházející jmenované osoby zaznamenejte běžným způsobem.

<a name="cs-publication-imprint"></a>

### publication (nakladatelské údaje)

- `placeTerm`: město podle tisku, včetně části města, je-li jeho součástí („V PRAZE II“), jeden prvek na místo.
  - Předložka zůstává u skloňovaného názvu („V Praze“, „Ve Vídni“, „Na Smíchově“, „V Pardubicích“); u základního
    tvaru se vynechává („in Leipzig“ → „Leipzig“, „A UTRECHT“ → „UTRECHT“, „zu Wien“ → „Wien“).
  - Bez ulice, čísla domu a PSČ („V PRAZE II., JERUSALEMSKÁ 11.“ → „V PRAZE II“, „656 91 BRNO, Pekařská 53“ →
    „BRNO“); adresa bez města nedává místo.
  - Totéž místo vytištěné dvakrát (jiný jazyk, záhlaví a impresum) → jednou, v podobě volené jako u nakladatele
    („V PRAZE 1949. … NAKLADATELSTVÍ BRÁZDA, PRAHA“ → `["V PRAZE"]`).
  - Jen místo nakladatele: tiskařovo patří do `manufacturePlaceTerm`, distributorovo do `distributionPlaceTerm`;
    místa osob a knihoven se nezaznamenávají.
- `publisher`: ten, kdo dílo vydal jako nakladatel („nákladem“, „Verlag von“) či vydavatel („vydal“, „vydává“,
  „herausgegeben von“ u spolku či instituce) – oba patří sem. Často bez role („V PRAZE / J. OTTO / 1900“).
  Jeden prvek na nakladatele.
  - Bez označení rolí: „Nákladem J. Otty“ → „J. Otty“, „NAKLADATELSTVÍ J. OTTO“ → „J. OTTO“, „Nakladatel FR. A.
    URBÁNEK, český knihkupec“ → „FR. A. URBÁNEK“, „Knihkupectví A. REINWART, nakladatelství.“ → „Knihkupectví A.
    REINWART“ (další označení: „auf Kosten“, „aux frais de“, „sumptibus“, „k. k. Hofbuchhändler“).
  - Zachovávají se oficiální názvy („Státní nakladatelství dětské knihy“), právní formy („NAKLADATELSKÉ DRUŽSTVO
    MÁJE, česká akciová společnost“, „„LOUTKÁŘE“, spol. s r. o.“), místo v názvu spolku („SPOLKU „PRÁVNÍK“ V BRNĚ“).
  - Výčet činností kolem názvu oddělený ornamenty či čárkami („KNIHKUPECTVÍ * JOS. R. VILÍMEK v PRAZE * KNIHTISKÁRNA“,
    „J. Gusek, nakladatelství v Kroměříži, knihkupectví a knihtiskárna“) je označením rolí: nakladatel je
    „JOS. R. VILÍMEK“, „J. Gusek“.
  - **Jeden nakladatel vytištěný vícekrát** (dva jazyky, záhlaví a impresum) → JEDEN nakladatel v JEDNÉ podobě:
    v jazyce názvu; je-li jazyků více nebo žádný, podoba v impresu; jinak první vytištěná. Nikdy dvě podoby jednoho
    jména v seznamu. Místo a datum se berou z impresa.
  - Zvlášť uvedený prodejce („V kommissi …“, „zu haben bei …“) není nakladatel (→ `distribution`);
    „Nákladem a v komisi X“ → pouze nakladatel.
- **„Nákladem vlastním“ / „vlastním nákladem“ / „nákladem autora“ / „Im Selbstverlage“**: nikdy neopisujte frázi.
  1. Tentýž údaj také jmenuje nakladatele („Vlastním nákladem nakladatelství Jan Novák“) → tento nakladatel,
     `publisherInferred: false`.
  2. Fráze označuje plátce jinou rolí („nákladem pořadatelovým“, „nákladem vydavatele“) → osoba uvedená v dané roli,
     `true`.
  3. Jinak vytištění autoři, každý podle tisku v samostatném prvku (a každý také `author` v agents), `true`;
     není-li autor, osoby jmenované v údaji o odpovědnosti (sestavovatel, editor), s vlastní rolí v agents.
     Rukopisné jméno se nepočítá.
  4. Jinak vydávající instituce (`issuingBody`, záhlaví nebo instituce vydávající edici), `true`.
  5. Jinak žádný nakladatel.

  Fráze o nákladu se jménem („nákladem X“, „auf Kosten der X“) není nepřímá: běžný nakladatel, `false`.
- `publisherInferred`: `true` jen u nakladatele odvozeného výše nebo instituce vydávající edici; jinak `false`.
  Hranaté závorky nikdy nepište – doplňuje je katalog.
- `dateIssued`: bez označení role („roku 1904“ → „1904“, „V dubnu 1920“, „M. DC. LXXXVII“). Nikdy z názvu,
  podnázvu, části či edice, tiskařského údaje (→ `manufactureDate`), údaje © (→ `copyrightDate`), věnování či předlohy.
- `edition`: celé, včetně slova označujícího vydání („Třetí, opravené a rozmnožené vydání“, „DRUHÉ VYDÁNÍ“,
  „5. vyd.“, „Zweite, verbesserte Auflage“, „Vydání B“ – varianta pro typ školy, ne část). Jmenovaný upravovatel
  patří do údaje o odpovědnosti a agents: „Druhé vydání. Upravil Jan Novák.“ → `edition` „Druhé vydání“, údaj
  „Upravil Jan Novák“, editor „Jan Novák“. Vydání, z něhož se překládalo, není vydáním této knihy.
- Dvě impresa různých nakladatelů, každé s místem („PRAHA / NAKLADATELSTVÍ ČSAV“ a „BERLIN / AKADEMIE-VERLAG“) →
  dva objekty; datum či vydání vytištěné jednou pro oba patří do objektu, v němž je uvedeno, nebo do prvního.
  Není-li přiřazení jasné, ponechte vše v jednom objektu.

<a name="cs-manufacture-printer"></a>

### manufacture (tiskařské údaje)

- Pouze pokud stránka uvádí, kdo knihu vytiskl – s označením tiskařské role nebo samostatně vytištěnou tiskárnou,
  obvykle při patě stránky či na rubu („KNIHTISKÁRNA „TYPUS“ PRAHA-SMÍCHOV.“).
- `manufacturePublisher` bez rolí („tiskem“, „tiskl“, „vytiskla“, „Druck von“, „gedruckt bei“, „typis“, popisky
  „Tisk:“, „Tiskárna:“, hodnost „c. k. dvorní“, označení firmy opakující roli): „Tiskem knihtiskárny Birguse a
  Riedla“ → „Birguse a Riedla“, „Druck von Ambr. Opitz“ → „Ambr. Opitz“, „c. k. dvorní knihtiskárny Hynka Fuchse“ →
  „Hynka Fuchse“. Oficiální názvy zůstávají („TISKÁRNY MINISTERSTVA NÁR. OBRANY“, „ROLNICKÁ TISKÁRNA“).
- Firma vydávající i tisknoucí („Tiskem a nákladem knihtiskárny Bratří Peřinů“) → „Bratří Peřinů“ jako `publisher`
  i `manufacturePublisher`, její místo v obou polích pro místo.
- Nakladatelův výčet činností zahrnující tisk („KNIHKUPECTVÍ * JOS. R. VILÍMEK * KNIHTISKÁRNA“) není tiskařský údaj.
- `manufacturePlaceTerm` podle pravidel pro `placeTerm` („V Hradci Král.“, „PRAHA-SMÍCHOV“).
- `manufactureDate` pouze má-li tiskařský údaj vlastní datum („V září 1910“, „roku 1923“ → „1923“).

<a name="cs-distribution"></a>

### distribution

- Jeden objekt na distribuční údaj: firma prodávající v komisi, uvedená zvlášť od nakladatele („V kommissi
  knihkupectví Frant. Řivnáče“, „In Kommission bei …“, „zu haben bei …“, „k dostání u …“, „Hlavní sklad: …“).
  „Nákladem a v komisi X“ → jen nakladatel.
- `distributor` bez rolí: „V kommissi knihkupectví Frant. Řivnáče“ → `["Frant. Řivnáče"]`.
- `distributionPlaceTerm`: místo u distributora (pravidla `placeTerm`), `[]`, nemá-li vlastní;
  `distributionDate` jen datum v samotném distribučním údaji.

<a name="cs-copyrightdate-isbn"></a>

### copyrightDate, isbn

- `copyrightDate`: datum v údaji ©, bez © a držitele práv: „© 1965 by Jan Novák“ → „1965“, „Copyright 1931 by …“ →
  „1931“, „© Nakladatelství Orbis, 1958“ → „1958“. Držitel práv se nezaznamenává.
- `isbn`: všechna ISBN v tištěném pořadí, bez „ISBN“, ale s upřesněním: „ISBN 80-7004-057-2 /tento svazek/“ →
  „80-7004-057-2 /tento svazek/“, „ISBN 978-80-200-1234-5 (váz.)“ → „978-80-200-1234-5 (váz.)“.
  ISSN patří do `seriesIssn`.

<a name="cs-illustrativecontent"></a>

### illustrativeContent

- Každý celý údaj o netextovém obsahu – ilustracích, obrázcích, kresbách, fotografiích, portrétech, mapách,
  plánech, grafech, tabulkách, hudbě, faksimiliích, přílohách – včetně „Se / S / Mit / With“ a počtů, bez vnějších
  závorek: „Se 14 vyobrazeními v textu“, „(Se 17 výkresy.)“ → „Se 17 výkresy“, „S nápěvy“.
- Zaznamenejte i bez obrázku na stránce a celý, i když věta jmenuje další věci („Se 34 pomocnými tabulkami
  a 19 praktickými příklady“).
- Poznámka jen o vazbě či papíru („Na křídovém papíře“) není údaj o ilustracích.
- Jmenuje-li údaj ilustrátora („S 95 obrazy L. BENETTA“, „Se 16 barevnými obr. od Josefa Lady“), jde také o údaj
  o odpovědnosti a osoba je `illustrator`. Samotné „Ilustroval X“ / „Obrázky přispěli: …“ je jen údaj o odpovědnosti;
  „Se 14 vyobrazeními“ bez jména je jen údaj o ilustracích.

<a name="cs-language-originallanguage-lang"></a>

### language, originalLanguage, lang

- `language` = jazyk (prvního) názvu. Další přidejte jen tehdy, pokud stránka uvádí vícejazyčný text („Text česky
  a německy“, „Mit deutschem und tschechischem Text“) nebo je celá stránka – název, údaje a impresum – vytištěna
  souběžně ve dvou jazycích. Samotný souběžný název nic nepřidává. `[]`, neobsahuje-li stránka text.
- `originalLanguage` pouze je-li vytištěn („Z ruštiny přeložil“ → `["rus"]`, „aus dem Französischen übersetzt“ →
  `["fre"]`); samotné „přeložil“ → `[]`. Nikdy podle národnosti autora či vlastní znalosti díla.
- `lang` názvu či edice: jazyk jeho textu; `null` u pouhého vlastního jména nebo čísla.
- Kódy ISO 639-2/B: `cze`, `slo`, `ger`, `eng`, `fre`, `ita`, `lat`, `pol`, `rus`, `hun`, `grc`, `gre`, `dut`,
  `spa` …; jazyk bez vlastního kódu je `mis`. Nikoli `ces`, `deu`, `cs`.

<a name="cs-most-frequent-model-errors"></a>

## Nejčastější chyby modelu

1. Rozdělení title / subTitle / partName.
2. Chybně přečtená nebo potichu opravená jména a názvy (velikost písmen, diakritika, starý pravopis).
3. Razítko nebo rukopis převzaté jako hodnota (issuingBody, podnázev, autor).
4. Samostatně vytištěné jméno chybějící v `statementOfResponsibility` nebo `agents`.
5. Soubor zaměněný za název, číslo edice za číslo části.
6. Vynechané hodnoty z upozornění na nepoužitý text.

---

<a name="english"></a>

# English

[Česky ↑](#cestina)

Each task shows a title page and the metadata a model (Luna) read from it, as JSON. **Correct the JSON so that it
says exactly what is printed on the page**, following the field rules below, then submit. Submitting means you have
checked the page; whether you changed anything is recorded automatically.

- [The task](#en-the-task)
- [Editing the JSON](#en-editing-the-json)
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
  - `unusable` – not a valid sample for this dataset (not a title page, no metadata, unreadable); the page is left
    out of the dataset. Do not correct the JSON.
- **Hint boxes** on the image show where each value was found in the OCR. The label is the field; click a box to see
  the exact path and value. They are only a help: hide them in the region list (eye icon), all or per label.
  - Black **`unusedText`** boxes are large printed lines that no value came from. Check whether they belong somewhere
    (often a missed subtitle, part or series). Sometimes they are a stamp, handwriting or an ornament – then ignore them.
- **Warnings** above the editor list
  - values **not found in the OCR** – check they are really printed and read right (or the OCR missed the line),
  - values that **differ from the OCR** – misread or "corrected" by the model?,
  - **large unused text** (as above).
- **Templates** under the editor: copy a whole item when you need a new agent, part, series, imprint …
- **Document online** opens the whole book in the digital library, when you need the next pages or a better image.

<a name="en-editing-the-json"></a>

## Editing the JSON

- Keep every key, in place. A missing single value is `null` (no quotes), a missing list is `[]`. Never delete a key,
  never add a new one.
- Text goes in double quotes: `"V PRAZE"`. Items of a list are separated by commas, with no comma after the last one:
  `["V PRAZE", "VE VÍDNI"]`. The same for objects in a list: `}, {` between them.
- A straight double quote inside a value is written as `\"`; Czech quotes „…“ and »…« need nothing.
- `publisherInferred` is `true` or `false` without quotes; `level` is a number `1`, `2` or `3` without quotes.
- The export checks the JSON. An invalid page comes back to you with the error and its line.

<a name="en-general-rules"></a>

## General rules

These apply to every field.

1. **Only what is printed on this page.** No values from other pages, from your knowledge or from the online
   catalogue. Not printed = `null` / `[]`. (The library record is used only to check the role of a printed agent,
   see [agents](#en-agents).)
2. **Copy exactly as printed** – same spelling, casing, word order, abbreviations, old orthography. Do not correct,
   modernize, expand or translate. Join line breaks with a single space; join a word hyphenated only by the line
   break, but keep hyphens that belong to the word. Text printed s p a c e d out is written normally ("JAN NOVÁK").
   - The image decides, not the OCR: read every printed line, also one the OCR missed. Partly unclear text: the most
     likely visible reading, nothing invented. Unreadable: `null`, or leave it out of a list.
3. **No end punctuation**: drop a final `.` `,` `:` `;` `/` `=` that only ends the value or separates it from the
   next text ("V PRAZE." → "V PRAZE", "1897." → "1897", "PŘELOŽIL JAR. PEKAŘ." → "PŘELOŽIL JAR. PEKAŘ"). Keep the dot
   of an abbreviation ("spol. s r. o.", "Dr.", "5. vyd.", "Hradci Král."), "?" and "!", and closing brackets, quotes
   and slashes that enclose a text ("»UNIE«", "/celý soubor/", "(Pro třetí školní rok.)" keeps its dot). Punctuation
   inside a value always stays.
4. **Role words are not part of a value**, wherever they are printed – before, after or around it: "napsal",
   "přeložil", "nákladem", "tiskem", "v komisi", "roku", "von", "Verlag von", "Druck von", labels like
   "Nakladatel:", trade or rank words added to a name like "knihkupec", "c. k. dvorní knihkupec", and the numbering
   words of a part number ("Díl", "Svazek", "sv.", "č.", "Band").
   - Exceptions: whole statements (`statementOfResponsibility`, `edition`, `illustrativeContent`, `etal`,
     `description`) keep them; a series number keeps them.
   - A word of an **official name** is not a role word and stays, even when it names the kind of institution
     ("LIDOVÉ NAKLADATELSTVÍ", "TISKÁRNY MINISTERSTVA NÁR. OBRANY", "SVĚTOVÁ KNIHOVNA"). A role word stands apart
     from the name: as a verb or preposition before it, as a label on its own line or before a colon, or as an
     apposition after a comma ("F. TOPIČ, KNIHKUPEC"). When in doubt, keep the word in the name.
   - A **word for the kind of firm** at the start of a name ("knihtiskárna", "tiskárna", "nakladatelství",
     "knihkupectví", "Verlag", "Buchdruckerei") is dropped only when it repeats the role of the statement and is
     followed by the firm's own name: "KNIHTISKÁRNA „TYPUS“" → printer "„TYPUS“", "NAKLADATELSTVÍ J. OTTO" →
     publisher "J. OTTO". It stays when it names another business than the role ("Nákladem knihtiskárny V. Nejedlého"
     → publisher "knihtiskárny V. Nejedlého"), when the name would name another body without it ("Nakladatelství
     Pražské akciové tiskárny"), with an adjective ("Národní knihtiskárna", "ROLNICKÁ TISKÁRNA"), and anywhere else
     than at the start ("A. Dreslers Buchdruckerei" stays whole).
   - Academic titles are left out of `agents` names and `seriesEditor` (they go to `termsOfAddress`); in a firm's
     name they stay ("Dr. ED. GRÉGRA").
5. **Ignore copy marks**: stamps and pasted labels (always, whatever they say – also one naming a publisher, body
   or person; recognised by another ink, a foreign typeface, a crooked impression, a frame or oval, an inventory
   number) and added handwriting (signatures, dedications, notes, shelf marks, handwritten names and dates). Read the
   print under them. Handwriting that is part of the publication itself (a page written or lithographed by hand, a
   printed facsimile, a script typeface) is read normally.
6. **Not extracted at all**: prices, addresses and contacts, offprint notes ("Zvláštní otisk z …", "Sonderabdruck
   aus …"), approvals ("Schváleno …", "Imprimatur", "Nihil obstat"), notes on summaries in other languages, original
   titles ("Název originálu: …"), notes like "Jako rukopis", "Neprodejné", the purpose of the edition ("Dar
   ministerstva … pro knihovnu"), life dates and real names ("(1792—1860)", "vlastním jménem …"), sponsorship
   ("Za podpory …"), dedications and mottos, notes on binding, paper or number of copies, reservation of rights,
   frequency of a series, any other note that says nothing about the work (prizes, "S pozdravem podává autor"), and
   the publisher's staff ("odpovědný redaktor", "technická redaktorka").
   - **Source edition** of a translation or new edition ("přeloženo dle třetího vydání …", "nach der 5. Auflage"):
     its edition and date are not this book's, and the person who prepared the source is not an agent. A statement of
     responsibility mentioning it is still copied whole, and everyone who worked on this book is extracted. When it
     is unclear who worked on which, extract the person.
7. **One value, one place** – unless it plays several roles: a firm that published and printed → `publisher` and
   `manufacturePublisher` (and its place in both place fields); an author named as the publisher; a person in two
   roles → two agents; an author named inside a title or series name → also an agent; a description printed with a
   name → in the statement of responsibility and in the person's `description`. Never repeat a value in the same
   role.
8. **One object per printed statement**: each object of `titleInfo`, `series`, `publication`, `manufacture`,
   `distribution` is one statement on the page; `agents` has one object per person or body. A typical page has at
   most one title, one imprint and one printer statement. The same statement printed twice (in another language, or
   in a heading and the imprint) is still ONE statement. When you cannot tell which statement a value belongs to,
   keep the values in ONE object – never split by guessing.

<a name="en-quick-reference"></a>

## Quick reference

| Field | In short |
|---|---|
| [`titleInfo[]`](#en-titleinfotitle) | One object per title; a second one only for a parallel title in another language. |
| [`titleInfo.title`](#en-titleinfotitle) | Main title of the work (for a volume of a multi-volume work: the whole work's title). |
| [`titleInfo.subTitle`](#en-titleinfosubtitle) | Secondary title text: genre ("Román"), other title information, contents or audience under the title. |
| [`titleInfo.parts[]`](#en-titleinfoparts) | The part(s) of the work this volume is: one object per printed part designation. |
| [`titleInfo.parts.level`](#en-titleinfoparts) | 1 = part, 2 = division of the part before it, 3 = division of that. |
| [`titleInfo.parts.partNumber`](#en-titleinfoparts) | Number of the part without "Díl / Svazek": "Díl II." → "II". |
| [`titleInfo.parts.partName`](#en-titleinfoparts) | Name or text printed after the part number. |
| [`titleInfo.lang`, `series.lang`](#en-language-originallanguage-lang) | Language code of the title / series name (cze, ger, lat …). |
| [`series[]`](#en-series) | Edition, library, collection or collected works the book belongs to; one object per series. |
| [`series.seriesName`](#en-series) | Name of the series, whole. |
| [`series.seriesPartNumber`](#en-series) | Number in the series WITH its words: "Sv. 12", "Číslo 340". |
| [`series.seriesPartName`](#en-series) | Subdivision of the series: "Řada přírodovědecká". |
| [`series.seriesIssn`](#en-series) | ISSN printed with the series, without "ISSN". |
| [`series.seriesEditor`](#en-series) | Persons who edit or direct the series ("Řídí …", "Rediguje …"), names only. |
| [`statementOfResponsibility`](#en-statementofresponsibility) | Every statement naming who made the work, copied WHOLE (role words, titles, descriptions included). |
| [`agents[]`](#en-agents) | One object per person or body responsible for the book. |
| [`agents.role`](#en-agents) | author, editor, translator, illustrator, photographer, composer, reviewer, issuingBody, other; check against the library record. |
| [`agents.name`](#en-agents) | Name as printed (same case and inflection), without role words and academic titles. |
| [`agents.termsOfAddress`](#en-agents) | Academic titles and honorifics printed with the name: "Dr.", "Prof.", "CSc." |
| [`agents.description`](#en-agents) | Position, profession or affiliation printed with the name, whole. |
| [`etal`](#en-etal) | "a kol.", "et al." … as printed. |
| [`publication[]`](#en-publication-imprint) | The imprint: one object per publisher's statement. |
| [`publication.placeTerm`](#en-publication-imprint) | Town of publication as printed, preposition kept when the name is inflected: "V PRAZE", "Wien". |
| [`publication.publisher`](#en-publication-imprint) | Publisher's name without "nákladem / Verlag von / knihkupec". |
| [`publication.publisherInferred`](#en-publication-imprint) | `true` only when the publisher is derived ("nákladem vlastním" → the author), not printed. |
| [`publication.dateIssued`](#en-publication-imprint) | Year or date of publication as printed, without "roku". |
| [`publication.edition`](#en-publication-imprint) | Edition statement, whole: "Druhé, opravené vydání". |
| [`manufacture[]`](#en-manufacture-printer) | Printer's statement: `manufacturePublisher` (the printer), `manufacturePlaceTerm`, `manufactureDate`. |
| [`distribution[]`](#en-distribution) | Seller on commission ("V komisi …"): `distributor`, `distributionPlaceTerm`, `distributionDate`. |
| [`copyrightDate`](#en-copyrightdate-isbn) | Year of the © notice, without © and the holder. |
| [`isbn`](#en-copyrightdate-isbn) | Every ISBN, without "ISBN", with its qualifier ("/tento svazek/"). |
| [`illustrativeContent`](#en-illustrativecontent) | Statements of illustrations, maps, tables …, whole: "Se 14 vyobrazeními v textu". |
| [`language`](#en-language-originallanguage-lang) | Language(s) of the text = language of the title; more only when the page says so. |
| [`originalLanguage`](#en-language-originallanguage-lang) | Language translated from, only when printed ("Z ruštiny přeložil"). |

<a name="en-fields-in-detail"></a>

## Fields in detail

<a name="en-titleinfotitle"></a>

### titleInfo.title

- Everything grammatically part of the title stays in it, also on further lines or in smaller type:
  "NAUKA O POLNÍM HOSPODÁŘSTVÍ PRO ÚSTAVY UČITELSKÉ", "ZEMĚPIS PRO ŠKOLY MĚŠŤANSKÉ", an author's name inside the
  title ("KREJČÍHO ZEMĚPIS" – the author is also an agent), an alternative title
  ("FIDLOVAČKA aneb Žádný hněv a žádná rvačka").
- Equal parts joined by a dash or a full stop and printed alike are one title ("CVIČENÍ POŘADOVÁ. — SIGNÁLY") – do
  not split them into title and subtitle.
- A congress or meeting named in the title ("Valný sjezd národní strany svobodomyslné konaný …") stays in the title;
  it is not an agent.
- A title printed in several languages gives one `titleInfo` object per language, in printed order; parts never give
  a further `titleInfo`.
- **Collections**: tell a collection of separate works from one work published in parts.
  - A volume with its own title in a numbered collection – collected writings ("SPISY …", "SEBRANÉ SPISY",
    "Goethes Werke") or a publisher's library ("HASIČSKÁ KNIHOVNA", "RUSKÁ KNIHOVNA") → its own title is the
    `title`, the collection with the volume number is a `series`, not a part.
  - Only when the volume prints no title of its own is the collection the title and the volume a part ("JOSEFA KAJ.
    TYLA SEBRANÉ SPISY. SVAZEK PÁTÝ." + list of the works it contains as `partName`).
  - One work published in parts keeps its title with `parts`: "ANNA KARENINA. II.", "STAVITELSTVÍ MOSTNÍ. DÍL
    DRUHÝ.", "PRSTEN NIBELUNGŮV … RÝNSKÉ ZLATO."
- **Known problems**: the model sometimes cuts a continuing phrase off into `subTitle`, or merges a real subtitle into
  the title; takes a collection as the title; "corrects" spelling or casing. When the boundary between title and
  subtitle is unclear, keep everything in `title`.

<a name="en-text-in-the-title-area--where-does-it-go"></a>

#### Text in the title area – where does it go?

Nothing printed between the title and the imprint is dropped, except what [General rules](#en-general-rules) 6 lists.
Decide in this order:

1. A **statement of responsibility** → `statementOfResponsibility` and its names → `agents`. This includes every
   phrase grammatically joined to its role word, saying how, from what or for what the work was written, compiled or
   translated – also when printed apart above the name ("Podle výkladů svých při c. k. české vysoké škole technické /
   sepsal …", "Dle přednášek …", "Se svolením autora", "Z ruštiny přeložil …"). Such a phrase is never a subtitle.
2. An edition statement → `edition`; a statement of illustrations → `illustrativeContent`; a series with the
   statements printed with it → `series`; the imprint → `publication`.
3. A phrase that grammatically continues the title → `title`.
4. A designation of the genre or form of the whole work ("Román v osmi částech", "POVÍDKY", "Veselohra v pěti
   jednáních"), wherever printed → `subTitle`.
5. **All text after the number or name of a part**, down to the next statement – also a list of contents, an
   audience or a scope – goes to that part: numbering ("ZPĚV I.—XII.", "Sešit 1–3") to `partNumber`, everything else
   to `partName`, lines joined in printed order.
6. Everything else describing the work itself, printed with the title of the whole work (contents, audience as a
   sentence of its own, scope) → `subTitle`. In doubt → `subTitle`.

<a name="en-titleinfosubtitle"></a>

### titleInfo.subTitle

- Clearly secondary text: genre or form of the work ("POVÍDKY", "Román v osmi částech", "HRA O TŘECH DĚJSTVÍCH"),
  other title information ("JEHO ŽIVOT A SMRT", "MORAVSKÝ ROMÁN Z LET 1890—1900"), a sentence about the contents,
  audience or scope printed with the title ("Pro česká gymnasia a četbu soukromou"). It may be printed before, after,
  above or beside the title, or after a colon; typography and layout decide.
- Not a subtitle:
  - a phrase joined to "napsal / sepsal / přeložil" ("Podle výkladů svých … sepsal …", "Z ruštiny přeložil …") –
    that is a statement of responsibility;
  - text printed after a part number – that belongs to the part.
- **Known problems**: subtitle vs `partName` is the most frequent error. Rule of thumb: text after
  "Díl / Svazek / Část / Band …" belongs to that part's `partName`; text about the whole work, printed with its
  title, is `subTitle` (steps 5 and 6 above).

<a name="en-titleinfoparts"></a>

### titleInfo.parts

- One object per printed part designation, in printed order; `[]` when no part is printed.
  "Svazek II. Zeměpis rakouskouherský. Pro IV. třídu." →
  `{"level": 1, "partNumber": "II", "partName": "Zeměpis rakouskouherský. Pro IV. třídu"}`.
- `partNumber` drops the numbering word and the punctuation around the number ("Díl II." → "II", "SVAZEK PRVNÍ" →
  "PRVNÍ"). A numbering of mixed kinds keeps its words ("DÍL I. (ZPĚV I.—XII.)"). Several parts of one kind under one
  word are one part ("Díl III. a IV." → "III. a IV", "Svazek 1–3" → "1–3"); parts each printed with their own word
  are separate parts.
- `partName`: all text after the number down to the next statement, lines joined. A designation word without a number
  stays in the name ("ČÁST PRAKTICKÁ" → `partName` "ČÁST PRAKTICKÁ", `partNumber` `null`). A part may have a name and
  no number ("RÝNSKÉ ZLATO").
- `level`: 1 = a part of the work; siblings contained together share a level ("Díl I. Ódy a epódy. Díl II. Satiry a
  listy." → two parts of level 1). A nested division, usually with another word (díl → část, Theil → Abtheilung,
  Band → Heft, svazek → sešit), takes the next level: "DÍL I. PŮDA A HOSPODÁŘSKÉ ZVÍŘECTVO / ČÁST 4. ČECHY …" →
  level 1 "I" + level 2 "4".
- A number in a series ("SVĚTOVÁ KNIHOVNA, sv. 312") is never a part – it is `seriesPartNumber`.

<a name="en-series"></a>

### series

- One object per series the work belongs to: edition (edice), library (knihovna), collection (sbírka) or collected
  writings ([Collections](#en-titleinfotitle)).
- `seriesName` whole ("KNIHOVNIČKA „KRAJE“", "„DĚDICTVÍ KOMENSKÉHO“"), including an author's name in it ("SPISY
  Hraběte Lva Nikolajeviče Tolstého"; the author is also an agent).
- `seriesPartNumber` WITH its words and a year or date printed as part of it: "Sv. 12", "Číslo 340", "SEŠIT TŘETÍ",
  "Ročník 1949 — Svazek 121", "Říjen 1937. Čís. 67". Only the punctuation separating it from the name is dropped
  ("…, sv. 312" → "sv. 312"). Several numbers (issued in instalments) → all, in printed order, joined by "; ",
  never as a range.
- `seriesPartName`: a part of a divided series ("Řada přírodovědecká", "Oddíl historický", "ŘADA XVI").
- A series and its sub-series, each with its own name and number → two objects: "ČESKOSLOVENSKÁ STATISTIKA - SVAZEK
  87 / ŘADA XVI. (SČÍTÁNÍ ZEMĚDĚLSKÝCH ZÁVODŮ, SEŠIT 4)" → `{"seriesName": "ČESKOSLOVENSKÁ STATISTIKA",
  "seriesPartNumber": "SVAZEK 87"}` and `{"seriesName": "SČÍTÁNÍ ZEMĚDĚLSKÝCH ZÁVODŮ", "seriesPartNumber": "SEŠIT 4",
  "seriesPartName": "ŘADA XVI"}`. Likewise collected writings numbered within a publisher's library ("RUSKÁ KNIHOVNA
  III. … SPISY … Svazek 3.") → two objects, each with its own number.
- A series name printed in several languages → one object per language; a number printed once is repeated in each.
- **A statement printed with the series** belongs to the series: one directly following the series name, before any
  statement about the book, with a role word about the series or its editing ("řídí", "rediguje", "pořádá",
  "redaktor edice", "Překlad rediguje", "vydává"). Its persons go to `seriesEditor` (names only, without role words and
  academic titles: "Řídí univ. prof. Dr. Otokar Chlup" → `["Otokar Chlup"]`), NOT to `statementOfResponsibility` or
  `agents`. A body that issues the series ("HASIČSKÁ KNIHOVNA. VYDÁVÁ ZEMSKÁ ÚSTŘEDNÍ HASIČSKÁ JEDNOTA …") is the
  book's publisher only when no other publisher is printed (then `publisherInferred: true`).
  - A name printed after the series without such a word ("SVĚTOVÁ KNIHOVNA / JULES VERNE / …"), and a statement with
    a role word about the book ("Napsal …"), belong to the book.
- `seriesIssn` without "ISSN" and brackets ("(ISSN 1211-3298)" → "1211-3298"). An ISSN is never the book's ISBN.
- A series title page (series name, perhaps editors and publisher, but no title of a work and no volume number) → a
  `series` object and `"titleInfo": []`.

<a name="en-statementofresponsibility"></a>

### statementOfResponsibility

- Every statement naming those responsible, copied WHOLE: "NAPSAL JOS. ROSICKÝ, prof. c. k. ústavu učitelského v
  Jičíně", "Z ruštiny přeložil Ing. Jan Valíček"; one element per statement, in printed order.
- A name printed alone (above the title, before a colon) is a statement too – **the most often forgotten one**:
  "JULES VERNE", "PROF. Dr. JAN KRČMÁŘ:" → "PROF. Dr. JAN KRČMÁŘ", "NEERA: LYDIA" → statement "NEERA", title
  "LYDIA". Not when the name is grammatically part of the title ("JOSEFA KAJ. TYLA SEBRANÉ SPISY").
- A statement begins with the first word grammatically joined to its role word ("K užitku hospodářské praxe … napsal
  Dr. techn. RUDOLF TRNKA, …") and includes the descriptions printed with the names, after a comma or on the
  following lines; each description also goes to that person's `description`.
- A body printed as a heading at the top of the page (not with a series), or as the one who issued or published the
  work in the title area ("VYDALA INFORMAČNÍ A PUBLIKAČNÍ KOMISE", "HERAUSGEGEBEN VON DER … KOMMISSION …"), is a
  statement too, copied whole. Such an issuing/publishing body is also the `publisher`.
- Not statements: the imprint, the printer statement, statements printed with the series, a statement of
  illustrations naming no one, approval notes and dedications.
- **Check both ways**: every person or body a statement names as responsible is in `agents` (except those excluded,
  e.g. the preparer of a source edition, or a body named only in a person's description); every agent printed outside
  the title, series, imprint and printer statement is in a statement.

<a name="en-agents"></a>

### agents

- One object per person, family or body responsible for this book, in printed order, taken from the statements of
  responsibility and the rest of the page. One statement naming several persons ("Napsali Karel Kadlec a Ladislav
  Novák") → one object per person. A person in two roles → two objects.
- Only persons, families and bodies: a periodical or series named as the one who prepared the book ("… uchystal
  časopis MALÝ ČTENÁŘ") is not an agent (its statement is still kept). A body may hold any role it is printed in
  ("Uspořádala redakce …" → `editor`).
- `role`:

  | role | typical wording |
  |---|---|
  | `author` | no role word, "napsal", "sepsal", "napsali", "von", "par", "by"; co-authors ("Společnou prací: …") are each an author |
  | `editor` | "uspořádal", "sestavil", "připravil", "k vydání připravil", "redigoval" / "za redakce" (of the book), "upravil", "nově zpracoval", "přepracoval", "herausgegeben von" a person, "(ed.)", "vydal" with a person's name in the title area (in the imprint "vydal" names the publisher) |
  | `translator` | "přeložil", "přeložila", "překlad", "übersetzt von", "traduit par" |
  | `illustrator` | "ilustroval", "ilustrace", "kreslil", "obrázky", "obrázky přispěli", "illustriert von" |
  | `photographer` | "fotografie", "fotografoval", "snímky", "photographs by" |
  | `composer` | "hudbu složil", "hudba", "nápěvy složil", "komponoval", "Musik von", "vertont von" |
  | `reviewer` | "recenzent", "recenzovali", "lektoroval", "odborný lektor", "posudek" – not an administrative approval |
  | `issuingBody` | an institution responsible for the work, printed as such, usually as a heading without a role word |
  | `other` | a contribution that fits none of the roles above, e.g. help or assistance with the work ("vydal za pomoci …", "za spolupráce …", "unter Mitwirkung von …") |

  - **Check the role against the library record.** Open the book via *Document online* and compare the person's role
    in the library's catalogue record (MODS / role, e.g. "other", "contributor") with the one in the JSON; prefer
    the catalogue's role when the page supports it. The record only helps decide the role of a person printed on
    the page – it never adds a person or a value that is not printed.
  - **A role the list does not have** (in the record or on the page – e.g. a commentator, a compiler of an index, a
    proofreader): use `other`, choose the `unsure` flag and write the role into the note ("role in record: …"), so we
    can decide whether to add it to the roles used in annotation.
  - A name without a role word outside the imprint: a person is an `author`, an institution an `issuingBody`. A name
    without a role word in the imprint is the publisher.
  - `issuingBody`: the body with its subordinate units is one name, line breaks merged ("UNIVERZITA KARLOVA V PRAZE
    FAKULTA PEDAGOGICKÁ"); separate bodies are separate objects, without connecting words ("ve spolupráci s"). A body
    printed as the one who issued or published the work ("VYDALA …", "Nákladem Ústavu …", "HERAUSGEGEBEN VON …") is a
    `publisher`, not an `issuingBody` or `editor`; a body printed both as the heading and as the publisher is both.
    Never an `issuingBody`: a body named only in a person's description (also a line like "Z ústavu pro zemědělskou
    politiku při ČAZ." under the name), a library or owner of the copy, a body seen only in a stamp.
- `name` as printed, keeping order, casing, initials and inflection ("od Karla Kadlece" → "Karla Kadlece"), without
  role words and academic titles; pseudonyms and ciphers ("INDIGNUS", "J. N.", "-ek-") are not expanded.
- An author named inside a title or series name ("SPISY Hraběte Lva Nikolajeviče Tolstého", "KREJČÍHO ZEMĚPIS") is
  also an `author`, with the name as printed ("Lva Nikolajeviče Tolstého", `termsOfAddress` `["Hraběte"]`).
- `termsOfAddress`: academic titles, degrees and honorifics, each as printed, without separating commas and "et":
  "Doc. MVDr. Jan Novák, CSc." → `["Doc.", "MVDr.", "CSc."]`, "PhDr. et PhDr. Jana Malá" → `["PhDr.", "PhDr."]`;
  also "univ. prof.", "Dr. techn.", "Sir", "P." (priest), "Hraběte". Always `[]` for a body.
- `description`: position, office, profession, membership or affiliation printed with the name, each statement whole:
  "profesor Komenského university v Bratislavě", "c. k. gymn. ředitel", "zvěrolékař". A title stating a position –
  written out ("c. k. professor") or with its institution ("prof. c. k. ústavu učitelského v Jičíně") – is a
  description, not a term of address. A description shared by several persons ("PROFESSOŘI ČESKÉ UNIVERSITY." under
  three names) goes to each.
- Not agents: series editors (→ `seriesEditor`), the publisher's staff, a body that only funded the work, dedicatees,
  persons a title is about ("Život Jana Husa"), persons on whose suggestion the work was made ("z podnětu …"), the
  preparer of a source edition.
- **Known problems**: misread or "normalized" names – always compare letter by letter with the image; a role guessed
  instead of the one printed.

<a name="en-etal"></a>

### etal

When the page says there are more authors or contributors than it names: "a kol.", "a kolektiv", "et al.", "u. a.",
"and others" as printed; otherwise `null`. The persons named before it are extracted as usual.

<a name="en-publication-imprint"></a>

### publication (imprint)

- `placeTerm`: the town as printed, with its district when printed as part of it ("V PRAZE II"), one element per
  place.
  - The preposition stays when the name is inflected after it ("V Praze", "Ve Vídni", "Na Smíchově", "V Pardubicích");
    it is dropped when the name is in its basic form ("in Leipzig" → "Leipzig", "A UTRECHT" → "UTRECHT", "zu Wien" →
    "Wien").
  - No street, house number or postal code ("V PRAZE II., JERUSALEMSKÁ 11." → "V PRAZE II", "656 91 BRNO, Pekařská 53"
    → "BRNO"); an address without a town gives no place.
  - The same place printed twice (other language, heading and imprint) → once, in the form chosen as for the
    publisher ("V PRAZE 1949. … NAKLADATELSTVÍ BRÁZDA, PRAHA" → `["V PRAZE"]`).
  - Only the publisher's place: the printer's goes to `manufacturePlaceTerm`, a distributor's to
    `distributionPlaceTerm`; places of persons and libraries are not extracted.
- `publisher`: the one who published (nakladatel: "nákladem", "Verlag von") or issued the work (vydavatel: "vydal",
  "vydává", "herausgegeben von" a society or institution) – both are publishers. Often printed without a role word
  ("V PRAZE / J. OTTO / 1900"). One element per publisher.
  - Without role words: "Nákladem J. Otty" → "J. Otty", "NAKLADATELSTVÍ J. OTTO" → "J. OTTO", "Nakladatel FR. A.
    URBÁNEK, český knihkupec" → "FR. A. URBÁNEK", "Knihkupectví A. REINWART, nakladatelství." → "Knihkupectví A.
    REINWART" (other role words: "auf Kosten", "aux frais de", "sumptibus", "k. k. Hofbuchhändler").
  - Kept: official names ("Státní nakladatelství dětské knihy"), legal forms ("NAKLADATELSKÉ DRUŽSTVO MÁJE, česká
    akciová společnost", "„LOUTKÁŘE“, spol. s r. o."), a place in the name of a society ("SPOLKU „PRÁVNÍK“ V BRNĚ").
  - A list of the firm's trades around the name, separated by ornaments or commas ("KNIHKUPECTVÍ * JOS. R. VILÍMEK
    v PRAZE * KNIHTISKÁRNA", "J. Gusek, nakladatelství v Kroměříži, knihkupectví a knihtiskárna") is role words: the
    publisher is "JOS. R. VILÍMEK", "J. Gusek".
  - **One publisher printed several times** (in two languages, or in a heading and the imprint) → ONE publisher in
    ONE form: the form in the language of the title; when there are several or none, the form in the imprint; else
    the first printed. Never two forms of one name in the list. Place and date come from the imprint.
  - A seller named apart ("V kommissi …", "zu haben bei …") is not a publisher (→ `distribution`); "Nákladem a v
    komisi X" → only the publisher.
- **"Nákladem vlastním" / "vlastním nákladem" / "nákladem autora" / "Im Selbstverlage"**: never copy the phrase.
  1. The same statement also names the publisher ("Vlastním nákladem nakladatelství Jan Novák") → that publisher,
     `publisherInferred: false`.
  2. The phrase names the payer by another role ("nákladem pořadatelovým", "nákladem vydavatele") → the person printed
     in that role, `true`.
  3. Otherwise the printed author(s), each as printed, one element each (and each an `author` agent), `true`; with no
     author, the person(s) a statement names as responsible (compiler, editor), keeping their own role in agents.
     A handwritten name does not count.
  4. Otherwise the issuing body (issuingBody, heading or the body issuing the series), `true`.
  5. Otherwise no publisher.

  A cost phrase followed by a name ("nákladem X", "auf Kosten der X") is not indirect: an ordinary publisher, `false`.
- `publisherInferred`: `true` only for a publisher derived as above or a body issuing the series; otherwise `false`.
  Never type square brackets – the catalogue adds them.
- `dateIssued`: without role words ("roku 1904" → "1904", "V dubnu 1920", "M. DC. LXXXVII"). Never from the title,
  subtitle, part or series name, the printer statement (→ `manufactureDate`), a © notice (→ `copyrightDate`), a
  dedication or a source edition.
- `edition`: whole, with its word for edition ("Třetí, opravené a rozmnožené vydání", "DRUHÉ VYDÁNÍ", "5. vyd.",
  "Zweite, verbesserte Auflage", "Vydání B" – a version for a type of school, not a part). A reviser named in it
  goes to the statement of responsibility and agents: "Druhé vydání. Upravil Jan Novák." → `edition` "Druhé vydání",
  statement "Upravil Jan Novák", editor "Jan Novák". The edition a translation was made from is not this book's.
- Two imprints of different publishers, each with its own place ("PRAHA / NAKLADATELSTVÍ ČSAV" and "BERLIN /
  AKADEMIE-VERLAG") → two objects; a date or edition printed once for both goes to the object it is printed in, or
  to the first. When the pairing is unclear, keep all values in one object.

<a name="en-manufacture-printer"></a>

### manufacture (printer)

- Only when the page says who printed the book – with a printer's role word, or as a printing house printed on its
  own, usually at the foot of the page or on its back ("KNIHTISKÁRNA „TYPUS“ PRAHA-SMÍCHOV.").
- `manufacturePublisher` without role words ("tiskem", "tiskl", "vytiskla", "Druck von", "gedruckt bei", "typis",
  labels "Tisk:", "Tiskárna:", rank "c. k. dvorní", a firm word repeating the role): "Tiskem knihtiskárny Birguse a
  Riedla" → "Birguse a Riedla", "Druck von Ambr. Opitz" → "Ambr. Opitz", "c. k. dvorní knihtiskárny Hynka Fuchse" →
  "Hynka Fuchse". Official names stay ("TISKÁRNY MINISTERSTVA NÁR. OBRANY", "ROLNICKÁ TISKÁRNA").
- A firm that published and printed ("Tiskem a nákladem knihtiskárny Bratří Peřinů") → "Bratří Peřinů" as both
  `publisher` and `manufacturePublisher`, its place in both place fields.
- A publisher's list of trades that includes printing ("KNIHKUPECTVÍ * JOS. R. VILÍMEK * KNIHTISKÁRNA") is not a
  printer statement.
- `manufacturePlaceTerm` follows the `placeTerm` rules ("V Hradci Král.", "PRAHA-SMÍCHOV").
- `manufactureDate` only when the printer statement has its own date ("V září 1910", "roku 1923" → "1923").

<a name="en-distribution"></a>

### distribution

- One object per distributor statement – a firm selling the book on commission, named apart from the publisher
  ("V kommissi knihkupectví Frant. Řivnáče", "In Kommission bei …", "zu haben bei …", "k dostání u …", "Hlavní sklad:
  …"). "Nákladem a v komisi X" → only the publisher.
- `distributor` without role words: "V kommissi knihkupectví Frant. Řivnáče" → `["Frant. Řivnáče"]`.
- `distributionPlaceTerm`: the place printed with the distributor (`placeTerm` rules), `[]` if none of its own;
  `distributionDate` only when printed in the distributor statement itself.

<a name="en-copyrightdate-isbn"></a>

### copyrightDate, isbn

- `copyrightDate`: the date of the © notice, without © and the holder: "© 1965 by Jan Novák" → "1965", "Copyright
  1931 by …" → "1931", "© Nakladatelství Orbis, 1958" → "1958". The holder is not extracted.
- `isbn`: every ISBN, in printed order, without "ISBN" but with its qualifier: "ISBN 80-7004-057-2 /tento svazek/" →
  "80-7004-057-2 /tento svazek/", "ISBN 978-80-200-1234-5 (váz.)" → "978-80-200-1234-5 (váz.)". An ISSN goes to
  `seriesIssn`.

<a name="en-illustrativecontent"></a>

### illustrativeContent

- Every statement of non-text content – illustrations, pictures, drawings, photographs, portraits, maps, plans,
  graphs, tables, music, facsimiles, plates – whole, with its "Se / S / Mit / With" and numbers, without enclosing
  brackets: "Se 14 vyobrazeními v textu", "(Se 17 výkresy.)" → "Se 17 výkresy", "S nápěvy".
- Extract it whether or not the page shows a picture, and whole even when the sentence names other things ("Se 34
  pomocnými tabulkami a 19 praktickými příklady").
- A note only about binding or paper ("Na křídovém papíře") is not illustrative content.
- When the statement names the illustrator ("S 95 obrazy L. BENETTA", "Se 16 barevnými obr. od Josefa Lady") it is
  also a statement of responsibility and the person an `illustrator`. "Ilustroval X" / "Obrázky přispěli: …" alone
  is only a statement of responsibility; "Se 14 vyobrazeními" naming no one is only illustrative content.

<a name="en-language-originallanguage-lang"></a>

### language, originalLanguage, lang

- `language` = the language of the (first) title. Add more only when the page says the text is in more languages
  ("Text česky a německy", "Mit deutschem und tschechischem Text"), or the whole page – title, statements and imprint
  – is printed in two languages side by side. A parallel title alone adds nothing. `[]` when the page carries no
  text.
- `originalLanguage` only when printed ("Z ruštiny přeložil" → `["rus"]`, "aus dem Französischen übersetzt" →
  `["fre"]`); a bare "přeložil" → `[]`. Never from the author's nationality or your knowledge of the work.
- `lang` of a title or series: the language of its text; `null` for a proper name or a number only.
- Codes are ISO 639-2/B: `cze`, `slo`, `ger`, `eng`, `fre`, `ita`, `lat`, `pol`, `rus`, `hun`, `grc`, `gre`, `dut`,
  `spa` …; a language without its own code is `mis`. Not `ces`, `deu`, `cs`.

<a name="en-most-frequent-model-errors"></a>

## Most frequent model errors

1. The split of title / subTitle / partName.
2. Misread or silently corrected names and titles (case, diacritics, old spelling).
3. A stamp or handwriting taken as a value (issuingBody, subtitle, author).
4. A name printed alone missing from `statementOfResponsibility` or `agents`.
5. A collection taken as the title, a series number taken as a part number.
6. Values from the unused-text warnings left out.
