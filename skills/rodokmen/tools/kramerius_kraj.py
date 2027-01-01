#!/usr/bin/env python3
"""Fulltext v krajských knihovnách se systémem Kramerius (rozhraní v7): místní noviny, knihy, almanachy.

Použití (z kořene projektu):
  kramerius_kraj.py <cbvk|svkpk|mzk> <dotaz> [dotaz ...] [--od ROK] [--do ROK] [--pocet N]
Dotaz: jedno slovo, "přesné spojení", nebo výraz s AND/OR/NOT; hledá se v textu stran (text_ocr).
  Příklad: kramerius_kraj.py cbvk '"Novák" AND Holice' --do 1948
Skloňuj (Novák, Nováka, Novákovi) – knihovna tvary sama nespojuje. Vypisuje jen úryvky, které knihovna sama nabízí.
"""
import json, re, sys, time, urllib.error, urllib.parse, urllib.request
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import slusne  # noqa: E402 – brzda proti zablokování archivem (tools/slusne.py)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

SERVERY = {"cbvk": "https://kramerius.cbvk.cz", "svkpk": "https://kramerius.svkpk.cz", "mzk": "https://api.kramerius.mzk.cz"}


def hledej(knihovna, dotaz, od=None, do=None, pocet=10):
    fq = ["model:page"]
    if od or do:
        fq.append(f"date_range_start.year:[{od or '*'} TO {do or '*'}]")
    par = [("q", f"text_ocr:({dotaz})"), ("rows", pocet), ("hl", "true"), ("hl.fl", "text_ocr"), ("hl.fragsize", 120),
           ("hl.snippets", 2), ("fl", "pid,root.title,date.str,page.number,accessibility")] + [("fq", f) for f in fq]
    url = SERVERY[knihovna] + "/search/api/client/v7.0/search?" + urllib.parse.urlencode(par)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (rodokmen)"}), timeout=20) as r:
        return json.load(r)


def main():
    a, vol = sys.argv[1:], {}
    for k in ("--od", "--do", "--pocet"):
        if k in a:
            i = a.index(k)
            if i + 1 >= len(a) or not a[i + 1].isdigit():
                sys.exit(__doc__)
            vol[k[2:]] = int(a[i + 1])
            del a[i:i + 2]
    if len(a) < 2 or a[0] not in SERVERY:
        sys.exit(__doc__)
    for dotaz in a[1:]:
        try:
            j = hledej(a[0], dotaz, **vol)
        except (OSError, ValueError) as e:
            print(f"## {dotaz}: knihovna neodpověděla ({e})")
            continue
        print(f"## {dotaz}: {j['response']['numFound']} stran")
        for d in j["response"]["docs"]:
            uryvky = j.get("highlighting", {}).get(d["pid"], {}).get("text_ocr", [])
            print(f"- {d.get('root.title')} | {d.get('date.str')} | s. {d.get('page.number')} | {d.get('accessibility')} | {d['pid']}")
            for u in uryvky:
                print("    " + re.sub(r"\s+", " ", re.sub(r"</?[^>]+>", "*", u)))
        time.sleep(0.5)


if __name__ == "__main__":
    main()
