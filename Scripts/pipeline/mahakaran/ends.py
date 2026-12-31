"""Start points of the test routes that stand inside or against a new object, and the nearest free place. ends.py route..."""
import json,sys,math,os
S=json.load(open('D:/PWWork/mahakaran/s5/shapes.json')); R=[r for _,v in S for r in v]
def seg(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/max(dx*dx+dy*dy,1e-9))); return math.hypot(p[0]-a[0]-dx*t,p[1]-a[1]-dy*t)
def ins(p,r):
    h=False
    for a,b in zip(r,r[1:]+r[:1]):
        if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]: h=not h
    return h
def d(p):
    m=9
    for r in R:
        if abs(r[0][0]-p[0])>60 or abs(r[0][1]-p[1])>60: continue
        m=min(m,0 if ins(p,r) else min(seg(p,a,b) for a,b in zip(r,r[1:]+r[:1])))
    return m
for f in sys.argv[1:]:
    for i,l in enumerate(open(f)):
        w=l.split()
        if w[:1]==['at']:
            p=(float(w[1])/100,-float(w[2])/100)
            if d(p)<.45:
                q=min(((p[0]+x*.1,p[1]+y*.1) for x in range(-40,41) for y in range(-40,41) if d((p[0]+x*.1,p[1]+y*.1))>.6),key=lambda q:math.hypot(q[0]-p[0],q[1]-p[1]),default=None)
                print(os.path.basename(f),i+1,l.strip(),round(d(p),2),'free',q and (round(q[0]*100),round(-q[1]*100)))
