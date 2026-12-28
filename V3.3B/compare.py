import xml.etree.ElementTree as ET,sys,pcbnew as k
b=k.LoadBoard('Core.kicad_pcb')
b.BuildConnectivity()
a={(m.GetReference(),p.GetNumber(),p.GetNetname()) for m in b.GetFootprints() for p in m.Pads() if p.GetNetname()}
s={(p.get('ref'),p.get('pin'),n.get('name')) for n in ET.parse(sys.argv[1]).findall('.//nets/net') for p in n}
print('Connected terminals:',sum(not v[2].startswith('unconnected-') for v in a),'NC:',sum(v[2].startswith('unconnected-') for v in a),'mismatches:',len(a^s),'opens:',b.GetConnectivity().GetUnconnectedCount(False))
assert a==s and not b.GetConnectivity().GetUnconnectedCount(False),list(a^s)[:8]
