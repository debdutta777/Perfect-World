"""jumpcheck.py <walk.csv>: every jump in a walk record: height and time in the air from the samples, lowest first."""
import csv,sys
rows=[(float(r['t']),r['order'],float(r['x']),float(r['y']),float(r['feet']),float(r['speed']),int(r['falling'])) for r in csv.DictReader(open(sys.argv[1]))]
out=[];i=0
while i<len(rows):
    if rows[i][6] and i and rows[i][1].startswith('jumps'):
        j=i
        while j<len(rows) and rows[j][6]: j+=1
        out.append((round(max(r[4] for r in rows[i:j])-rows[i-1][4],1),round(rows[min(j,len(rows)-1)][0]-rows[i-1][0],2),j-i,rows[i][1],rows[i][0],round(rows[i][2]),round(rows[i][3]))); i=j
    else: i+=1
out.sort(); print(len(out)); [print(o) for o in out[:12]]; print(out[-3:])
