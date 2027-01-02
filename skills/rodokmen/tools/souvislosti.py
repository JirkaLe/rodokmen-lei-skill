#!/usr/bin/env python3
"""Souvislosti mezi předky: nemožná data, nejslabší články rodokmenu a doklady vztahů. Volá ho kontrola.py, jde spustit i sám.

Použití (z kořene projektu): python3 -I tools/souvislosti.py [složka projektu]

Nemožná data: rodič příliš mladý nebo starý, dítě po smrti rodiče, sňatek v dětství nebo po smrti, úmrtí před narozením,
věk přes 110 let. Hlásí jen to, co nesedí při každém výkladu nepřesného data („asi“ = ± 10 let; „před“, „po“ a „mezi“ vynechá).

Nejslabší články: krok „toto dítě patří těmto rodičům“ je nejistý, když je rodič prob nebo mh, od pradědečků dál i fam,
nebo má vazba="prob" (osoba doložená, vztah k dítěti ne). Řadí je podle toho, kolik známých předků za krokem stojí.

Doklady (formát reference/data.md): předci bez zápisu, který je spojuje s dítětem, nevyřešené rozpory (proti), zápisy bez
druhého čtení (cteni) a vyloučení kandidáti (data/vylouceni.json), kteří se do rodokmenu vrátili.
"""
import calendar, datetime, json, os, re, sys

ASI = re.compile(r"^(?:asi|cca|kolem|okolo|≈)\.?\s*", re.I)
MESICE = {m: i for i, dvojice in enumerate((
    "leden ledna", "únor února", "březen března", "duben dubna", "květen května", "červen června", "červenec července",
    "srpen srpna", "září září", "říjen října", "listopad listopadu", "prosinec prosince"), 1) for m in dvojice.split()}
DATUM = re.compile(r"(?:(?:(?P<d>\d{1,2})\.\s*)?(?:(?P<m>\d{1,2})\s*[./]|(?P<mes>" + "|".join(MESICE) + r"))\s*)?"
                   r"(?P<r>1[0-9]\d\d|20\d\d)(?!\d)(?:\s*[–/-]\s*(?P<r2>\d{4}|\d{2})(?![\d.]))?(?P<nejiste>\s*\(?\?)?", re.I)
NEJMENE_MATKA, NEJMENE_OTEC, NEJVIC_MATKA, NEJVIC_OTEC, SNATEK_OD, NEJVIC_VEK = 13, 14, 56, 90, 12, 110


def rozsah(text):
    """(nejdřív, nejpozději) podle data na začátku textu; None, když tam datum není nebo je jen „před/po/mezi“."""
    text = text.strip()
    asi = ASI.match(text)
    m = DATUM.match(text[asi.end():] if asi else text)
    if not m:
        return None
    r1 = r2 = int(m["r"])
    if m["r2"]:
        r2 = int(m["r2"]) if len(m["r2"]) == 4 else r1 // 100 * 100 + int(m["r2"])
        if r2 < r1:
            return None
    mesic = int(m["m"]) if m["m"] else MESICE.get((m["mes"] or "").lower())
    try:
        if mesic and r1 == r2:
            a = datetime.date(r1, mesic, int(m["d"] or 1))
            b = datetime.date(r1, mesic, int(m["d"] or calendar.monthrange(r1, mesic)[1]))
        else:
            a, b = datetime.date(r1, 1, 1), datetime.date(r2, 12, 31)
    except ValueError:   # 31. 2. – překlep, nic z něj neodvozuj
        return None
    if asi or m["nejiste"]:
        a, b = datetime.date(a.year - 10, 1, 1), datetime.date(b.year + 10, 12, 31)
    return a, b


def udalosti(p, znak):
    """Rozsahy všech událostí (* × †) z faktů. Narození a úmrtí, které ve faktech není, se vezme z „y“."""
    fakta = [f.strip()[1:] for f in p.get("f", []) if isinstance(f, str) and f.strip().startswith(znak)]
    if not fakta and znak in "*†":
        y = (p.get("y") or "").strip()
        if y.startswith(znak):
            fakta = [y[1:]]
        elif y[:1] not in "*†":
            casti = re.split(r"\s*[–-]\s*", y)
            if len(casti) == 2:
                fakta = [casti[0 if znak == "*" else 1]]
    return [rozsah(f) for f in fakta]


def jednou(p, znak):
    """Narození nebo úmrtí: víc údajů, které si odporují, se spojí do jednoho rozsahu; neurčitý údaj (None) ruší závěr."""
    r = udalosti(p, znak)
    return (min(a for a, _ in r), max(b for _, b in r)) if r and None not in r else None


def let(od, do):
    return (do - od).days / 365.25


def neznamy(p):
    return p.get("n", "").startswith(("otec neuveden", "matka neuvedena")) or p.get("n", "").strip() in ("", "?")


def cisla(P):
    return sorted(k for k in P if isinstance(k, int) and k >= 1)


def nemozna_data(P, SAME):
    """Seznam upozornění na data, která nemohou platit zároveň."""
    out, hotovo = [], set()
    kdo = lambda k: f"{k} ({P[k].get('n')})"   # noqa: E731
    for k in cisla(P):
        if SAME.get(k, k) != k:
            continue
        nar, umr = jednou(P[k], "*"), jednou(P[k], "†")
        if nar and umr and umr[1] < nar[0]:
            out.append(f"osoba {kdo(k)}: úmrtí je dřív než narození")
        elif nar and umr and let(nar[1], umr[0]) > NEJVIC_VEK:
            out.append(f"osoba {kdo(k)}: dožila by se přes {NEJVIC_VEK} let – nejsou to dvě osoby stejného jména?")
        for s in filter(None, udalosti(P[k], "×")):
            if nar and let(nar[0], s[1]) < SNATEK_OD:
                out.append(f"osoba {kdo(k)}: sňatek {s[1].year} dřív než ve {SNATEK_OD} letech")
            if umr and s[0] > umr[1]:
                out.append(f"osoba {kdo(k)}: sňatek {s[0].year} až po úmrtí")
    for k in cisla(P):
        r, d = SAME.get(k, k), SAME.get(k // 2, k // 2)
        if k == 1 or r not in P or d not in P or (r, d) in hotovo:
            continue
        hotovo.add((r, d))
        dite, nar, umr = jednou(P[d], "*"), jednou(P[r], "*"), jednou(P[r], "†")
        if not dite:
            continue
        matka = k % 2 == 1
        role = "matka" if matka else "otec"
        if nar:
            nejvic, nejmene = let(nar[0], dite[1]), let(nar[1], dite[0])
            if nejvic < 0:
                out.append(f"{role} {kdo(r)}: narození až po narození dítěte {kdo(d)}")
            elif nejvic < (NEJMENE_MATKA if matka else NEJMENE_OTEC):
                out.append(f"{role} {kdo(r)}: při narození dítěte {kdo(d)} nejvýš {int(nejvic)} let")
            elif nejmene > (NEJVIC_MATKA if matka else NEJVIC_OTEC):
                out.append(f"{role} {kdo(r)}: při narození dítěte {kdo(d)} nejméně {int(nejmene)} let")
        # matka: rezerva na křest zapsaný místo narození; otec: dítě narozené po jeho smrti
        if umr and (dite[0] - umr[1]).days > (21 if matka else 310):
            out.append(f"{role} {kdo(r)}: dítě {kdo(d)} se narodilo až po úmrtí rodiče")
    return [u if "nejsou to" in u else u + " – ověř obě data a jestli nejde o jinou osobu stejného jména" for u in out]


def slaby(k, p):
    return p.get("vazba") == "prob" or p.get("st") in ("prob", "mh") or (p.get("st") == "fam" and k >= 8)


def predci(k, P, SAME):
    """Známí předci osoby k (každý jednou, předek vedený dvakrát se počítá pod hlavním číslem)."""
    videno, fronta = set(), [SAME.get(k, k)]
    while fronta:
        n = fronta.pop()
        for r in (SAME.get(2 * n, 2 * n), SAME.get(2 * n + 1, 2 * n + 1)):
            if r in P and r not in videno:
                videno.add(r)
                fronta.append(r)
    return {r for r in videno if not neznamy(P[r])}


def nejslabsi_clanky(P, SAME):
    """[(počet předků za krokem, číslo rodiče)] od nejdůležitějšího; jen kroky, za kterými někdo stojí."""
    kroky = [(len(predci(k, P, SAME)), k) for k in cisla(P) if k > 1 and not neznamy(P[k]) and slaby(k, P[k])]
    return sorted((x for x in kroky if x[0]), key=lambda x: (-x[0], x[1]))


def pevne(P, SAME):
    """Předci, ke kterým vede od osoby 1 aspoň jedna cesta bez nejistého kroku."""
    videno, fronta = set(), [1]
    while fronta:
        n = fronta.pop()
        for k in (2 * n, 2 * n + 1):
            r = SAME.get(k, k)
            if k in P and r in P and r not in videno and not (slaby(k, P[k]) if k == r else P[k].get("vazba") == "prob"
                                                              or slaby(r, P[r])):
                videno.add(r)
                fronta.append(r)
    return {r for r in videno if not neznamy(P[r])}


def prehled(P, SAME, kolik=5):
    """Řádky o nejslabších článcích pro výpis kontroly."""
    clanky = nejslabsi_clanky(P, SAME)
    if not clanky:
        return []
    popis = "; ".join(f"{k} {P[k].get('n')} → dítě {k // 2} (za ním {n})" for n, k in clanky[:kolik])
    return [f"nejslabší články: bez nejistého kroku vede rodokmen k {len(pevne(P, SAME))} z {len(predci(1, P, SAME))} "
            f"předků. Nejdřív ověř: {popis}" + (f" … a dalších {len(clanky) - kolik}" if len(clanky) > kolik else "")]


def spatna_vazba(P):
    return [f"osoba {k}: vazba={P[k]['vazba']!r} – může být jen \"prob\", jinak pole vynech"
            for k in cisla(P) if "vazba" in P[k] and P[k]["vazba"] != "prob"]


def vypis(zacatek, polozky, kolik):
    """Jeden řádek z [(váha, text)], nejdůležitější první; bez položek nic."""
    polozky = [t for _, t in sorted(polozky, key=lambda x: -x[0])]
    return [f"{zacatek} ({len(polozky)}): " + "; ".join(polozky[:kolik])
            + (f" … a dalších {len(polozky) - kolik}" if len(polozky) > kolik else "")] if polozky else []


def vazby_bez_dokladu(P, SAME):
    """[(váha, číslo rodiče)]: doložený rodič, kterého s dítětem nespojuje žádný zápis (vazba_r ani společný zápis v r)."""
    out, hotovo = [], set()
    zapisy = lambda k: set(P[k].get("r", [])) | set(P[SAME.get(k, k)].get("r", []))   # noqa: E731
    for k in cisla(P):
        r, d = SAME.get(k, k), SAME.get(k // 2, k // 2)
        # u rodičů a prarodičů (pod 8) stačí rodina, zápisy ještě nejsou přístupné
        if k < 8 or r not in P or k // 2 not in P or d not in P or (r, d) in hotovo or neznamy(P[r]):
            continue
        hotovo.add((r, d))
        if P[r].get("st") == "doc" and P[k].get("vazba") != "prob" and not P[k].get("vazba_r") \
                and not zapisy(k) & zapisy(k // 2):
            out.append((len(predci(k, P, SAME)) + 1, k))
    return sorted(out, key=lambda x: (-x[0], x[1]))


def doklady(P, SAME, zaznamy, vylouceni, kolik=5):
    """(chyby, upozornění, informace) o dokladech pro a proti, druhém čtení a vyloučených kandidátech."""
    err, warn = [], []
    klice = {z.get("klic") for z in zaznamy}
    cituje, rozpory = {}, []
    for k in cisla(P):
        p, kdo = P[k], f"{k} ({P[k].get('n')})"
        for r in p.get("r", []):
            cituje.setdefault(r, set()).add(k)
        vr, proti = p.get("vazba_r", []), p.get("proti", [])
        if not isinstance(vr, (list, tuple)):
            err.append(f"osoba {kdo}: vazba_r má být seznam klíčů zápisů")
            vr = []
        rodina = set(p.get("r", [])) | set(P.get(k // 2, {}).get("r", []))
        for r in vr:
            if r not in klice:
                err.append(f"osoba {kdo}: vazba_r odkazuje na neexistující zápis '{r}'")
            elif r not in rodina:
                warn.append(f"osoba {kdo}: zápis '{r}' z vazba_r nemá v „r“ ani rodič, ani dítě (zapis.py odkaz)")
        if not isinstance(proti, (list, tuple)) or any(
                not (isinstance(x, (list, tuple)) and len(x) == 2 and all(isinstance(y, str) for y in x)) for x in proti):
            err.append(f"osoba {kdo}: proti má být seznam dvojic (\"klíč zápisu\", \"co nesedí\")")
            continue
        for r, text in proti:
            if r not in klice:
                err.append(f"osoba {kdo}: proti odkazuje na neexistující zápis '{r}'")
            elif not text.startswith("Vyřešeno:"):
                rozpory.append((len(predci(k, P, SAME)), f"{kdo}: {text} [{r}]"))
    bez_cteni = []
    for z in zaznamy:
        k = z.get("klic")
        if z.get("cteni") not in (None, "podruhe", "clovek"):
            err.append(f"zápis {k}: cteni={z['cteni']!r} – může být jen \"podruhe\" nebo \"clovek\", jinak pole vynech")
        elif not z.get("cteni") and not z.get("ukazka"):
            vaha = max((len(predci(o, P, SAME)) for o in cituje.get(k, ())), default=0)
            if vaha:
                bez_cteni.append((vaha, f"{k} (za ním {vaha})"))
    if not isinstance(vylouceni, dict):
        err.append("vylouceni.json: má být slovník {\"klíč\": {\"osoba\": …, \"kdo\": …, \"proc\": …}}")
        vylouceni = {}
    for v, x in vylouceni.items():
        if not isinstance(x, dict) or not x.get("kdo") or not x.get("proc") or x.get("osoba") not in P \
                or not isinstance(x.get("zapisy", []), list):
            err.append(f"vylouceni.json „{v}“: chybí kdo nebo proc, zapisy není seznam, nebo osoba není číslo z osoby.py")
            continue
        cislo = SAME.get(x["osoba"], x["osoba"])
        for r in x.get("zapisy", []):
            if r not in klice:
                err.append(f"vylouceni.json „{v}“: neexistující zápis '{r}'")
            elif any(SAME.get(o, o) == cislo for o in cituje.get(r, ())):
                warn.append(f"osoba {x['osoba']} ({P[x['osoba']].get('n')}) cituje zápis '{r}' vyloučeného kandidáta "
                            f"{x['kdo']} ({x['proc']}) – odpoj ho, nebo vyloučení oprav")
    info = (vypis("nevyřešené rozpory", rozpory, kolik)
            + vypis("vztah k dítěti bez zápisu, doplň vazba_r, nebo vazba=\"prob\"",
                    [(n, f"{k} {P[k].get('n')} → dítě {k // 2} (v sázce {n})") for n, k in vazby_bez_dokladu(P, SAME)], kolik)
            + vypis("zápisy bez druhého čtení, na kterých stojí další předci", bez_cteni, kolik))
    return err, warn, info


if __name__ == "__main__":
    if sys.argv[1:2] in (["-h"], ["--help"]):
        sys.exit(__doc__.strip())
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8", errors="replace")
    koren = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ns = {}
    exec(open(os.path.join(koren, "data", "osoby.py"), encoding="utf-8-sig").read(), ns)
    osoby, same = ns.get("P", {}), ns.get("SAME", {})

    def jload(jmeno, jinak):
        cesta = os.path.join(koren, "data", jmeno)
        return json.load(open(cesta, encoding="utf-8-sig")) if os.path.exists(cesta) else jinak
    radky = spatna_vazba(osoby) + nemozna_data(osoby, same) + prehled(osoby, same, 20)
    for cast in doklady(osoby, same, jload("zaznamy.json", []), jload("vylouceni.json", {}), 20):
        radky += cast
    print("\n".join(radky) or "Nic nesedícího ani nejistého.")
