from pathlib import Path
import csv,re
g=Path('gerber')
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

layers=list(g.glob('*_Cu.*'))
assert len(layers)==4
for p in layers:
 print(p,check(p))
 assert not any(check(p))
# At the boundary use a 1 nm tolerance for printed decimals.
for l in Path('pads.txt').read_text().splitlines():
 n,x,y,w,h,side,ref,no=l.split();x,y,w,h=map(float,(x,y,w,h))
 assert y-h/2 >= -7.200001 and (x+w/2<=-.499999 or x-w/2>=3.899999 or y-h/2>=-4.100001),l
for l in Path('routes.txt').read_text().splitlines():
 n,x,y,z,u,v,t=l.split();x,y,u,v=map(float,(x,y,u,v));r=.075 if z==t else .25
 assert min(y,v)-r>=-7.200001 and (max(x,u)+r<=-.499999 or min(x,u)-r>=3.899999 or min(y,v)-r>=-4.100001),l

refs=[t for r in csv.DictReader(open('RFQ-BOM.csv')) for t in r['Designator'].split(',')]
parts=[p['Ref'] for p in csv.DictReader(open('pos.csv')) if not p['Ref'].startswith('TP')]
assert len(set(refs))==len(refs)==31 and sorted(refs)==sorted(parts)
print('Copper regions and refdes checked. Manually review orientation, footprints and DFM.')

# Validate actual X2 aperture geometry and position at each charger land.
def flashes(filename):
 ap={};out={};d=None
 for l in (g/filename).read_text().splitlines():
  m=re.match(r'%ADD(\d+)RoundRect,([.0-9X-]+)\*%',l)
  if m:
   a=list(map(float,m[2].split('X')))
   assert len(a)==10 and a[-1]%180==0
   ap[int(m[1])]=tuple(round(2*(abs(v)+a[0]),5) for v in a[1:3])
  if re.fullmatch(r'D\d+\*',l):d=int(l[1:-1])
  m=re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*',l)
  if m and d in ap:out[(int(m[1]),int(m[2]))]=ap[d]
 return out
for file,center in [('Core-B_Paste.gbp',(.85,1.38)),('Core-B_Cu.gbl',(.9,1.5))]:
 f=flashes(file)
 assert f[107300000,-102950000]==center
 for x in (106250000,108350000):
  for i in range(5):assert f[x,-102150000-400000*i]==(.5,.2)
print('DLH0010A copper and paste dimensions verified')
