"""Generate drilling table and an unmirrored top-view probe guide concept."""
import csv,math
from pathlib import Path
points=[]
for row in csv.DictReader(open('../hardware/parts.csv')):
 if row['ref'].startswith('TP'):
  points.append((row['ref'],row['part'],float(row['x_mm']),-float(row['y_mm'])))
assert len(points)==7
pitch=min(math.hypot(x-u,y-v) for i,(_,_,x,y) in enumerate(points) for _,_,u,v in points[i+1:])
assert pitch>2.0
print('pitch',pitch)
with open('Probe.csv','w') as f:
 w=csv.writer(f);w.writerow(['Ref','Net','X right mm','Y toward antenna mm','pad diameter mm'])
 for i,p in enumerate(points):w.writerow([*p,1.5 if i<2 else 1])
with open('Guide.scad','w') as f:
 print('''// Concept, dimensions in mm. Front view, USB at negative Y.
// Verify probe barrel fit and compressed tip travel before manufacture.
// Use nonconductive plate, fixture spacers and separate PCB nest.
// Keep plate underside above tallest component. Never clamp on U1 or U2.
$fn=64;
bore=1.0; // placeholder, depends on sleeve
h=3;
module hole(x,y,d){translate([x,y,-1])cylinder(d=d,h=h+2);}
difference(){
 translate([-20,-18,0])cube([40,36,h]);
 for(x=[-16,16]) for(y=[-14,14]) hole(x,y,3.3);
 // USB orientation notch
 translate([-4,-19,-1])cube([8,4,h+2]);''',file=f)
 for ref,net,x,y in points:print(f' hole({x},{y},bore); // {ref} {net}',file=f)
 print('}',file=f)
