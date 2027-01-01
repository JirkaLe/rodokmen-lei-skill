"""Test kramerius_kraj.py, mzk.py, mzk_text.py a mzk_vyrez.py bez sítě (odpovědi knihoven jsou podvržené).
Potřebuje Pillow. Z kořene repozitáře: python3 -I tests/nastroje/test_kramerius_kraj_mzk.py
"""
import contextlib, io, json, os, runpy, sys, tempfile, time, urllib.error, urllib.parse, urllib.request

TOOLS = os.path.abspath("skills/rodokmen/tools")
TMP = tempfile.mkdtemp(prefix="mzk_")
os.environ["SLUSNE_STAV"] = TMP + "/stav"   # brzda nesmí sahat na skutečný stav
os.environ.pop("KRAMERIUS", None)
chyby = []


def check(nazev, ok, detail=""):
    print("[OK ]" if ok else "[CHYBA]", nazev)
    if not ok:
        chyby.append(nazev)
        print(detail)


def spust(nastroj, odpoved, *argv):
    """(výstup, adresy, chyba); odpoved(adresa) → bajty nebo výjimka"""
    adresy = []

    def urlopen(u, timeout=None):
        u = u if isinstance(u, str) else u.full_url
        adresy.append(u)
        t = odpoved(u)
        if isinstance(t, Exception):
            raise t
        return io.BytesIO(t if isinstance(t, bytes) else json.dumps(t).encode())

    zpet = sys.argv, urllib.request.urlopen, time.sleep
    sys.argv, urllib.request.urlopen, time.sleep = [nastroj, *argv], urlopen, lambda s: None
    out, chyba = io.StringIO(), None
    try:
        with contextlib.redirect_stdout(out):
            runpy.run_path(os.path.join(TOOLS, nastroj), run_name="__main__")
    except SystemExit as e:
        chyba = str(e.code)
    except Exception as e:  # noqa: BLE001
        chyba = repr(e)
    finally:
        sys.argv, urllib.request.urlopen, time.sleep = zpet
    return out.getvalue(), adresy, chyba


def par(u):
    return urllib.parse.parse_qs(urllib.parse.urlparse(u).query)


def strana(i, **k):
    return {"pid": f"uuid:{i}", "root.title": "Noviny", "date.str": "1907", "page.number": "3", "title.search": "3", "accessibility": "public", **k}


# kramerius_kraj.py
nalez = {"response": {"numFound": 12, "docs": [strana(1)]}, "highlighting": {"uuid:1": {"text_ocr": ["mlynář <em>Novák</em>\n z Holic"]}}}
v, a, ch = spust("kramerius_kraj.py", lambda u: nalez, "cbvk", '"Novák" AND Holice', "--od", "1900", "--do", "1948", "--pocet", "5")
p = par(a[0])
check("kramerius_kraj: dotaz, roky a počet", ch is None and a[0].startswith("https://kramerius.cbvk.cz/") and p["rows"] == ["5"]
      and p["q"] == ['text_ocr:("Novák" AND Holice)'] and p["fq"] == ["model:page", "date_range_start.year:[1900 TO 1948]"], (a, ch))
check("kramerius_kraj: výpis s úryvkem", "12 stran" in v and "mlynář *Novák* z Holic" in v and "uuid:1" in v, v)
v, a, ch = spust("kramerius_kraj.py", lambda u: urllib.error.URLError("nejde") if "Prvn" in u else nalez, "mzk", "Prvni", "Druhy")
check("kramerius_kraj: výpadek se nevydává za nula nálezů, další dotaz proběhne",
      ch is None and "Prvni: knihovna neodpověděla" in v and "Druhy: 12 stran" in v, (v, ch))
v, a, ch = spust("kramerius_kraj.py", lambda u: nalez, "neznama", "Novák")
check("kramerius_kraj: neznámá knihovna vypíše použití a nic nehledá", not a and ch and "Použití" in ch, (a, ch))

# mzk.py
v, a, ch = spust("mzk.py", lambda u: nalez, "text_ocr:Novák OR text_ocr:Nováka")
check("mzk: dotaz v závorce, jen strany", ch is None and par(a[0])["q"] == ["(text_ocr:Novák OR text_ocr:Nováka) AND model:page"]
      and "-> 12" in v and "*Novák*" in v, (a, v, ch))

# mzk_text.py: 150 stran ve dvou dávkách, jedna strana se nestáhne
TEXTY = {"5": "x " * 50 + "Jan Novák, mlynář v Holicích", "6": "Novák " + "y " * 500 + "Holice", "7": None}


def knihovna(u):
    if "/search?" in u:
        q = par(u)
        od, kolik = int(q["start"][0]), int(q["rows"][0])
        return {"response": {"numFound": 150, "docs": [strana(i) for i in range(od, min(150, od + kolik))]}}
    i = u.split("uuid:")[1].split("/")[0]
    t = TEXTY.get(i, "nic")
    return OSError("nejde") if t is None else t.encode()


ulozene = TMP + "/strany"
v, a, ch = spust("mzk_text.py", knihovna, ulozene, "Nov[aá]k", "Holic", "text_ocr:Novák")
hledani = [par(u) for u in a if "/search?" in u]
check("mzk_text: stáhne všechny dávky", ch is None and [(h["start"][0], h["rows"][0]) for h in hledani] == [("0", "100"), ("100", "100")]
      and "nalezeno 150 | staženo 150" in v, (hledani, v[:300], ch))
check("mzk_text: vypíše jen jméno, které má místo nablízku", "| 5\n" in v and "| 6\n" not in v, v)
check("mzk_text: nestažená strana se přizná", "CHYBA uuid:7" in v and "chyb při stahování: 1" in v, v)
v, a, ch = spust("mzk_text.py", knihovna, ulozene, "Nov[aá]k", "Holic", "text_ocr:Novák")
check("mzk_text: podruhé stahuje jen to, co chybí", {u.split("uuid:")[1].split("/")[0] for u in a if "uuid:" in u} == {"7"} and "| 5\n" in v, a)
v, a, ch = spust("mzk_text.py", knihovna, ulozene, "Nov[aá]k", "Holic", "text_ocr:Novák", "20", "40")
h = par(a[0])
check("mzk_text: navázání od 40. strany", h["start"] == ["40"] and h["rows"] == ["20"] and "staženo 20" in v, (h, v))

# mzk_vyrez.py: ALTO má poloviční rozměry než obrázek
from PIL import Image  # noqa: E402
b = io.BytesIO()
Image.new("L", (2000, 3000), 200).save(b, "PNG")
ALTO = ('<alto><Page WIDTH="1000" HEIGHT="1500"><TextLine HPOS="100" VPOS="200" WIDTH="300" HEIGHT="20"><String CONTENT="jiný"/></TextLine>'
        '<TextLine HPOS="100" VPOS="400" WIDTH="300" HEIGHT="20"><String CONTENT="Jan"/><String CONTENT="Novák"/></TextLine></Page></alto>')
v, a, ch = spust("mzk_vyrez.py", lambda u: ALTO.encode() if u.endswith("/ocr/alto") else b.getvalue(), "abc", "Jan Novák", TMP + "/vyrez", "100", "300")
velikost = None
if os.path.exists(TMP + "/vyrez_0.png"):
    with Image.open(TMP + "/vyrez_0.png") as im:
        velikost = im.size
check("mzk_vyrez: jediný výřez, přepočtený z ALTO na obrázek", ch is None and velikost == (750, 400)
      and not os.path.exists(TMP + "/vyrez_1.png"), (v, velikost, ch))
sys.exit(1 if chyby else 0)
