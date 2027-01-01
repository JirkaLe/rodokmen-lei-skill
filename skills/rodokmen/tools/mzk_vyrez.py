# python3 tools/mzk_vyrez.py UUID "slovo1|slovo2" vystup [nahoru dolu] : vyřízne okolí prvního řádku s hledaným textem podle ALTO
import os,sys,re,io,urllib.request
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import slusne  # noqa: E402 – brzda proti zablokování archivem (tools/slusne.py)
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
id,rx,out=sys.argv[1:4];up=int(sys.argv[4]) if len(sys.argv)>4 else 150;dn=int(sys.argv[5]) if len(sys.argv)>5 else 700
B=os.environ.get('KRAMERIUS','https://api.kramerius.mzk.cz')+'/search/api/client/v7.0/items/uuid:'+id
g=lambda u:urllib.request.urlopen(u,timeout=60).read()
a=g(B+'/ocr/alto').decode('utf-8','replace');im=Image.open(io.BytesIO(g(B+'/image'))).convert('L')
pw=re.search(r'<(?:\w+:)?Page[^>]*?WIDTH="(\d+)"',a);ph=re.search(r'<(?:\w+:)?Page[^>]*?HEIGHT="(\d+)"',a)
s=im.width/int(pw.group(1)) if pw else 1
print('obraz',im.size,'alto',pw and pw.group(1),ph and ph.group(1),'s',round(s,3))
n=0
for m in re.finditer(r'<(?:\w+:)?TextLine\b([^>]*)>(.*?)</(?:\w+:)?TextLine>',a,re.S):
    t=' '.join(re.findall(r'CONTENT="([^"]*)"',m.group(2)))
    if re.search(rx,t):
        v={k:float(x) for k,x in re.findall(r'(HPOS|VPOS|WIDTH|HEIGHT)="([\d.]+)"',m.group(1))}
        x,y,w=v['HPOS']*s,v['VPOS']*s,v['WIDTH']*s
        im.crop((int(max(0,x-60)),int(max(0,y-up)),int(min(im.width,x+w+90)),int(min(im.height,y+dn)))).save(f'{out}_{n}.png');print(out,n,t,(int(x),int(y),int(w)));n+=1
        if n>=3:break
