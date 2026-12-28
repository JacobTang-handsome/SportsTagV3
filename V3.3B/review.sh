#!/bin/sh
# Run from V3.3B, KiCad 10 with pcbnew in python3; source is never overwritten.
set -eu
node parse.cjs
node check.cjs
node test.cjs
node test-align.cjs
node fit.cjs
node charge.cjs
out=$(mktemp -d)
echo "Review only: $out"
cp Core.kicad_* *.kicad_sym *-lib-table compare.py postfill.py *.txt RFQ-BOM.csv "$out/"
cp -R *.pretty "$out/"
cd "$out"
python3 - <<'PY'
import pcbnew as k
from pathlib import Path
p=str(Path("Core.kicad_pcb").resolve())
b=k.LoadBoard(p)
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard(p,b)
PY
kicad-cli pcb drc --schematic-parity --all-track-errors --exit-code-violations -o check.rpt Core.kicad_pcb
kicad-cli sch erc --exit-code-violations -o erc.rpt Core.kicad_sch
kicad-cli sch export netlist --format kicadxml -o net.xml Core.kicad_sch
python3 compare.py net.xml
kicad-cli pcb export gerbers -l F.Cu,In1.Cu,In2.Cu,B.Cu,F.Silkscreen,B.Silkscreen,F.Paste,B.Paste,F.Mask,B.Mask,Edge.Cuts -o gerber/ Core.kicad_pcb
kicad-cli pcb export drill -o gerber/ Core.kicad_pcb
kicad-cli pcb export pos --format csv --units mm -o pos.csv Core.kicad_pcb
python3 postfill.py
