#!/usr/bin/env python3
"""Kontrola, že se při sloučení dvou verzí nic neztratilo. Jen čte, nic nemění.

Použití (z kořene projektu):
  kontrola_slouceni.py            rozdělané sloučení (před uložením), jinak poslední commit
  kontrola_slouceni.py <commit>   už uložené sloučení

ZTRÁTA  = položka z jedné verze ve výsledku chybí, i když ji druhá verze nesmazala → opravit
POSOUDIT = obě verze změnily totéž, nebo se řádek při sloučení přepsal → přečíst a rozhodnout
Návratový kód 1, pokud je nějaká ZTRÁTA nebo chyba.
"""
import json, os, re, subprocess, sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

TEXTY = (".md", ".py", ".json", ".mjs", ".astro", ".css", ".js", ".html")
KLICE_SEZNAMU = {"data/zaznamy.json": "klic", "data/dokumenty.json": "img"}
RADEK_DENIKU = re.compile(r"^\| *(\d+) *\|")


def git(*args, ok=(0,)):
    r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8")
    if r.returncode not in ok:
        sys.exit(f"CHYBA: git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def nacti(verze, cesta):
    """Obsah souboru ve verzi; verze None = soubor na disku. Chybí-li, vrátí None."""
    if verze is None:
        if not os.path.exists(cesta):
            return None
        with open(cesta, encoding="utf-8") as f:
            return f.read()
    r = subprocess.run(["git", "show", f"{verze}:{cesta}"], capture_output=True)
    return r.stdout.decode("utf-8") if r.returncode == 0 else None


def seznam(jmeno, hodnoty):
    """Seznam z osoby.py → {označení: položka}; stejně označené se číslují, ať se žádná neschová za jinou."""
    vysl = {}
    for x in hodnoty:
        if isinstance(x, dict):
            k = f"{x.get('n')} (u {x.get('k')})" if jmeno == "SIDE" else str(x.get("nadpis") or x)
        else:
            k = str(x[0]) if isinstance(x, (tuple, list)) and x else str(x)
        k = zaklad = f"{jmeno} {k}"
        i = 1
        while k in vysl:
            i += 1
            k = f"{zaklad} #{i}"
        vysl[k] = x
    return vysl


def polozky(cesta, text):
    """Datový soubor → {klíč: hodnota}. None = soubor nemá položky, které by šlo porovnat."""
    if text is None:
        return {}
    if cesta == "data/osoby.py":
        ns = {}
        exec(text, ns)  # vlastní datový soubor projektu, stejně ho čte tools/kontrola.py
        vysl = {f"{jm} {k}": v for jm in ("P", "LINES", "SAME") for k, v in ns.get(jm, {}).items()}
        for jm in ("SIDE", "ISSUES", "HYPOTEZY"):
            vysl.update(seznam(jm, ns.get(jm, [])))
        return vysl
    if cesta.startswith("data/") and cesta.endswith(".json"):
        d = json.loads(text)
        if isinstance(d, list):
            pole = KLICE_SEZNAMU.get(cesta)
            return {str(x.get(pole)): x for x in d} if pole else None
        return d
    return None


def radky(text):
    """Řádky bez pořadového čísla deníku (to se při sloučení smí změnit)."""
    return {RADEK_DENIKU.sub("|", r).strip().rstrip(",") for r in (text or "").splitlines() if r.strip()}


def main():
    os.chdir(git("rev-parse", "--show-toplevel").strip())
    if len(sys.argv) > 1:
        vysledek = sys.argv[1]
    else:
        rozdelane = subprocess.run(["git", "rev-parse", "-q", "--verify", "MERGE_HEAD"], capture_output=True)
        vysledek = None if rozdelane.returncode == 0 else "HEAD"
    if vysledek is None:
        a, b = "HEAD", "MERGE_HEAD"
    else:
        rodice = git("rev-list", "--parents", "-n", "1", vysledek).split()[1:]
        if len(rodice) != 2:
            print(f"{vysledek} není sloučení dvou verzí – není co porovnávat.")
            return
        a, b = rodice
    zaklad = git("merge-base", a, b).strip()

    def zmenene(verze):
        return set(git("-c", "core.quotepath=off", "diff", "--name-only", "--no-renames", zaklad, verze).splitlines())

    zm_a, zm_b = zmenene(a), zmenene(b)
    ztraty, posoudit = [], []

    for cesta in sorted(zm_a | zm_b):
        if not cesta.endswith(TEXTY):
            je = os.path.exists(cesta) if vysledek is None else bool(git("ls-tree", vysledek, "--", cesta))
            for verze, jm in ((a, "naší"), (b, "druhé")):
                if not je and cesta in (zm_a if verze == a else zm_b) and git("ls-tree", verze, "--", cesta):
                    ztraty.append(f"{cesta}: soubor z {jm} verze ve výsledku chybí")
            if cesta in zm_a and cesta in zm_b and git("ls-tree", a, "--", cesta) != git("ls-tree", b, "--", cesta):
                posoudit.append(f"{cesta}: obě verze změnily stejný obrázek/soubor – prohlédnout obě podoby")
            continue

        tz, ta, tb, tv = (nacti(v, cesta) for v in (zaklad, a, b, vysledek))
        if tv is None:
            if ta is not None and tb is not None:
                ztraty.append(f"{cesta}: soubor je v obou verzích, ve výsledku chybí")
            else:
                posoudit.append(f"{cesta}: soubor ve výsledku chybí (v jedné z verzí byl smazaný)")
            continue
        znacky = [i for i, r in enumerate(tv.splitlines(), 1) if re.match(r"^(<{7}|>{7}|\|{7})( |$)|^={7}$", r)]
        if znacky:
            ztraty.append(f"{cesta}: nevyřešený konflikt na řádcích {znacky[:6]}")
            continue

        try:
            pz, pa, pb, pv = (polozky(cesta, t) for t in (tz, ta, tb, tv))
        except Exception as e:  # noqa: BLE001
            ztraty.append(f"{cesta}: nejde načíst: {e}")
            continue
        if pv is not None:
            for k in sorted({*pa, *pb}, key=str):
                if k not in pv and not (k in pz and (k not in pa or k not in pb)):
                    ztraty.append(f"{cesta}: chybí „{k}“ ({'v obou verzích' if k in pa and k in pb else 'z naší verze' if k in pa else 'z druhé verze'})")
                elif k in pa and k in pb and pa[k] != pb[k] and pa[k] != pz.get(k) and pb[k] != pz.get(k):
                    posoudit.append(f"{cesta}: „{k}“ změnily obě verze")

        rz, ra, rb, rv = (radky(t) for t in (tz, ta, tb, tv))
        # Smazal-li řádek druhý rodič, nejde o ztrátu; hlídají se jen řádky, které jedna verze přidala.
        for strana, jm in ((ra - rz, "naší"), (rb - rz, "druhé")):
            chybi = [r for r in strana - rv if len(r) > 3]
            for r in sorted(chybi)[:8]:
                posoudit.append(f"{cesta}: řádek z {jm} verze není ve výsledku doslova: {r[:110]}")
            if len(chybi) > 8:
                posoudit.append(f"{cesta}: … a dalších {len(chybi) - 8} řádků z {jm} verze")

        if cesta == "data/research_log.md":
            cisla = [int(m.group(1)) for r in tv.splitlines() if (m := RADEK_DENIKU.match(r))]
            dvojite = sorted({c for c in cisla if cisla.count(c) > 1})
            if dvojite:
                posoudit.append(f"{cesta}: stejné číslo řádku vícekrát: {dvojite} – přečíslovat novější")

    for z in ztraty:
        print("ZTRÁTA  ", z)
    for p in posoudit:
        print("POSOUDIT", p)
    print(f"Porovnáno {len(zm_a | zm_b)} změněných souborů: {len(ztraty)} ztrát, {len(posoudit)} k posouzení.")
    sys.exit(1 if ztraty else 0)


main()
