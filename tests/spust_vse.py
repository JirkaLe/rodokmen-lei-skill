#!/usr/bin/env python3
"""Spustí všechny testy a vypíše jen ty, které neprošly. Použití z kořene repozitáře: python3 -I tests/spust_vse.py

Testy chtějí různý argument (nic, skill, tools/, kontrola.py), proto se zkusí postupně; stačí, když projde jeden.
"""
import glob, os, subprocess, sys

S = os.path.abspath("skills/rodokmen")
spatne = []
for t in sorted(glob.glob("tests/*/test_*.py")):
    vystupy = []
    for arg in ([], [S], [S + "/tools"], [S + "/tools/kontrola.py"]):
        r = subprocess.run([sys.executable, "-I", t, *arg], capture_output=True, text=True, timeout=600)
        if r.returncode == 0:
            break
        vystupy.append((arg, (r.stdout + r.stderr)[-500:]))
    else:
        spatne.append(t)
        print("NEPROŠLO", t, *(f"\n  {a}: {v}" for a, v in vystupy), flush=True)
print(f"Neprošlo {len(spatne)}: {', '.join(spatne) or 'nic'}")
sys.exit(1 if spatne else 0)
