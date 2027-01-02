# Správa rodokmen-lei-skill

**Repozitář je určený ke zveřejnění: žádná jména, místa ani odkazy z konkrétních rodokmenů**, ani v příkladech (Novák, Holice), ani v textu
commitů. Autor commitů je adresa GitHubu noreply. Základ je `sarsonj/rodokmen-skill` (vzdálený repozitář `autor`,
`git remote add autor https://github.com/sarsonj/rodokmen-skill`). Opravuje se **jen tady**, rodokmeny
si změnu převezmou samy na začátku dalšího kola. Plugin se načítá z účtu claude.ai (Customize → Plugins), v počítači i v cloudu.
S uživatelem mluv česky a bez žargonu.

## Co je tu navíc
| Soubor | K čemu |
|---|---|
| `skills/kolo/`, `hooks/hooks.json` | celé kolo: verze, git, sloučení, web; kontrola při startu (mlčí mimo rodokmeny) |
| `skills/rodokmen/reference/zkusenosti.md` | zkušenosti z praxe |
| `skills/rodokmen/reference/amerika.md` | vystěhovalci do USA |
| `skills/rodokmen/AUTOR_VERZE` | z jaké verze autora vycházíme |
| `tests/kolo/`, `tests/nastroje/`, `tests/spust_vse.py`, `.github/workflows/testy.yml` | testy vlastních částí a jejich spouštění |
| `tools/`: `kolo_lib`, `vzor_kola`, `fronta_aron`, `souvislosti`, `kramerius_kraj`, `mzk*` | vlastní nástroje |
| `template/`: `data/vylouceni.json`, `vercel.json`, `.rodokmen/`, `CLAUDE.md`, `web/vercel/`, `web/scripts/vercel-build.mjs` | vyloučení kandidáti, web na Vercelu |

Nápad převzatý z cizího projektu zapiš i s odkazem a licencí do tabulky v `README.md`.

V autorových souborech měň co nejméně, každá změna je možný konflikt při přebírání. Úvodní odstavec „Úpravy této verze“ v `SKILL.md` má
přednost před zbytkem autorova návodu.

## Vydání změny
1. Zapracuj `poznamky_pro_skill.md` z rodokmenů: obecně, bez jmen a údajů o rodinách. Hotové řádky pak v projektu smaž při dalším kole.
   Každé pravidlo jen na jednom místě, návody nesmí kynout.
2. `python3 -I tests/spust_vse.py` (na Macu neprojdou `test_brzda` a `test_mezipamet`, chybí
   adresa 127.0.0.x; v cloudu `test_ramecky`, chybí ImageMagick 7).
   Po nahrání je spustí i GitHub (`.github/workflows/testy.yml`), tam musí projít všechny. Nový vlastní nástroj dostane test v `tests/nastroje/`.
3. Mění-li se `tools/` nebo `template/`, **zvedni `skills/rodokmen/VERZE`**, jinak ji rodokmeny nepřevezmou. Jen návody a `kolo`:
   číslo nech. `version` v `.claude-plugin/plugin.json` schválně není: plugin se pak řídí uloženými změnami.
4. Vyzkoušej převzetí na čerstvém klonu jednoho rodokmenu (`novy_projekt.py`, `vercel-build.mjs`, `kontrola.py`), pak ulož a nahraj.

## Nová verze od autora
`git fetch autor && git merge autor/main` (nikdy rebase). U konfliktu nech obojí, u `VERZE` zdejší. Autorova čísla ve `VERZE` a `version`
v `plugin.json` nepřebírej, novou verzi zapiš do `AUTOR_VERZE`. Přidal-li autor totéž (nástroj, poznatek), nech jeho a zdejší smaž.
Zkontroluj, jestli jeho změny neodporují „Úpravám této verze“. Pak postup Vydání změny.
