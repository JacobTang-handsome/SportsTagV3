from pathlib import Path
import csv,zipfile,collections,re,hashlib
h=Path('hardware')
g=Path('quote/gerber')
out=Path('quote')
pcb=(h/'Core.kicad_pcb').read_text()
assert pcb.count('(drill 0.3)')==pcb.count('(via\n')==48
assert pcb.count('(keepout\n')==2 and '(pad "40"' not in pcb and '(pad "41"' not in pcb
assert 'Found 0 DRC violations' in (h/'V31-DRC.rpt').read_text()
drill=(g/'Core.drl').read_text()
assert re.findall('^T[0-9]+C[.0-9]+',drill,re.M)==['T1C0.300','T2C0.600']
holes=re.findall(r'^X([.0-9]+)Y-([.0-9]+)$',drill,re.M)
expected=[(round(100+float(x),5),round(100+float(y),5)) for n,x,y,z,u,v,t in map(str.split,(h/'routes.txt').read_text().splitlines()) if z!=t]
assert len(holes)==48 and sorted(expected)==sorted((float(a),float(b)) for a,b in holes)
assert drill.count('G85')==4
assert (g/'Core-Edge_Cuts.gm1').read_text().count('12700000J0D01')==2
assert set(re.findall(r'%TO.P,U1,(\d+)\*%',(g/'Core-F_Cu.gtl').read_text()))==set(map(str,range(1,40)))
assert len(list(g.glob('Core*')))==13
for p in g.glob('Core*'):
 if p.suffix not in ('.gbrjob','.drl'):assert p.read_text().strip().endswith('M02*')
with zipfile.ZipFile(out/'SportTag-V31-Gerber.zip','w',8) as z:
 for p in sorted(g.glob('Core*')):z.write(p,p.name)
pos=[r for r in csv.DictReader(open(out/'pos.csv')) if not r['Ref'].startswith('TP')]
parts={r['ref']:r for r in csv.DictReader(open(h/'parts.csv')) if not r['ref'].startswith('TP')}
assert len(pos)==len(parts)==19 and {r['Ref'] for r in pos}==set(parts)
bom=collections.defaultdict(list)
with open(out/'CPL.csv','w') as f:
 w=csv.writer(f);w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
 for r in pos:
  v=parts[r['Ref']]
  assert abs(float(v['x_mm'])+100-float(r['PosX']))<1e-5 and abs(float(v['y_mm'])+100+float(r['PosY']))<1e-5
  assert r['Side']=={'F':'top','B':'bottom'}[v['side']] and r['Val']==v['part']
  w.writerow([r['Ref'],r['PosX'],r['PosY'],r['Side'].title(),r['Rot']])
  bom[r['Val'],r['Package']].append(r['Ref'])
with open(out/'BOM.csv','w') as f:
 w=csv.writer(f);w.writerow(['Comment','Designator','Footprint','Qty'])
 for (v,package),refs in bom.items():w.writerow([v,','.join(sorted(refs)),package,len(refs)])
print('Drills 48 x 0.30, 4 USB slots, U1 lands 1..39, BOM',len(bom),'CPL',collections.Counter(r['Side'] for r in pos))
with open('SHA256SUMS','w') as f:
 for p in [h/'Core.kicad_pcb',h/'Core.kicad_sch',h/'V31-DRC.rpt',h/'erc.rpt',out/'SportTag-V31-Gerber.zip',out/'BOM.csv',out/'CPL.csv']:
  print(hashlib.sha256(p.read_bytes()).hexdigest(),p,sep='  ',file=f)
