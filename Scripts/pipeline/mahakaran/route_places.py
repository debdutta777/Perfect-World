import sys,json,os
sys.path.insert(0,'D:/PWWork/worktrees/w-renew/Tools/Art/blender'); sys.dont_write_bytecode=True
import kit_mahakaran_site as s, kit_landmark_lib as lib
P=s.ground(lambda n,far=False: lib.Mesh(far))
trees=[(w,x,y,sc) for w,x,y,z,a,sc in s.layout(P,None)]
json.dump(dict(stage=tuple(P['stage']),bank=tuple(P['bank']),front=[tuple(q) for q in P['front']],top=tuple(P['walk'][0]),side=tuple(P['walk'][2]),tank=s.tank_ring(0),layout=trees),open('D:/PWWork/mahakaran/s4/places.json','w'))
os._exit(0)
