# Projekt rodokmenu

Tohle je projekt rodokmenu vedený pluginem **rodokmen-lei-skill** (skilly `rodokmen` a `kolo`).
Na začátku každé konverzace:
1. Načti skill `rodokmen-lei-skill:rodokmen` a `rodokmen-lei-skill:kolo`.
2. Přečti `data/STAV.md` – stav, pravidla a co je rozpracované – a konec `data/research_log.md`.
3. Pokračuj tam, kde se skončilo. Komunikuj česky, stručně a srozumitelně pro člověka bez zkušeností s genealogií a programováním.
4. Síť na weby archivů jen přes brzdu `tools/slusne.py` (vlastní skripty, curl), i v zadání pomocníků – viz skill, „Šetrně k archivům“.
5. Co by šlo ve skillu zlepšit (chyby nástrojů, nové archivy, nápady), zapisuj do `poznamky_pro_skill.md`. Skill ani jeho postupy
   do tohoto projektu nekopíruj, opravují se jednou v repozitáři skillu.

## „Pokračuj“ = celé kolo

Když uživatel řekne „pokračuj“ (nebo zadá další kolo),
platí celý postup ze skillu `rodokmen-lei-skill:kolo`: aktuální verze → práce → uložení do gitu → sloučení přes PR do `main` → kontrola webu.
Co přitom smíš bez ptaní, je v „Souhlasy uživatele“. Web nasazuje jen Vercel sám po sloučení do `main`, ručně ho nenahrávej.
Tohle má přednost před staršími poznámkami v `data/STAV.md` o větvích, slučování a nasazování.

## Souhlasy uživatele
Platí jen to, co je tu zapsané; prázdné = zeptat se a odpověď doplnit.
- Uložit, sloučit do `main` a zveřejnit na webu bez ptaní, když řeknu „pokračuj“:
- Citlivé věci z minulosti (nemanželské děti, nemoci…) dávat na web bez schvalování:
- Číst se mnou v prohlížeči i archivy, které omezují AI nebo automaty (jsem u toho, po jednom snímku, za podmínky archivu odpovídám já):

## Skilly nejsou k dispozici?
Řekni to uživateli hned na začátku: plugin se přidává na claude.ai → Customize → Plugins a načte se
v novém sezení. Do té doby: `git fetch origin && git merge origin/main` před prací, po práci `python3 -I tools/kontrola.py`, uložit
a podle „Souhlasy uživatele“ sloučit přes PR do `main`. Nikdy `push --force`, mazání větví ani `git stash`.
