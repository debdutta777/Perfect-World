import json,sys
from shapely.geometry import Polygon,Point,LineString
sys.dont_write_bytecode=True; sys.path.insert(0,'D:/PWWork/worktrees/w-renew/Tools/Art/unreal'); import pw_fbx
# near.py X Y (game cm): collision triangles within 0.9 m
p0=Point(float(sys.argv[1])/100,-float(sys.argv[2])/100)
plan=json.load(open('D:/PWWork/artlab/fbx/mahakaran/solid_plan.json'))
for i,r in enumerate(plan['tank']+plan['building']):
    q=Polygon(r['ring'],r['holes']).buffer(0)
    if q.distance(p0)<3: print('piece',i,round(q.distance(p0),2),round(q.area,1))
for n in ('ground','tank','planting','furniture','steps','edge'):
    f=pw_fbx.Fbx(f'D:/PWWork/artlab/fbx/mahakaran/SM_mahakaran_solid_{n}.fbx'); P=f.points; cur=[]; res={}
    if n=='ground': print(f.unreal_bounds(), P[:6], f.scaling, f.rotation)
    k=.01 if max(abs(v) for v in P)>2000 else 1; 
    for i in f.corners:
        cur.append(i if i>=0 else ~i)
        if i<0:
            v=[(P[3*j]*k,P[3*j+1]*k,P[3*j+2]*k) for j in cur]; cur=[]
            if min(a[0] for a in v)-p0.x>1 or p0.x-max(a[0] for a in v)>1 or min(a[1] for a in v)-p0.y>1 or p0.y-max(a[1] for a in v)>1: continue
            q=Polygon([(a[0],a[1]) for a in v]); q=q if q.is_valid and q.area>1e-7 else LineString([(a[0],a[1]) for a in v])
            d=q.distance(p0)
            if d<.9:
                e=(round(d,2),round(min(a[2] for a in v),3),round(max(a[2] for a in v),3)); res[e]=res.get(e,0)+1
    print(n,sorted(res.items())[:24])
