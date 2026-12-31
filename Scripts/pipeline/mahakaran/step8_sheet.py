import sys
from PIL import Image
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ims=[Image.open(p).convert('RGB') for p in sys.argv[4:]]
ims=[i.resize((w,int(i.height*w/i.width))) for i in ims]; h=max(i.height for i in ims); r=-(-len(ims)//c)
s=Image.new('RGB',(c*w,r*h))
for k,i in enumerate(ims): s.paste(i,(k%c*w,k//c*h))
s.save(o,quality=88)
