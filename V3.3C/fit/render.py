"""Orthographic drawings from actual triangulations. Requires Pillow, system fonts."""
from make import *
from PIL import Image,ImageDraw,ImageFont
from math import radians,cos,sin
canvas=Image.new("RGB",(1620,1130),'#edf2f4')
pen=ImageDraw.Draw(canvas)
ink='#193043'
mut='#526b78'
teal='#097669'
def label(x,y,s,pt=22,color=ink,b=False):
    fn='Arial Bold.ttf' if b else 'Arial Unicode.ttf'
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+fn,pt)
    pen.text((x,y),s,fill=color,font=font,anchor='lm')
pen.rectangle((0,0,1620,100),fill=ink)
label(40,52,'SPORTTAG   /   CORE    V3.3C',36,'white',True)
label(1040,52,'无电试装   /   三维模型投影    ·    尺寸单位 mm',23,'#d4e2e8')
pen.rectangle((30,128,741,1070),fill='white')
pen.rectangle((767,128,1590,1070),fill='white')
label(57,166,'01    装配顺序',27)
label(796,166,'02    轴向剖面',27)
label(1280,166,'USB 侧在左，天线在右',18,mut)
colors=['#36536c','#8ea6b5','#198473','#cfac7e','#f0aa39','#547994','#238986','#cc5629']
def render(items,xc,yc,w,h,scale,az,el,origin):
    a,b=map(radians,[az,el]);f=2
    mat=np.array([[cos(a),sin(a),0],[sin(a)*sin(b),-cos(a)*sin(b),-cos(b)],[sin(a)*cos(b),-cos(a)*cos(b),sin(b)]])
    zbuf=np.full((h*f,w*f),-np.inf)
    img=np.full((h*f,w*f,3),255,np.uint8)
    for m,col in items:
        mesh=m.to_mesh()
        vs=(mesh.vert_properties[:,:3]-origin)@mat.T*scale*f+[w*f/2,h*f/2,0]
        rgb=np.array([int(col[i:i+2],16) for i in (1,3,5)])
        for v in vs[mesh.tri_verts]:
            u,v1,v2=v
            r=v1-u;s=v2-u
            normal=np.cross(r,s)
            if normal[2]>=-1e-9:continue
            x,y=np.maximum(0,np.floor(v[:,:2].min(0)).astype(int))
            X,Y=np.minimum([w*f,h*f],np.ceil(v[:,:2].max(0)).astype(int)+1)
            if X<=x or Y<=y:continue
            j,i=np.ogrid[y:Y,x:X]
            dx,dy=i-u[0],j-u[1]
            t=(s[1]*dx-s[0]*dy)/normal[2];l=(r[0]*dy-r[1]*dx)/normal[2]
            z=u[2]+r[2]*t+s[2]*l
            buf=zbuf[y:Y,x:X]
            mask=(t>=-1e-7)&(l>=-1e-7)&(l+t<=1.0000001)&(z>buf)
            buf[mask]=z[mask]
            shade=.60+.52*max(0,normal@[.42,.67,-.60]/np.linalg.norm(normal))
            img[y:Y,x:X][mask]=np.clip(rgb*shade+3,0,255)
    canvas.paste(Image.fromarray(img).resize((w,h),Image.Resampling.LANCZOS),(xc-w//2,yc-h//2))
spec=[
 (6,262,114,7.8,'独立防脱横梁','穿 8 mm 织带，另系器材'),
 (5,384,124,7.6,'三点压盖','3 个 M2 通孔，密封圈在下方'),
 (4,482,70,8.2,'电池假件','15 x 13.5 x 4.3'),
 (3,588,136,7.6,'带键托盘','四处限位，留出引线孔'),
 (2,714,112,7.6,'PCB 假件','板径 25.4，含 USB 突出部'),
 (1,852,156,6.65,'内壳','从上方装板，取出后接线'),
 (0,996,145,5.7,'封闭外座','底部及侧面无开孔')]
objects=[*parts.values(),seal]
for idx,y,h,k,title,note in spec:
    m=objects[idx];mid=(m.bounding_box()[2]+m.bounding_box()[5])/2
    render([(m,colors[idx])],228,y,366,h,k,29,19,[0,0,mid])
    label(426,y-16,title,23);label(426,y+20,note,18,mut)
half=box(-20,0,-4,40,58,30)
render([(o^half,col) for o,col in zip(objects,colors)],1182,435,786,440,17.4,90,0,[0,0,9])
label(834,669,'外座筒身直径 35.2   /   压盖总高 19.35   /   加横梁高 21.75',21,teal)
label(834,708,'不计紧固件、织带与底部器材连接件。外耳最大横向尺寸约 40.1。',18,mut)
pen.line((798,751,1558,751),fill='#b8cbd1',width=2)
label(799,790,'03    拆下外座后的插线空间',25)
render([(cup,colors[1]),(pcb,colors[2]),(plug,'#df7143')],981,923,347,240,9.0,34,24,[0,-3,7])
label(1180,875,'橙色为线头包胶量规',22,ink)
label(1180,918,'截面 12 x 5，正面抵近母座。',19,mut)
label(1180,957,'尚需验证插入行程、壳体强度、',19,mut)
label(1180,990,'锁紧力、抗冲击与防水。',19,mut)
label(32,1100,'V3.3C    /    模型仅包含装配包络，未画螺钉、导线、胶层与织带。不得直接用于挥棒试验。',19,mut)
canvas.save('SportTag-C.png')
