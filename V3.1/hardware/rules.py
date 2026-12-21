import json
f='Core.kicad_pro';p=json.load(open(f));p['board']['design_settings']['rules'].update(min_clearance=.14,min_track_width=.15,min_via_diameter=.50,min_through_hole_diameter=.30,min_hole_clearance=.24,min_copper_edge_clearance=.35)
p['net_settings']['classes'][0].update(clearance=.14,track_width=.15,via_diameter=.50,via_drill=.30)
json.dump(p,open(f,'w'),indent=2)
