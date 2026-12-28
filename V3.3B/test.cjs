const compensate=require('./compensate.cjs')
const cfg={rotation:[1,0,0,0,1,0,0,0,1],offset_mm:[8,0,0],bias_dps:[0,0,0],nominal_hz:480}
const csv=(g,ax=0)=>'slot,tick,seconds,gx,gy,gz,ax,ay,az,hx,hy,hz\n'+g.map((z,i)=>[i%4,(4294967200+i*96)>>>0,i/480,0,0,z,ax,0,2049,0,0,96].join(',')).join('\n')
const run=(c,profile=cfg)=>compensate(c,profile).split('\n')[2].split(',').slice(12)
function near(x,y,tol=1e-8){if(x===''||!(Math.abs(x-y)<tol))throw Error([x,y])}
function reject(c,p){try{run(c,p)}catch{return}throw Error('expected rejection')}
let sample=csv([21429,21429,21429],-4583),v=run(sample)
near(v[1],-2.2365,.001);near(v[4],0,.001);near(v[6],1,.001)
near(run(csv([-10,0,10]))[2],10*.14*Math.PI/180*480*.008/9.80665)
near(run(sample,{...cfg,rotation:[0,-1,0,1,0,0,0,0,1],offset_mm:[0,8,0]})[5],0,.001)
near(run(sample,{...cfg,offset_mm:[0,0,8]})[1],0)
reject(sample.replace('1,0,','2,0,'))
reject(sample.replace('1,0,','1,100,'))
reject(sample,{...cfg,rotation:[-1,0,0,0,1,0,0,0,1]})
if(run(csv([28600,0,0]))[4]!==''||run(csv([1,2,3],32767))[4]!==''||run(sample)[0]!=='OK')throw Error('flags')
const old='index,gx,gy,gz,ax,ay,az,hx,hy,hz\n0,0,0,0,0,0,0,0,0,0\n1,0,0,0,0,0,0,0,0,0\n2,0,0,0,0,0,0,0,0,0'
reject(old)
if(!compensate(old,{...cfg,allow_nominal:true}).includes(',NOMINAL,'))throw Error('nominal')
console.log('PASS rigid-body correction and validity guards')
