// Only the two reference ladders are scaled. Keep the 10k NTC divider.
function sweep(){
let lines=['scale,leak_nA,hot_min_C,hot_max_C,cold_min_C,cold_max_C,mA_3V7_25C']
for(let k of [1,10,100])for(let na of [0,10,100,500]){
let row=[k,na]
for(let d0 of [6340,18200]){
let arr=[]
for(let m=0;m<512;m++){
let s=i=>(m>>i&1)?1:-1
let v=3.8+.7*s(0),b=3435*(1+.01*s(1)),r25=10000*(1+.01*s(2))
let p=1e4*(1+.001*s(3)),a=1e4*k*(1+.001*s(4)),d=d0*k*(1+.001*s(5))
let t=(v/a+na*1e-9*s(7))/(1/a+1/d)+.020*s(6)
let r=t/((v-t)/p+na*1e-9*s(8))
if(!(r>0))throw Error('outside domain')
arr.push(1/(1/298.15+Math.log(r/r25)/b)-273.15)
}
row.push(Math.min(...arr),Math.max(...arr))
}
row.push(3700*(1/20000+1/(16340*k)+1/(28200*k)))
lines.push(row.map(x=>+x.toFixed(4)).join(','))
}return lines.join('\n')+'\n'}
console.log(sweep())
