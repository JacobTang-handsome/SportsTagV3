import csv,uuid,re
from collections import defaultdict
def uid(x):return str(uuid.uuid5(uuid.NAMESPACE_URL,'sporttag-core-v3/'+x))
root=uid('root')
pins=defaultdict(dict)
for line in open('pads.txt'):
 n,_,_,_,_,_,r,p=line.split()
 pins[r][p]=n
names={'U1':'GND P25 P26 P27 P28 P29 P30 P31 DEC4 DCC VDD GND XL1 XL2 P02 P03 P04 P05 P06 P07 P08 NFC1 NFC2 GND P11 P12 P13 P14 P15 P16 P17 P18 P19 P20 RESET SWCLK SWDIO P22 GND P24 P23','U2':'SDO SDx SCx INT1 VDDIO GND GND VDD INT2 OCS_AUX SDO_AUX CS SPC SDI','U3':'CS DO WP GND DI CLK HOLD VCC','U4':'STAT VSS BAT VDD PROG','U5':'IN GND EN NC OUT'}
def effects(size=1.27,hide=''):return f'(effects (font (size {size} {size})) {hide})'
def prop(key,value,x,y,hide=''):
 return f'(property "{key}" "{value}" (at {x} {y} 0) {effects(1.27,hide)})'
lib=[];items=[]
positions=[(60,85),(155,55),(250,55),(155,130),(250,130),(60,180)]
positions+=[(48+i%5*77,220+i//5*20) for i in range(13)]
positions+=[(355,38+i*22) for i in range(7)]
pcb=open('Core.kicad_pcb').read()
for (r,val,fp,*_),(x,y) in zip(list(csv.reader(open('parts.csv')))[1:],positions):
 x,y=[round(round(z/1.27)*1.27,3) for z in (x,y)]
 data=pins[r];m=(len(data)+1)//2;H=m*2.54;W=12.7 if len(data)>2 else 5.08
 props=prop('Reference',r,0,H+4)+prop('Value',val,0,H+2)
 defs=f'(symbol "{r}_0_1" (rectangle (start {-W} {H})(end {W} {-H})(stroke(width 0.254)(type default))(fill(type background))))'
 terms=''
 for i,(p,n) in enumerate(data.items()):
  left=i<m; dx=(-1 if left else 1)*(W+5.08);dy=H-2.54-(i%m)*5.08
  nm=names[r].split()[i] if r in names else p
  terms+=f'(pin passive line (at {dx} {dy} {0 if left else 180})(length 5.08)(name "{nm}" {effects(1)})(number "{p}" {effects(.9)}))'
  at=f'{x+dx:.3f} {y-dy:.3f}'
  if n=='-':items.append(f'(no_connect(at {at})(uuid "{uid(r+p+"nc")}"))')
  else:items.append(f'(global_label "{n}" (shape bidirectional) (at {at} {180 if left else 0}) (effects(font(size 1.27 1.27))(justify {"right" if left else "left"}))(uuid "{uid(r+p+"net")}"))')
 lib.append(f'(symbol "ST3:{r}" (pin_names(offset 1))(in_bom yes)(on_board yes){props}{defs}(symbol "{r}_1_1" {terms}))')
 vals=prop('Reference',r,x,y-H-5)+prop('Value',val,x,y-H-2.5)+prop('Footprint',fp,x,y,'hide')
 ps=''.join(f'(pin "{p}"(uuid "{uid(r+"pin"+p)}"))' for p in data)
 items.append(f'(symbol(lib_id "ST3:{r}")(at {x} {y} 0)(unit 1)(in_bom yes)(on_board yes)(uuid "{uid(r)}"){vals}{ps}(instances(project "Core"(path "/{root}"(reference "{r}")(unit 1)))))')
 def update(match):
  z=match.group()
  if f'(property "Reference" "{r}"' not in z:return z
  z=re.sub(r'\(path "[^"]+"\)','',z)
  return z.replace('(attr ',f'(path "/{uid(r)}")\n\t\t(attr ',1)
 pcb=re.sub(r'(?ms)^\t\(footprint .*?^\t\)$',update,pcb)
open('Core.kicad_pcb','w').write(pcb)
open('Core.kicad_sch','w').write(f'(kicad_sch(version 20231120)(generator "sporttag")(uuid "{root}")(paper "A3")(title_block(title "SportTag Core / V3")(rev "EVT-A"))(lib_symbols\n'+'\n'.join(lib)+')\n'+'\n'.join(items)+'(sheet_instances(path "/"(page "1"))))')
open('ST3.kicad_sym','w').write('(kicad_symbol_lib(version 20231120)(generator "sporttag")\n'+'\n'.join(lib).replace('symbol "ST3:', 'symbol "')+')')
