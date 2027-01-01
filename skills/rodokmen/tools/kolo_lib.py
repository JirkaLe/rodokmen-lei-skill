"""Pomocné funkce pro zápis nálezů jednoho kola (vzor použití: tools/vzor_kola.py).

  add(...)     zápis + přepis + výřez + rámeček jedním voláním
  sheet(...)   kontrolní list: rámečky víc zápisů na jednom obrázku
  detaily(...) několik zvětšených detailů pod sebou (na ověření čtení)
  Os()         opravy v data/osoby.py; každá změna musí sedět přesně jednou, jinak se skript zastaví
  ed(...)      totéž pro ostatní textové soubory
  denik(...)   přidá řádek na konec data/research_log.md
"""
import json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
UUID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")


def r(*a):
    subprocess.run([sys.executable, "-I", *a], check=True, stdout=subprocess.DEVNULL)


def im(*a):
    """ImageMagick 7 (magick …), nebo 6 (convert, montage, identify), který bývá v cloudu."""
    if shutil.which("magick"):
        return ["magick", *a]
    return [*a] if a[0] in ("montage", "identify") else ["convert", *a]


def link(svazek, sn):
    """Odkaz na snímek v ARONu; id svazku se bere z url v data/svazky.json."""
    with open("data/svazky.json", encoding="utf-8") as h:
        m = UUID.search(json.load(h)[svazek]["url"])
    assert m, f"svazek {svazek} není z ARONu, zadej add(…, odkaz=…)"
    return subprocess.check_output([sys.executable, "-I", "tools/aron_img.py", m[0], "link", str(sn)],
                                   text=True).strip().splitlines()[-1]


def add(k, sv, sn, druh, datum, nazev, shr, orig, cs, img, c, b, odkaz=None):
    """k = klíč zápisu, sv = klíč svazku, img = stažený snímek; c = výřez, b = rámeček, obojí zlomky celé stránky"""
    os.makedirs("pracovni", exist_ok=True)
    x = "pracovni/_vstup.json"
    for f, v in (("zaznamy", dict(svazek=sv, snimek=sn, druh=druh, datum=datum, nazev=nazev, shrnuti=shr,
                                  odkaz=odkaz or link(sv, sn))),
                 ("prepisy", dict(orig=orig, cs=cs))):
        with open(x, "w", encoding="utf-8") as h:
            json.dump(v, h, ensure_ascii=False)
        r("tools/zapis.py", f, k, x)
    r("tools/vyrez.py", img, k, ",".join(map(str, c)))
    w, h = c[2] - c[0], c[3] - c[1]
    r("tools/ramecek.py", k, ",".join("%.3f" % v for v in
      ((b[0] - c[0]) / w, (b[1] - c[1]) / h, (b[2] - c[0]) / w, (b[3] - c[1]) / h)))


def sheet(klice, vystup):
    subprocess.run(im("montage", *[f"pracovni/ramecek_{k}.jpg" for k in klice],
                      "-tile", "3x", "-geometry", "640x+4+4", vystup), check=True)


def detaily(vystup, *casti):
    """casti = (soubor, x0, y0, x1, y1) se zlomky; složí je pod sebe, každý na šířku 1800 px"""
    tmp = []
    for i, (f, x0, y0, x1, y1) in enumerate(casti):
        w, h = map(int, subprocess.check_output(im("identify", "-format", "%w %h", f)).split())
        q = f"pracovni/_detail{i}.jpg"
        subprocess.run(im(f, "-crop", f"{int((x1 - x0) * w)}x{int((y1 - y0) * h)}+{int(x0 * w)}+{int(y0 * h)}",
                          "+repage", "-resize", "1800x", q), check=True)
        tmp.append(q)
    subprocess.run(im(*tmp, "-append", vystup), check=True)


class Os:
    p = "data/osoby.py"

    def __init__(s):
        with open(s.p, encoding="utf-8") as h:
            s.t = h.read()

    def seg(s, n, fn):
        m = re.search(r"^ %d: dict\(.*?(?=^ \d+: dict\(|^\}|^ *#|^$)" % n, s.t, re.S | re.M)
        assert m, n
        s.t = s.t[:m.start()] + fn(m.group(0)) + s.t[m.end():]

    def sub(s, n, *pp):
        """Náhrady (staré, nové) jen uvnitř osoby č. n."""
        def f(x):
            for a, c in pp:
                assert x.count(a) == 1, (n, x.count(a), a, x[:400])
                x = x.replace(a, c)
            return x
        s.seg(n, f)

    def one(s, a, b):
        assert s.t.count(a) == 1, a
        s.t = s.t.replace(a, b)

    def side(s, x):
        s.one("SIDE = [\n", "SIDE = [\n" + x + "\n")

    def save(s):
        with open(s.p, "w", encoding="utf-8", newline="\n") as h:
            h.write(s.t)


def ed(p, *z):
    with open(p, encoding="utf-8") as h:
        s = h.read()
    for a, b in z:
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    with open(p, "w", encoding="utf-8", newline="\n") as h:
        h.write(s)


def denik(radek):
    p = "data/research_log.md"
    with open(p, encoding="utf-8") as h:
        s = h.read().rstrip("\n")
    with open(p, "w", encoding="utf-8", newline="\n") as h:
        h.write(s + "\n" + radek + "\n")
