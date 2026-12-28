const align=require('./align.cjs'),compensate=require('./compensate.cjs')
const head='slot,tick,seconds,gx,gy,gz,ax,ay,az,hx,hy,hz'
function csv(a,g=[0,0,0],n=480){
 return [head,...Array.from({length:n},(_,i)=>[i%4,i*96,i/480,...g,...a,0,0,0].join(','))].join('\n')
}
function reject(f){try{f()}catch{return}throw Error('expected rejection')}
let worst=0,gyroWorst=0
for(let deg=0;deg<360;deg+=5){
 const t=deg*Math.PI/180,c=Math.cos(t),s=Math.sin(t)
 // Sensor mounted face down, then rotated about implement Z.
 function raw([x,y,z]){return [x*c+y*s,x*s-y*c,-z].map(Math.round)}
 const poses=[[0,0,2049],[2049,0,0],[0,2049,0]].map(a=>csv(raw(a)))
 const cfg=align(poses,[0,0,0])
 const fields=compensate(csv(raw([1500,-800,2049]),raw([600,-400,900]),3),cfg).split('\n')[2].split(',').map(Number)
 const r=fields.slice(16,19)
 const w=raw([600,-400,900])
 for(let j=0;j<3;j++){
   const out=cfg.rotation.slice(j*3,j*3+3).reduce((a,v,i)=>a+v*w[i],0)
   if(Math.abs(out*.14-fields[22+j])>1e-6)throw Error("gyro columns")
   gyroWorst=Math.max(gyroWorst,Math.abs(out-[600,-400,900][j])*.14)
 }
 worst=Math.max(worst,...r.map((x,i)=>Math.abs(x-[1500,-800,2049][i]*.000488)))
 if(deg===0){
   reject(()=>align([poses[0],poses[0],poses[2]],[0,0,0]))
   reject(()=>align([poses[0],poses[1],poses[1]],[0,0,0]))
   reject(()=>align([poses[0],poses[1],csv([0,-2049,0],[100,0,0])],[0,0,0]))
 }
}
if(worst>.001||gyroWorst>.2)throw Error('rotation mismatch')
console.log({angles:72,maxAccelerationErrorG:worst,maxGyroErrorDps:gyroWorst})
