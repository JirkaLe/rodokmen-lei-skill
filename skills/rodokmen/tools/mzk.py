# Hledání ve veřejných stranách digitální knihovny MZK: python3 tools/mzk.py 'accessibility:public AND text_ocr:X AND text_ocr:Y'
import sys,json,re,urllib.request,urllib.parse,time
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import slusne  # noqa: E402 – brzda proti zablokování archivem (tools/slusne.py)
def mzk(q,rows=25):
    p={'q':'('+q+') AND model:page','rows':rows,'hl':'true','hl.fl':'text_ocr'}
    d=json.load(urllib.request.urlopen('https://api.kramerius.mzk.cz/search/api/client/v7.0/search?'+urllib.parse.urlencode(p),timeout=50))
    print('\n### MZK',q,'->',d['response']['numFound'])
    for x in d['response']['docs']:
        h=' | '.join(d.get('highlighting',{}).get(x['pid'],{}).get('text_ocr',[])); h=re.sub(r'\s+',' ',re.sub('</?em>','*',h))
        print('-',x.get('date.str',x.get('date.min','')[:10]),'|',str(x.get('root.title'))[:50],'|',x.get('title.search'),'|',x['pid'][5:],'|',x.get('accessibility'),'\n   ',h[:450])
for q in sys.argv[1:]:
    try: mzk(q)
    except urllib.error.HTTPError as e: print('CHYBA',q,e,e.read()[:300])
