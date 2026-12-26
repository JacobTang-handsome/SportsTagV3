set -eu
python3 refine.py
kicad-cli pcb drc --all-track-errors --exit-code-violations -o check.rpt Core.kicad_pcb
kicad-cli sch erc --exit-code-violations -o erc.rpt Core.kicad_sch
kicad-cli sch export netlist --format kicadxml -o /tmp/st5net.xml Core.kicad_sch
python3 ../hardware/compare.py /tmp/st5net.xml
kicad-cli pcb export gerbers -l F.Cu,In1.Cu,In2.Cu,B.Cu,F.Silkscreen,B.Silkscreen,F.Paste,B.Paste,F.Mask,B.Mask,Edge.Cuts -o gerber/ Core.kicad_pcb
kicad-cli pcb export drill -o gerber/ Core.kicad_pcb
kicad-cli pcb export pos --format csv --units mm -o pos.csv Core.kicad_pcb
python3 audit.py
