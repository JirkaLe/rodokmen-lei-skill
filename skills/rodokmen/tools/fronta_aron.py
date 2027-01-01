#!/usr/bin/env python3
"""Jediná fronta pro archiv ARON: vždy jen jeden požadavek najednou, pomocníci se střídají.

Použití (z kořene projektu, pustit na pozadí a jen jednou):
  python3 -I tools/fronta_aron.py
Žádosti: pracovni/fronta_aron/<pomocník>.txt, řádek = cílový_soubor|argumenty aron_img.py (bez cíle)
  pracovni/pom_x/s12.jpg|<apu> 12 2              snímek (úroveň 0-2, za ni lze x0,y0,x1,y1)
  pracovni/pom_x/info.txt|<apu> info             popis svazku
  pracovni/pom_x/hled.txt|hledej Obec            aron_search.py
Neúspěch = vedle cíle vznikne soubor .chyba. Konec: soubor pracovni/fronta_aron/STOP nebo 90 minut nečinnosti.
"""
import glob, os, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = "pracovni/fronta_aron"


def zadosti():
    """Z každého souboru žádostí první, která ještě není hotová."""
    out = []
    for f in sorted(glob.glob(D + "/*.txt")):
        for radek in open(f, encoding="utf-8"):
            if "|" not in radek:
                continue
            cil, arg = (x.strip() for x in radek.split("|", 1))
            if (cil.startswith("pracovni/") and ".." not in cil and len(arg.split()) >= 2
                    and not os.path.exists(cil) and not os.path.exists(cil + ".chyba")):
                out.append((cil, arg))
                break
    return out


def main():
    if len(sys.argv) > 1:
        sys.exit(__doc__)
    os.chdir(ROOT)
    os.makedirs(D, exist_ok=True)
    kolo, klid, pokusy = 0, time.time(), {}
    while not os.path.exists(D + "/STOP") and time.time() - klid < 5400:
        fronta = zadosti()
        if not fronta:
            time.sleep(3)
            continue
        cil, arg = fronta[kolo % len(fronta)]
        kolo += 1
        os.makedirs(os.path.dirname(cil), exist_ok=True)
        q, start, je_text = arg.split(), time.time(), True
        if q[0] == "hledej":
            cmd = ["tools/aron_search.py", arg.split(None, 1)[1]]
        elif q[1] in ("info", "link"):
            cmd = ["tools/aron_img.py"] + q
        else:
            cmd = ["tools/aron_img.py", q[0], q[1], q[2] if len(q) > 2 else "2", cil + ".tmp.jpg"] + q[3:4]
            je_text = False
        try:
            r = subprocess.run([sys.executable, "-I"] + cmd, capture_output=True, text=True, timeout=420)
            ok, chyba = r.returncode == 0, r.stderr[-400:]
        except subprocess.TimeoutExpired:
            ok, chyba = False, "timeout"
        if ok and je_text:
            with open(cil, "w", encoding="utf-8") as h:
                h.write(r.stdout)
        elif ok:
            os.replace(cil + ".tmp.jpg", cil)
        else:
            pokusy[cil] = pokusy.get(cil, 0) + 1
            if pokusy[cil] > 1:
                with open(cil + ".chyba", "w", encoding="utf-8") as h:
                    h.write(chyba)
        print(time.strftime("%H:%M:%S"), "ok" if ok else "CHYBA", round(time.time() - start), "s", cil, flush=True)
        klid = time.time()
        time.sleep(2)


if __name__ == "__main__":
    main()
