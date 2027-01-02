# Zkušenosti z praxe – doplněk k ostatním návodům

Poznatky z několika rodokmenů, které v `matriky.md`, `metodika.md` a `portaly.md` nejsou. Jen obecné postupy, žádné údaje o rodinách. Nové věci patří ke správnému
oddílu, ne jako deník podle dat.

## Kde hledat a v jakém pořadí
- **Nejdřív nejslabší článek.** Chybný krok dítě → rodič znehodnotí všechny předky za ním. `kontrola.py` na konci vypíše
  nejisté kroky podle toho, kolik předků za nimi stojí (všechny `souvislosti.py`). Vyřešit je i dokázat, že je krok špatně. Rodiče
  kvůli tomu neodpojuj sám: ukaž uživateli doklady a počkej na „ano“.
- **Vybírej podle mezer, ne podle posledního zápisu.** Vypiš přímé předky, kterým v `osoby.py` chybí rodiče (číslo n bez 2n
  a 2n+1), a začni nejnižšími čísly. Když větev dvě až tři kola nic nepřinese, přejdi na jinou.
- **Rejstřík první, v celém rozsahu let.** Sňatek rodičů mohl být i 15–20 let před známým dítětem (první manželství,
  starší sourozenci). Projdi všechny bloky písmene až po prázdnou stránku. Bloky N, O a Z bývají zvlášť a mohou
  odkazovat do různých knih.
- **Jeden rejstřík nebo knihu projdi pro všechny předky najednou.** Předem vypiš, komu chybí křest, sňatek nebo úmrtí,
  a všechna příjmení předků z dané vsi. Kniha zemřelých čtená kvůli jednomu člověku běžně dá několik dalších.
- **Zemřelí jako zkratka:** úmrtí dětí a vnoučat ukáže, že rodina v místě žije, kde přesně bydlí a kdy už rodič nežil
  („dcera po † …“, „nebožka“ u matky ve křtu, „matka hospodáře“).
- **Nenašlo se v oddílu ženicha?** Oddíly sousedních vsí ve stejných letech, pak fary, odkud byli cizí kmotři, a fara,
  kam se vdala dcera.
- **Pole „Obsah“ u všech knih fary,** i starších a mladších: zvláštní seznamy (mor, vojáci, nemanželské křty), mezery
  a zápisy mimo hlavní řadu. Popis ani roky v názvu knihy nemusí být úplné, ověř první snímky.
- **„Nenalezeno“ musí něco dokazovat.** Ověř, že stejné hledání ve stejném rejstříku, knize nebo databázi najde zápis, o kterém
  víš, že tam je, a napiš ho do deníku („kontrola: …“). Nenajde-li ho, je chyba v hledání. Ostatní neúspěchy piš jinak,
  o předkovi nic neříkají a zkusí se znovu:
  - **odmítnuto** – CAPTCHA, přihlášení, blokace nebo chyba archivu,
  - **nedokončeno** – co zbývá projít,
  - **neúplné** – které roky nebo strany chybějí. Spočítej zápisy za rok, chybět mohou i celé měsíce; nepiš „nekonal se“.
- Nejstarší matriky výjimečně leží v Národním archivu a v online katalozích chybí. Národní ARON (archiv.gov.cz/aron)
  má stejné rozhraní jako ARON Zámrsk, jen cestu `/aron/api/aron`.

## Jména a ztotožnění
- **Do konce 18. století se příjmení měnilo** podle gruntu, samoty nebo řemesla („jinak“, „vel“, „recte“, „vulgo“, Schuster =
  švec). Chybí-li křest, hledej podle domu, křestních jmen obou rodičů a stejných kmotrů, přečti křty sourozenců a zkus
  i jméno děda. Potvrzením jsou děti pokřtěné pod jedním jménem a oddané pod druhým.
- **První písmeno v rejstříku:** J stojí pod G (oddíl před H), K i pod Ch a H, dále L/Č, F/V, B/W, Ř/R. Kurentní T s vlnovkou
  vypadá jako F nebo D, G jako H nebo S, otevřená 4 jako 7.
- **Nečitelné příjmení neluštit donekonečna:** vypiš z rejstříku křtů všechny rodiny té vsi a doby a hledej podle
  křestních jmen rodičů. Když osoba pod čteným písmenem není, ačkoli rok a dům sedí, je nejspíš špatně přečtené.
- **Doklad o osobě není doklad o vztahu.** Zápis musí spojit právě toto dítě s právě těmito rodiči. Je-li rodič doložený, ale
  vztah jen pravděpodobný, dej mu v `osoby.py` `vazba="prob"` a do `note` důvod; je-li vztah doložený, zapiš čím (`vazba_r`). Otce a matku posuzuj zvlášť: porovnej svatbu
  s daty dětí, starší děti mohou být z prvního manželství.
- **Dva stejnojmenní hospodáři:** vypiš všechny nositele jména, rozděl je podle vsi a manželky a porovnej data (dítě jednoho
  těsně před svatbou druhého). Často rozhodne úmrtí jednoho z nich s věkem a manželkou. Když ne, rodiče nepřipojuj.
- **Jiné jméno manželky ve svatbě a ve křtech:** nejdřív hledej úmrtí první ženy, teprve pak zapisuj druhý sňatek.
  Jméno matky z jednoho pozdějšího zápisu (jiná fara, syn sirotek) je jen stopa.
- **Jména prarodičů v pozdních zápisech bývají špatně.** Přednost má zápis, u kterého rodina byla přítomná.
- **„Rodem Martin X“** (asi 1825) je otec ženy, ne příjmení. Vypadá-li rodné příjmení jako křestní jméno, čti znovu.
- **Vdova v rejstříku** stojí pod jménem prvního muže. Chybí-li svatba, hledej ji podle ženicha a domu.
- Křest „správného“ jména nemusí být předek: dočti knihu do nejpozdějšího možného roku (mladší sourozenec téhož jména)
  a ověř, že dítě nezemřelo.
- **Kmotři do tabulky:** rozhodují u rodin se dvěma jmény, ukazují rodiště matky a „manželka“ u kmotry dokládá, že muž žil.
- Mlynáři, šafáři a pachtýři se stěhovali. Kde kdy byli, ukáže rejstřík zemřelých a kmotrovství.
- U pravděpodobného ztotožnění zapiš, **čím by se dalo vyvrátit**.

## Čtení
- **Druhé čtení** nejdřív u zápisů, které vypíše `kontrola.py` (stojí na nich nejvíc předků); ověřeným dej `cteni` (`data.md`).
- **Revize po každých asi 50 zápisech:** vylosuj (ne vyber) asi 10 zápisů, i těch jistých. Přečti výřez naslepo ve velkém
  přiblížení, teprve pak porovnej s přepisem. Čte-li pomocník, nedávej mu jména, očekávání ani výmluvný název souboru, jen „kdo
  se narodil a kdo jsou rodiče?“. Vyjde-li jiný rodič nebo víc než jedna chyba z deseti, zkontroluj další. Chyby
  bývají u kmotrů, svědků, kněží a rodných příjmení matek. Ověřená čtení opakujících se jmen veď v `data/jmena_fary.md`.
- **Linie se zasekla?** Přečti znovu výchozí zápis v plném rozlišení. Chybný věk nebo stav pošle hledání o desítky let vedle.
- Stopu z náhledu piš do deníku jen „k ověření“. Číslo domu a sloupce N/O/Z v rejstříku čti až z ostrého obrazu.
- **Rok** dolož nadpisem „Anno“, ověř ho na předchozí a další straně. Sousední zápisy rozhodnou i přepsaný měsíc a kojence
  (věk v týdnech vypadá jako roky).
- Ustálené formule jednoho písaře ověř na sousedech („senex“ u třicetiletého neznamená stařec).
- Znak „″“ v rejstříku opakuje slovo z řádku nad ním, i když jde o jinou rodinu.
- **Rychlé procházení:** z uložených snímků vystřihni sloupec se jmény nebo okraj a slož 4–12 pruhů vedle sebe
  (`mapa_knihy.py`). Do obrázku patří číslo snímku, jinak se po výpadku jednoho snímku vše posune.
- Do deníku piš, **jaké jméno** se hledalo a které snímky jsi viděl. Po opravě čtení je potřeba stejné stránky projít znovu.

## Noviny, adresáře a úřední seznamy (Kramerius)
Vyplatí se i u sedláků a řemeslníků, hlavně po roce 1890, když matriky ještě nejsou online nebo archiv nejde.
- `kramerius.py` Národní knihovna: hledání, `text <id>`, `snimek <id>`. `kramerius_kraj.py` krajské knihovny (České Budějovice,
  Plzeň, MZK). `mzk.py`, `mzk_text.py`, `mzk_vyrez.py` veřejné strany MZK; jiná knihovna přes proměnnou `KRAMERIUS`.
- **Dotaz:** vždy s polem `text_ocr:`. Dvě slova blízko sebe `"Příjmení Ves"~10`. V uvozovkách nefunguje hvězdička, vypiš
  tvary (Novák, Nováka, Novákovi, Nováková). Krátké dotazy; dlouhé s OR vracejí chybu 500.
- Přepis komolí jména a číslice a slévá sousední inzeráty. **Vždy ověř na snímku.** Při shodě přečti celou stranu i předchozí.
- **Prameny:** místní týdeníky (nekrology řemeslníků), adresáře živnostníků 1905 a Chytilovy 1912–1924, výroční zprávy škol
  (žáci s obcí, někdy s datem narození), rakouské seznamy ztrát (`root_title:Verlustliste*`), Úřední list pražských novin
  1825–1861 (`root_title:"Prager Zeitung"` a `rok:[1825 TO 1861]`, hledej panství a ves), Berní rula v MZK.
- U vojáků ověř rok narození a ves, samotné noviny se pletou.
- Městské zpravodaje v PDF bez textu přečte na Macu vestavěné rozpoznávání (Vision). Diplomové práce o vsích mívají dějiny
  domů podle čísel popisných.
- Druh záznamu v `zaznamy.json`: `V` válečný seznam, `T` noviny.

## Pozemkové knihy
Jakmile znáš panství, hledej je hned: jeden grunt dá otce, syny, provdané sestry i roky úmrtí a překlene dobu před matrikami.
Porta fontium: `portafontium.py info soap-pn/vs-<panství>/k0067` (číslo přesně podle portálu), druh záznamu `J`.
Soupis poddaných 1651 se pro Prácheňsko nedochoval.

## Když archiv nejde
Ověřování certifikátu nevypínej a blokaci neobcházej. Mezitím: Kramerius, čísla domů předků v už stažených snímcích
v `pracovni/` (proto je nemaž), místa s „(?)“, ke kterým snímek máme. Neověřené stopy piš do deníku, po obnovení se
vyřeší rychle. Na jeden web jen jeden pomocník; pro ARON společná fronta `fronta_aron.py`.

## Zápis do dat
- Celé kolo najednou: `kolo_lib.py`, vzor `vzor_kola.py` (záznam, přepis, výřez, rámeček, osoby, deník). Kontrolní obrázky
  rámečků si prohlédni, občas je některý o řádek vedle.
- Hromadná náhrada v `osoby.py` musí sedět přesně jednou; stejný řádek `r=[…]` mívá otec i matka.
- Alias v `SAME` potřebuje i vlastní řádek v `P`.
- Změní-li se rok narození nebo „žil“, změní se adresa stránky osoby. Po `npm run data` oprav odkazy hlášené jako POZOR.
- Pomocník zapisuje každý nález hned, ne až na konci, jinak se při vyčerpání limitu ztratí.
- Neznámá místa `mista.py pridej`: u stejnojmenných vsí uveď okres a zkontroluj výsledek, hledaný výraz ověř na 1. i 6. pádu.
- iPhone fotky `.HEIC` převeď: `magick x.HEIC -auto-orient -resize 2400x2400\> x.jpg`.

## Cloud
- Chybí `magick`, je jen `convert` (ImageMagick 6), a Pillow nemusí jít načíst. Nástroje si poradí, vlastní ořezy piš přes `convert`.
- Některé archivy spojení z cloudu ukončí. Na začátku kola to ověř jedním dotazem na archiv a podle toho vyber práci.
- `pracovni/` je v cloudu prázdná: poznámky a výpisy patří do `data/pomocnici/<jméno>/`.
