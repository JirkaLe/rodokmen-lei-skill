#!/usr/bin/env python3
"""Úkoly pro člověka nesmějí na web a Matriculu brzda skriptům nepustí. Použití z kořene repozitáře: bez argumentů. Síť nepotřebuje."""
import os, shutil, subprocess, sys, tempfile

S = os.path.abspath("skills/rodokmen")
TAJNE = "TAJNY-TEXT-DOPISU"

with tempfile.TemporaryDirectory() as tmp:
    env = {**os.environ, "HOME": tmp, "LOCALAPPDATA": tmp, "XDG_CACHE_HOME": tmp}
    for adresa in ("https://data.matricula-online.eu/en/", "https://img.data.matricula-online.eu/x.jpg"):
        r = subprocess.run([sys.executable, "-I", S + "/tools/slusne.py", "curl", "-s", adresa],
                           capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
        assert r.returncode == 3 and "Matricula" in r.stdout + r.stderr, (adresa, r.returncode, r.stdout, r.stderr)

    p = os.path.join(tmp, "rodokmen")
    for src, dst in (("template/ukazka", "data"), ("tools", "tools"), ("template/web", "web")):
        shutil.copytree(os.path.join(S, src), os.path.join(p, dst), ignore=shutil.ignore_patterns("node_modules", "dist"))
    for sub in ("vyrezy", "zdroje"):
        src = os.path.join(S, "template", "ukazka_" + sub)
        shutil.copytree(src, os.path.join(p, sub)) if os.path.isdir(src) else os.makedirs(os.path.join(p, sub))
    with open(os.path.join(p, "data", "ukoly.md"), "a", encoding="utf-8") as f:
        f.write("\n## U1\n" + TAJNE + "\n")
    with open(os.path.join(p, "data", "archivni_dotazy.md"), "a", encoding="utf-8") as f:
        f.write("\nVEREJNY-DOTAZ\n")
    r = subprocess.run([sys.executable, "-I", "tools/export_web.py"], cwd=p, capture_output=True, text=True,
                       encoding="utf-8", env=env, timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    web = b"".join(open(os.path.join(d, x), "rb").read() for d, _, fs in os.walk(os.path.join(p, "web")) for x in fs)
    assert b"VEREJNY-DOTAZ" in web, "export nepřenesl archivní dotazy, test nic nedokazuje"
    assert TAJNE.encode() not in web, "data/ukoly.md se dostalo na web"
print("OK")
