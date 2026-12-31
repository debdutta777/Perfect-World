import sys; from PIL import Image; import glob,os
d='D:/PWWork/results/mahakaran/step5_place/'; names=sys.argv[2].split(','); W=int(sys.argv[3]) if len(sys.argv)>3 else 1000
L=[f for n in names for f in sorted(glob.glob(d+n+'*.png'))]; H=W*9//16; c=2 if len(L)>1 else 1
S=Image.new('RGB',(c*W,-(-len(L)//c)*H))
for i,f in enumerate(L): S.paste(Image.open(f).convert('RGB').resize((W,H),Image.BOX),(i%c*W,i//c*H))
S.save(sys.argv[1]); print([os.path.basename(f) for f in L])
