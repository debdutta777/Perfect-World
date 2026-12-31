import json,math,sys
from shapely.geometry import Polygon,box
from shapely import affinity
plan=json.load(open('D:/PWWork/artlab/fbx/mahakaran/solid_plan.json')); print(plan.keys())
B=[Polygon(r['ring'],r['holes']).buffer(0) for r in plan['building']]
for k in plan:
    if isinstance(plan[k],list): print(k,len(plan[k]),str(plan[k][:1])[:300])
D=json.load(open('D:/PWWork/worktrees/w-renew/Tools/Art/landmarks/mahakaran_place_doors.json'))['doors']
for d in D:
    x,y,z,a=d['at'][:4]; L=d['leaf']
    for sgn in (1,-1):
        out=[]
        for ang in list(range(0,81,5))+[82,84,85,86,87,88]:
            for far in (0,1):
                # local box x 14..L-4, y +-half
                b=box(14,-6,L-4,6)
                A=sgn*ang
                if far: b=affinity.translate(affinity.rotate(b,180-A,origin=(0,0)),2*L,0)
                else: b=affinity.rotate(b,A,origin=(0,0))
                b=affinity.translate(affinity.rotate(b,a,origin=(0,0)),x,y)
                g=Polygon([(p[0]/100,-p[1]/100) for p in b.exterior.coords])
                hit=[round(g.intersection(q).area*1e4) for q in B if q.intersects(g)]
                if hit: c=[q for q in B if q.intersects(g)][0].intersection(g).centroid; out.append((ang,far,hit,round(c.x,2),round(c.y,2)))
        print(d['id'].split('_')[-1],sgn,out[:6],len(out))
