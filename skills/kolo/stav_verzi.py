#!/usr/bin/env python3
"""Zjistí, jestli je tahle složka aktuální a jestli někde neleží nesloučená práce.

Použití (z kořene projektu):
  stav_verzi.py            jen zjistí stav
  stav_verzi.py --srovnej  navíc posune složku na origin/main, když v ní není nic vlastního (jen ff, nic nepřepíše)

Spouští se samo na začátku každé konverzace (hooks/hooks.json pluginu, volba --hook). Nic nemaže a nic neodesílá.
  --hook   mlčí všude, kde není projekt rodokmenu, a v projektu, který má ještě vlastní kopii kola (spouští si ji sám)
Adresa webu a seznam vyřízených větví jsou v projektu: .rodokmen/adresa_webu.txt a .rodokmen/vyrizene.txt.
"""
import hashlib, json, os, re, shutil, subprocess, sys, time, urllib.error, urllib.request

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

TADY = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(os.path.dirname(TADY), "rodokmen")
PROJEKT = ".rodokmen"   # údaje kola v projektu, od kořene (main() do něj přejde)


def git(*args, cwd=None, limit=60):
    """(povedlo se, výstup)"""
    try:
        r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, timeout=limit,
                           env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    except (subprocess.TimeoutExpired, OSError) as e:
        return False, str(e)
    text = (r.stdout if r.returncode == 0 else r.stderr).decode("utf-8", "replace")
    return r.returncode == 0, text.strip()


def vyrizene():
    """Otisky větví a rozdílů, které už někdo posoudil a nic z nich nechybí (vyrizene.txt)."""
    try:
        with open(os.path.join(PROJEKT, "vyrizene.txt"), encoding="utf-8") as f:
            return {r.split()[0] for r in f if r.strip() and not r.startswith("#")}
    except OSError:
        return set()


def verze_webu():
    """Zkratka commitu, ze kterého je web na adrese z adresa_webu.txt, nebo důvod, proč ji neznáme."""
    try:
        with open(os.path.join(PROJEKT, "adresa_webu.txt"), encoding="utf-8") as f:
            adresa = f.read().strip()
    except OSError:
        adresa = ""
    if not adresa:
        return None, None
    try:
        with urllib.request.urlopen(f"https://{adresa}/prihlaseni.html?t={int(time.time())}", timeout=10) as r:
            m = re.search(r"<!-- verze ([0-9a-f]{40}) -->", r.read().decode("utf-8", "replace"))
            return adresa, m.group(1) if m else None
    except (urllib.error.URLError, OSError):
        return adresa, None


def verze_skillu():
    """Úkol, když projekt vznikl ze starší (nebo novější) verze skillu, než je tahle; jinak None."""
    def cti(p):
        try:
            with open(p, encoding="utf-8") as f:
                t = f.read().strip()
        except OSError:
            return None
        return tuple(map(int, t.split("."))) if re.fullmatch(r"\d+\.\d+\.\d+", t) else None
    skill, projekt = cti(os.path.join(SKILL, "VERZE")), cti(".skill_verze")
    if not skill or not projekt or skill == projekt:
        return None
    s, p = (".".join(map(str, v)) for v in (skill, projekt))
    if projekt > skill:
        return f"Projekt je z novější verze skillu ({p}), než je tady načtená ({s}) → projekt neaktualizuj, restartuj sezení."
    return (f"Projekt je ze skillu {p}, načtený je {s} → převzít novou verzi: "
            f"python3 -I {os.path.join(SKILL, 'tools', 'novy_projekt.py')} . (SKILL.md, krok 1)")


def otevrene_zadosti():
    """Otevřené PR přes REST; `gh pr list` používá GraphQL a ten cloudová sezení odmítají (403). None = nezjištěno."""
    m = re.search(r"([^/:]+/[^/:]+?)(?:\.git)?/?$", git("remote", "get-url", "origin")[1])
    if not m or not shutil.which("gh"):
        return None
    try:
        r = subprocess.run(["gh", "api", f"repos/{m.group(1)}/pulls?state=open&per_page=100"],
                           capture_output=True, text=True, timeout=20)
        seznam = json.loads(r.stdout) if r.returncode == 0 else None
        return seznam if isinstance(seznam, list) else None
    except (subprocess.TimeoutExpired, ValueError, OSError):
        return None


def main():
    ok, koren = git("rev-parse", "--show-toplevel")
    if not ok:
        return
    os.chdir(koren)
    if "--hook" in sys.argv:
        if not (os.path.exists("data/STAV.md") and os.path.exists(".skill_verze")):
            return
        if os.path.exists(".claude/skills/kolo/stav_verzi.py"):
            return
    if not git("remote", "get-url", "origin")[0]:
        print("Projekt rodokmenu není napojený na GitHub, verze neporovnávám (skill kolo, Nový projekt).")
        return
    ukoly = []

    ok, chyba = git("fetch", "--quiet", "--prune", "origin")
    if not ok:
        ukoly.append(f"Nepodařilo se stáhnout stav z GitHubu ({chyba[-160:]}). Verze NENÍ ověřená, zkus `git fetch origin`.")

    # V cloudu se stahuje jen kus historie. Bez celé by i dávno sloučené větve vypadaly jako nesloučené.
    if git("rev-parse", "--is-shallow-repository")[1] == "true":
        ok, chyba = git("fetch", "--quiet", "--unshallow", "origin", limit=300)
        if not ok:
            ukoly.append(f"Nepodařilo se stáhnout celou historii ({chyba[-160:]}). Seznam nesloučených větví nemusí platit.")

    _, vetev = git("branch", "--show-current")
    _, zmeny = git("status", "--porcelain")
    _, pocty = git("rev-list", "--left-right", "--count", "HEAD...origin/main")
    napred, pozadu = (int(x) for x in pocty.split()) if re.match(r"^\d+\s+\d+$", pocty) else (0, 0)
    if pozadu and not napred and not zmeny and "--srovnej" in sys.argv:
        ok, chyba = git("merge", "--ff-only", "origin/main")
        if ok:
            print(f"Složka byla o {pozadu} uložení pozadu, srovnána s hlavní verzí. Soubory přečtené dřív načti znovu.")
            pozadu = 0
        else:
            ukoly.append(f"Složku se nepodařilo srovnat s hlavní verzí: {chyba[-200:]}")
    if pozadu:
        ukoly.append(f"Tahle složka je o {pozadu} uložení pozadu za hlavní verzí → `git merge origin/main` PŘED prací.")
    if napred:
        ukoly.append(f"Tahle větev má {napred} uložení, která nejsou v hlavní verzi → sloučit.")
    if zmeny:
        ukoly.append(f"V téhle složce je {len(zmeny.splitlines())} neuložených souborů → prohlédnout, uložit a sloučit.")

    hotove = vyrizene()  # až po srovnání, seznam se jím mohl změnit

    # ostatní pracovní složky na tomhle počítači
    _, seznam = git("worktree", "list", "--porcelain")
    for w in re.findall(r"^worktree (.+)$", seznam, re.M):
        if os.path.realpath(w) == os.path.realpath(koren) or not os.path.isdir(w):
            continue
        _, z = git("status", "--porcelain", cwd=w)
        if not z:
            continue
        _, rozdil = git("diff", "HEAD", cwd=w)
        otisk = hashlib.sha1((z + "\n" + rozdil).encode()).hexdigest()[:12]
        if otisk in hotove:
            continue
        # jména zvlášť přes -z: ve výpisu výš git diakritiku přepisuje a první řádek je oříznutý
        jmena = [j for a in (("diff", "--name-only", "-z", "HEAD"), ("ls-files", "-o", "--exclude-standard", "-z"))
                 for j in git(*a, cwd=w)[1].split("\0") if j]
        casy = [os.path.getmtime(p) for j in jmena if os.path.exists(p := os.path.join(w, j))]
        stari = f", naposledy změněno před {(time.time() - max(casy)) / 3600:.0f} h" if casy else ""
        ukoly.append(f"Neuložená práce v jiné složce: {w} ({len(z.splitlines())} souborů{stari}, otisk {otisk}).")

    # větve s prací, která není v main (místní i na GitHubu, stejný commit jen jednou)
    _, vetve = git("for-each-ref", "--no-merged=origin/main", "--sort=-committerdate",
                   "--format=%(objectname:short=12)%09%(refname:short)%09%(committerdate:short)%09%(subject)",
                   "refs/heads", "refs/remotes/origin")
    videno = set()
    for r in filter(None, vetve.splitlines()):
        sha, jmeno, datum, popis = r.split("\t", 3)
        if sha in videno or sha in hotove or jmeno in (vetev, "origin/" + vetev):
            continue
        videno.add(sha)
        ukoly.append(f"Nesloučená větev {jmeno} ({datum}, {sha}): {popis[:110]}")

    zadosti = otevrene_zadosti()
    for p in zadosti or []:
        ukoly.append(f"Otevřená žádost o sloučení č. {p['number']} ({p['head']['ref']}): {p['title'][:110]}")
    if zadosti is None:
        print("Otevřené žádosti o sloučení se nepodařilo zjistit, ověř je jinak (nesloučené větve kontroluji zvlášť).")

    if u := verze_skillu():
        ukoly.append(u)

    _, hlavni = git("rev-parse", "origin/main")
    adresa, web = verze_webu()
    if adresa is None:
        print("Adresa webu není v .rodokmen/adresa_webu.txt, web nekontroluji.")
    elif web is None:
        print(f"Verzi webu {adresa} se nepodařilo zjistit.")
    elif web != hlavni:
        ukoly.append(f"Web {adresa} běží z verze {web[:8]}, hlavní verze je {hlavni[:8]} → web není aktuální "
                     "(těsně po sloučení počkej na sestavení).")

    _, posledni = git("log", "-1", "--format=%h %cd %s", "--date=format:%d. %m. %H:%M", "origin/main")
    print(f"Hlavní verze: {posledni}")
    if ukoly:
        print(f"K VYŘEŠENÍ PŘED PRACÍ (postup: skill kolo, {os.path.join(TADY, 'SKILL.md')}):")
        for u in ukoly:
            print(" -", u)
    else:
        print("Vše je sloučené a složka je aktuální." + (" Web odpovídá hlavní verzi." if web else ""))


try:
    main()
except Exception as e:  # noqa: BLE001 – kontrola při startu nesmí zablokovat konverzaci
    print(f"Kontrola verzí selhala ({e}). Ověř ručně: git fetch origin && git status -sb")
