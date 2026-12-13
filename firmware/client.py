"""Bench client. Usage: python3 client.py status|arm|stop|read [slot]"""
import asyncio,struct,sys,csv,zlib
UUID='54533001-6221-4726-b2a1-db33ab8e41ce'
def decode(frames,checksum):
 if len(frames)!=720 or any(len(f)!=20 or int.from_bytes(f[:2],'little')!=i for i,f in enumerate(frames)):
  raise ValueError('incomplete or reordered clip')
 if zlib.crc32(b''.join(frames))!=checksum:raise ValueError('CRC mismatch')
 return [struct.unpack('<H9h',f) for f in frames]
async def main(op,index=0):
 from bleak import BleakClient,BleakScanner
 device=await BleakScanner.find_device_by_name('SportTag3',timeout=12)
 if not device:raise RuntimeError('SportTag3 not found')
 async with BleakClient(device) as c:
  q=asyncio.Queue()
  await c.start_notify(UUID,lambda _,data:q.put_nowait(bytes(data)))
  cmd={'status':b'?','arm':b'A','stop':b'S','read':b'R'+struct.pack('<HH',index,0)}[op]
  await c.write_gatt_char(UUID,cmd,response=True)
  tag,count,armed,crc,n=struct.unpack('<5I',await asyncio.wait_for(q.get(),5))
  if tag!=0xffffffff:raise ValueError('bad header')
  print('slots used',count,'armed',armed)
  if op!='read':return
  if n!=720:raise RuntimeError('Stop capture first and select a committed slot')
  frames=[await asyncio.wait_for(q.get(),5) for _ in range(n)]
  rows=decode(frames,crc)
  with open(f'clip-{index:03d}-{crc:08x}.csv','x') as file:
   w=csv.writer(file);w.writerow('index gx gy gz ax ay az hx hy hz'.split());w.writerows(rows)
if __name__=='__main__':asyncio.run(main(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 0))
