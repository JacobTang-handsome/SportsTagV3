from pathlib import Path
from html import escape
out=open('Review.svg','w')
def emit(s):print(s,file=out)
emit('''<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="840" viewBox="0 0 1320 840">
<defs>
<linearGradient id="rim"><stop stop-color="#313939"/><stop offset=".36" stop-color="#636b69"/><stop offset=".9" stop-color="#242d2c"/><stop offset="1" stop-color="#37403e"/></linearGradient>
<linearGradient id="ceramic" x2=".55" y2="1"><stop stop-color="#fffefa"/><stop offset="1" stop-color="#dadcd5"/></linearGradient>
<filter id="soft" x="-40%" y="-80%" width="180%" height="300%"><feGaussianBlur stdDeviation="17"/></filter>
</defs><rect width="1320" height="840" fill="#f3f3ee"/>
<g font-family="Helvetica,Arial,sans-serif" fill="#152a29">
<text x="54" y="65" font-size="35" font-weight="bold">SportTag  /  Core</text>
<text x="1260" y="61" text-anchor="end" font-size="17" letter-spacing="3">GEN 03    ·    EVT A</text>
<path d="M54 94H1266 M54 492H1266" stroke="#bac4bb"/>
<ellipse cx="325" cy="385" rx="205" ry="46" fill="#0e2423" opacity=".26" filter="url(#soft)"/>
<path d="M103 238v91a217 89 0 0 0 434 0v-91" fill="url(#rim)"/>
<path d="M103 272v62a217 89 0 0 0 434 0v-62a217 89 0 0 1-434 0" fill="#222d2d"/>
<path d="M103 273a217 89 0 0 0 434 0" fill="none" stroke="#64706a" stroke-width="2"/>
<ellipse cx="320" cy="237" rx="217" ry="90" fill="#bfc4bb"/>
<ellipse cx="320" cy="232" rx="210" ry="86" fill="url(#ceramic)"/>
<path d="M126 223l25 1v16l-25 1z" fill="#707976"/>
<g transform="translate(320 235) scale(1 .52)" stroke="#2d3934" stroke-linecap="round" stroke-width="7"><path d="M-25 12l12-24 M-7 12L5-12"/><path d="M11 12l12-24" stroke="#a0ba38"/></g>
<text x="320" y="463" text-anchor="middle" font-size="16" letter-spacing="2">Ø 30.1 × 13.95 MM   /   NOMINAL</text>
<text x="660" y="143" font-size="17" letter-spacing="3">SECTION    /    USB-C EDGE</text>''')
def box(x,y,w,h,color):
 emit(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')
def label(x,y,s,sz=16):
 emit(f'<text x="{x}" y="{y}" font-size="{sz}">{escape(s)}</text>')
def layer(x,z,w,h,col):box(850+12*(x-w/2),381-12*(z+h),12*w,12*h,col)
for side in [-1,1]:
 layer(side*13.6,0,1.3,12,'#7b8582');layer(side*14.65,0,.8,8,'#253334')
layer(0,-.75,30.1,.75,'#253334');layer(0,0,28.5,.9,'#7b8582')
layer(0,12,28.5,1.2,'#afb4aa');layer(-2,8.4,12,3.2,'#aec4be');layer(3,5.95,16,2.1,'#677b7c')
layer(0,4.95,25.4,1,'#268673');layer(1.7,2.75,5.3,2.2,'#303936');layer(-13.6,1.05,1.3,3.9,'#f3f3ee');layer(-9.6,1.65,6.8,3.3,'#a5a99d')
for z,x,t in [(12.65,10,'Bonded lid'),(10,3,'Cell envelope'),(7,9,'BLE module'),(5.45,12,'1.0 mm PCB'),(3.8,4,'SPI flash'),(-.35,13,'Removable seal')]:
 y=381-12*z;emit(f'<path d="M{850+12*x} {y}H1060" stroke="#839992"/>');label(1072,y+5,t,15)
label(672,430,'USB-C     /     Cover removed for charging',15)
for side,cx in enumerate([213,659]):
 label(cx-145,534,['01    /    FRONT','02    /    BACK  ·  MIRRORED'][side],16)
 emit(f'<g transform="translate({cx} 679) scale({-10 if side else 10} 10)"><circle r="12.7" fill="#144640"/><path d="M-6 -7.2H6V-10 Q0 -15 -6 -10Z" fill="#437063"/>')
 for l in open('../hardware/routes.txt'):
  n,x,y,z,u,v,w=l.split()
  if z!=w:emit(f'<circle cx="{x}" cy="{y}" r=".225" fill="#cebf95"/><circle cx="{x}" cy="{y}" r=".1" fill="#0b302b"/>')
  elif int(z)==side:emit(f'<path d="M{x} {y} L{u} {v}" stroke="#61a99a" stroke-width=".15"/>')
 for l in open('../hardware/pads.txt'):
  n,x,y,w,h,z,ref,p=l.split()
  if int(z) in (side,2):box(float(x)-float(w)/2,float(y)-float(h)/2,w,h,'#e5c582')
 emit('</g>')
label(904,534,'03    /    RECORDING',16)
for y,t,s in [(602,'480 Hz','Nominal sample rate'),(680,'512 × 1.5 s','8 MiB · event storage'),(758,'BLE','Indexed downloads · CRC32')]:
 label(904,y,t,30);label(904,y+23,s,15)
emit('</g></svg>')
