import sys,glob,os
from PIL import Image,ImageDraw
d,w,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); only=sys.argv[4].split(',') if len(sys.argv)>4 else None
f=sorted(x for x in glob.glob(d+'/*.png')+glob.glob(d+'/*.jpg') if 'warm' not in x and 'mosaic' not in x and (not only or any(os.path.basename(x).startswith(o) for o in only)))
h=w*9//16; r=-(-len(f)//c); im=Image.new('RGB',(w*c,h*r)); dr=ImageDraw.Draw(im)
for i,x in enumerate(f):
    im.paste(Image.open(x).convert('RGB').resize((w,h),Image.LANCZOS),(i%c*w,i//c*h)); dr.text((i%c*w+6,i//c*h+4),os.path.basename(x),fill='red')
im.save('D:/PWWork/schools/campus/mosaic.jpg',quality=88); print(len(f))
