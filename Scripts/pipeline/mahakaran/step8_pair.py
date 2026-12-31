import sys
from PIL import Image
o=sys.argv[1]; r=[Image.open(p).convert('RGB') for p in sys.argv[2:]]; H=640; rows=[]
for a,b in zip(r[::2],r[1::2]):
    a,b=[i.resize((int(i.width*H/i.height),H)) for i in (a,b)]; s=Image.new('RGB',(a.width+b.width+8,H)); s.paste(a,(0,0)); s.paste(b,(a.width+8,0)); rows.append(s)
W=max(s.width for s in rows); f=Image.new('RGB',(W,(H+8)*len(rows)))
for k,s in enumerate(rows): f.paste(s,(0,k*(H+8)))
f.save(o,quality=90)
