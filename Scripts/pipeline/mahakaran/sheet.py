import sys
from PIL import Image
d,out=sys.argv[1:3]; f=sys.argv[3:]; c=2 if len(f)<5 else 3; w=1920//c; h=w*9//16; r=-(-len(f)//c); s=Image.new('RGB',(1920,h*r))
for i,n in enumerate(f): s.paste(Image.open(d+'/'+n+'.png').convert('RGB').resize((w,h),Image.LANCZOS),((i%c)*w,(i//c)*h))
s.save(out,quality=90)
