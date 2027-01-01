#!/usr/bin/env python3
"""Souvislosti mezi předky: nemožná data a nejslabší články rodokmenu. Volá ho kontrola.py, jde spustit i sám.

Použití (z kořene projektu): python3 -I tools/souvislosti.py [složka projektu]

Nemožná data: rodič příliš mladý nebo starý, dítě po smrti rodiče, sňatek v dětství nebo po smrti, úmrtí před narozením,
věk přes 110 let. Hlásí jen to, co nesedí při každém výkladu nepřesného data („asi“ = ± 10 let; „před“, „po“ a „mezi“ vynechá).

Nejslabší články: krok „toto dítě patří těmto rodičům“ je nejistý, když je rodič prob nebo mh, od pradědečků dál i fam,
nebo má vazba="prob" (osoba doložená, vztah k dítěti ne). Řadí je podle toho, kolik známých předků za krokem stojí.
"""
import calendar, datetime, os, re, sys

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
    print("\n".join(spatna_vazba(osoby) + nemozna_data(osoby, same) + prehled(osoby, same, 20)) or "Nic nesedícího ani nejistého.")
