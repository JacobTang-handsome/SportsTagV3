"""Independent 2D copper check. Closed rectangular pad bounds, capsule tracks."""
from math import hypot
from itertools import combinations
import csv
def pt(p,a,b):
 x,y=p;u,v=a;dx,dy=b[0]-u,b[1]-v
 t=max(0,min(1,((x-u)*dx+(y-v)*dy)/(dx*dx+dy*dy or 1)))
 return hypot(x-u-t*dx,y-v-t*dy)
def cross(a,b,c):
 return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def gap(a,b,c,d):
 if cross(a,b,c)*cross(a,b,d)<0 and cross(c,d,a)*cross(c,d,b)<0:return 0
 return min(pt(a,c,d),pt(b,c,d),pt(c,a,b),pt(d,a,b))
objects=[]
for l in open('pads.txt'):
 n,x,y,w,h,z,r,p=l.split();x,y,w,h=map(float,[x,y,w,h])
 objects.append((n if n!='-' else r+p,int(z),[(x+i*w/2,y+j*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],0,r+'.'+p))
for l in open('routes.txt'):
 n,x,y,z,u,v,t=l.split()
 objects.append((n,int(z) if z==t else 2,[(float(x),float(y)),(float(u),float(v))],.075 if z==t else .225,l.strip()))
def dist(a,b):
 A,B=a[2],b[2]
 for P,Q in [(A,B),(B,A)]:
  if len(P)==4 and P[0][0]<=Q[0][0]<=P[2][0] and P[0][1]<=Q[0][1]<=P[2][1]:return 0
 return min(gap(i,j,k,l) for i,j in zip(A,A[1:]+A[:1]) for k,l in zip(B,B[1:]+B[:1]))-a[3]-b[3]
ds=[]
for a,b in combinations(objects,2):
 if a[1]!=b[1] and 2 not in [a[1],b[1]]:continue
 if a[0]==b[0]:
  if {a[3],b[3]}=={0,.225} and dist(a,b)<0:print('pad/via',a[-1],b[-1])
  continue
 d=dist(a,b);ds.append(d)
 if d<.139999:print('short/clearance',round(d,3),a[-1],b[-1])
edge=min(12.7-hypot(x,y)-r for _,_,P,r,_ in objects for x,y in P)
print('Minimum unlike-net gap %.3f mm, outline margin %.3f mm'%(min(ds),edge))
assert min(ds)>.139999 and edge>.35
