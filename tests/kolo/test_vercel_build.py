"""Test web/scripts/vercel-build.mjs a brány middleware.js na ukázkovém projektu.
Místo npm je náhrada: „data“ pustí skutečný export, „build“ jen založí dist/ (Astro se neinstaluje). Potřebuje Node.js.
Z kořene repozitáře: python3 -I tests/kolo/test_vercel_build.py
"""
import hashlib, json, os, re, subprocess, sys, tempfile

SKILL = os.path.abspath("skills/rodokmen")
TMP = tempfile.mkdtemp(prefix="vercel_")
PROJEKT = os.path.join(TMP, "p")
MW = os.path.join(PROJEKT, "middleware.js")
chyby = []


def check(nazev, ok, detail=""):
    print("[OK ]" if ok else "[CHYBA]", nazev)
    if not ok:
        chyby.append(nazev)
        print(detail)


subprocess.run([sys.executable, "-I", "-X", "utf8", SKILL + "/tools/novy_projekt.py", PROJEKT, "--ukazka"], check=True, capture_output=True)
os.mkdir(TMP + "/bin")
with open(TMP + "/bin/npm", "w") as f:
    f.write('#!/bin/sh\n[ "$1" = run ] || exit 9\ncase "$2" in\n'
            'data) shift 3; exec node scripts/data.mjs "$@";;\n'
            'build) mkdir -p dist && echo "<html>otazka</html>" > dist/prihlaseni.html;;\n*) exit 9;;\nesac\n')
os.chmod(TMP + "/bin/npm", 0o755)


def odpoved(text):
    p = PROJEKT + "/data/web.json"
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    d["prihlaseni"] = {"otazka": "Jak se jmenoval mlýn?", "odpoved": text} if text else {}
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


def sestav(**env):
    cisty = {k: v for k, v in os.environ.items() if not k.startswith("VERCEL")}
    r = subprocess.run(["node", "scripts/vercel-build.mjs"], cwd=PROJEKT + "/web", capture_output=True, text=True,
                       env={**cisty, "PATH": TMP + "/bin" + os.pathsep + os.environ["PATH"], **env})
    return r.returncode, r.stdout + r.stderr


def mw():
    with open(MW, encoding="utf-8") as f:
        return f.read()


odpoved("")
kod, v = sestav()
check("bez přihlašovací odpovědi se web nesestaví", kod != 0 and not os.path.exists(MW), v)

odpoved("Kučerův")
kod, v = sestav(VERCEL="1", VERCEL_GIT_COMMIT_SHA="a" * 40)
check("na Vercelu bez uloženého middleware.js sestavení skončí chybou", kod != 0 and "uložte ho do gitu" in v, v)
kod, v = sestav(VERCEL="1", VERCEL_GIT_COMMIT_SHA="a" * 40)
with open(PROJEKT + "/web/dist/prihlaseni.html") as f:
    login = f.read()
check("s uloženým projde a zapíše otisk verze", kod == 0 and re.search(r"<!-- verze a{40} -->", login), v + login)

stary = mw()
odpoved("jiná odpověď")
kod, v = sestav(VERCEL="1")
check("změněná odpověď: na Vercelu chyba, brána se přepíše", kod != 0 and mw() != stary, v)
check("odpověď ani její text v bráně není", "jiná odpověď" not in mw() and "{{HASH}}" not in mw())

otisk = re.search(r"const HASH = '([0-9a-f]{64})'", mw())[1]
check("otisk odpovídá odpovědi", otisk in {hashlib.sha256(("rodokmen:" + x).encode()).hexdigest()
                                          for x in ("jiná odpověď", "jina odpoved", "jinaodpoved")}, otisk)
with open(TMP + "/zkouska.mjs", "w") as f:
    f.write("""
import brana, { config } from %s;
let login = 200;
globalThis.fetch = async u => new Response('OTAZKA ' + new URL(u).pathname, { status: login });
const zkus = async cookie => {
  const r = await brana(new Request('https://rodokmen.example/pribehy/', { headers: cookie ? { cookie } : {} }));
  return r ? [r.status, await r.text(), r.headers.get('x-robots-tag'), r.headers.get('cache-control')] : 'dal';
};
const v = { bez: await zkus(), spatny: await zkus('rodokmen=' + '0'.repeat(64)), cast: await zkus('xrodokmen=%s'),
            dobry: await zkus('a=1; rodokmen=%s') };
login = 302; v.presmerovani = await zkus();
const re = new RegExp('^' + config.matcher + '$');
v.hlida = ['/', '/img/x.jpg', '/data/web.json', '/prihlaseni.html'].map(c => re.test(c));
console.log(JSON.stringify(v));
""" % (json.dumps("file://" + TMP + "/brana.mjs"), otisk, otisk))
with open(TMP + "/brana.mjs", "w", encoding="utf-8") as f:
    f.write(mw())
r = subprocess.run(["node", TMP + "/zkouska.mjs"], capture_output=True, text=True)
b = json.loads(r.stdout) if r.returncode == 0 else {}
odmitnuto = [401, "OTAZKA /prihlaseni.html", "noindex, nofollow", "no-store"]
check("brána: bez přihlášení, se špatným i podobně pojmenovaným cookie 401",
      b and all(b[k] == odmitnuto for k in ("bez", "spatny", "cast")), r.stdout + r.stderr)
check("brána: správná odpověď pustí dál", b and b["dobry"] == "dal", b)
check("brána: cizí přesměrování nepošle dál, zůstane 401", b and b["presmerovani"][0] == 401 and "hlavní adrese" in b["presmerovani"][1], b)
check("brána hlídá vše kromě přihlašovací stránky", b and b["hlida"] == [True, True, True, False], b)
sys.exit(1 if chyby else 0)
