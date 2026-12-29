#include "shim.h"
#include "sky_cut.inc"
#include "NeighbourhoodTraffic.h"
#include <cstdio>
#include <set>
// Writes the data of the compass picture (argument 1, or standard output) and returns 1 when the sun or a docked bus is in the wrong place.
using namespace PerfectWorld;
int main(int argc,char** argv){
 if(argc>1 && !std::freopen(argv[1],"w",stdout)) { std::fputs("cannot write the output file\n",stderr); return 1; }
 bool good=true; const auto need=[&](bool ok,const char* what){ if(!ok){ good=false; std::fprintf(stderr,"FAIL: %s\n",what); } };
 const auto p=BuildNeighbourhoodPlan(1);
 for(const auto& f:p.Features){ printf("F|%s|%d|%d|%s",f.Id.c_str(),int(f.Kind),int(f.FootprintKind),f.ParentId.c_str()); for(auto& g:f.Geometry) printf("|%d,%d",g.X,g.Y); puts(""); }
 NeighbourhoodTraffic t(p,72); std::size_t most=0; int best=450; for(int m=430;m<590;++m){auto v=t.VehiclesAt({m,30000},{8000,4000,-200},50000); if(v.size()>most){most=v.size();best=m;}}
 t.Reconstruct({best,30000}); printf("T|%d\n",best);
 for(auto& v:t.VehiclesNear({8000,4000,-200},50000)) printf("V|%s|%d|%d|%d|%d|%d\n",v.LaneId.c_str(),int(v.Kind),v.Position.X,v.Position.Y,v.LengthCm,v.WidthCm);
 // One docked bus for each direction of the Main Road, and whether it stands on the crossing.
 const auto* crossing=FindNeighbourhoodFeature(p,"crossing.nabapara.main"); need(crossing!=nullptr,"the main crossing exists");
 std::set<std::string> docked; NeighbourhoodTraffic day(p,72);
 for(int s=420*60;s<540*60 && docked.size()<2;++s) for(auto& v:day.VehiclesAt({s/60,(s%60)*1000},{16000,6000,-200},3000))
  if(v.State==NeighbourhoodVehicleState::DwellingAtBusStop && docked.insert(v.LaneId).second){
   printf("B|%s|%d|%d|%d|%d\n",v.LaneId.c_str(),v.Position.X,v.Position.Y,v.LengthCm,v.WidthCm);
   need(crossing && (v.Position.Y-v.LengthCm/2>=crossing->Bounds.Y1 || v.Position.Y+v.LengthCm/2<=crossing->Bounds.Y0),"a docked bus stays off the main crossing"); }
 need(docked.size()==2,"a bus docks in each direction");
 {const auto noon=PWSky::LightDirection(PWSky::SunOverKolkata(355,700)); need(noon.Y<-0.5 && noon.Z<0,"winter noon light travels north, from a sun in the south");
  const auto morning=PWSky::LightDirection(PWSky::SunOverKolkata(153,450)); need(morning.X<-0.5 && morning.Z<0,"June morning light travels west");
  const auto evening=PWSky::LightDirection(PWSky::SunOverKolkata(153,1020)); need(evening.X>0.5,"June evening light travels east");}
 struct S{const char*n;int d;double m;}; for(S s:{S{"21 December, solar noon",355,695},S{"21 December, 08:00",355,480},S{"21 December, 16:00",355,960},S{"2 June, 07:30",153,450},S{"21 June, solar noon",172,698}}){
  const auto q=PWSky::SunOverKolkata(s.d,s.m); const auto l=PWSky::LightDirection(q); printf("S|%s|%.3f|%.3f|%.5f|%.5f|%.5f\n",s.n,q.Elevation,q.Azimuth,l.X,l.Y,l.Z);}
 struct G{const char*n;double a,o;}; for(G g:{G{"New Town Gate",22.5786,88.4718},G{"Maidan Gate",22.5565,88.3480},G{"Howrah Yard Gate",22.5896,88.3335},G{"Canal Works Gate",22.6082,88.3692}}){auto c=CityFrame::GeoToCity({g.a,g.o}); printf("G|%s|%.1f|%.1f\n",g.n,c.XCm,c.YCm);} 
 return good?0:1;
}
