#!/usr/bin/env python3
"""Počká, až na webu poběží verze shodná s origin/main, a ověří, že je web za přihlášením.

Použití (z kořene projektu):  kontrola_webu.py [minut]      (výchozí čekání 12 minut)
Nepotřebuje přihlášení k Vercelu: verzi čte z přihlašovací stránky, kam ji zapisuje web/scripts/vercel-build.mjs.
Návratový kód: 0 v pořádku, 1 chyba (web nemá novou verzi, nebo není chráněný).
"""
import json, os, re, subprocess, sys, time, urllib.error, urllib.request

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ADRESA = ""   # doplní main() z .rodokmen/adresa_webu.txt v projektu


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit(f"CHYBA: git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


def stahni(cesta):
    """(kód, tělo, x-robots-tag) jako nepřihlášený návštěvník; kód 0 = web neodpověděl."""
    try:
        with urllib.request.urlopen(f"https://{ADRESA}{cesta}", timeout=20) as r:
            return r.status, r.read().decode("utf-8", "replace"), r.headers.get("x-robots-tag") or ""
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace"), e.headers.get("x-robots-tag") or ""
    except (urllib.error.URLError, OSError) as e:
        return 0, str(e), ""


def main():
    global ADRESA
    os.chdir(git("rev-parse", "--show-toplevel"))
    try:
        with open(".rodokmen/adresa_webu.txt", encoding="utf-8") as f:
            ADRESA = f.read().strip()
    except OSError:
        pass
    if not ADRESA:
        sys.exit("CHYBA: chybí adresa webu v .rodokmen/adresa_webu.txt (jeden řádek, např. nazev.vercel.app).")
    git("fetch", "--quiet", "origin")
    cil = git("rev-parse", "origin/main")
    konec = time.time() + 60 * float(sys.argv[1] if len(sys.argv) > 1 else 12)
    while True:
        kod, telo, _ = stahni(f"/prihlaseni.html?t={int(time.time())}")
        m = re.search(r"<!-- verze ([0-9a-f]{40}) -->", telo)
        bezi = m.group(1) if m else None
        if bezi == cil:
            break
        if time.time() > konec:
            sys.exit(f"CHYBA: na https://{ADRESA} běží {bezi[:8] if bezi else f'neznámá verze (kód {kod})'}, čekáno {cil[:8]}.\n"
                     "Zjisti stav sestavení: gh api repos/{owner}/{repo}/commits/main/status (kontext „Vercel“).")
        time.sleep(15)

    with open("data/zaznamy.json", encoding="utf-8") as f:
        klice = [z["klic"] for z in json.load(f)]
    obrazek = next((k for k in reversed(klice) if os.path.exists(f"vyrezy/{k}.jpg")), "zadny")  # 401 má přijít i na neexistující
    chyby = []
    for cesta in ("/", "/pribehy/", f"/img/{obrazek}.jpg", "/pagefind/pagefind-entry.json", "/data/web.json"):
        kod, _, robots = stahni(cesta)
        if kod != 401:
            vyklad = {200: " – CHYBÍ PŘIHLÁŠENÍ, obsah je veřejný!", 404: " – prázdné nebo špatné nasazení"}.get(kod, "")
            chyby.append(f"{cesta} vrací {kod} místo 401{vyklad}")
        elif "noindex" not in robots:
            chyby.append(f"{cesta}: chybí zákaz indexování vyhledávači")
    if chyby:
        sys.exit("CHYBY NA WEBU:\n  " + "\n  ".join(chyby))
    print(f"Na https://{ADRESA} běží hlavní verze {cil[:8]} ({git('log', '-1', '--format=%s', 'origin/main')[:80]}), web je za přihlášením.")


main()
