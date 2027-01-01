#!/usr/bin/env python3
"""Kramerius Národní knihovny: hledání v textu starých novin, adresářů a úředních seznamů, text a snímek strany.

Použití:
  kramerius.py '<dotaz>' [počet] [--verejna] -> nálezy: datum | titul | strana | id | dostupnost + úryvek
       např. kramerius.py 'text_ocr:Holic* AND root_title:Šumavan' 50
             kramerius.py 'text_ocr:"Jan Novák" AND datum_begin:[1860 TO 1920]'
  kramerius.py text <id>                -> strojově přečtený text celé strany
  kramerius.py snimek <id> <soubor.jpg> -> snímek strany v plném rozlišení (dál tools/vyrez.py)
Veřejné jsou zhruba tisky do roku 1914 až 1919, u novějších („private“) jde vidět jen úryvek.
Strojový text komolí jména, každý nález ověř na snímku. Odkaz na stranu: https://kramerius5.nkp.cz/uuid/<id>
"""
import json, re, sys, urllib.error, urllib.parse, urllib.request
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import slusne  # noqa: E402 – brzda proti zablokování archivem (tools/slusne.py)
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

API = "https://kramerius5.nkp.cz/search/api/v5.0"


def get(url):
    try:
        with urllib.request.urlopen(url, timeout=90) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            sys.exit("Strana není veřejná (chrání ji autorské právo), jde vidět jen v knihovně.")
        sys.exit(f"Kramerius odmítl požadavek ({e.code}). U hledání zkontroluj zápis dotazu: {url}")
    except OSError as e:
        sys.exit(f"Kramerius neodpovídá: {e}")


def strana(pid, proud):
    pid = pid.strip().rsplit("uuid:", 1)[-1]
    if not re.fullmatch(r"[0-9a-f-]{36}", pid):
        sys.exit(f"„{pid}“ není id strany (má tvar uuid:xxxxxxxx-xxxx-…).")
    return get(f"{API}/item/uuid:{pid}/streams/{proud}")


def hledej(dotaz, pocet, verejna=False):
    p = {"q": f"({dotaz}) AND fedora.model:page" + (" AND dostupnost:public" if verejna else ""), "fl": "PID,root_title,root_pid,datum_str,details,dostupnost",
         "rows": pocet, "wt": "json", "hl": "true", "hl.fl": "text_ocr", "hl.fragsize": "250"}
    d = json.loads(get(f"{API}/search?" + urllib.parse.urlencode(p)))
    print("found", d["response"]["numFound"])
    hl = d.get("highlighting", {})
    for x in d["response"]["docs"]:
        h = " | ".join(hl.get(x["PID"], {}).get("text_ocr", []))[:400].replace("\n", " ")
        print("-", x.get("datum_str"), "|", str(x.get("root_title"))[:60], "|", x.get("details"), "|", x["PID"], "|",
              "public" if x.get("dostupnost") == "public" else f"NEVEŘEJNÉ ({x.get('dostupnost')})")
        if h:
            print("   ", h)


def main():
    a = [x for x in sys.argv[1:] if x != "--verejna"]
    verejna = "--verejna" in sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        sys.exit(__doc__)
    if any(x.startswith("--") for x in a):   # překlep ve volbě nesmí tiše hledat jinak
        sys.exit(__doc__)
    if a[0] == "text" and len(a) == 2:
        t = strana(a[1], "TEXT_OCR")
        print(t.decode("utf-16" if t[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8", "replace"))
    elif a[0] == "snimek" and len(a) == 3:
        data = strana(a[1], "IMG_FULL")
        if data[:2] != b"\xff\xd8":
            sys.exit("Kramerius nevrátil obrázek JPEG, nic se neuložilo.")
        with open(a[2], "wb") as f:
            f.write(data)
        print("uloženo:", a[2])
    else:
        if len(a) > 2 or (len(a) == 2 and not a[1].isdigit()):   # překlep nesmí tiše hledat jinak
            sys.exit(__doc__)
        hledej(a[0], a[1] if len(a) > 1 else "30", verejna)


if __name__ == "__main__":
    main()
