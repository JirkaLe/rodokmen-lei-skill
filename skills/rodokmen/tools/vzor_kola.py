"""VZOR zápisu jednoho kola: nespouštět, zkopírovat do pracovni/kolo_<číslo>.py, vyplnit a pustit z kořene projektu.

Každý skript se pouští jen jednou, podruhé se zastaví na už provedené změně. Hotové skripty se neschovávají,
výsledek je v datech a v deníku.
"""
import sys
sys.exit(__doc__)   # ve své kopii tenhle řádek smaž
sys.path.insert(0, "tools")
from kolo_lib import *

K = "obec_krest_jmeno_prijmeni_1700"
add(K, "<klíč svazku>", 47, "N", "1. 1. 1700", "Název zápisu", "Shrnutí jednou větou.",
    "Doslovný přepis, nejisté (?), nečitelné […].", "Český překlad.",
    "pracovni/<svazek>/s47.jpg", (.48, .05, .95, .40), (.495, .205, .89, .305))

o = Os()
o.sub(256, ("staré znění u osoby 256", "nové znění"))
o.side(' dict(k=256, n="Boční příbuzný", t="Co o něm víme.", r=["%s"]),' % K)
o.save()

ed("data/STAV.md", ("staré znění", "nové znění"))
denik("| <další číslo> | <datum> | archiv, kniha (sign., apu) | sn. od–do | co hledám | **nalezeno:** … **nenalezeno:** … | odkaz |")
sheet([K], "pracovni/kontrolni_list.jpg")   # prohlédnout, jestli rámečky sedí
