import json,subprocess,sys,zlib
from client import decode,PACKETS
from pathlib import Path
base=Path(sys.argv[1])
def reject(p,crc):
    try:decode(p,crc,0)
    except ValueError:return
    raise AssertionError('accepted invalid recording')
with (base/'packets.bin').open('rb') as f:
    for i in range(103):
        crc=int.from_bytes(f.read(4),'little')
        p=[f.read(20) for _ in range(PACKETS)]
        meta,body=decode(p,crc,i)
        assert len(body.splitlines())==721 and meta['fine']==-2
        if i<3:(base/f'{i}.csv').write_text(body)
        else:assert int(body.splitlines()[192].split(',')[3])==4000
        if not i:
            reject(p[:-1],crc);reject(p[::-1],crc);reject(p,crc^1)
            q=p.copy();q[5]=bytes(20);reject(q,crc)
            q=p.copy();q[5]=q[5][:8]+bytes(4)+q[5][12:]
            reject(q,zlib.crc32(b''.join(x[2:] for x in q)))
    assert not f.read()
def run(script,*args):subprocess.run(['node','../../V3.3B/'+script,*args],check=True)
out=base/'profile.json'
run('align.cjs',*[base/f'{i}.csv' for i in range(3)],'0','0','0',out)
assert json.loads(out.read_text())['y_error_deg']<1e-4
run('compensate.cjs',base/'0.csv',out,base/'check.csv')
print('PASS C -> packets -> Python CRC/time validation -> CSV -> Node calibration and compensation')
