import pcbnew as k
b=k.LoadBoard('Core.kicad_pcb')
k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard('Core.kicad_pcb',b)
b.BuildConnectivity()
print('Unconnected:',b.GetConnectivity().GetUnconnectedCount(False))
