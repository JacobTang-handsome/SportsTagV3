"""Manufacturing study in mm. Z+ faces athlete. The USB opening faces -Y."""
from math import sin,cos,pi
from collections import Counter
import struct
N=192
# Meridian order: bottom centre, outside up, inside down, inner centre.
cup=[(0,0),(13.65,0),(14.25,.6),(14.25,1.05),(14.25,4.95),(14.25,8.2),(14.25,12),(12.95,12),(12.95,4.95),(12.95,1.05),(0,1.05)]
# The pocket cut should not meet the floor at a non-manifold vertex.
cup[9]=(12.95,1.05)
cup[10]=(0,.9)
cup.insert(10,(12.95,.9))
lid=[(0,12),(14.25,12),(14.25,12.5),(13.55,13.2),(12.9,13.2),(11.2,13.2),(0,13.2)]
# Silicone boot dimensions in free state. Diameter increases after stretch.
boot=[(0,-.75),(13.85,-.75),(14.9,.3),(14.9,8),(14.1,8),(14.1,7.3),(13.97,7.1),(14.1,6.9),(14.1,6.4),(13.97,6.2),(14.1,6),(14.1,.55),(13.55,0),(0,0)]
def point(r,z,i):
 a=(i%N)*2*pi/N
 return (round(r*cos(a),6),round(r*sin(a),6),z)
def mesh(name,profile):
 faces=[]
 def quad(a,b,c,d):
  for f in [(a,b,c),(a,c,d)]:
   if len(set(f))==3:faces.append(f)
 def q(j,i):return point(*profile[j],i)
 for i in range(N):
  for j in range(len(profile)-1):
   if name=='Cup' and 131<=i<157 and j in (3,8):continue
   if name=='Lid' and 91<=i<101 and j==4:continue
   quad(q(j,i),q(j,i+1),q(j+1,i+1),q(j+1,i))
 if name=='Cup':
  for i in range(131,157):
   quad(q(3,i),q(3,i+1),q(9,i+1),q(9,i))
   quad(q(4,i+1),q(4,i),q(8,i),q(8,i+1))
  for i,j,k,l,m in [(131,3,9,8,4),(157,9,3,4,8)]:quad(q(j,i),q(k,i),q(l,i),q(m,i))
 if name=='Lid':
  def r(j,i):return point(profile[j][0],12.6,i)
  for i in range(91,101):
   quad(q(4,i),q(4,i+1),r(4,i+1),r(4,i))
   quad(r(4,i),r(4,i+1),r(5,i+1),r(5,i))
   quad(r(5,i),r(5,i+1),q(5,i+1),q(5,i))
  i=91;quad(q(4,i),r(4,i),r(5,i),q(5,i))
  i=101;quad(q(5,i),r(5,i),r(4,i),q(4,i))
 edges=Counter((a,b) for f in faces for a,b in zip(f,f[1:]+f[:1]))
 assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
 def normal(a,b,c):
  u=[x-y for x,y in zip(b,a)];v=[x-y for x,y in zip(c,a)]
  return [u[j-2]*v[j-1]-u[j-1]*v[j-2] for j in range(3)]
 vol=0
 with open(name+'.stl','w') as out:
  print('solid '+name,file=out)
  for a,b,c in faces:
   t=normal(a,b,c);mag=sum(x*x for x in t)**.5
   vol+=sum(x*y for x,y in zip(t,a))/6
   print('facet normal '+' '.join('%.7g'%(x/mag) for x in t)+'\nouter loop',file=out)
   for p in (a,b,c):print('vertex',*p,file=out)
   print('endloop\nendfacet',file=out)
  print('endsolid '+name,file=out)
 assert vol>0
 print(name,len(faces),'triangles, volume %.2f mm3'%vol)
if __name__=='__main__':
 for n,p in [('Cup',cup),('Lid',lid),('Boot',boot)]:mesh(n,p)
