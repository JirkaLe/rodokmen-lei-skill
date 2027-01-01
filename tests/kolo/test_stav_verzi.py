"""Test skills/kolo/stav_verzi.py nad dočasnými repozitáři: co je nesloučené, neuložené nebo zastaralé, musí být vidět.
GitHub (příkaz gh) i web jsou podvržené, na síť se nechodí.
Z kořene repozitáře: python3 -I tests/kolo/test_stav_verzi.py
"""
import contextlib, io, json, os, re, runpy, subprocess, sys, tempfile, time, urllib.error, urllib.request

SKRIPT = os.path.abspath("skills/kolo/stav_verzi.py")
VERZE = open("skills/rodokmen/VERZE", encoding="utf-8").read().strip()
TMP = tempfile.mkdtemp(prefix="stav_verzi_")
os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
                  GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
chyby = []


def check(nazev, ok, detail=""):
    print("[OK ]" if ok else "[CHYBA]", nazev)
    if not ok:
        chyby.append(nazev)
        print(detail)


def git(cwd, *a):
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def zapis(slozka, **soubory):
    for cesta, text in soubory.items():
        p = os.path.join(slozka, cesta.replace("__", "/").replace("_md", ".md").replace("_txt", ".txt"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)


def uloz(slozka, zprava="zmena", vetev="main", **soubory):
    zapis(slozka, **soubory)
    git(slozka, "add", "-A"); git(slozka, "commit", "-qm", zprava); git(slozka, "push", "-q", "origin", f"HEAD:{vetev}")


def projekt(jmeno):
    """(repozitář místo GitHubu, naše složka, složka jiného sezení)"""
    puvod, nase, jine = (os.path.join(TMP, jmeno, x) for x in ("puvod.git", "nase", "jine"))
    git(TMP, "init", "-q", "--bare", "-b", "main", puvod)
    git(TMP, "clone", "-q", puvod, jine)
    git(jine, "switch", "-qc", "main")
    with open(os.path.join(jine, ".skill_verze"), "w") as f:
        f.write(VERZE)
    uloz(jine, data__STAV_md="stav\n", data__denik_md="1\n")
    git(TMP, "clone", "-q", puvod, nase)
    return puvod, nase, jine


def gh(vystup, kod=0):
    """podvržený příkaz gh"""
    d = os.path.join(TMP, "bin")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "odpoved.json"), "w") as f:
        f.write(vystup)
    with open(os.path.join(d, "gh"), "w") as f:
        f.write(f'#!/bin/sh\ncat "{d}/odpoved.json"\nexit {kod}\n')
    os.chmod(os.path.join(d, "gh"), 0o755)
    if d not in os.environ["PATH"]:
        os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]


def beh(slozka, *volby, web=None):
    """Výstup skriptu; web = commit na přihlašovací stránce, None = web neodpovídá"""
    def urlopen(url, timeout=None):
        if web is None:
            raise urllib.error.URLError("test")
        return io.BytesIO(f"<html><!-- verze {web} -->".encode())

    zpet = os.getcwd(), sys.argv, urllib.request.urlopen
    out = io.StringIO()
    try:
        os.chdir(slozka)
        sys.argv, urllib.request.urlopen = [SKRIPT, *volby], urlopen
        with contextlib.redirect_stdout(out):
            runpy.run_path(SKRIPT, run_name="__main__")
    finally:
        os.chdir(zpet[0])
        sys.argv, urllib.request.urlopen = zpet[1:]
    return out.getvalue()


gh("[]")

_, nase, jine = projekt("zaklad")
v = beh(nase)
check("čistý projekt: vše sloučené", "Vše je sloučené" in v and "K VYŘEŠENÍ" not in v, v)

uloz(jine, data__denik_md="1\n2\n")
v = beh(nase)
check("pozadu bez --srovnej: jen hlásí", "1 uložení pozadu" in v and git(nase, "rev-parse", "HEAD") != git(jine, "rev-parse", "HEAD"), v)
v = beh(nase, "--srovnej")
check("--srovnej posune čistou složku", "srovnána" in v and "Vše je sloučené" in v
      and git(nase, "rev-parse", "HEAD") == git(jine, "rev-parse", "HEAD"), v)

uloz(jine, data__denik_md="1\n2\n3\n")
zapis(nase, data__denik_md="moje neuložená práce\n")
pred = git(nase, "rev-parse", "HEAD")
v = beh(nase, "--srovnej")
with open(os.path.join(nase, "data/denik.md"), encoding="utf-8") as f:
    obsah = f.read()
check("--srovnej nesáhne na složku s neuloženou prací", "1 neuložených souborů" in v and "pozadu" in v
      and obsah == "moje neuložená práce\n" and git(nase, "rev-parse", "HEAD") == pred, v)

_, nase, jine = projekt("vlastni")
zapis(nase, data__nove_md="x\n"); git(nase, "add", "-A"); git(nase, "commit", "-qm", "moje")
uloz(jine, data__denik_md="2\n")
pred = git(nase, "rev-parse", "HEAD")
v = beh(nase, "--srovnej")
check("vlastní uložení i pozadu: obojí hlášeno, nic neposunuto",
      "má 1 uložení, která nejsou v hlavní verzi" in v and "1 uložení pozadu" in v and git(nase, "rev-parse", "HEAD") == pred, v)

_, nase, jine = projekt("vetve")
git(jine, "switch", "-qc", "claude/hotova")
uloz(jine, "nález z jiného sezení", "claude/hotova", data__nalez_md="x\n")
v = beh(nase)
check("nesloučená větev z GitHubu je vidět", "Nesloučená větev origin/claude/hotova" in v and "nález z jiného sezení" in v, v)
otisk = re.search(r"claude/hotova \([^,]+, ([0-9a-f]{12})\)", v)[1]
git(jine, "switch", "-q", "main")
os.makedirs(os.path.join(jine, ".rodokmen"))
with open(os.path.join(jine, ".rodokmen", "vyrizene.txt"), "w", encoding="utf-8") as f:
    f.write(f"# poznámka\n{otisk} už je v main\n")
uloz(jine)
v = beh(nase, "--srovnej")
check("vyřízená větev se po srovnání nehlásí", "Nesloučená" not in v and "Vše je sloučené" in v, v)

_, nase, _ = projekt("slozky")
for jmeno, soubor in (("w1", "data/STAV.md"), ("w2", "data/příběh.md")):
    w = os.path.join(TMP, "slozky", jmeno)
    git(nase, "worktree", "add", "-q", "--detach", w)
    p = os.path.join(w, soubor)
    with open(p, "w", encoding="utf-8") as f:
        f.write("rozdělané\n")
    os.utime(p, (time.time() - 20 * 3600,) * 2)
radky = [r for r in beh(nase).splitlines() if "Neuložená práce v jiné složce" in r]
check("neuložená práce v jiných složkách", len(radky) == 2, radky)
check("stáří změněného souboru (podle něj se rozhoduje, jestli ji převzít)",
      any("w1 " in r and "před 20 h" in r for r in radky), radky)
check("stáří nového souboru s diakritikou", any("w2 " in r and "před 20 h" in r for r in radky), radky)

puvod, _, jine = projekt("melky")
uloz(jine, data__denik_md="2\n"); uloz(jine, data__denik_md="3\n")
git(jine, "push", "-q", "origin", "main~1:refs/heads/davno-sloucena")
melky = os.path.join(TMP, "melky", "cloud")
git(TMP, "clone", "-q", "--depth", "1", "--no-single-branch", "file://" + puvod, melky)
v = beh(melky)
check("mělký klon (cloud): dávno sloučená větev se nehlásí", "Vše je sloučené" in v, v)

_, nase, _ = projekt("zadosti")
gh(json.dumps([{"number": 7, "title": "Další kolo", "head": {"ref": "claude/x"}}]))
v = beh(nase)
check("otevřená žádost o sloučení je vidět", "č. 7 (claude/x): Další kolo" in v, v)
gh('{"message": "403"}', 1)
v = beh(nase)
check("nezjištěné žádosti se přiznají", "se nepodařilo zjistit" in v, v)
gh("[]")

hlavni = git(nase, "rev-parse", "origin/main")
os.makedirs(os.path.join(nase, ".rodokmen"), exist_ok=True)
with open(os.path.join(nase, ".rodokmen", "adresa_webu.txt"), "w") as f:
    f.write("rodokmen.example\n")
git(nase, "add", "-A"); git(nase, "commit", "-qm", "adresa"); git(nase, "push", "-q", "origin", "main")
v = beh(nase, web=hlavni)
check("web ze starší verze", "web není aktuální" in v, v)
v = beh(nase, web=git(nase, "rev-parse", "HEAD"))
check("web odpovídá", "Web odpovídá hlavní verzi" in v, v)
v = beh(nase)
check("nedostupný web se nevydává za aktuální", "se nepodařilo zjistit" in v and "Web odpovídá" not in v, v)

for verze, text in (("0.0.1", "převzít novou verzi"), ("99.0.0", "projekt neaktualizuj")):
    with open(os.path.join(nase, ".skill_verze"), "w") as f:
        f.write(verze)
    v = beh(nase)
    check(f"projekt ze skillu {verze}", text in v, v)

mimo = os.path.join(TMP, "mimo")
git(TMP, "init", "-q", mimo)
check("--hook mlčí mimo rodokmen", beh(mimo, "--hook") == "")

git(nase, "remote", "set-url", "origin", os.path.join(TMP, "neexistuje.git"))
v = beh(nase)
check("bez spojení s GitHubem se netvrdí, že je vše sloučené", "NENÍ ověřená" in v and "Vše je sloučené" not in v, v)

print("neprošlo:", len(chyby))
sys.exit(1 if chyby else 0)
