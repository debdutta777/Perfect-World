"""Writes the route of the walk test: road, kerbs, steps, front door, hall, rooms, passage, court, rear gates, all round, tank, 200 jumps, pushes."""
import json, math, sys
P=json.load(open('D:/PWWork/mahakaran/s4/places.json')); D={d['id'].split('_')[-1]:d for d in json.load(open('D:/PWWork/worktrees/w-renew/Tools/Art/landmarks/mahakaran_place_doors.json'))['doors']}
L=json.load(open('D:/PWWork/worktrees/w-renew/Tools/Art/landmarks/mahakaran_place_doors.json'))['locked']
W,E=(-103.61,39.83),(103.6,-39.82); n=math.dist(W,E); d=((E[0]-W[0])/n,(E[1]-W[1])/n)
def F(x,y): x*=n/222; return (W[0]+d[0]*x-d[1]*y, W[1]+d[1]*x+d[0]*y)          # front frame, metres
R=[]; g=lambda p:(round(p[0]*100),round(-p[1]*100))
def go(p,name,verb='walk'): R.append('%s %d %d %s'%(verb,*g(p),name))
def yaw(a,b): a,b=g(a),g(b); return round(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])))
def shot(a,b,name,pitch=0): R.append('shot %d %d %s'%(yaw(a,b),pitch,name))
def at(p,z,look,name): R.append('at %d %d %d %d %s'%(*g(p),round(z*100),yaw(p,look),name))
def door(k):
    r=D[k]; a=math.radians(r['at'][3]); c=(r['at'][0]+math.cos(a)*r['leaf'],r['at'][1]+math.sin(a)*r['leaf']); m=(-math.sin(a),math.cos(a))
    return lambda s:( (c[0]+m[0]*s*100)/100, -(c[1]+m[1]*s*100)/100 )
def use(k,how,name): R.append('door door.lal_dighi.secretariat_%s %s %s'%(k,how,name))
def away(k,p):                                                   # the point 1.4 m before the door on the side of p
    f=door(k); return min((f(1.4),f(-1.4)),key=lambda q:math.dist(q,p))
def through(k,here,label,shots=None):
    a=away(k,here); f=door(k); o=2.75 if k=='rear' else 1.4; b=f(o) if math.dist(a,f(1.4))>1 else f(-o)   # the gate's leaves are 2.2 m long
    go(a,label+'_before'); 
    if shots: shot(a,b,shots)
    use(k,'open',label+'_open'); go(b,label+'_through'); use(k,'close',label+'_close'); return b
part=sys.argv[1] if len(sys.argv)>1 else 'all'
top=P['top']; stage=P['stage']; bank=P['bank']; inland=(-bank[1],bank[0])
mid=lambda a,b,t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
S=lambda u,v:(stage[0]+bank[0]*u+inland[0]*v,stage[1]+bank[1]*u+inland[1]*v)  # along the bank, v inland
def tour():
    R.append('view first'+' start_view'); R[-1]='view first first_view'
    shot((0,0),(0,0),'x') if 0 else None
    shot(mid(top,stage,.2),F(111,0),'01_start',6)
    go((top[0]+.85*d[0],top[1]+.85*d[1]),'to_road'); go(F(111.5,-18),'cross_road_mid','run'); shot(F(111.5,-18),F(60,-6),'02_road',2)
    go(F(111,-6),'over_kerb'); R.append('view third third_person'); shot(F(111,-6),F(111,0),'03_front_third',4); R.append('view first first_again')
    p=through('front',F(111,-6),'front','04_front_door')
    shot(p,F(111,8),'05_hall'); go(F(113.9,4.6),'hall_right'); shot(F(113.9,4.6),F(103,3.5),'06_hall_west')
    q=through('enquiry',F(118,4.7),'enquiry'); shot(q,F(126.5,7.5),'07_enquiry'); go(F(122.2,4.5),'enquiry_in'); q=through('enquiry',F(122.2,4.7),'enquiry_out')
    go(F(113,4.5),'hall_mid'); go(F(109,4.5),'hall_mid2'); q=through('reading',F(104,4.7),'reading'); go(F(99.8,3.6),'reading_in'); shot(F(99.8,3.6),F(94.8,8),'08_reading',-3); go(F(100,4.7),'reading_back'); q=through('reading',F(100,4.7),'reading_out')
    go(F(105.15,6.8),'arch_west'); go(F(105.15,10.6),'passage_west'); R.append('view third third_inside'); shot(F(105,10.6),F(128,10.6),'09_passage_third'); R.append('view first first_inside'); shot(F(105,10.6),F(128,10.6),'10_passage')
    go(F(126.3,10.8),'passage_east','run'); q=through('court',F(126.7,11.5),'court','11_court_door')
    shot(q,F(126,50),'12_court',4); go(F(118,16.5),'court_west_side'); go(F(113,24),'court_a'); go(F(112.5,46),'court_b','run'); go(F(121,54.5),'court_c'); 
    r=door('rear'); go(F(125.9,56),'to_arch'); go(F(126,61),'carriage'); q=through('rear',F(126,55),'rear','13_rear_gates'); e=r(6.5) if math.dist(r(6.5),F(126,90))<math.dist(r(-6.5),F(126,90)) else r(-6.5)
    go(e,'rear_street'); shot(e,q,'14_rear_from_street',8); return e
def around(e):
    O=[(205.8,81.0),(-6.4,53.8)]; h=math.dist(*O); a=((O[1][0]-O[0][0])/h,(O[1][1]-O[0][1])/h); o=(a[1],-a[0]); o=o if o[1]>0 else (-o[0],-o[1])
    K=lambda t,s:F(O[0][0]+a[0]*t+o[0]*s,O[0][1]+a[1]*t+o[1]*s)
    for t,o9 in ((120,4.6),(154,9.4),(190,9.4),(206,5.0)): go(K(t,o9),'rear_lane_west_%d'%t,'run')
    go(K(h+5,4.8),'rear_corner_west','run'); go(F(-9,30),'west_side','run'); go(F(-21,30),'west_block_n'); go(F(-28,22),'west_block_nw'); go(F(-28,10),'west_block_w'); go(F(-20,1.5),'west_block_s'); shot(F(-20,1.5),F(-2,12),'15_west_corner',20)
    go(F(-6,-2),'front_corner_west'); go(F(8,-7.4),'front_footpath_w'); go(F(60,-7.4),'front_footpath_w2','run'); go(F(108,-7.4),'front_middle','run'); go(F(160,-7.4),'front_footpath_e','run'); go(F(215,-7.4),'front_footpath_e2','run'); shot(F(215,-7.4),F(120,2),'16_front_from_east',6)
    go(F(227,-3),'front_corner_east'); go(F(228.2,20),'east_side','run'); go(F(228.2,42),'east_side2','run'); go(F(218,66),'east_side3','run'); go(K(-6,6.0),'rear_corner_east','run'); shot(K(-6,6.0),K(90,4),'17_rear_street',6)
    for t in (10,50,90): go(K(t,4.6),'rear_lane_east_%d'%t,'run')
def tank():
    at(mid(top,stage,.55),.05,stage,'garden_walk'); go(S(0,3.2),'to_the_steps','run'); shot(S(0,3.2),S(4,-30),'18_tank_steps',-8); go(S(0,-1.5),'down_the_steps'); go(S(0,-6),'into_the_water'); go(S(20,-6),'wade_east'); go(S(20,-.2),'out_on_a_side_bank'); go(S(20,-6),'in_again'); go(S(3,-6),'wade_back'); go(S(3,3),'out_by_the_stage'); shot(S(3,3),F(111,0),'19_from_the_tank',6)
    s0=P['tank'][1]; s1=P['tank'][2]; m=mid(s0,s1,.5); q=((s1[0]-s0[0])/math.dist(s0,s1),(s1[1]-s0[1])/math.dist(s0,s1)); w=(-q[1],q[0]); T=lambda u,v:(m[0]+q[0]*u+w[0]*v,m[1]+q[1]*u+w[1]*v)
    at(T(2.1,8),-1.25,T(2.1,0),'south_water'); go(T(2.1,-3),'out_by_the_south_stage')
def jumps():
    for i,(p,z,l,c) in enumerate(((F(111,-7),0,F(140,-7),40),(F(111,-15),-.15,F(140,-15),40),(F(111,3.6),.16,F(118,3.6),40),(F(118,30),.02,F(118,40),30),(F(111,-1.6),0,F(120,-1.6),25),(mid(top,stage,.4),.045,stage,25))):
        at(p,z,l,'jump_place_%d'%i); R.append('jumps %d %d jumps_%d'%(c,yaw(p,l),i))
def pushes():
    ring=[(F(97,-1),0,F(97,2),'front_wall'),(F(103.2,-1.5),0,F(103.2,2),'front_window'),(F(108.6,-1.2),0,F(110,.8),'door_corner'),(F(21,-2),0,F(21,3),'porch'),(F(13.8,-2),0,F(14.6,2),'porch_column'),(F(60,5),0.02,F(60,9),'wing_wall'),(F(222,-1),0,F(219,3),'pavilion_corner'),
      (F(107,3.5),.16,F(107,0),'hall_window'),(F(111,4.3),.16,F(111,8),'hall_desk'),(F(103.5,2.9),.16,F(101,2.9),'hall_bench'),(F(104,3),.16,F(101.8,1.5),'hall_palm_corner'),(F(94.86,4.6),.16,F(98,4.6),'reading_tables'),(F(124,4.6),.16,F(124,8),'enquiry_counter'),(F(103,10.8),.16,F(100,10.8),'passage_end'),(F(115,11.6),.16,F(115.6,14),'passage_window'),
      (F(121,20),.02,F(121,26),'court_bed'),(F(112,30),.02,F(108,30),'court_wall'),(F(142,17),.02,F(145,13),'court_corner'),(F(126,62),.03,F(131,62),'carriage_wall')]
    lay={}; sg=lambda p:1 if (p[0]-top[0])*P['side'][0]+(p[1]-top[1])*P['side'][1]>0 else -1
    for w,x,y,s in P['layout']:
        if w.startswith('SM') and s>.7 and math.dist((x,y),top)<120: lay.setdefault('tree',(x,y))
        if w=='hedge' and math.dist((x,y),top)<30: lay.setdefault('hedge',(x,y))
        if w=='bench' and math.dist((x,y),top)<40: lay.setdefault('bench',(x,y))
        if w=='bed' and y>-60 and math.dist((x,y),F(76.8,-4.6))<6: lay.setdefault('bed',(x,y))
    for k,p in lay.items(): 
        o=(p[0]+2.2*d[1]*-1*-1, p[1]-2.2*d[0]) if k in('tree','bed') else (p[0]-1.6*sg(p)*P['side'][0],p[1]-1.6*sg(p)*P['side'][1])
        if k=='hedge': o=(p[0]-d[1]*1.6,p[1]+d[0]*1.6)
        ring.append((o,.03 if k=='hedge' else .0 if k!='bench' else .045,p,'garden_'+k))
    ring.append((S(22,3.5),.03,S(22,0),'tank_railing')); ring.append((S(0,-1.2),-.79,S(16,-1.2),'stage_wall')); ring.append((F(134,-17),-.15,F(134,-4),'kerb_and_lamp'))
    for p,z,l,name in ring: at(p,z,l,'to_'+name); R.append('push %d 6 push_%s'%(yaw(p,l),name))
def locked():
    ways=dict(east_end=F(129.8,10.85),west_end=F(101.4,10.85),enquiry_back=F(124.4,9.1),behind_the_desk=F(111,8.6),pavilion=F(14.6,1.0))
    for name,p in ways.items():
        x,y,z,a=min(L,key=lambda l:math.dist((l[0]/100,-l[1]/100),p)); t=math.radians(a); o=(x-math.sin(t)*90,y+math.cos(t)*90)
        R.append('at %d %d %d %d to_locked_%s'%(o[0],o[1],2 if z<125 else 16 if name!='pavilion' else 0,math.degrees(math.atan2(y-o[1],x-o[0])),name)); R.append('try %d %d locked_%s'%(x,y,name))
if part in('all','tour'): e=tour(); around(e)
if part in('all','tank'): tank()
if part in('all','jumps'): jumps()
if part in('all','pushes'): pushes()
if part in('all','locked'): locked()
R.append('leave esc leave_the_game')
open('D:/PWWork/mahakaran/route_%s.txt'%part,'w').write('\n'.join(R)); print(len(R),'orders')
