import math
def at(a,o): return (.9334*a-.3588*o)*100,(.3588*a+.9334*o)*100
def cam(name,a,o,h,b,p,g,floor,fov=None):
    x,y=at(a,o); u,v=at(b,p); yaw=math.degrees(math.atan2(v-y,u-x)); pit=math.degrees(math.atan2(g-h,math.hypot(u-x,v-y)/100))
    return [f"at {x:.0f} {y:.0f} {floor} {yaw:.0f} to_{name}",f"shot {yaw:.0f} {pit:.0f} {name}"]
looks=[("m1_corner",128.16,27.87,1.6,113.987,14.89,6.6,-15),("m2_centre",-42.15,24.97,1.59,-25.583,15.0,6.0,-15),("m6_road",137.83,25.83,1.61,119.02,19.67,3.2,-15),
 ("p11_road_east",104,23.5,1.6,60,17,4.2,-15),("footpath_east",84,6.5,1.6,40,7,2.2,0),("portico",-26,22,1.6,0,4,7.5,-15),("end_se",70,22,1.6,130,20,1.8,-15),("end_nw",-60,22,1.6,-130,20,1.8,-15),("crossing",96,8,1.6,114,20,1.2,0)]
L=["view first first_view"]
for m,n in ((0,"day"),(1,"golden"),(2,"night")):
    L+=[f"exec pw.Place.Mood {m} set_{n}","wait 3 settle"]
    for i,(name,*r) in enumerate(looks):
        if m and i not in (0,1,3,4,8): continue
        L+=cam(f"{n}_{name}",*r)
    if m==0:
        for nm,x,y,z,yaw,p in (("day_west_road_south",-14600,2000,-15,107,2),("day_west_road_north",-10900,-7000,-15,-72,2),("day_side_street_north",12400,1200,-15,-62,2),("day_tram_road_east",11400,8300,-15,14,2),("day_church",11600,7200,-15,-40,8)):
            L+=[f"at {x} {y} {z} {yaw} to_{nm}",f"shot {yaw} {p} {nm}"]
L+=["exec pw.Place.Mood 0 set_day_again","leave esc leave"]
open('D:/PWWork/mahakaran/route_looks.txt','w').write("\n".join(L)+"\n")
# third person
L=["view third third_view","at 4308 2448 0 -159 stand","wait 1 settle","shot -159 -8 t_stand","act -159 -8 W 1.4 t_walk","act -159 -8 W+LeftShift 1.4 t_run","act -159 -8 W+LeftShift+SpaceBar 1.6 t_jump","act 21 -10 D 1.2 t_side","act 21 -10 S 1.2 t_back","act 21 -8 SpaceBar 1.0 t_jump_still",
"at 1000 6000 5 21 lawn","shot 21 -8 t_garden","at 435 -326 16 -165 hall","shot -165 -6 t_hall","act -165 -6 W 1.0 t_hall_walk",
"exec pw.Place.Mood 2 set_night","at 4308 2448 0 -159 stand_n","shot -159 -8 t_night","leave esc leave"]
open('D:/PWWork/mahakaran/route_third.txt','w').write("\n".join(L)+"\n")
# doors: shut and open from both sides
D=[("front",(-18,44,0),-69,(83,-217,16),111),("enquiry",(933,-145,16),21,(1195,-45,16),-159),("reading",(-597,-733,16),-159,(-859,-834,16),21),("court",(1913,-575,16),-70,(2007,-838,0),110),("rear",(3892,-6033,0),-70,(4036,-6422,0),110)]
L=["view first first_view"]
for n,a,ya,b,yb in D:
    d=f"door door.lal_dighi.secretariat_{n}"
    L+=[f"at {a[0]} {a[1]} {a[2]} {ya} {n}_side_a",f"shot {ya} 0 {n}_a_shut",f"{d} open {n}_open_a",f"shot {ya} 0 {n}_a_open",f"walk {b[0]} {b[1]} {n}_through",f"shot {yb} 0 {n}_b_open",f"{d} close {n}_close_b",f"shot {yb} 0 {n}_b_shut"]
L+=["leave esc leave"]
open('D:/PWWork/mahakaran/route_doors.txt','w').write("\n".join(L)+"\n")
