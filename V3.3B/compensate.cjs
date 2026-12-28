'use strict';
// Input: one synchronous recording, raw int16 counts. Preserve every source column.
function compensate(csv,cfg) {
  function check(ok,msg){if(!ok)throw Error(msg)}
  function nums(v,n){return Array.isArray(v)&&v.length===n&&v.every(Number.isFinite)}
  const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
  const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x]
  const scale=(a,k)=>a.map(x=>x*k),sub=(a,b)=>a.map((x,i)=>x-b[i])
  const {rotation:R,offset_mm,bias_dps,nominal_hz:hz}=cfg
  check(nums(offset_mm,3)&&nums(bias_dps,3)&&nums(R,3*3)&&Number.isFinite(hz)&&hz>0,'calibration required')
  const axes=[R.slice(0,3),R.slice(3,6),R.slice(6)]
  for(let i=0;i<3;i++)for(let j=0;j<3;j++)check(Math.abs(dot(axes[i],axes[j])-(i===j?1:0))<1e-5,'not orthonormal')
  check(dot(cross(axes[0],axes[1]),axes[2])>0.99999,'mirrored axes')
  const rot=a=>axes.map(row=>dot(row,a)),r=scale(offset_mm,0.001)
  const [head,...lines]=csv.trim().split(/\r?\n/),cols=head.split(',')
  const timed=head==='slot,tick,seconds,gx,gy,gz,ax,ay,az,hx,hy,hz'
  check(timed||(head==='index,gx,gy,gz,ax,ay,az,hx,hy,hz'&&cfg.allow_nominal===true),'expected decode.py CSV, nominal timing requires opt in')
  check(lines.length>=3,'short clip')
  let last
  const samples=lines.map((line,k)=>{
    const a=line.split(',');check(a.length===cols.length&&a.every(x=>x.trim()&&Number.isFinite(+x)),'invalid row '+k)
    const [idx,tick,s]=a.map(Number),data=a.slice(-9).map(Number)
    check(data.every(x=>Number.isInteger(x)&&x>=-32768&&x<=32767),'not int16')
    const t=timed?s:k/hz
    check(Number.isInteger(idx)&&idx>=0&&(!timed||(idx<=3&&Number.isInteger(tick)&&tick>=0&&tick<2**32)),'index/tick')
    if(last){
      check(idx===(timed?(last.idx+1)%4:last.idx+1),'sequence gap '+k)
      check(Math.abs((t-last.t)*hz-1)<.1,'timestamp gap '+k)
      if(timed){const dt=(tick-last.tick)>>>0;check(dt>=94&&dt<=98,'tick gap '+k)}
    }
    last={idx,t,tick}
    const g=scale(data.slice(0,3),.140),lo=scale(data.slice(3,6),.000488),hi=scale(data.slice(6),.010417)
    const near=(v,fs)=>v.some(x=>Math.abs(x)>=.98*fs)
    return {t,w:rot(scale(sub(g,bias_dps),Math.PI/180)),lo:rot(lo),hi:rot(hi),
            gyro:near(g,4000),low:near(lo,16),high:near(hi,320)}
  })
  const out=[head+',flags,rot_x_g,rot_y_g,rot_z_g,low_x_g,low_y_g,low_z_g,high_x_g,high_y_g,high_z_g,gx_target_dps,gy_target_dps,gz_target_dps,omega_norm_dps,low_norm_g,high_norm_g']
  samples.forEach((b,k)=>{
    const a=samples[k-1],c=samples[k+1],flags=timed?[]:['NOMINAL']
    if(!a||!c)flags.push('EDGE')
    if(b.low)flags.push('LOW_LIMIT')
    if(b.high)flags.push('HIGH_LIMIT')
    const risk=[a,b,c].some(x=>x&&x.gyro)
    if(risk)flags.push('GYRO_LIMIT')
    const blank=['','',''];let correction=blank,low=blank,high=blank
    if(a&&c&&!risk){
      const h=b.t-a.t,j=c.t-b.t
      const alpha=b.w.map((w,i)=>(j*(w-a.w[i])/h+h*(c.w[i]-w)/j)/(h+j))
      const tang=cross(alpha,r),rad=cross(b.w,cross(b.w,r))
      correction=scale(tang.map((x,i)=>x+rad[i]),1/9.80665)
      if(!b.low)low=sub(b.lo,correction)
      if(!b.high)high=sub(b.hi,correction)
    }
    out.push([lines[k],flags.join('|')||'OK',...correction,...low,...high,
      ...(b.gyro?blank:scale(b.w,180/Math.PI)),b.gyro?'':Math.hypot(...b.w)*180/Math.PI,
      low===blank?'':Math.hypot(...low),high===blank?'':Math.hypot(...high)].join(','))
  })
  return out.join('\n')+'\n'
}
module.exports=compensate
if(require.main===module){
  const fs=require('node:fs'),[input,config,output]=process.argv.slice(2)
  if(!output)throw Error('node compensate.cjs raw.csv calibration.json output.csv')
  fs.writeFileSync(output,compensate(fs.readFileSync(input,'utf8'),JSON.parse(fs.readFileSync(config,'utf8'))),{flag:'wx'})
}
