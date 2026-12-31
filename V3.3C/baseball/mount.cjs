// SportTag baseball mount, units mm. No dependencies. Only for unpowered fitting.
function baseball(D=49,H=13,G=26){
 const ok=(v,m)=>{if(!v)throw Error(m)}
 ok(D>=46&&D<=52&&H>=11&&H<=17&&G>=22&&G<=31,'outside sample limits')
 const R=D/2,M=Math.max(R-4.25,G/2+2.75),ra=Math.max(27.1,R+2.3),rb=Math.max(27.7,R+3.7)
 const rad=x=>x*Math.PI/180,vec=(r,a)=>[r*Math.cos(rad(a)),r*Math.sin(rad(a))]
 const rot=([x,y],a)=>[x*Math.cos(rad(a))-y*Math.sin(rad(a)),y*Math.cos(rad(a))+x*Math.sin(rad(a))]
 const range=(n,fn)=>Array.from({length:n},(_,i)=>fn(i))
 const orient=([a,b],[c,d],[e,f])=>(c-a)*(f-b)-(d-b)*(e-a)
 const plus=([x,y],[a,b])=>[a+x,b+y]
 const wrap=a=>((a+540)%360)-180
 let tri=[],files={}
 function t(a,b,c){tri.push([a,b,c])}
 function quad(a,b,c,d){t(a,b,c);t(a,c,d)}
 function contour(loop,z,Z,inside=false){
   loop.forEach((p,i)=>{
     const q=loop[(i+1)%loop.length]
     if(inside)quad([...q,z],[...p,z],[...p,Z],[...q,Z])
     else quad([...p,z],[...q,z],[...q,Z],[...p,Z])
   })
 }
 // Triangulate an annular face between loops visible from o. Both are CCW.
 function cap(A,B,o,z,down=false){
   const polar=p=>Math.atan2(p[1]-o[1],p[0]-o[0])
   function order(loop){
     let angles=loop.map(polar),k=angles.indexOf(Math.min(...angles)),r=loop.slice(k).concat(loop.slice(0,k))
     ok(r.every((p,i)=>orient(o,p,r[(i+1)%r.length])>1e-9),'non radial loop')
     return r
   }
   let a=order(A),b=order(B),i=0,j=0,P=a.at(-1),Q=b.at(-1)
   function face(u,v,w){
     ok(orient(u,v,w)>1e-9,'cap fold '+JSON.stringify([u,v,w]))
     t(...(down?[w,v,u]:[u,v,w]).map(p=>[...p,z]))
   }
   while(i<a.length||j<b.length){
     if(j===b.length||(i<a.length&&polar(a[i])<polar(b[j]))){face(P,a[i],Q);P=a[i++]}
     else {face(P,b[j],Q);Q=b[j++]}
   }
 }
 function finish(name){
   let buf=new ArrayBuffer(84+50*tri.length),v=new DataView(buf),cursor=84,V=0
   v.setUint32(80,tri.length,true)
   const E=new Map(),uf=new Int32Array(tri.length).map((_,k)=>k)
   function root(k){while(k!==uf[k])k=uf[k];return k}
   const min=[Infinity,Infinity,Infinity],max=min.map(x=>-x)
   const round=x=>Math.fround(Math.round(x*1e6)/1e6)
   const sub=(p,q)=>p.map((x,i)=>x-q[i])
   const dot=(p,q)=>p.reduce((s,x,i)=>s+x*q[i],0)
   const cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a]
   let bottom=Infinity
   for(let f of tri)for(let p of f)bottom=Math.min(bottom,p[2])
   tri.forEach((f,k)=>{
     let [a,b,c]=f.map(p=>p.map((x,i)=>round(x-(i===2?bottom:0))))
     const n=cross(sub(b,a),sub(c,a)),len=Math.hypot(...n)
     ok(len>1e-8,'degenerate '+name+' '+k)
     V+=dot(a,cross(b,c))/6
     for(let [u,w] of [[a,b],[b,c],[c,a]]){
       u.forEach((x,i)=>{min[i]=Math.min(min[i],x);max[i]=Math.max(max[i],x)})
       const A=u.join(','),B=w.join(','),id=A<B?A+'|'+B:B+'|'+A
       if(E.has(id)){
         const e=E.get(id);ok(e&&e.from===B,'nonmanifold '+id)
         uf[root(k)]=root(e.k);E.set(id,null)
       }else E.set(id,{from:A,k})
     }
     for(const x of [...n.map(x=>x/len),...a,...b,...c]){v.setFloat32(cursor,x,true);cursor+=4}
     cursor+=2
   })
   ok([...E.values()].every(e=>!e),'open mesh '+name+' '+[...E].find(e=>e[1]))
   ok(uf.every((_,k)=>root(k)===root(0))&&V>0,'volume or disconnected '+name)
   files[name]={data:new Uint8Array(buf),volume:V/1000,faces:tri.length,dimensions:max.map((x,i)=>+(x-min[i]).toFixed(3))}
   tri=[]
 }
 // Face packing. 3 captive M2 hex nuts, 3 strap slots and six round openings.
 const low=1.3,high=7.7,seat=4.15
 function outside(a){return Math.abs(wrap(a-30))<5.01?22.55:24.9}
 const outer=[],inner=[]
 for(let k=0;k<12;k++){
   let a=k*30,A=range(25,i=>a-15+i*1.25)
   let out=A.map(q=>vec(outside(q),q)),inn=A.map(q=>vec(8.9,q))
   outer.push(...out.slice(0,-1));inner.push(...inn.slice(0,-1))
   let sector=out.concat(range(19,j=>vec(24.9-.8*(j+1),a+15)),inn.reverse(),range(19,j=>vec(8.9+.8*(j+1),a-15))),u=k%4===0?19.35:k%2?14.25:20.3,o=vec(u,a)
   const circle=(r,n)=>range(n,i=>plus(o,vec(r,a+i*360/n)))
   const slot=()=>[1,-1].flatMap(sign=>range(13,i=>plus(o,rot(plus([0,sign*3.4],vec(1.1,(sign===1?0:180)+15*i)),a))))
   const top=k%4===0?circle(1.15,36):k%2?circle(3.2,48):slot()
   const bot=k%4===0?circle(4.24/Math.sqrt(3),6):top
   cap(sector,top,o,high);cap(sector,bot,o,low,true)
   if(top!==bot){cap(bot,top,o,seat,true);contour(top,seat,high,true);contour(bot,low,seat,true)}
   else contour(top,low,high,true)
 }
 contour(outer,low,high);contour(inner,low,high,true)
 finish('00-Carrier-PA12')
 function endface(p,angle,reverse){
   let pts=p.slice()
   while(pts.length>2){
     let j=pts.findIndex((b,i)=>{
       const a=pts[(i+pts.length-1)%pts.length],c=pts[(i+1)%pts.length]
       return orient(a,b,c)>1e-8&&!pts.some(q=>q!==a&&q!==b&&q!==c&&orient(a,b,q)>=-1e-9&&orient(b,c,q)>=-1e-9&&orient(c,a,q)>=-1e-9)
     })
     ok(j>=0,'end cap')
     let f=[pts[(j+pts.length-1)%pts.length],pts[j],pts[(j+1)%pts.length]]
     if(reverse)f.reverse()
     t(...f.map(([r,z])=>[...vec(r,angle),z]));pts.splice(j,1)
   }
 }
 function shell(angles,profile,open=false){
   const ring=q=>profile(q).map(([r,z])=>[...vec(r,q),z])
   for(let i=1;i<angles.length;i++){
     let a=ring(angles[i-1]),b=ring(angles[i])
     a.forEach((p,j)=>quad(p,b[j],b[(j+1)%a.length],a[(j+1)%a.length]))
   }
   if(open){endface(profile(angles[0]),angles[0],false);endface(profile(angles.at(-1)),angles.at(-1),true)}
 }
 const angles=range(289,i=>i*1.25)
 function crown(a,r){
   const q=Math.abs(wrap(a-30)),rkey=q<=3.76?22.9:25.1
   // Shoulder staggered slightly to avoid degenerate geometry at the key transition.
   return [[r,9.0],[r-.85,9.8],[23.4,9.8],[22.9,9.3],[22.9,7.8],[25.1,7.8],[rkey,7.55],[rkey,1.55],[25.1,1.30]]
 }
 shell(angles,a=>{
   const th=Math.abs(wrap(8*a))/8,r=R+.25-.4*Math.max(0,1-(th/3.6)**2)
   return [[M,-H-1.05],[M+.65,-H-1.7],[R+.85,-H-1.7],[ra,-H+.1],...crown(a,ra),
     [9.8,1.3],[9.8,0],[R+.25,0],[r,-1.5],[r,-H+1.5],[R+.25,-H],[M+.35,-H],[M,-H-.35]]
 })
 finish('A-Roll-Cuff-Silicone')
 for(let a of [30,210]){
   const span=[a-89.2,...range(143,i=>a-88.75+i*1.25),a+89.2],m=-H/2
   shell(span,q=>[[M,-H-1.05],[M+.75,-H-1.9],[R+1.5,-H-1.9],[rb,-H+.1],
     [rb,m-4.8],[rb-.85,m-4.3],[rb-.85,m+4.3],[rb,m+4.8],...crown(q,rb),
     [R+.75,1.0],[R+.75,-H],[M+.45,-H],[M,-H-.45]],true)
   finish(a===30?'B-Key-Jaw-PA12':'B-Plain-Jaw-PA12')
 }
 for(let [name,r1,r2,h] of [['BC-Pad-Template',9.8,Math.min(R-.9,23.4),1.3],['B-Lining-Template',R,R+.75,H]]){
   shell(angles,()=>[[r1,0],[r2,0],[r2,h],[r1,h]])
   finish(name)
 }
 return files
}
module.exports=baseball
if(require.main===module){
 const fs=require('node:fs'),path=require('node:path')
 const args=process.argv.slice(2).map(Number)
 if(args.length!==0&&args.length!==3)throw Error('node mount.cjs 49 13 26')
 const models=baseball(...args)
 const out='fit-'+(args.length?args:[49,13,26]).join('-')
 fs.mkdirSync(out,{recursive:true})
 for(const [name,part] of Object.entries(models)){
   fs.writeFileSync(path.join(out,name+'.stl'),part.data)
   console.log(name,part.dimensions,part.volume.toFixed(3),'cm3',part.faces,'triangles')
 }
}
