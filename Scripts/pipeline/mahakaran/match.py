"""Side by side: real photo | Unreal picture from the solved camera. match.py folder [names]"""
import json,sys,glob
from PIL import Image,ImageDraw
F=sys.argv[1]; C=json.load(open('D:/PWWork/mahakaran/crops.json'))
for n,c in C.items():
    try: g=Image.open(f'{F}/{n}.png').convert('RGB')
    except Exception as e: print(n,'missing'); continue
    p=Image.open(c['photo'][5:] if c['photo'].startswith('FROM:') else glob.glob(f"D:/PWWork/photos/commons/*/{c['photo']}.*")[0]).convert('RGB')
    b=c['box']; H=round(b[3]-b[1]); g=g.crop([round(v) for v in b]); p=p.resize((round(p.width*H/p.height),H),Image.LANCZOS)
    o=Image.new('RGB',(p.width+g.width+12,H),(255,255,255)); o.paste(p,(0,0)); o.paste(g,(p.width+12,0)); o.save(f'{F}/match_{n}.jpg',quality=92); print(n,o.size)
