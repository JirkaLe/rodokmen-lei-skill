#!/usr/bin/env python3
"""Spustí všechny testy a vypíše jen ty, které neprošly. Použití z kořene repozitáře: python3 -I tests/spust_vse.py

Testy běží souběžně (nejvýš 4). Chtějí různý argument (nic, skill, tools/, kontrola.py), proto se zkusí postupně; stačí,
když projde jeden. Co potřebuje něco jiného, je v ARGUMENTY.
"""
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

S = os.path.abspath("skills/rodokmen")
ARGUMENTY = {"tests/brzda/test_brzda.py": [[S + "/tools/slusne.py"]]}
OBVYKLE = [[], [S], [S + "/tools"], [S + "/tools/kontrola.py"]]


def spust(t):
    """None = prošel, jinak výpis všech pokusů"""
    vystupy = []
    for arg in ARGUMENTY.get(t, OBVYKLE):
        try:
            r = subprocess.run([sys.executable, "-I", t, *arg], capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired:
            vystupy.append((arg, "nedoběhl do 10 minut"))
            continue
        if r.returncode == 0:
            return None
        vystupy.append((arg, (r.stdout + r.stderr)[-500:]))
    return "".join(f"\n  {a}: {v}" for a, v in vystupy)


testy = [t.replace(os.sep, "/") for t in glob.glob("tests/*/test_*.py")]
testy.sort(key=lambda t: (t not in ARGUMENTY, t))   # brzda trvá nejdéle, ať začne první
spatne = []
with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
    for t, chyba in zip(testy, ex.map(spust, testy)):
        if chyba is not None:
            spatne.append(t)
            print("NEPROŠLO", t, chyba, flush=True)
print(f"Testů {len(testy)}, neprošlo {len(spatne)}: {', '.join(spatne) or 'nic'}")
sys.exit(1 if spatne else 0)
