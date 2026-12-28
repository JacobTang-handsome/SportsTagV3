'use strict'
// Two known, orthogonal static poses PLUS independent Y verification.
// Specific force at rest points up. All inputs in sensor axes, raw counts.
function align(poses,offset_mm) {
  const check=(ok,msg)=>{if(!ok)throw Error(msg)}
  const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
  const mul=(v,k)=>v.map(x=>x*k),norm=v=>Math.hypot(...v)
  const unit=v=>mul(v,1/norm(v))
  const cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a]
  const avg=xs=>xs[0].map((_,i)=>xs.reduce((s,x)=>s+x[i],0)/xs.length)
  check(Array.isArray(offset_mm)&&offset_mm.length===3&&offset_mm.every(Number.isFinite),'target-to-sensor offset_mm required')
  const estimates=poses.map(csv=>{
    const [head,...rows]=csv.trim().split(/\r?\n/)
    check(head==='slot,tick,seconds,gx,gy,gz,ax,ay,az,hx,hy,hz'&&rows.length>=480,'use at least 480 decoded frames')
    const samples=rows.map(l=>l.split(',').map(x=>x.trim()===''?NaN:Number(x)))
    for(let [i,r] of samples.entries()){
      check(r.length===12&&r.every(Number.isFinite)&&r.slice(3).every(v=>Number.isInteger(v)&&Math.abs(v)<=32768),'bad row')
      if(i){
        const p=samples[i-1],dt=(r[1]-p[1])>>>0
        check(r[0]===(p[0]+1)%4&&dt>=94&&dt<=98&&Math.abs(480*(r[2]-p[2])-1)<.1,'gap')
      }
    }
    const gyro=samples.map(r=>mul(r.slice(3,6),.14)),acc=samples.map(r=>mul(r.slice(6,9),.000488))
    const g=avg(gyro),a=avg(acc)
    function rms(v,m){return Math.sqrt(v.reduce((s,w)=>s+w.reduce((t,x,i)=>t+(x-m[i])**2,0),0)/v.length)}
    check(Math.abs(norm(a)-1)<.05&&norm(g)<6&&rms(gyro,g)<1&&rms(acc,a)<.025,'unstable pose or wrong scales')
    return {g,a:unit(a)}
  })
  check(estimates.length===3,'need +Z, +X and check +Y')
  const [z,u,v]=estimates.map(e=>e.a)
  check(Math.abs(dot(z,u))<Math.sin(Math.PI/60),'Z and X not perpendicular')
  const y=unit(cross(z,u)),x=unit(cross(y,z))
  const err=a=>Math.acos(Math.max(-1,Math.min(1,a)))*180/Math.PI
  const y_error_deg=err(dot(v,y))
  check(y_error_deg<2,'Y check failed; inspect mount and signs')
  const bias_dps=avg(estimates.map(e=>e.g))
  return {rotation:[...x,...y,...z],bias_dps,offset_mm,nominal_hz:480,allow_nominal:false,y_error_deg}
}
module.exports=align
if(require.main===module){
  const fs=require('node:fs'),args=process.argv.slice(2)
  if(args.length!==7)throw Error('node align.cjs Z.csv X.csv Y.csv rx_mm ry_mm rz_mm profile.json')
  const cfg=align(args.slice(0,3).map(p=>fs.readFileSync(p,'utf8')),args.slice(3,6).map(Number))
  fs.writeFileSync(args[6],JSON.stringify(cfg,null,2)+'\n',{flag:'wx'})
}
