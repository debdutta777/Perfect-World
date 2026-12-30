import numpy as np, math
from scipy.optimize import least_squares
dp=5.787;W=222.;o=.777;o2=.792
P={ 'C1w':((-o,dp+o,17.525),(1020,782)),'C2w':((-o2,dp+o2,22.785),(1024,612)),'C1e':((30.48+o,dp+o,17.525),(1741,966)),'C2e':((30.48+o2,dp+o2,22.785),(1710,821)),
 'C2b':((-o2,dp-10.45,22.785),(840,754)),'M1':((3.59,dp-3.16,28.8),(1054,547)),'M2':((26.89,dp-3.16,28.8),(1521,701)),'dorm':((15.24,dp-.3,26.85),(1396,641)),'A1w':((-.1,dp+.1,15.87),(1037,850)),'A1c':((0,None,15.87),(862,939))}
wh=(1920,1440)
def basis(c):
    x,y,z,yaw,pit,rol,f=c
    F=np.array([math.cos(pit)*math.cos(yaw),math.cos(pit)*math.sin(yaw),math.sin(pit)]);R=np.array([math.sin(yaw),-math.cos(yaw),0.]);U=np.cross(R,F)
    return F,R*math.cos(rol)+U*math.sin(rol),U*math.cos(rol)-R*math.sin(rol),math.exp(f)
def proj(c,X):
    F,R,U,f=basis(c); v=np.array([X[0]-c[0],-(X[1]-c[1]),X[2]-c[2]]); d=max(v@F,.5); return 960+f*(v@R)/d,720-f*(v@U)/d
def res(c,full=0):
    r=[]
    for k,(X,p) in P.items():
        if X[1] is None: continue
        a=proj(c,X); r+=[(a[0]-p[0])/4,(a[1]-p[1])/4]
        if full: print(k,round(a[0]-p[0],1),round(a[1]-p[1],1))
    return np.array(r+[(c[2]-1.6)/.3])
best=None
for x0 in (-40,-25,-10,5):
  for y0 in (25,40,60):
    for f0 in (1200,1500,1900):
      v=[x0,y0,1.6,math.atan2(y0-5,15-x0),.3,0,math.log(f0)]
      q=least_squares(res,v,loss='soft_l1',x_scale=[10,10,1,.5,.3,.1,.3],max_nfev=300)
      if best is None or q.cost<best.cost: best=q
c=best.x; print(best.cost,[round(float(t),3) for t in c],'f',math.exp(c[6]),'yaw',math.degrees(c[3]),'pit',math.degrees(c[4]),'rol',math.degrees(c[5])); res(c,1)
F,R,U,f=basis(c)
def at(p,z):
    d=F*f+R*(p[0]-960)-U*(p[1]-720); t=(z-c[2])/d[2]; return round(float(c[0]+d[0]*t),2),round(float(c[1]-d[1]*t),2)
for n,p,z in (('in1',(862,939),15.87),('in2',(798,930),15.87),('Rcorner',(691,836),15.87),('Lcorner',(311,761),15.87),('left',(0,785),15.87),('Rlip',(705,765),17.52),('Llip',(325,677),17.52),('in2lip',(812,888),17.52)):
    print(n,at(p,z))
def z_at(p,X):   # height over ground point X
    d=F*f+R*(p[0]-960)-U*(p[1]-720); k=math.hypot(X[0]-c[0],X[1]-c[1])/math.hypot(d[0],d[1]); return round(float(c[2]+d[2]*k),2), (round(float(c[0]+d[0]*k),1),round(float(c[1]-d[1]*k),1))
import json; json.dump(dict(c=[float(t) for t in c]),open(r'D:/PWWork/mahakaran/cam_gate6.json','w'))
print('---')
ga=lambda X,Y:(X/1.432+0, 500+(Y-141)/1.432)
cen=(-13.2,-8.3)
for n,p,X in (('parapet low S face',ga(545,330),(-13,2.5)),('coping L post',ga(465,318),(-17.9,2.3)),('upper post',ga(580,265),(-14,.5)),('Rpost',ga(945,430),(-8.5,2.3)),('dormer top',ga(740,205),(-13.2,0)),('dorm win top',ga(725,280),(-13.2,.3)),('dorm foot',ga(725,345),(-13.2,.5)),('crest base L',ga(590,155),cen),('crest base R',ga(782,190),cen),('crest top',ga(680,70),cen),('dome L',ga(390,280),cen),('dome R',ga(920,400),cen),('dome mid R',ga(800,235),cen),('dome Lm',ga(500,190),cen)):
    d=F*f+R*(p[0]-960)-U*(p[1]-720)
    # depth plane: perpendicular to horizontal view dir through X
    h=np.array([F[0],F[1]])/math.hypot(F[0],F[1]); D=np.array([X[0]-c[0],-(X[1]-c[1])])@h; k=D/(d[:2]@h)
    side=np.array([h[1],-h[0]]); off=(k*d[:2]-np.array([X[0]-c[0],-(X[1]-c[1])]))@side
    print(n,'z',round(float(c[2]+k*d[2]),2),'side off',round(float(off),2))
print('=== side')
gb=lambda X,Y:(900+(X-90)/1.43,700+(Y-353)/1.43)
def side(p):
    d=F*f+R*(p[0]-960)-U*(p[1]-720); t=(0-c[0])/d[0]; return 'depth',round(5.787-float(c[1]-d[1]*t),2),'z',round(float(c[2]+d[2]*t),2)
for n,p in dict(arc1=(207,630),arc2=(135,665),arc3=(75,700),arc1L=(175,705),arc1R=(243,665),arc2L=(105,740),arc2R=(168,715),w1top=(210,930),w2top=(140,960),w3top=(70,975),w1L=(190,985),w1R=(235,975),w1sill=(205,1120),w2sill=(130,1135),w3sill=(70,1145),u1=(222,400),u2=(190,425),u3=(152,447),u4=(115,470),u5=(90,490),cap0=(240,590),end=(35,690),stripR=(275,840),stripL=(35,920),base1=(235,965),mid12=(172,700)).items(): print(n,side(gb(*p)))
