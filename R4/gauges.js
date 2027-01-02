// mm. Run with Node or JS. Closed meshes, no real cells or bats.
function gauges(){
let T=[],N=128,round=x=>+x.toFixed(5)
function tri(a,b,c){T.push([a,b,c])}
function lathe(x,y,P){
let ring=(r,z,i)=>[round(x+r*Math.cos(2*Math.PI*i/N)),round(y+r*Math.sin(2*Math.PI*i/N)),z]
for(let i=0;i<N;i++)for(let j=1;j<P.length;j++){
let p=P[j-1],q=P[j],a=ring(...p,i),b=ring(...p,i+1),c=ring(...q,i+1),d=ring(...q,i)
if(p[0])tri(a,b,c)
if(q[0])tri(a,c,d)
}}
for(let [i,d] of [48,49,50].entries())lathe(26+i*54,26,[[0,0],[d/2-.5,0],[d/2,.5],[d/2,12.5],[d/2-.5,13],[13,13],[13,45],[0,45]])
lathe(19,72,[[0,0],[16,0],[16,15],[0,15]])
for(let [i,[x,y,z]] of [[17,10,3],[18,10.2,3.2],[18,10.2,3.4]].entries()){
let r=[[0,0],[x,0],[x,y],[0,y]].map(([a,b])=>[43+i*25+a,64+b,0])
let t=r.map(([a,b])=>[a,b,z])
for(let j=0;j<4;j++){let k=(j+1)%4;tri(r[j],r[k],t[k]);tri(r[j],t[k],t[j])}
tri(r[0],r[2],r[1]);tri(r[0],r[3],r[2]);tri(t[0],t[1],t[2]);tri(t[0],t[2],t[3])
}
let e=new Set(),vol=0,stl="solid R4_FIT_ONLY_mm\n"
for(let [a,b,c] of T){
let u=b.map((x,i)=>x-a[i]),v=c.map((x,i)=>x-a[i])
let n=u.map((_,i)=>u[(i+1)%3]*v[(i+2)%3]-u[(i+2)%3]*v[(i+1)%3]),l=Math.hypot(...n)
if(!l)throw Error("degenerate")
vol+=a.reduce((s,x,i)=>s+x*n[i],0)/6
for(let [p,q] of [[a,b],[b,c],[c,a]]){
if(e.has(p+"|"+q))throw Error("orientation")
e.add(p+"|"+q)}
stl+="facet normal "+n.map(x=>round(x/l)).join(" ")+"\nouter loop\n"+[a,b,c].map(p=>"vertex "+p.join(" ")+"\n").join("")+"endloop\nendfacet\n"
}
for(let s of e)if(!e.has(s.split("|").reverse().join("|")))throw Error("open")
if(vol<=0)throw Error("volume")
return {stl:stl+"endsolid R4_FIT_ONLY_mm\n",triangles:T.length,volume:vol}
}
const out=gauges();console.log(out.triangles,out.volume);require('fs').writeFileSync("fit-only.stl",out.stl,{flag:'wx'})
