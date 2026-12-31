"""inside.py <walk.csv>: every recorded body place against the measured plan of walls, columns and furniture: how near the body's middle came, and any place inside."""
import csv,json,sys
from shapely.geometry import Polygon,Point
plan=json.load(open('D:/PWWork/artlab/fbx/mahakaran/solid_plan.json'))
walls=[('wall',Polygon(r['ring'],r['holes']).buffer(0),-9,9) for r in plan['building']]
things=[(s['name'],Polygon(s['ring']).buffer(0),s['z0'],s['z1']) for s in plan['shapes']]
rows=[r for r in csv.DictReader(open(sys.argv[1]))]; near={}; bad=[]
from shapely.strtree import STRtree
def look(kind,items):
    tree=STRtree([i[1] for i in items]); low=(9,)
    for r in rows:
        p=Point(float(r['x'])/100,-float(r['y'])/100); z=float(r['feet'])/100
        for k in tree.query(p.buffer(1)):
            n,q,z0,z1=items[k]
            if z>z1-.06 or z+1.65<z0: continue          # above it (standing on it) or under it
            d=q.exterior.distance(p) if not q.contains(p) else -q.exterior.distance(p)
            for h in q.interiors: pass
            if q.contains(p): d=-q.boundary.distance(p)
            else: d=q.distance(p)
            low=min(low,(round(d,3),n,r['order'],r['t'],r['x'],r['y'],r['feet']))
            if d<.10: bad.append((round(d,3),n,r['order'],r['t'],r['x'],r['y'],r['feet']))
    print(kind,len(items),'nearest',low)
look('walls',walls); look('furniture',things); print('samples',len(rows),'inside or too near',len(bad)); print(*sorted(bad)[:15],sep='\n')
