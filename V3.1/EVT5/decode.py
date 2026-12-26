"""Decode an SWD dump from bench.c. No BLE, no flash, no smoothing."""
import struct,csv,statistics as st,json,sys
from pathlib import Path
def decode(data):
 if len(data)!=21044:raise ValueError('length')
 version,lo,hi,state,err,over,n,peak,fine,imu,jedec=struct.unpack_from('<8IiII',data)
 if (version,state,err,over,n,imu,jedec)!=(0x45563501,2,0,0,3000,0x73,0xef4017) or not -128<=fine<=127:
  raise ValueError(('header',version,state,err,over,n,imu,jedec,fine))
 groups=[]
 for tag,raw in struct.iter_unpack('<B6s',data[44:]):
  kind,c=tag>>3,(tag>>1)&3
  if kind not in (1,2,4,29):raise ValueError(('unexpected tag',tag))
  if not groups or c!=groups[-1][0]:
   if groups and (c-groups[-1][0])%4!=1:raise ValueError('counter gap')
   groups.append((c,{}))
  d=groups[-1][1]
  if kind in d:raise ValueError('duplicate')
  d[kind]=raw
 rows=[];last=None;elapsed=0
 for i,(c,d) in enumerate(groups):
  if len(d)<4:
   if i in (0,len(groups)-1):continue
   raise ValueError('incomplete slot')
  t=int.from_bytes(d[4][:4],'little')
  if last is not None:
   delta=(t-last)&0xffffffff
   if not 94<=delta<=98:raise ValueError(('tick discontinuity',i,delta))
   elapsed+=delta
  last=t
  vals=struct.unpack('<9h',d[1]+d[2]+d[29])
  rows.append((c,t,elapsed/(46080*(1+0.0013*fine)),*vals))
 if len(rows)<720:raise ValueError('too short')
 rows=rows[-720:]
 status=dict(device='%08X%08X'%(hi,lo),version=hex(version),max_fifo_words=peak,fine=fine,
  hz_internal=719/(rows[-1][2]-rows[0][2]),frames=len(rows),
  gyro_mean_dps=[round(st.mean(x)*.14,5) for x in list(zip(*rows))[3:6]],
  gyro_sd_dps=[round(st.stdev(x)*.14,5) for x in list(zip(*rows))[3:6]],
  near_320g_frames=sum(max(map(abs,r[-3:]))*.010417>=.98*320 for r in rows))
 return status,rows
if __name__=='__main__':
 p=Path(sys.argv[1]);status,rows=decode(p.read_bytes())
 print(json.dumps(status,indent=2))
 with p.with_suffix('.csv').open('x') as f:
  w=csv.writer(f);w.writerow('slot tick seconds gx gy gz ax ay az hx hy hz'.split());w.writerows(rows)
