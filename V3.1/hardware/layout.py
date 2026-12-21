"""Run with KiCad 10 pcbnew and FP pointing at the KiCad footprint directory."""
import os,csv,math
import pcbnew as k
B=k.BOARD()
B.SetCopperLayerCount(4)
B.GetDesignSettings().SetBoardThickness(1000000)
mm=k.FromMM
def xy(x,y):return k.VECTOR2I(mm(100+x),mm(100+y))
edge=k.PCB_SHAPE(B);edge.SetShape(k.SHAPE_T_CIRCLE);edge.SetLayer(k.Edge_Cuts);edge.SetCenter(xy(0,0));edge.SetEnd(xy(12.7,0));edge.SetWidth(mm(.05));B.Add(edge)
nets={}
bom=csv.writer(open('parts.csv','w'));bom.writerow('ref part footprint x_mm y_mm side'.split())
pads=open('pads.txt','w')
def add(ref,val,lib,x,y,side,pins):
 a,b=lib.split(':');m=k.FootprintLoad(('./' if a=='ST31' else os.environ['FP']+'/')+a+'.pretty',b)
 m.SetFPID(k.LIB_ID(a,b));m.SetReference(ref);m.SetValue(val);m.SetPosition(xy(x,y))
 B.Add(m)
 if side:m.Flip(m.GetPosition(),k.FLIP_DIRECTION_LEFT_RIGHT)
 for f in [m.Reference(),m.Value()]:f.SetVisible(False)
 bom.writerow([ref,val,lib,x,y,'B' if side else 'F'])
 if isinstance(pins,str):pins={str(i+1):v for i,v in enumerate(pins.split())}
 for q in m.Pads():
  n=pins.get(q.GetNumber(),'-')
  if n!='-':
   if n not in nets:
    nets[n]=k.NETINFO_ITEM(B,n);B.Add(nets[n])
   q.SetNet(nets[n])
  pos=q.GetPosition();size=q.GetSize()
  w,h=size.x,size.y
  if abs(q.GetOrientationDegrees())%180>45:w,h=h,w
  print(n,round(pos.x/1e6-100,5),round(pos.y/1e6-100,5),w/1e6,h/1e6,2 if q.GetDrillSize().x else side,ref,q.GetNumber(),file=pads)
add('U1','MDBT42Q-512KV2','ST31:MDBT42Q_NC40_41',0,-3,0,dict(zip('1 2 3 4 5 11 12 24 26 27 31 29 35 36 37 39'.split(),'GND FCS FMISO FMOSI FCLK VDD GND GND INT MISO CS SCK RESET SWCLK SWDIO GND'.split()))|{'28':'MOSI'})
add('U2','LSM6DSV320XTR','Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y',8,0,0,'MISO GND GND INT VDD GND GND VDD - - - CS SCK MOSI')
add('U3','W25Q64JVSSIQ','Package_SO:SOIC-8_5.3x5.3mm_P1.27mm',0,-1.7,1,'FCS FMISO VDD GND FMOSI FCLK VDD VDD')
s='Package_TO_SOT_SMD:SOT-23-5'
add('U4','MCP73831T-2ACI/OT',s,7.6,4.25,1,'- GND BAT USB PROG')
add('U5','TLV75530PDBVR',s,-7,3,1,'BAT GND BAT - VDD')
add('J1','USB4125-GF-A','Connector_USB:USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal',0,9.6,1,dict(A5='CC1',B5='CC2',A9='USB',B9='USB',A12='GND',B12='GND',SH='GND'))
def small(ref,val,x,y,side,pins,big=False):
 a=ref[0];lib='Capacitor' if a=='C' else 'Resistor'
 add(ref,val,lib+'_SMD:'+a+('_0603_1608Metric' if big else '_0402_1005Metric'),x,y,side,pins)
small('C1','4.7u 10V',-7.35,2.5,0,'GND VDD',1)
small('C2','100n',6.95,3.25,0,'VDD GND')
small('C3','100n',9.95,3.25,0,'GND VDD')
small('C4','100n',-6.3,-3.6,1,'VDD GND')
small('C5','4.7u 10V',7.2,6.95,1,'GND BAT',1)
small('C6','4.7u 10V',6.9,.25,1,'GND USB',1)
small('C7','4.7u 10V',-7,5.6,1,'GND BAT',1)
small('C8','2.2u 10V',-7,.4,1,'VDD GND',1)
small('R1','49.9k',7,1.65,1,'GND PROG')
small('R2','5.1k',1.5,8,0,'GND CC1')
small('R3','5.1k',-1.5,8,0,'CC2 GND')
small('R4','47k',10.1,-2.5,0,'VDD CS')
small('R5','47k',6.3,-3.7,1,'FCS VDD')
for i,(n,x,y) in enumerate([('BAT',-9.6,4.8),('GND',-7,5.35),('SWDIO',6.85,-6.25),('SWCLK',9.15,-6.25),('RESET',8.9,-4.05),('VDD',6.7,-2.9),('GND',-9,-2)]):
 add('TP'+str(i+1),n,'TestPoint:TestPoint_Pad_D'+('1.5' if i<2 else '1.0')+'mm',x,y,0,n)
pads.close()
if os.path.exists('routes.txt'):
 for line in open('routes.txt'):
  n,x,y,z,u,v,w=line.split();a=xy(float(x),float(y));b=xy(float(u),float(v))
  if z!=w:
   t=k.PCB_VIA(B);t.SetPosition(a);t.SetWidth(mm(.50));t.SetDrill(mm(.30));t.SetLayerPair(k.F_Cu,k.B_Cu)
  else:
   t=k.PCB_TRACK(B);t.SetStart(a);t.SetEnd(b);t.SetWidth(mm(.15));t.SetLayer([k.F_Cu,k.B_Cu][int(z)])
  t.SetNet(nets[n]);B.Add(t)
for l,n in [(k.In1_Cu,'GND'),(k.In2_Cu,'VDD'),(k.F_Cu,'GND'),(k.B_Cu,'GND')]:
 z=k.ZONE(B);z.SetLayer(l);z.SetNet(nets[n]);z.SetLocalClearance(mm(.16));z.SetMinThickness(mm(.15));z.SetPadConnection(k.ZONE_CONNECTION_FULL)
 z.Outline().NewOutline()
 for x,y in [(-13,-7),(13,-7),(13,13),(-13,13)]:z.Outline().Append(xy(x,y))
 B.Add(z)
k.SaveBoard('Core.kicad_pcb',B)
