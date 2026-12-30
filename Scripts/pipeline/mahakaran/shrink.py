import sys,glob
from PIL import Image
for f in glob.glob(sys.argv[1]+'/*.png'):
    i=Image.open(f)
    if i.width>1920: i.convert('RGB').resize((1920,1080),Image.BOX).save(f)
