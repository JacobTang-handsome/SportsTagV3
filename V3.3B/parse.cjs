// Limited S-expression reader for this board, including flipped footprints.
function parse(s){
 const root=[],stack=[root]
 for(const t of s.match(/"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+/g)){
   let a=stack[stack.length-1]
   if(t==='('){const b=[];a.push(b);stack.push(b)}
   else if(t===')')stack.pop()
   else a.push(t.startsWith('"')?t.slice(1,-1):t)
 }
 if(stack.length!==1||root.length!==1)throw Error('parentheses')
 return root[0]
}
function extract(pcb,sch){
 const all=(o,key)=>o.filter(v=>Array.isArray(v)&&v[0]===key)
 const get=(o,key)=>all(o,key)[0],property=(o,k)=>all(o,'property').find(a=>a[1]===k)[2]
 const fmt=x=>+x.toFixed(6),pos=(o,k)=>get(o,k).slice(1,3).map(x=>fmt(x-100))
 const syms=all(sch,'symbol'),defs=all(get(sch,'lib_symbols'),'symbol')
 const labels=all(sch,'global_label'),no=all(sch,'no_connect')
 const A=[],R=[],parts=all(pcb,'footprint')
 if(parts.length!==40||syms.length!==40)throw Error('parts')
 for(let f of parts){
   const r=property(f,'Reference'),sym=syms.find(o=>property(o,'Reference')===r)
   if(get(f,'path')[1]!=='/'+get(sym,'uuid')[1]||property(f,'Value')!==property(sym,'Value')||property(sym,'Footprint')!==f[1])throw Error(r)
   const [x,y]=pos(f,'at'),sign=+get(f,'at')[3]===180?-1:1
   const def=defs.find(o=>o[1]===get(sym,'lib_id')[1])
   const pins=all(def,'symbol').flatMap(s=>all(s,'pin'))
   for(let p of all(f,'pad')){
     const i=p[1];if(!i)continue
     const raw=get(p,'net')?.[1]||'-'
     const n=raw.startsWith('unconnected-')&&get(p,'pintype')?.[1]?.endsWith('+no_connect')?'-':raw
     const at=get(p,'at'),z=p[2]==='thru_hole'?2:+(get(f,'layer')[1]==='B.Cu')
     const pin=pins.find(o=>get(o,'number')[1]===i)
     const px=+get(sym,'at')[1]+ +get(pin,'at')[1],py=+get(sym,'at')[2]-get(pin,'at')[2]
     const matched=(n==='-'?no:labels).filter(o=>Math.abs(get(o,'at')[1]-px)<1e-5&&Math.abs(get(o,'at')[2]-py)<1e-5)
     if(matched.length!==1||(n!=='-'&&matched[0][1]!==n))throw Error('net mismatch '+r+'.'+i)
     let [,w,h]=get(p,'size').map(Number)
     if(Math.abs(+at[3])%180===90)[w,h]=[h,w]
     A.push([n,fmt(x+sign*at[1]),fmt(y+sign*at[2]),w,h,z,r,i].join(' '))
   }
 }
 for(let a of all(pcb,'segment')){
   let z=+(get(a,'layer')[1]==='B.Cu')
   if(+get(a,'width')[1]!==.15)throw Error('trace')
   R.push([get(a,'net')[1],...pos(a,'start'),z,...pos(a,'end'),z].join(' '))
 }
 for(let a of all(pcb,'via')){
   if(+get(a,'size')[1]!==.5||+get(a,'drill')[1]!==.3)throw Error('via')
   R.push([get(a,'net')[1],...pos(a,'at'),0,...pos(a,'at'),1].join(' '))
 }
 return [A,R]
}
function compare(read){
 const [A,R]=extract(parse(read('Core.kicad_pcb')),parse(read('Core.kicad_sch')))
 const eq=(a,b)=>{if(a.sort().join('\n')!==b.sort().join('\n'))throw Error(JSON.stringify([a.filter(x=>!b.includes(x)),b.filter(x=>!a.includes(x))]).slice(0,500))}
 eq(A,read('pads.txt').trim().split('\n'))
 eq(R,read('routes.txt').trim().split('\n').map(x=>{let a=x.split(' ');if(a[3]==='1'&&a[6]==='0'){a[3]='0';a[6]='1'}return a.join(' ')}))
 console.log('PASS PCB pad geometry, routes, symbol links and schematic labels')
}
if(require.main===module)compare(f=>require('node:fs').readFileSync(f,'utf8'))
