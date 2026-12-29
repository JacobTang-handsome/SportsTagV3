"""V3.3C bench only. Commands: status, arm, pose, stop, diag, read INDEX."""
import asyncio, csv, io, json, struct, sys, zlib
from pathlib import Path

UUID='54533001-6221-4726-b2a1-db33ab8e41cf'
PACKETS=964
FIELDS='magic version id0 id1 index fine frames manual trigger overrun bad_tag broken gap missing_estimate backlog peak partial clipped'.split()

def decode(packets,crc,index):
    if len(packets)!=PACKETS or any(len(p)!=20 or int.from_bytes(p[:2],'little')!=i for i,p in enumerate(packets)):
        raise ValueError('missing, invalid or reordered packet')
    data=b''.join(p[2:] for p in packets)
    if zlib.crc32(data)!=crc:
        raise ValueError('CRC')
    meta=dict(zip(FIELDS,struct.unpack_from('<5Ii12I',data)))
    fine=meta['fine']
    if (meta['magic'],meta['version'],meta['index'],meta['frames'])!=(0x43334753,0x330c0001,index,720) or not -128<=fine<=127:
        raise ValueError('header')
    if (meta['manual'],meta['trigger']) not in ((1,0xffffffff),(0,191)):
        raise ValueError('mode')
    meta['crc32']=f'{crc:08x}'
    meta['device']=f"{meta['id1']:08x}{meta['id0']:08x}"
    seconds_per_tick=1/(46080*(1+.0013*fine))
    elapsed=0
    rows=[]
    meta['limits']={}
    for i,(tick,c,flags,*v) in enumerate(struct.iter_unpack('<IBB9h',data[72:])):
        if c>3 or flags>7:raise ValueError('counter or limits')
        if i:
            dt=(tick-rows[-1][1])&0xffffffff
            if c!=(rows[-1][0]+1)%4 or not 94<=dt<=98:raise ValueError('discontinuity')
            elapsed+=dt
        if flags:meta['limits'][i]=flags
        rows.append((c,tick,elapsed*seconds_per_tick,*v))
    if len(meta['limits'])!=meta['clipped']:raise ValueError('limits')
    out=io.StringIO()
    w=csv.writer(out,lineterminator='\n')
    w.writerow('slot tick seconds gx gy gz ax ay az hx hy hz'.split())
    w.writerows(rows)
    return meta,out.getvalue()

async def run(op,index=0):
    from bleak import BleakClient,BleakScanner
    if not 0<=index<409:raise ValueError('slot 0..408')
    matches=[d for d in await BleakScanner.discover(timeout=6) if d.name=='SportTagC']
    if len(matches)!=1:raise RuntimeError('Power only the single bench device to test')
    async with BleakClient(matches[0]) as c:
        q=asyncio.Queue()
        await c.start_notify(UUID,lambda _,data:q.put_nowait(bytes(data)))
        async def request(cmd):
            await c.write_gatt_char(UUID,cmd,response=True)
            tag,*vals=struct.unpack('<5I',await asyncio.wait_for(q.get(),5))
            if tag!=0xffffffff:raise ValueError('bad reply')
            return vals
        if op=='diag':
            print(dict(zip(FIELDS[9:17],await request(b'D')+await request(b'E'))))
            return
        count,state,crc,n=await request({'status':b'?','arm':b'A','pose':b'C','stop':b'S','read':b'R'+struct.pack('<H',index)}[op])
        print('occupied slots',count,'active',bool(state&1),'writing',bool(state&2),'pose',bool(state&4))
        if op=='pose' and state&5!=5:raise RuntimeError('pose not active')
        if op=='arm' and state&5!=1:raise RuntimeError('motion mode not active')
        if op!='read':return
        if n!=PACKETS:raise RuntimeError('stop and wait for writer, select committed slot')
        meta,body=decode([await asyncio.wait_for(q.get(),8) for _ in range(n)],crc,index)
        base=Path(f"{meta['device']}-{index:03d}-{crc:08x}")
        if base.with_suffix('.json').exists():raise FileExistsError(base)
        with base.with_suffix('.csv').open('x') as f:f.write(body)
        with base.with_suffix('.json').open('x') as f:json.dump(meta,f,indent=2)
        print(base)
if __name__=='__main__':asyncio.run(run(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 0))
