"""Test tools/kolo_lib.py: zápis kola do dočasného projektu a hlavně to, že se nejistá náhrada zastaví a nic nepokazí.
Potřebuje ImageMagick. Z kořene repozitáře: python3 -I tests/nastroje/test_kolo_lib.py
"""
import json, os, subprocess, sys, tempfile

SKILL = os.path.abspath("skills/rodokmen")
PROJEKT = os.path.join(tempfile.mkdtemp(prefix="kolo_lib_"), "p")
OSOBY = '''P = {
 1: dict(n="Jan Novák", y="1890", st="doc", f=["* 1890 Holice"], r=[]),
 10: dict(n="Josef Novák", y="1860", st="fam",
   f=["* 1860 Holice", "kovář"], r=[]),
 11: dict(n="Anna Malá", y="1862", st="fam", f=["* 1862 Holice"], r=[]),
}
SIDE = [
]
LINES = {}
ISSUES = []
HYPOTEZY = []
SAME = {}
'''
chyby = []


def check(nazev, ok, detail=""):
    print("[OK ]" if ok else "[CHYBA]", nazev)
    if not ok:
        chyby.append(nazev)
        print(detail)


def cti(p):
    with open(os.path.join(PROJEKT, p), encoding="utf-8") as f:
        return f.read()


def skript(kod):
    p = os.path.join(PROJEKT, "pracovni", "kolo.py")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write('import sys\nsys.path.insert(0, "tools")\nfrom kolo_lib import *\n' + kod)
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", "pracovni/kolo.py"], cwd=PROJEKT, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def osoby():
    ns = {}
    exec(cti("data/osoby.py"), ns)
    return ns


subprocess.run([sys.executable, "-I", "-X", "utf8", SKILL + "/tools/novy_projekt.py", PROJEKT, "--ukazka"], check=True, capture_output=True)
with open(PROJEKT + "/data/osoby.py", "w", encoding="utf-8") as f:
    f.write(OSOBY)

kod, v = skript('o = Os()\no.sub(10, (\'"* 1860 Holice"\', \'"* 3. 4. 1860 Holice"\'))\n'
                'o.side(\' dict(k=10, n="Marie Nováková", t="Sestra.", r=[]),\')\no.save()\n')
ns = osoby()
check("Os.sub změní jen danou osobu, side přidá příbuzného", kod == 0 and ns["P"][10]["f"] == ["* 3. 4. 1860 Holice", "kovář"]
      and ns["P"][1]["f"] == ["* 1890 Holice"] and ns["P"][11]["f"] == ["* 1862 Holice"] and len(ns["SIDE"]) == 1, v)

pred = cti("data/osoby.py")
kod, v = skript("o = Os()\no.sub(11, ('Anna', 'Jana'))\no.sub(11, ('kovář', 'mlynář'))\no.save()\n")
check("text jiné osoby se nezmění, skript skončí bez zápisu", kod != 0 and cti("data/osoby.py") == pred, v)
kod, v = skript("o = Os()\no.one('Novák', 'Nowak')\no.save()\n")
check("nejednoznačná náhrada skončí bez zápisu", kod != 0 and cti("data/osoby.py") == pred, v)
kod, v = skript("o = Os()\no.sub(99, ('a', 'b'))\no.save()\n")
check("neexistující osoba skončí bez zápisu", kod != 0 and cti("data/osoby.py") == pred, v)

pred = cti("data/STAV.md")
kod, v = skript("ed('data/STAV.md', ('#', '#'), ('tohle tam není', 'x'))\n")
check("ed: jedna nesedící náhrada zastaví celý soubor", kod != 0 and cti("data/STAV.md") == pred, v)

pred = cti("data/research_log.md")
kod, v = skript("denik('| 4 | dnes | x | x | x | x | x |')\n")
check("denik přidá jediný řádek na konec", kod == 0 and cti("data/research_log.md") == pred.rstrip("\n") + "\n| 4 | dnes | x | x | x | x | x |\n", v)

pocet = len(json.loads(cti("data/zaznamy.json")))
kod, v = skript('K = "holice_krest_josef_novak_1860"\n'
                'add(K, "ukazka01", 47, "N", "3. 4. 1860", "Křest Josefa Nováka", "Shrnutí.", "Josephus (?)", "Josef",\n'
                '    "vyrezy/ukazka_krest_jan_novak_1890.jpg", (.2, .1, .8, .5), (.35, .2, .65, .4), odkaz="https://example.cz/47")\n'
                'sheet([K], "pracovni/list.jpg")\n')
if kod == 0:
    z = [x for x in json.loads(cti("data/zaznamy.json")) if x["klic"] == "holice_krest_josef_novak_1860"]
    b = json.loads(cti("data/zvyrazneni.json"))["holice_krest_josef_novak_1860"]["boxes"]
    p = json.loads(cti("data/prepisy.json"))["holice_krest_josef_novak_1860"]
    check("add zapíše zápis, přepis i výřez", len(z) == 1 and z[0]["snimek"] == 47 and z[0]["odkaz"] == "https://example.cz/47"
          and p["orig"] == "Josephus (?)" and p["cs"] == "Josef" and len(json.loads(cti("data/zaznamy.json"))) == pocet + 1
          and os.path.exists(PROJEKT + "/vyrezy/holice_krest_josef_novak_1860.jpg") and os.path.exists(PROJEKT + "/pracovni/list.jpg"), (z, p))
    check("rámeček je přepočítaný ze stránky na výřez",
          len(b) == 1 and all(abs(x - y) < .002 for x, y in zip(b[0], (.25, .25, .75, .75))), b)
else:
    check("add proběhne", False, v)
sys.exit(1 if chyby else 0)
