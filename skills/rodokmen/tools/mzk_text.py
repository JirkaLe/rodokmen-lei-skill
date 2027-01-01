"""Hledání v MZK s úryvky: python3 -I tools/mzk_text.py MEZIPAMET 'regulární výraz jména' 'regulární výraz místa' 'dotaz' [nejvýš stran] [od kolikáté strany]
Stáhne strojový přepis veřejných stran (3 najednou, do složky MEZIPAMET) a vypíše okolí jména, je-li místo do 600 znaků od něj."""
import sys, re, json, os, time, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import slusne  # noqa: E402 – brzda proti zablokování archivem (tools/slusne.py)
cache, jm, ms, q = sys.argv[1:5]
lim = int(sys.argv[5]) if len(sys.argv) > 5 else 200
od = int(sys.argv[6]) if len(sys.argv) > 6 else 0  # navázat na dřívější hledání (strany jsou seřazené podle data)
B = os.environ.get('KRAMERIUS', 'https://api.kramerius.mzk.cz') + '/search/api/client/v7.0/'  # např. KRAMERIUS=https://kramerius.svkhk.cz
os.makedirs(cache, exist_ok=True)
def get(u):
    for i in range(3):
        try: return urllib.request.urlopen(u, timeout=30).read().decode('utf-8', 'replace')
        except Exception as e:
            err = e; time.sleep(1 + i)
    raise err
docs, st = [], od
while st < od + lim:
    p = {'q': f'(accessibility:public AND ({q})) AND model:page', 'rows': min(100, od + lim - st), 'start': st,
         'sort': 'date.min asc', 'fl': 'pid,date.str,date.min,root.title,title.search'}
    r = json.loads(get(B + 'search?' + urllib.parse.urlencode(p)))['response']
    docs += r['docs']; st += 100
    if st >= r['numFound']: break
print('###', q, '| nalezeno', r['numFound'], '| staženo', len(docs))
def text(d):
    f = os.path.join(cache, d['pid'][5:] + '.txt')
    if not os.path.exists(f):
        try: t = get(B + 'items/' + d['pid'] + '/ocr/text')
        except Exception as e: return d, None, e
        open(f, 'w').write(t)
    return d, open(f).read(), None
chyby = 0
with ThreadPoolExecutor(3) as ex:
    for d, t, e in ex.map(text, docs):
        if t is None: chyby += 1; print('CHYBA', d['pid'], e); continue
        t = re.sub(r'\s+', ' ', t); posl = -999
        for m in re.finditer(jm, t):
            ok = t[max(0, m.start() - 600):m.end() + 600]
            if m.start() - posl > 300 and re.search(ms, ok):
                posl = m.start()
                print(f"- {d.get('date.str')} | {str(d.get('root.title'))[:45]} | {d.get('title.search')} | {d['pid'][5:]}\n    {t[max(0, m.start() - 200):m.end() + 260]}")
print('chyb při stahování:', chyby)
