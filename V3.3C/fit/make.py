"""V3.3C unpowered fit gauges. Units mm, physical +Y toward antenna. No load rating."""
from manifold3d import Manifold as M, Error
from itertools import combinations
from math import sin,cos,radians
from pathlib import Path
import struct, csv
import numpy as np
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib
def cyl(r,z,h,x=0,y=0,n=144):
    return M.cylinder(h,r,r,n).translate((x,y,z))
def box(x,y,z,w,d,h):
    return M.cube((w,d,h)).translate((x-w/2,y-d/2,z))
def ann(ri,ro,z,h):
    return cyl(ro,z,h)-cyl(ri,z-.1,h+.2)
def spin(m,a):
    return m.rotate((0,0,a))
def pin(r,a,z,h,radius):
    return spin(cyl(radius,z,h,r,0,48),a)
posts=[0,180,55,125,-51,-129]
cup=cyl(15.2,0,15.35)-cyl(12.88,1,16)-cyl(13.55,9.25,8)
for a in posts:cup+=pin(12.68,a,.94,4.01,.84)
# Keep continuous floor under USB, provide clearance for 12x5 cable gauge.
cup-=box(0,-13.8,.60,12.8,4.0,5.68)
cup-=box(0,-12.175,5.20,9.7,2.35,10.3)
cup-=box(15.2,0,-.1,2,3.4,13.5)
cup+=box(-13.405,0,9.25,.89,2.8,5.85)
# Bridge the PCB only over non-populated rim. Pad with selected shims after gauging.
tray=cyl(13.35,9.25,.85)-box(-10,-4.6,9.1,3.8,4.2,1.3)-box(-13.2,0,9,1.2,3.04,2)
for a in [0,180,55,125]:
    tray+=pin(12.13,a,6.1,3.4,.56)
    tray+=pin(12.13,a,10,5.20,.82)
for x in [-8.16,8.16]:
    for y in [-.6,-8.1]:tray+=box(x,y,10,.6,2,2.1)
for y,w in [(-11.17,7),(3.67,10)]:tray+=box(0,y,10,w,.6,2.1)
# PCB dummy includes main package envelopes and top/bottom passives by placement.
pcb=cyl(12.7,4.95,1)
pcb+=box(0,3,5.94,10,16,2.21)+box(0,0,4.05,3,2.5,.91)
pcb+=box(-6.7,1.95,2.7,7.8,5.3,2.26)+box(0,-9.55,1.65,8.94,6.9,3.31)
pcb+=box(7.3,-2.95,4.1,2.2,2.2,.86)+box(-7,-3,3.55,3.1,3,1.41)
pcb+=box(8.12,0,5.94,3.1,3,1.41)
with open('../../V3.3B/review/pos.csv') as f:
    for row in csv.DictReader(f):
        if row['Ref'][0] not in 'CRD':continue
        w,d,h=(1.65,.9,.95) if '0603' in row['Package'] else (1.05,.55,.6)
        pcb+=box(float(row['PosX'])-100,float(row['PosY'])+100,5.94 if row['Side']=='top' else 4.95-h,w,d,h+.01)
cell=box(0,-3.75,10.10,15,13.5,4.3)
# No ports in receiver. Three external M2 through holes outside gasket.
def flanged(z,h):
    m=cyl(17.6,z,h)
    for a in (0,120,240):
        m+=pin(19.35,a,z,h,3.15)
        m-=pin(19.35,a,z-.1,h+.2,1.15)
    return m
base=flanged(-1.8,17.15)-cyl(15.4,0,18)
base+=box(15.05,0,-.05,1.3,3.06,13.05)
base-=ann(15.75,17.25,14.75,.8)
lid=flanged(15.35,2.2)
# Gasket represented at installed height; cut actual 0.8 mm sheet separately.
seal=ann(16.025,16.975,14.75,.60)
# Independent crossbar for a webbing loop around an external fixture.
keeper=box(0,0,17.55,12,44,2.4)
for y in (-19.5,19.5):keeper-=box(0,y,17.4,8.8,1.8,3)
plug=box(0,-18,0.82,12,10,5)
parts=dict(receiver=base,cup=cup,board=pcb,tray=tray,pack=cell,lid=lid,keeper=keeper)
def clear(label,a,b):
    vol=(a^b).volume()
    assert abs(vol)<1e-6,(label,vol)
def check():
    for k,m in parts.items():
        assert m.status()==Error.NoError and len(m.decompose())==1 and m.volume()>0,k
    for (s,a),(t,b) in combinations(dict(**parts,compressed_seal=seal).items(),2):clear(s+'/'+t,a,b)
    for i in range(1,62):
        z=i*.25
        clear('board insertion',pcb.translate((0,0,z)),cup)
        clear('tray insertion',tray.translate((0,0,z)),cup+pcb)
        clear('cup insertion',cup.translate((0,0,z)),base)
    clear('charging gauge',plug,cup+pcb+tray)
    print('PASS 8 solids, 28 final pairs, 183 sampled insertion poses, undocked cable gauge')
def save(m):
    mesh=m.to_mesh()
    v=mesh.vert_properties[:,:3].astype('<f4').copy()
    v[:,2]-=v[:,2].min()
    tri=v[mesh.tri_verts]
    normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    length=np.linalg.norm(normal,axis=1)
    assert length.min()>0
    normal/=length[:,None]
    edges={}
    for a,b,c in tri:
        for x,y in ((a,b),(b,c),(c,a)):
            e=tuple(sorted((tuple(x),tuple(y))))
            edges[e]=edges.get(e,0)+1
    assert set(edges.values())=={2}
    return struct.pack('<80sI',b'SportTag V3.3C FIT ONLY mm',len(tri))+b''.join(struct.pack('<12fH',*n,*t.ravel(),0) for n,t in zip(normal,tri))
if __name__=='__main__':
    check()
    with ZipFile('SportTag-C-fit.zip','w',ZIP_DEFLATED) as z:
        for name,m in parts.items():
            data=save(m)
            print(name,np.round(np.ptp(np.array(m.bounding_box()).reshape(2,3),axis=0),3),len(data),hashlib.sha256(data).hexdigest()[:10])
            from zipfile import ZipInfo
            z.writestr(ZipInfo(name+'.stl'),data,compress_type=ZIP_DEFLATED)
        if Path('PRINT.md').exists():z.writestr(ZipInfo('PRINT.md'),Path('PRINT.md').read_bytes(),compress_type=ZIP_DEFLATED)
