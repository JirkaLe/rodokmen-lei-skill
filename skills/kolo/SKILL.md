---
name: kolo
description: Celý postup práce na rodokmenu od začátku do konce – aktuální verze, sloučení všeho nesloučeného včetně konfliktů, práce, uložení do gitu, sloučení do hlavní verze a kontrola webu. Použij VŽDY, když uživatel řekne „pokračuj“, „dál“, „další kolo“, „nasaď“, „ulož“, „slouč“, „vyřeš konflikty“, „pošli to na web“ nebo „je všechno sloučené?“, a u každé naplánované úlohy, která mění data.
---

# Kolo: aktuální verze → práce → git → sloučení → web

`KOLO` v příkazech je složka tohoto skillu („Base directory“ při načtení, tam leží i skripty); příkazy se pouštějí z kořene
rodokmenu. Skill je společný pro všechny rodokmeny. V projektu jsou jen `.rodokmen/adresa_webu.txt` a `.rodokmen/vyrizene.txt`.
Skripty ani tento návod do projektu nekopíruj; chybu v nich zapiš do `poznamky_pro_skill.md`.
Má-li projekt vlastní `.claude/skills/kolo/`, platí v něm ta.

**Souhlas uživatele.** Co smíš bez ptaní, určuje oddíl „Souhlasy uživatele“ v `CLAUDE.md` projektu. Je-li u kola „ano“, znamená
„pokračuj“ souhlas s uložením, odesláním větve, založením PR, sloučením do `main` (i ostatních hotových větví a PR tohoto projektu)
a zveřejněním webu, v počítači i v cloudu; na jednotlivé kroky se neptej. Chybí-li odpověď, polož otázku jednou, srozumitelně
vysvětli, co „ano“ znamená, a odpověď zapiš. Při „ne“ kolo připrav a před sloučením a zveřejněním se zeptej.

Zakázané zůstává: `push --force`, mazání větví a cizích složek, přímé uložení do `main` bez PR, `git stash`.
Když krok zamítne kontrola oprávnění, neobcházej ji. Dodělej zbytek a řekni uživateli přesně, co zbývá.

**Web nasazuje výhradně Vercel sám po sloučení do `main`.** Z počítače ani z větve ho nenahrávej (`vercel deploy`):
web by pak neodpovídal gitu a další sloučení by změny zase smazalo.

## 1. Začátek: měj aktuální verzi
```bash
python3 -I KOLO/stav_verzi.py --srovnej
```
Spouští se i samo při startu konverzace. V delší konverzaci ho spusť znovu **před každým kolem**, jiné sezení mohlo
mezitím něco sloučit. Všechno pod „K VYŘEŠENÍ“ vyřeš, než začneš novou práci:

| Hlášení | Co s tím |
|---|---|
| složka je pozadu | `git merge origin/main`, pak znovu přečíst `data/STAV.md` a konec deníku |
| nesloučená větev, otevřený PR | sloučit do své větve (krok 3) a poslat do `main`; přejatý PR pak zavřít s odkazem |
| větev, jejíž obsah už v `main` je | ověřit po jednotlivých záznamech a přidat řádek do `.rodokmen/vyrizene.txt` (otisk + důvod) |
| neuložená práce v jiné složce | starší než 12 h: převzít podle krok 3 (nejdřív záloha `git diff --binary` do `pracovni/`), cizí složku neměnit a její otisk zapsat do `.rodokmen/vyrizene.txt`. Mladší: nejspíš tam někdo pracuje, jen to řekni uživateli |
| projekt je ze starší verze skillu | převzít ji hned na začátku kola (níže) |
| web není aktuální | po sloučení chvíli počkat, jinak krok 5 |

Jsi-li na `main` nebo na větvi, jejíž PR už je sloučený, založ novou: `git switch -c claude/<popis> origin/main`.

**Nová verze skillu:** příkaz vypíše skript (`novy_projekt.py .`). Data nechá být, `tools/` a `web/` sloučí s vlastními úpravami.
Soubory „Ke kontrole“ porovnej, potřebné převezmi a označ `--vyreseno`. Vlastní úpravu nástroje, která by se hodila všem, zapiš
do `poznamky_pro_skill.md`. Pak `cd web && npm ci && node scripts/vercel-build.mjs`, `python3 -I tools/kontrola.py` a uložit zvlášť
(„Nová verze skillu X.Y.Z“). Když sestavení neprojde, verzi nepřebírej, vrať ji a řekni to.

## 2. Práce
Podle `data/STAV.md`. Ukládej průběžně po menších celcích (`git commit`) a větev hned posílej (`git push -u origin HEAD`),
ať práce nezůstane jen v jedné složce. Před uložením `python3 -I tools/kontrola.py`. Do gitu nepatří klíče, tokeny a `.env*`.

Do `data/STAV.md` nepiš, co je „jen v místním gitu“, „na webu“ nebo „nemergovat“. Rychle to zastará a mate další sezení;
skutečný stav vždy zjistí skript z kroku 1.

**`pracovni/` není v gitu a v cloudu je prázdná**, patří tam jen stažené snímky a kontrolní obrázky. Poznámky, které mají
přežít (co je prošlé, stopy, výpisy), piš rovnou do `data/pomocnici/<jméno>/`, znovu použitelné skripty do `tools/`.

## 3. Sloučení a konflikty
```bash
git fetch origin && git merge origin/main
```
Vždy merge, ne rebase. Nejčastěji pracovala dvě sezení souběžně a **obě přidala správné věci**, výchozí řešení je nechat
obojí. Nikdy `--ours` / `--theirs` na celý datový soubor.

| Soubor | Jak sloučit |
|---|---|
| `data/research_log.md` | Nechat řádky z obou stran, novějším dát další volná čísla a opravit odkazy na ně. |
| `data/ukoly.md` | Nechat úkoly z obou stran, novějším dát další volná čísla. U téhož úkolu platí pokročilejší stav a zůstává odpověď. |
| `data/STAV.md` | Nechat odstavce obou podle data. „Další na řadě“ spojit a vyškrtnout, co je už vyřešené. |
| `data/*.json` | Nechat položky z obou stran; hlídat čárky. |
| `data/osoby.py` | Stejné Kekulého číslo = tatáž osoba: spojit fakta (`f`) i zápisy (`r`), `doc` má přednost před `prob`, `fam` a `mh`. Stejně spojit `vazba_r` a `proti`. |
| `data/zajimavosti.md`, `data/pribeh.md` | Nechat oba texty, stejný příběh spojit do jednoho. |
| `vyrezy/`, `zdroje/` | Stejný název, jiný obrázek: prohlédnout oba. Tentýž zápis → lepší výřez, různé → jeden přejmenovat i v datech. |
| `web/package-lock.json` | Vzít verzi z `main` a ve `web/` spustit `npm install`. |

**Odporují si údaje?** Přečti výřez zápisu a rozhodni podle něj. Když to nerozhodne, nech opatrnější variantu s „(?)“
a rozpor zapiš do `ISSUES`. Neptej se, jen to na konci řekni.

Po každém sloučení, i když git konflikt nehlásil:
```bash
python3 -I KOLO/kontrola_slouceni.py
python3 -I tools/kontrola.py
```
`ZTRÁTA` oprav vždy; jen když jsi dvě položky `SIDE`, `ISSUES` nebo `HYPOTEZY` schválně spojil do jedné, ověř, že v ní je obojí. `POSOUDIT` přečti, hlavně „změnily obě verze“ u `P <číslo>` (osoba může zmizet potichu).

## 4. Do hlavní verze
```bash
git push -u origin HEAD
gh pr create --base main --title "…" --body "…"
gh pr merge <číslo> --merge --match-head-commit "$(git rev-parse HEAD)"
```
Má-li větev otevřený PR, nový nezakládej. Hlásí-li GitHub konflikt, `main` se mezitím posunul: zpět na krok 3.
V cloudu `gh pr …` skončí chybou 403 (GraphQL). Použij nástroje GitHubu, které sezení má, nebo REST (`R` = vlastník/repozitář):
```bash
gh api repos/R/pulls -f base=main -f head=<větev> -f title="…" -f body="…"
gh api -X PUT repos/R/pulls/<číslo>/merge -f merge_method=merge -f sha="$(git rev-parse HEAD)"
```
Větev se po sloučení už nepoužívá.

## 5. Web
```bash
python3 -I KOLO/kontrola_webu.py
```
Počká, až Vercel sestaví hlavní verzi (několik minut, pusť na pozadí), a ověří, že na webu běží právě ona a že je za
přihlášením. Nepotřebuje žádný klíč. **200 místo 401 = web je veřejný** – řekni to uživateli hned.
Nenaskočí-li nová verze, zjisti stav: `gh api repos/{owner}/{repo}/commits/main/status`. Sestavení si vyzkoušej
u sebe: `cd web && npm ci && node scripts/vercel-build.mjs`. Změnila-li se přihlašovací odpověď v `data/web.json`,
tenhle příkaz přepíše `middleware.js` v kořeni; ulož ho do gitu, jinak sestavení na Vercelu skončí chybou.
Selhané sestavení web nerozbije, zůstává na něm předchozí verze.

## 6. Kolo je hotové, až když
- skript z kroku 1 hlásí „Vše je sloučené a složka je aktuální. Web odpovídá hlavní verzi.“
- uživatel ví, co přibylo, jaké konflikty byly a jak jsou vyřešené. Co se nepovedlo, řekni jako první.

Dojde-li dřív limit, měj aspoň uloženo a odesláno (krok 2): další sezení na to samo narazí v kroku 1.

## Nový projekt
1. Zeptej se na „Souhlasy uživatele“ a odpovědi zapiš do `CLAUDE.md` projektu.
2. Složka: `python3 -I KOLO/../rodokmen/tools/novy_projekt.py <složka>`, dál skill `rodokmen`, Fáze 0 a 1.
3. Přihlašovací otázka a odpověď do `data/web.json`, pak `cd web && npm install && node scripts/vercel-build.mjs` (poprvé skončí
   chybou a vyrobí `middleware.js`, podruhé projde).
4. **Soukromý** repozitář na GitHubu a projekt na Vercelu napojený na něj: obojí jen se souhlasem uživatele, přihlášení dělá on.
   Nastavení sestavení je ve `vercel.json`. Přidělenou adresu zapiš do `.rodokmen/adresa_webu.txt` a ověř krokem 5.
5. Aby šel projekt v cloudu, musí mít k repozitáři přístup aplikace Claude na GitHubu. Plugin se znovu nepřidává.
