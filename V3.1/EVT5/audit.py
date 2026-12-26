"""KiCad X2 linear Gerber region scan, plus unchanged drills, BOM, positions and pads."""
import csv,re,zipfile,math
from pathlib import Path
old=Path('../quote')
g=Path('gerber')
def norm(p):
 return [l for l in p.read_text().splitlines() if 'AperFunction' not in l and 'CreationDate' not in l and 'date ' not in l]
assert len(list(g.glob('Core*')))==13
for p in g.glob('Core*'):
 if p.suffix not in ('.gbrjob','.gtl','.gbl','.g1','.g2'):
  assert norm(p)==norm(old/'gerber'/p.name),p
assert Path('pos.csv').read_bytes()==(old/'pos.csv').read_bytes()
def check(p):
 s=p.read_text()
 assert 'FSLAX46Y46' in s and '%LPC' not in s and 'G02*' not in s and 'G03*' not in s
 def polygons():
  for block in re.findall('G36[*](.*?)G37[*]',s,re.S):
   assert block.count('D02*')==1
   coords=[(int(x)*1e-6,-int(y)*1e-6) for x,y in re.findall(r'X(-?\d+)Y(-?\d+)D0[12][*]',block)]
   assert len(coords)==block.count('D01*')+1
   yield coords
 # Scan at every height interval separated by vertices and box-edge crossings.
 def enters(poly,l,r,t,b):
  edges=list(zip(poly,poly[1:]+poly[:1]))
  ys={t,b}
  for (x,y),(u,v) in edges:
   if t<y<b:ys.add(y)
   for boundary in [l,r]:
    if min(x,u)<boundary<max(x,u):
     z=y+(boundary-x)*(v-y)/(u-x)
     if t<z<b:ys.add(z)
  a=sorted(ys)
  for y0,y1 in zip(a,a[1:]):
   if y1-y0<1e-8:continue
   z=(y0+y1)/2
   xs=sorted(x+(z-y)*(u-x)/(v-y) for (x,y),(u,v) in edges if min(y,v)<z<max(y,v))
   assert len(xs)%2==0
   if any(min(x2,r)-max(x1,l)>1e-7 for x1,x2 in zip(xs[::2],xs[1::2])):return True
  return False
 ps=list(polygons());assert ps
 return [any(enters(poly,*box) for poly in ps) for box in [(87,113,87,92.8),(99.5,103.9,92.8,95.9)]]
for p in sorted(g.glob('*_Cu.*')):
 prev=old/'gerber'/p.name
 strip=lambda f: re.sub(r'G36[*].*?G37[*]','', '\n'.join(norm(f)),flags=re.S)
 assert strip(p).split()==strip(prev).split(),p
 print(p.name,'pour overlap [cap, notch]',check(prev),'->',check(p))
 assert not any(check(p))
# At the boundary use a 1 nm tolerance for printed decimals.
for l in Path('../hardware/pads.txt').read_text().splitlines():
 n,x,y,w,h,side,ref,no=l.split();x,y,w,h=map(float,(x,y,w,h))
 assert y-h/2 >= -7.200001 and (x+w/2<=-.499999 or x-w/2>=3.899999 or y-h/2>=-4.100001),l
for l in Path('../hardware/routes.txt').read_text().splitlines():
 n,x,y,z,u,v,t=l.split();x,y,u,v=map(float,(x,y,u,v));r=.075 if z==t else .25
 assert min(y,v)-r>=-7.200001 and (max(x,u)+r<=-.499999 or min(x,u)-r>=3.899999 or min(y,v)-r>=-4.100001),l
rows=list(csv.DictReader((old/'BOM-LCSC.csv').open()))
refs=[v for row in rows for v in row['Designator'].split(',')]
assert len(set(refs))==len(refs)==19 and sorted(refs)==sorted(r['Designator'] for r in csv.DictReader((old/'CPL.csv').open()))
assert sum(int(r['Qty per board']) for r in rows)==19
with open('BOM-JLC.csv','w') as f,open('Procurement-5.csv','w') as h:
 a=csv.writer(f);a.writerow(['Comment','Designator','Footprint','LCSC Part #'])
 b=csv.writer(h);b.writerow(['Manufacturer','MPN','LCSC Part #','Qty per board','Net qty for 5 before attrition'])
 for r in rows:
  a.writerow([r['MPN'],r['Designator'],r['Footprint'],r['LCSC Part #']])
  b.writerow([r['Manufacturer'],r['MPN'],r['LCSC Part #'],r['Qty per board'],5*int(r['Qty per board'])])
Path('CPL.csv').write_bytes((old/'CPL.csv').read_bytes())
assert 'Found 0 DRC violations' in Path('check.rpt').read_text()
with zipfile.ZipFile('EVT5-Gerber-DFM.zip','w',8) as z:
 for p in sorted(g.glob('Core*')):z.write(p,p.name)
print('19 placements x 5 = 95. All 13 Gerber package files present. Single-board RFQ only.')
