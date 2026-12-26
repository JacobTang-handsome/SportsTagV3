"""Run only in a fresh EVT5 build directory beside hardware. Never run on edited boards."""
from pathlib import Path
import re,shutil,pcbnew as k
src=Path('../hardware')
for name in ['Core.kicad_sch','Core.kicad_pro','ST3.kicad_sym','fp-lib-table','sym-lib-table']:
 shutil.copyfile(src/name,name)
shutil.copytree(src/'ST31.pretty','ST31.pretty',dirs_exist_ok=True)
p=Path('Core.kicad_pcb')
s=(src/p).read_text()
assert s.count('(xy 87 93) (xy 113 93)')==4
s=s.replace('(xy 87 93) (xy 113 93)','(xy 87 92.8) (xy 99.5 92.8) (xy 99.5 95.9) (xy 103.9 95.9) (xy 103.9 92.8) (xy 113 92.8)')
# Retain both original footprint rules. Extend copper exclusion to all layers,
# including the full antenna-end cap. No restriction on backside package body here.
z='''(zone (net "") (layers "F.Cu" "In1.Cu" "In2.Cu" "B.Cu")
 (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.15)
 (keepout (tracks not_allowed)(vias not_allowed)(pads not_allowed)(copperpour not_allowed)(footprints allowed))
 (polygon (pts (xy 87 87)(xy 113 87)(xy 113 92.8)(xy 103.9 92.8)(xy 103.9 95.9)(xy 99.5 95.9)(xy 99.5 92.8)(xy 87 92.8))))'''
p.write_text(s.rstrip()[:-1]+z+'\n)')
b=k.LoadBoard(str(p.resolve()))
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard(str(p.resolve()),b)
