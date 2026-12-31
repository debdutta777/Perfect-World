import json,math
from shapely.geometry import Polygon,Point
plan=json.load(open('D:/PWWork/artlab/fbx/mahakaran/solid_plan.json'))
B=[Polygon(r['ring'],r['holes']).buffer(0) for r in plan['building']]
L=json.load(open('D:/PWWork/worktrees/w-renew/Tools/Art/landmarks/mahakaran_place_doors.json'))['locked']
for i,(x,y,z,a) in enumerate(L):
    t=math.radians(a); n=(-math.sin(t),math.cos(t)); s=''
    for k in range(-1,12):
        p=Point((x+n[0]*k*10)/100,-(y+n[1]*k*10)/100); s+='#' if any(q.contains(p) for q in B) else '.'
    print(i,round(x),round(y),z,a,s)
