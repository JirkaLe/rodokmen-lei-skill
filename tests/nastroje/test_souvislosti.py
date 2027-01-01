"""Test tools/souvislosti.py: nemožná data, nejslabší články a napojení na kontrola.py.

Z kořene repozitáře: python3 -I tests/nastroje/test_souvislosti.py
"""
import datetime, importlib.util, os, shutil, subprocess, sys, tempfile

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")
spec = importlib.util.spec_from_file_location("souvislosti", os.path.join(TOOLS, "souvislosti.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
V = []


def check(nazev, ok, detail=""):
    V.append(bool(ok))
    print(("OK   " if ok else "CHYBA ") + nazev + ("" if ok else f"\n    {detail}"))


def o(n, *f, st="doc", y="", **kw):
    return dict(n=n, y=y, st=st, f=list(f), **kw)


D = datetime.date
for text, cekam in (("12. 3. 1873 Hořice čp. 47", (D(1873, 3, 12), D(1873, 3, 12))), ("1919 Holice", (D(1919, 1, 1), D(1919, 12, 31))),
                    ("6/1919", (D(1919, 6, 1), D(1919, 6, 30))), ("5. března 1850", (D(1850, 3, 5), D(1850, 3, 5))),
                    ("asi 1850", (D(1840, 1, 1), D(1860, 12, 31))), ("1848–1852 Holice", (D(1848, 1, 1), D(1852, 12, 31))),
                    ("1848/50", (D(1848, 1, 1), D(1850, 12, 31))), ("1850 (?)", (D(1840, 1, 1), D(1860, 12, 31))),
                    ("před 1850", None), ("po 1850", None), ("mezi 1850 a 1860", None), ("Holice", None), ("31. 2. 1850", None)):
    check(f"rozsah({text!r})", s.rozsah(text) == cekam, s.rozsah(text))


def data(dite, otec=(), matka=(), SAME=None):
    return " | ".join(s.nemozna_data({1: o("Petr Novák", *dite), 2: o("Jan Novák", *otec), 3: o("Anna Malá", *matka)}, SAME or {}))


for nazev, args, cekam in (
        ("běžná rodina", (["* 1. 5. 1850"], ["* 1820", "× 1848 Holice, Anna Malá", "† 1890"], ["* 1825", "† 1880"]), ""),
        ("matka příliš mladá", (["* 1850"], [], ["* 1842"]), "nejvýš 8 let"),
        ("matka narozená po dítěti", (["* 1850"], [], ["* 1860"]), "až po narození dítěte"),
        ("matka příliš stará", (["* 1850"], [], ["* 1780"]), "nejméně 68 let"),
        ("starý otec nevadí", (["* 1850"], ["* 1780"], []), ""),
        ("dítě po smrti matky", (["* 1. 5. 1850"], [], ["† 1. 2. 1850"]), "po úmrtí rodiče"),
        ("křest pár dní po smrti matky nevadí", (["* 5. 5. 1850"], [], ["† 1. 5. 1850"]), ""),
        ("pohrobek nevadí", (["* 1. 5. 1850"], ["† 1. 9. 1849"], []), ""),
        ("dítě dva roky po smrti otce", (["* 1850"], ["† 1847"], []), "po úmrtí rodiče"),
        ("„asi“ dává rezervu", (["* 1850"], [], ["* asi 1842"]), ""),
        ("„před“ se nehodnotí", (["* 1850"], [], ["† před 1840"]), ""),
        ("úmrtí před narozením", (["* 1850", "† 1840"],), "dřív než narození"),
        ("věk přes 110", (["* 1700", "† 1850"],), "dvě osoby"),
        ("sňatek v dětství", (["* 1850", "× 1855 Holice, Eva Nová"],), "dřív než ve 12"),
        ("sňatek po smrti", (["† 1850", "× 1855 Holice, Eva Nová"],), "až po úmrtí"),
        ("rozporná narození se nehodnotí přísně", (["* 1850"], [], ["* 1825", "* 1842 (podle stromu)"]), "")):
    out = data(*args)
    check(nazev, cekam in out if cekam else out == "", out)
out = " | ".join(s.nemozna_data({1: o("Petr Novák", y="1850–1900"), 2: o("Jan Novák", y="1845–1900")}, {}))
check("roky z „y“, když ve faktech nejsou", "nejvýš 5 let" in out, out)

P = {1: o("Petr", st="fam"), 2: o("Jan", st="fam"), 3: o("Anna", st="fam"), 4: o("Karel"), 5: o("Eva", vazba="prob"),
     8: o("Josef"), 9: o("Marie"), 10: o("Matěj", st="prob"), 11: o("Dorota"), 20: o("Václav"), 21: o("?", st="unk"),
     16: o("Šimon", st="fam"), 32: o("Vít")}
check("nejslabší články podle počtu předků za nimi", s.nejslabsi_clanky(P, {}) == [(3, 5), (1, 10), (1, 16)], s.nejslabsi_clanky(P, {}))
check("fam u rodičů a prarodičů není slabý článek", not s.slaby(2, P[2]) and s.slaby(16, P[16]))
check("pevně spojení předci", s.pevne(P, {}) == {2, 3, 4, 8, 9}, s.pevne(P, {}))
check("SAME: předci za aliasem se berou z hlavní osoby", s.predci(9, {**P, 9: o("TÁŽ")}, {9: 5}) == {10, 11, 20}, s.predci(9, P, {9: 5}))
check("bez nejistých kroků žádný řádek", s.prehled({1: o("A"), 2: o("B")}, {}) == [])

d = tempfile.mkdtemp(prefix="souvislosti_")
try:
    os.makedirs(os.path.join(d, "data"))
    os.makedirs(os.path.join(d, "tools"))
    for f in ("kontrola.py", "souvislosti.py"):
        shutil.copy(os.path.join(TOOLS, f), os.path.join(d, "tools", f))

    def spust(P, nastroj="kontrola.py"):
        with open(os.path.join(d, "data", "osoby.py"), "w", encoding="utf-8") as f:
            f.write(f"P = {P!r}\n")
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(d, "tools", nastroj)], capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr
    kod, out = spust(P)
    check("kontrola.py vypíše nejslabší články", kod == 0 and "informace: nejslabší články" in out and "5 Eva → dítě 2 (za ním 3)" in out, out)
    kod, out = spust({1: o("Petr Novák", "* 1850"), 3: o("Anna Malá", "* 1842")})
    check("kontrola.py upozorní na nemožná data", kod == 0 and "upozornění: matka 3" in out, out)
    kod, out = spust({1: o("Petr Novák"), 2: o("Jan Novák", vazba="doc")})
    check("neplatná vazba je chyba", kod == 1 and "může být jen" in out, out)
    kod, out = spust(P, "souvislosti.py")
    check("souvislosti.py jde spustit samo", kod == 0 and "nejslabší články" in out, out)
finally:
    shutil.rmtree(d, ignore_errors=True)
sys.exit(0 if all(V) else 1)
