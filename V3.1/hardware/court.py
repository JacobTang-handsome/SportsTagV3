import pcbnew as k,itertools
b=k.LoadBoard("Core.kicad_pcb")
rects={}
for m in b.GetFootprints():
 for g in m.GraphicalItems():
  if g.GetLayer() not in (k.F_CrtYd,k.B_CrtYd):continue
  key=(m.GetReference(),m.GetLayer())
  bb=g.GetBoundingBox()
  if key in rects: rects[key].Merge(bb)
  else:rects[key]=bb
for (a,i),(c,j) in itertools.combinations(rects,2):
 if i==j and rects[a,i].Intersects(rects[c,j]):print('Review courtyard',a,c)
print('Courtyards',len(rects))
for (a,i),r in sorted(rects.items()):print(a,*[round(x/1e6-100,3) for x in [*r.GetOrigin(),*r.GetEnd()]])
