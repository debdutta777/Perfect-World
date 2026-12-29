# Independent transverse Mercator: Gauss-Krueger as analytic continuation of the meridian arc (complex Newton + Gauss-Legendre).
from decimal import Decimal
import cmath, math
a=6378137.0; f=1/298.257223563; e2=f*(2-f); e=math.sqrt(e2)
def gl(n):
    out=[]
    for i in range(n):
        x=math.cos(math.pi*(i+.75)/(n+.5))
        for _ in range(100):
            p0,p1=1.0,x
            for k in range(2,n+1): p0,p1=p1,((2*k-1)*x*p1-(k-1)*p0)/k
            d=n*(x*p1-p0)/(x*x-1); dx=p1/d; x-=dx
            if abs(dx)<1e-16: break
        out.append((x,2/((1-x*x)*d*d)))
    return out
G=gl(24)
iso=lambda p: cmath.atanh(cmath.sin(p))-e*cmath.atanh(e*cmath.sin(p))
def arc(p0,p1):
    m=(p0+p1)/2;h=(p1-p0)/2
    return a*(1-e2)*h*sum(w*(1-e2*cmath.sin(m+h*x)**2)**-1.5 for x,w in G)
def tm(lat,lon,lat0=22.555,lon0=88.37):
    t=iso(math.radians(lat))+1j*math.radians(lon-lon0); p=complex(math.radians(lat),0)
    for _ in range(30):
        d=(iso(p)-t)*cmath.cos(p)*(1-e2*cmath.sin(p)**2)/(1-e2); p-=d
        if abs(d)<1e-16: break
    z=arc(math.radians(lat0),p); return z.imag,z.real
for n,la,lo in [("origin",22.555,88.37),("sw",22.43,88.22),("se",22.43,88.52),("nw",22.68,88.22),("ne",22.68,88.52),("canal works",22.6082,88.3692),("dockyard",22.5183,88.3077),("maidan",22.5565,88.3480),("newtown",22.5786,88.4718),("nabapara",22.6103,88.37)]:
    E,N=tm(la,lo); print(f'{{"{n}", {la}, {lo}, {E:.6f}, {N:.6f}}},')
