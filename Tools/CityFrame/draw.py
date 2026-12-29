# Draws dump.cpp's data: draw.py <dump.txt> <picture.png>. Needs Pillow.
import sys, math
from PIL import Image, ImageDraw, ImageFont
data,out=sys.argv[1:3]
F=[];V=[];Docked=[];S=[];G=[];T=0
for l in open(data):
    a=l.rstrip('\n').split('|')
    if a[0]=='F': F.append((a[1],int(a[2]),int(a[3]),a[4],[tuple(map(int,p.split(','))) for p in a[5:]]))
    if a[0]=='V': V.append((a[1],*map(int,a[2:])))
    if a[0]=='B': Docked.append((a[1],*map(int,a[2:])))
    if a[0]=='S': S.append((a[1],*map(float,a[2:])))
    if a[0]=='G': G.append((a[1],float(a[2]),float(a[3])))
    if a[0]=='T': T=int(a[1])
W,H=1900,1330; X0,Y0,s=-5000,-6800,0.0585
im=Image.new('RGB',(W,H),'#f4f1ea'); d=ImageDraw.Draw(im)
def f(z):
    try: return ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',z)
    except OSError: return ImageFont.load_default(z)
P=lambda x,y:((x-X0)*s+20,(y-Y0)*s+80)     # +X right, +Y down: nothing is flipped here
def rect(g,**k):
    q=[P(*p) for p in g]; d.rectangle((min(p[0] for p in q),min(p[1] for p in q),max(p[0] for p in q),max(p[1] for p in q)),**k)
def arrow(a,b,c,w=4,h=13):
    d.line((a,b),fill=c,width=w); t=math.atan2(b[1]-a[1],b[0]-a[0])
    d.polygon([(b[0]+h*.6*math.cos(t),b[1]+h*.6*math.sin(t))]+[(b[0]-h*math.cos(t+r),b[1]-h*math.sin(t+r)) for r in(.5,-.5)],fill=c)
K=dict(CentreLine=0,Carriageway=1,Footpath=2,Site=3,Footprint=4,Crossing=8,VehicleLane=9,StopLine=10,BusStop=12)
for k,c in((3,'#dfe8d2'),(2,'#d9d3c7'),(1,'#8c8f94'),(4,'#c9b08f'),(8,'#f7f7f2')):
    for n,kind,fk,par,g in F:
        if kind==k: rect(g,fill=c)
for n,kind,fk,par,g in F:
    if kind==0: d.line([P(*p) for p in g],fill='#ffffff',width=1)
    if kind==10: d.line([P(*p) for p in g],fill='#e0202a',width=4)
    if kind==12: x,y=P(*g[0]); d.ellipse((x-7,y-7,x+7,y+7),fill='#1c6fb8'); d.text((x-88 if x<P(16000,0)[0] else x+12,y-10),'bus stop',font=f(16),fill='#1c6fb8')
lane={n:g for n,k,_,_,g in F if k==9}
for l,k,x,y,L,B in V:
    a,b=lane[l]; dx=(b[0]>a[0])-(b[0]<a[0]); dy=(b[1]>a[1])-(b[1]<a[1])
    h=(L/2,B/2) if dx else (B/2,L/2); col={(1,0):'#e07b00',(-1,0):'#7a2fb0',(0,1):'#007a53',(0,-1):'#b0104c'}[(dx,dy)]
    rect([(x-h[0],y-h[1]),(x+h[0],y+h[1])],fill=col)
    p=P(x+dx*h[0],y+dy*h[1]); arrow(p,(p[0]+dx*34,p[1]+dy*34),col)
for l,x,y,L,W2 in Docked:
    a,b=P(x-W2/2-60,y-L/2),P(x+W2/2+60,y+L/2); d.rectangle((a,b),outline='#1c6fb8',width=3)
def name(t,x,y,z=19): 
    p=P(x,y); d.text(p,t,font=f(z),fill='#222',anchor='mm')
name('school',8500,8200); name('Nabapara lane (0, 0)',1400,-1900); name('para road',1500,5250,17); name('Main Road',13300,-2500,17); name('open end, Y = 14,000 (south)',12700,13600,17)
x,y=P(0,0); d.ellipse((x-5,y-5,x+5,y+5),fill='black')
d.text((20,14),'Nabapara, north up: the game map, the sun and the traffic share one compass',font=f(30),fill='#111')
d.text((20,50),f'Drawn with +X to the right and +Y down, nothing flipped. Vehicles from the rules core at {T//60:02d}:{T%60:02d}; India drives on the left.',font=f(18),fill='#444')
cx,cy=1560,250; R=95
for t,az in(('N',0),('E',90),('S',180),('W',270)):
    a=math.radians(az); q=(cx+R*math.sin(a),cy-R*math.cos(a)); arrow((cx,cy),q,'#111',3,11); d.text((cx+(R+28)*math.sin(a),cy-(R+28)*math.cos(a)),t,font=f(26),fill='#111',anchor='mm')
d.text((cx+140,cy-12),'east = +X\nsouth = +Y',font=f(18),fill='#111')
y=430; d.text((1400,y),'Sun (from the game\'s own sun code)',font=f(21),fill='#111'); y+=36
for n,el,az,lx,ly,lz in S:
    q=(1450,y+42); d.ellipse((q[0]-36,q[1]-36,q[0]+36,q[1]+36),outline='#bbb')
    m=max(math.hypot(lx,ly),1e-9); k=36*min(1,max(math.cos(math.radians(el)),.25))
    if math.hypot(lx,ly)>.03: arrow((q[0]-lx/m*36,q[1]-ly/m*36),(q[0]+lx/m*20,q[1]+ly/m*20),'#e0a000',5,12); d.ellipse((q[0]-lx/m*36-7,q[1]-ly/m*36-7,q[0]-lx/m*36+7,q[1]-ly/m*36+7),fill='#ffb800',outline='#a06000')
    else: d.ellipse((q[0]-7,q[1]-7,q[0]+7,q[1]+7),fill='#ffb800',outline='#a06000')
    d.text((1505,y+18),f'{n}\nbearing {az:.0f} deg, height {el:.0f} deg',font=f(17),fill='#222'); y+=88
y+=10; d.text((1400,y),'Real places from the lane (city frame)',font=f(21),fill='#111'); y+=34
for n,gx,gy in G:
    b=math.degrees(math.atan2(gx,-gy))%360; q=(1430,y+16); a=math.radians(b); arrow((q[0]-13*math.sin(a),q[1]+13*math.cos(a)),(q[0]+13*math.sin(a),q[1]-13*math.cos(a)),'#1c6fb8',3,8)
    d.text((1462,y+4),f'{n}: {math.hypot(gx,gy)/1e5:.2f} km, bearing {b:.0f} deg',font=f(17),fill='#222'); y+=38
y+=14
for c,t in(('#e07b00','eastbound: north side'),('#7a2fb0','westbound: south side'),('#007a53','southbound: east side'),('#b0104c','northbound: west side'),('#e0202a','stop line'),('#1c6fb8','blue outline: a bus at its stop')):
    d.rectangle((1410,y+5,1440,y+17),fill=c); d.text((1455,y),t,font=f(17),fill='#222'); y+=27
im.save(out)
