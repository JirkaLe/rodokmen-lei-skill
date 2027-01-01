"""Test tools/fronta_aron.py bez sítě: nástroje ARONu jsou náhrady, které si jen zapíšou, s čím byly spuštěné.
Z kořene repozitáře: python3 -I tests/nastroje/test_fronta_aron.py
"""
import contextlib, io, os, runpy, shutil, sys, tempfile, time

NASTROJ = os.path.abspath("skills/rodokmen/tools/fronta_aron.py")
P = os.path.realpath(tempfile.mkdtemp(prefix="fronta_"))
os.makedirs(P + "/tools"); os.makedirs(P + "/pracovni/fronta_aron")
shutil.copy(NASTROJ, P + "/tools")
NAHRADA = '''import os, sys
a = sys.argv[1:]
with open("volani.txt", "a", encoding="utf-8") as f:
    f.write(os.path.basename(sys.argv[0]) + " " + "|".join(a) + "\\n")
if "spatny" in a:
    sys.exit("archiv neodpovídá")
if len(a) > 3 and a[1].isdigit():
    open(a[3], "w").write("obrazek " + a[1])
print("vypis", *a)
'''
for n in ("aron_img.py", "aron_search.py"):
    with open(f"{P}/tools/{n}", "w", encoding="utf-8") as f:
        f.write(NAHRADA)
ZADOSTI = {"anna.txt": "pracovni/pom_a/s1.jpg|apu1 1 0 0.1,0.2,0.3,0.4\npracovni/pom_a/s2.jpg|apu1 2\n"
                       "pracovni/pom_a/hotovo.jpg|apu1 3\nbez oddělovače\ndata/osoby.py|apu1 4\npracovni/../data/x.jpg|apu1 5\n",
           "bedrich.txt": "pracovni/pom_b/hled.txt|hledej Horní Lhota\npracovni/pom_b/zle.jpg|spatny 1\npracovni/pom_b/info.txt|apu2 info\n"}
for n, t in ZADOSTI.items():
    with open(f"{P}/pracovni/fronta_aron/{n}", "w", encoding="utf-8") as f:
        f.write(t)
os.makedirs(P + "/pracovni/pom_a")
with open(P + "/pracovni/pom_a/hotovo.jpg", "w") as f:
    f.write("už stažené")

cekani, skutecny = [], time.sleep


def sleep(s):
    """3 s = prázdná fronta → konec; 2 s = rozestup mezi požadavky"""
    if s < 1:   # takhle čeká sám Python na podproces
        return skutecny(s)
    cekani.append(s)
    if s == 3 or len(cekani) > 30:
        open("pracovni/fronta_aron/STOP", "w").close()


time.sleep, sys.argv = sleep, [P + "/tools/fronta_aron.py"]
zpet = os.getcwd()
try:
    with contextlib.redirect_stdout(io.StringIO()):
        runpy.run_path(P + "/tools/fronta_aron.py", run_name="__main__")
finally:
    time.sleep = skutecny
    os.chdir(zpet)

chyby = []


def check(nazev, ok, detail=""):
    print("[OK ]" if ok else "[CHYBA]", nazev)
    if not ok:
        chyby.append(nazev)
        print(detail)


def cti(p):
    with open(f"{P}/{p}", encoding="utf-8") as f:
        return f.read()


volani = cti("volani.txt").splitlines()
check("snímek: úroveň i výřez se předají, obrázek skončí v cíli", cti("pracovni/pom_a/s1.jpg") == "obrazek 1"
      and "aron_img.py apu1|1|0|pracovni/pom_a/s1.jpg.tmp.jpg|0.1,0.2,0.3,0.4" in volani, volani)
check("snímek bez úrovně: 2", "aron_img.py apu1|2|2|pracovni/pom_a/s2.jpg.tmp.jpg" in volani, volani)
check("hledání víceslovné obce je jeden argument", "aron_search.py Horní Lhota" in volani
      and cti("pracovni/pom_b/hled.txt").startswith("vypis Horní Lhota"), volani)
check("popis svazku se uloží jako text", cti("pracovni/pom_b/info.txt").startswith("vypis apu2 info"))
check("neúspěch: dva pokusy, pak .chyba s důvodem a fronta jede dál", sum("spatny" in v for v in volani) == 2
      and "archiv neodpovídá" in cti("pracovni/pom_b/zle.jpg.chyba") and not os.path.exists(P + "/pracovni/pom_b/zle.jpg"), volani)
check("hotové, neúplné a cíle mimo pracovni/ se nestahují", len(volani) == 6 and not os.path.exists(P + "/data"), volani)
check("pomocníci se střídají", ["apu1" in v for v in volani[:2]] == [True, False], volani)
check("mezi požadavky je rozestup", cekani.count(2) == len(volani), cekani)
sys.exit(1 if chyby else 0)
