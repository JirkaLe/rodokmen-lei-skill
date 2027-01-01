"""Test skills/kolo/kontrola_slouceni.py: co při sloučení zmizí z data/osoby.py, musí být ZTRÁTA.
Z kořene repozitáře: python3 -I tests/kolo/test_kontrola_slouceni.py
"""
import os, subprocess, sys, tempfile

SKRIPT = os.path.abspath("skills/kolo/kontrola_slouceni.py")
ZAKLAD = dict(P=[' 1: dict(n="Jan Novák"),'], SIDE=[' dict(k=1, n="Marie Nováková", t="", r=[]),'],
              ISSUES=[' ("Kde se narodil Jan?", "Otevřené: hledá se."),'], HYPOTEZY=[])
NASE = dict(P=' 2: dict(n="Josef Novák"),', SIDE=' dict(k=1, n="Václav Novák", t="", r=[]),',
            ISSUES=' "Kdo byl otec Josefa?",', HYPOTEZY=' dict(rod=8, nadpis="Novákové z Holic", text=""),')
DRUHE = dict(P=' 3: dict(n="Anna Malá"),', SIDE=' dict(k=3, n="Rozálie Malá", t="", r=[]),',
             ISSUES=' ("Odkud přišla Anna?", "Otevřené: jiná fara."),', HYPOTEZY=' dict(rod=3, nadpis="Malí z Holic", text=""),')
chyby = []


def spoj(*casti):
    return {k: ZAKLAD[k] + [c[k] for c in casti if k in c] for k in ZAKLAD}


def beh(nase, druhe, vysledek):
    """(kód, výstup) kontroly nad rozdělaným sloučením s daným výsledkem"""
    with tempfile.TemporaryDirectory() as d:
        def git(*a, kontrola=True):
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", *a],
                           cwd=d, check=kontrola, capture_output=True)

        def uloz(o):
            with open(os.path.join(d, "data", "osoby.py"), "w", encoding="utf-8") as f:
                f.write("P = {\n" + "\n".join(o["P"]) + "\n}\nLINES = {}\nSAME = {}\n")
                for s in ("SIDE", "ISSUES", "HYPOTEZY"):
                    f.write(f"{s} = [\n" + "\n".join(o[s]) + "\n]\n")

        os.mkdir(os.path.join(d, "data"))
        git("init", "-q", "-b", "main")
        uloz(spoj()); git("add", "."); git("commit", "-qm", "z")
        git("switch", "-qc", "druha"); uloz(druhe); git("commit", "-qam", "b")
        git("switch", "-q", "main"); uloz(nase); git("commit", "-qam", "a")
        git("merge", "--no-commit", "druha", kontrola=False)
        uloz(vysledek)
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", SKRIPT], cwd=d, capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr


def check(nazev, ok, vystup):
    print("[OK ]" if ok else "[CHYBA]", nazev)
    if not ok:
        chyby.append(nazev)
        print(vystup)


uplne = spoj(NASE, DRUHE)
kod, v = beh(spoj(NASE), spoj(DRUHE), uplne)
check("úplné sloučení projde", kod == 0 and "ZTRÁTA" not in v, v)

for seznam, text in (("P", "P 3"), ("SIDE", "Rozálie Malá"), ("ISSUES", "Odkud přišla Anna?"), ("HYPOTEZY", "Malí z Holic")):
    kod, v = beh(spoj(NASE), spoj(DRUHE), {**uplne, seznam: [r for r in uplne[seznam] if r != DRUHE[seznam]]})
    ztraty = [r for r in v.splitlines() if r.startswith("ZTRÁTA")]
    check(f"chybějící položka {seznam} je ztráta", kod == 1 and len(ztraty) == 1 and text in ztraty[0], v)

bez_issue = {**spoj(NASE), "ISSUES": []}   # naše verze otázku vyřešila a smazala, druhá ji nechala být
kod, v = beh(bez_issue, spoj(DRUHE), {**uplne, "ISSUES": [DRUHE["ISSUES"]]})
check("položka smazaná jednou verzí není ztráta", kod == 0, v)

jmenovec = ' dict(k=1, n="Marie Nováková", t="mladší sestra téhož jména", r=[]),'
nase = spoj(NASE); nase["SIDE"] = nase["SIDE"] + [jmenovec]
kod, v = beh(nase, spoj(DRUHE), uplne)
check("ztráta druhého sourozence téhož jména", kod == 1 and "Marie Nováková" in v, v)

zmena = {**spoj(NASE), "ISSUES": [' ("Kde se narodil Jan?", "Vyřešeno: Holice."),']}
zmena2 = {**spoj(DRUHE), "ISSUES": [' ("Kde se narodil Jan?", "Otevřené: zkusit 1850."),']}
kod, v = beh(zmena, zmena2, {**uplne, "ISSUES": zmena["ISSUES"]})
check("otázka změněná v obou verzích je k posouzení", kod == 0 and "změnily obě verze" in v, v)

sys.exit(1 if chyby else 0)
