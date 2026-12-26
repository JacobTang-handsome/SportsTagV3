// Pre-fill 2D geometry. Conservative pad boxes, actual trace/via radii.
// Plane reachability assumes all through connections to each inner plane join after refill.
function verify(A,R){
 const problems=[],objects=[],eps=1e-7
 function add(n,z,ps,r,label,kind){
   const edges=ps.map((p,i)=>[p,ps[(i+1)%ps.length]])
   objects.push({n,z,ps,r,label,kind,edges})
 }
 for(const {n,x,y,w,h,z,r,i} of A)add(n,z,[[x-w/2,y-h/2],[x+w/2,y-h/2],[x+w/2,y+h/2],[x-w/2,y+h/2]],0,r+'.'+i,'pad')
 for(const [n,x,y,z,u,v,t] of R)add(n,z===t?z:2,[[x,y],[u,v]],z===t?.075:.25,[n,x,y,z,u,v,t].join(' '),z===t?'line':'via')
 const cross=([x,y],[u,v],[a,b])=>(u-x)*(b-y)-(v-y)*(a-x)
 function pt([x,y],[a,b],[u,v]){
  const dx=u-a,dy=v-b,t=Math.max(0,Math.min(1,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy||1)))
  return Math.hypot(x-a-t*dx,y-b-t*dy)
 }
 function dist(A,B){
  for(const [a,b] of A.edges)for(const [c,d] of B.edges)
   if(cross(a,b,c)*cross(a,b,d)<0&&cross(c,d,a)*cross(c,d,b)<0)return 0
  let m=Infinity
  for(const [o,p] of [[A,B],[B,A]])for(const a of o.ps){
   if(p.kind==='pad'&&p.edges.every(([b,c])=>cross(b,c,a)>=0))return 0
   for(const [b,c] of p.edges)m=Math.min(m,pt(a,b,c))
  }
  return m
 }
 let groups=objects.map((_,i)=>i),min=Infinity
 function root(i){while(groups[i]!==i)i=groups[i];return i}
 for(let i=0;i<objects.length;i++){
  const a=objects[i]
  if(a.ps.some(([x,y])=>Math.hypot(x,y)+a.r>12.35+eps))problems.push(['edge',a.label])
  const xs=a.ps.map(x=>x[0]),y=Math.min(...a.ps.map(x=>x[1]))-a.r
  if(y< -7.2-eps||(y< -4.1-eps&&Math.max(...xs)+a.r>-.5+eps&&Math.min(...xs)-a.r<3.9-eps))problems.push(['antenna',a.label])
  for(let j=0;j<i;j++){
   const b=objects[j];if(a.z!=b.z&&a.z!=2&&b.z!=2)continue
   const gap=dist(a,b)-a.r-b.r
   if(a.kind==='via'&&b.kind==='pad'&&gap<.05-eps)problems.push(['via by pad',a.label,b.label,gap])
   if(a.kind==='via'&&b.kind==='via'&&gap<.14-eps)problems.push(['via pair',a.label,b.label,gap])
   if(a.n===b.n&&a.n!=='-'){
     if(gap<=eps||(a.z===2&&b.z===2&&['VDD','GND'].includes(a.n)))groups[root(i)]=root(j)
   }else{
     min=Math.min(min,gap)
     if(gap<.14-eps)problems.push(['gap',a.label,b.label,gap])
   }
  }
 }
 const byNet={}
 objects.forEach((a,i)=>{if(a.n!=='-')(byNet[a.n]??=new Set).add(root(i))})
 for(const [key,s] of Object.entries(byNet))if(s.size!==1)problems.push(['open',key,[...s].map(i=>objects[i].label)])
 return {pads:A.length,segments:R.filter(a=>a[3]===a[6]).length,vias:R.filter(a=>a[3]!==a[6]).length,nets:Object.keys(byNet).length,min_gap_mm:+min.toFixed(6),problems}
}
if(require.main===module){
 const fs=require('node:fs'),read=f=>fs.readFileSync(f,'utf8').trim().split('\n').map(s=>s.split(' '))
 const result=verify(read('pads.txt').map(([n,x,y,w,h,z,r,i])=>({n,x:+x,y:+y,w:+w,h:+h,z:+z,r,i})),read('routes.txt').map(([n,...q])=>[n,...q.map(Number)]))
 console.log(JSON.stringify(result));if(result.problems.length)process.exitCode=1
}
