function review(csv) {
const p=Object.fromEntries(csv.trim().split(/\r?\n/).slice(1).map(l=>{let [ref,...a]=l.split(',');return [ref,a]}))
const check=x=>{if(!x)throw Error('unexpected pin or state')}
check(p.U6.slice(1).join(' ')==='OK LO S GND HI S OK SYS GND')
check(p.U7.slice(1,9).join(' ')==='ARM SYS NC GND PERMIT OK SYS SYS')
check(p.U8.slice(1,4).join(' ')==='GND OK SYS')
check(p.Q2.slice(1,4).join(' ')==='PERMIT GND GUARD_RET')
const R=i=>parseFloat(p['R'+i][0])*1000
let results=[]
for(let j of [13,15]){
let temps=[]
for(let m=0;m<128;m++){
let sign=i=>(m>>i&1)?1:-1
let sys=3.8+.7*sign(0),b=3435*(1+.01*sign(1)),r25=1e4*(1+.01*sign(2))
let rp=R(12)*(1+.001*sign(3)),a=R(j)*(1+.001*sign(4)),d=R(j+1)*(1+.001*sign(5))
let ratio=d/(a+d)+.02*sign(6)/sys
temps.push(1/(1/298.15+Math.log(rp*ratio/(1-ratio)/r25)/b)-273.15)
}
results.push([j===13?'hot':'cold',Math.min(...temps),Math.max(...temps)])
}
let count=0
for(let fault of ['cold','hot','short','open','brownout'])for(let q1 of [0,1])for(let req of [0,1]){
let prev=0,q=0
for(let [a,f,expected] of [[0,'ok',0],[1,'ok',1],[1,fault,0],[1,'ok',0],[0,'ok',0],[1,'ok',1]]){
let r={ok:10000,cold:20000,hot:5500,short:0,open:Infinity,brownout:10000}[f]
let ok=f!=='brownout'&&r>R(14)&&r<R(16)
q=ok&&(q||(a&&!prev));prev=a
check(!!q===!!expected);check(!!(q&&(req||q1))===!!(expected&&(req||q1)))
}count++}
let ma=3700*(1/(R(12)+10000)+1/(R(13)+R(14))+1/(R(15)+R(16)))
return {window_C:results,sequences:count,divider_mA_at_3V7_25C:ma,ideal_days_dividers_only:45/ma/24,fast_equivalent_min:[9,10,11].map(i=>45/i*60)}
}
console.log(review(require("fs").readFileSync(__dirname+"/guard-delta.csv","utf8")))
