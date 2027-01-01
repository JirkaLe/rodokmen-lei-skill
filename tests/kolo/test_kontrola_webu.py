"""Test skills/kolo/kontrola_webu.py: pozná veřejný web, starou verzi i prázdné nasazení. Web je podvržený.
Z kořene repozitáře: python3 -I tests/kolo/test_kontrola_webu.py
"""
import contextlib, email.message, io, json, os, runpy, subprocess, sys, tempfile, time, traceback, urllib.error, urllib.parse, urllib.request

SKRIPT = os.path.abspath("skills/kolo/kontrola_webu.py")
TMP = tempfile.mkdtemp(prefix="kontrola_webu_")
PROJEKT = os.path.join(TMP, "p")
os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
                  GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
chyby = []


def git(*a, cwd=PROJEKT):
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def zaznamy(d):
    with open(os.path.join(PROJEKT, "data", "zaznamy.json"), "w") as f:
        json.dump(d, f)


git("init", "-q", "--bare", "-b", "main", TMP + "/o.git", cwd=TMP)
git("clone", "-q", TMP + "/o.git", PROJEKT, cwd=TMP)
os.makedirs(PROJEKT + "/data"); os.makedirs(PROJEKT + "/.rodokmen"); os.makedirs(PROJEKT + "/vyrezy")
with open(PROJEKT + "/.rodokmen/adresa_webu.txt", "w") as f:
    f.write("rodokmen.example\n")
open(PROJEKT + "/vyrezy/holice_krest.jpg", "w").close()
zaznamy([{"klic": "holice_krest"}, {"klic": "bez_vyrezu"}])
git("add", "-A"); git("commit", "-qm", "kolo"); git("push", "-q", "origin", "HEAD:main")
HLAVNI = git("rev-parse", "HEAD")


def beh(verze=HLAVNI, kody=None, robots="noindex, nofollow", nabehne=0):
    """(hláška nebo None, výpis, dotazy); nabehne = kolikátý dotaz na verzi už vrátí správnou"""
    dotazy = []

    def urlopen(url, timeout=None):
        cesta = urllib.parse.urlparse(url).path
        dotazy.append(cesta)
        if cesta == "/prihlaseni.html":
            v = verze if dotazy.count(cesta) > nabehne else "0" * 40
            r = io.BytesIO(f"<html><!-- verze {v} -->".encode())
            r.status, r.headers = 200, {}
            return r
        h = email.message.Message()
        if robots:
            h["x-robots-tag"] = robots
        kod = (kody or {}).get(cesta, 401)
        if kod == 200:
            r = io.BytesIO(b"obsah")
            r.status, r.headers = 200, h
            return r
        raise urllib.error.HTTPError(url, kod, "", h, io.BytesIO(b""))

    zpet = os.getcwd(), sys.argv, urllib.request.urlopen, time.sleep
    out, konec = io.StringIO(), None
    try:
        os.chdir(PROJEKT)
        sys.argv, urllib.request.urlopen, time.sleep = [SKRIPT, "1" if nabehne else "0"], urlopen, lambda s: None
        with contextlib.redirect_stdout(out):
            runpy.run_path(SKRIPT, run_name="__main__")
    except SystemExit as e:
        konec = str(e.code)
    except Exception:  # noqa: BLE001
        konec = "PÁD " + traceback.format_exc()
    finally:
        os.chdir(zpet[0])
        sys.argv, urllib.request.urlopen, time.sleep = zpet[1:]
    return konec, out.getvalue(), dotazy


def check(nazev, ok, detail=""):
    print("[OK ]" if ok else "[CHYBA]", nazev)
    if not ok:
        chyby.append(nazev)
        print(detail)


r = beh()
check("správná verze za přihlášením projde", r[0] is None and "za přihlášením" in r[1] and "/img/holice_krest.jpg" in r[2], r)
r = beh(nabehne=2)
check("počká, až nová verze naběhne", r[0] is None and r[2].count("/prihlaseni.html") == 3, r)
r = beh(verze="1" * 40)
check("stará verze je chyba", r[0] and "běží 11111111" in r[0], r)
for cesta in ("/", "/img/holice_krest.jpg", "/data/web.json"):
    r = beh(kody={cesta: 200})
    check(f"veřejné {cesta} je chyba", r[0] and "obsah je veřejný" in r[0] and not r[0].startswith("PÁD"), r)
r = beh(kody={"/": 404})
check("prázdné nasazení je chyba", r[0] and "prázdné nebo špatné nasazení" in r[0], r)
r = beh(robots="")
check("chybějící zákaz indexování je chyba", r[0] and "zákaz indexování" in r[0], r)
zaznamy([])
r = beh()
check("nový projekt bez zápisů nespadne", r[0] is None, r)
r = beh(kody={"/": 200})
check("nový projekt bez zápisů: veřejný web se pozná", r[0] and "obsah je veřejný" in r[0], r)
sys.exit(1 if chyby else 0)
