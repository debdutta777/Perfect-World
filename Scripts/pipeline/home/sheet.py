import sys,glob,os
from PIL import Image
d='D:/PWWork/results/home/'+sys.argv[1]; pat=sys.argv[2]
f=sorted(glob.glob(d+'/*'+pat+'*.png'))
s=Image.new('RGB',(1920,540*((len(f)+1)//2)))
for i,k in enumerate(f): s.paste(Image.open(k).convert('RGB').resize((960,540),Image.LANCZOS),((i%2)*960,(i//2)*540))
s.save(d+'/sheet_'+pat+'.jpg',quality=90); print(f)
