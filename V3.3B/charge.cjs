// Bench review of the LP401313 + BQ25185 design. No hardware is driven here.
// Units: mV, uA, ohms, deg C. Thresholds depend on tolerances, not a certification.
const resistance=t=>10000*Math.exp(3435*(1/(t+273.15)-1/298.15))
const temperature=r=>1/(1/298.15+Math.log(r/10000)/3435)-273.15
function permit({fresh,hardwareQualified,watchdogOK,usb_mV,ts_mV,slopeOK,charging}){
 // Only consider enabling after resistor substitution, simulator and pack qualification.
 // Preserve distance from 10 / 45 C limits with measured ADC error and NTC error.
 if(fresh!==true||hardwareQualified!==true||watchdogOK!==true||slopeOK!==true||
    !Number.isFinite(usb_mV)||usb_mV<4750||usb_mV>5250||!Number.isFinite(ts_mV))return false
 return charging===true ? ts_mV>=245&&ts_mV<=530 : ts_mV>=270&&ts_mV<=480
}
module.exports=permit
if(require.main===module){
 const good={fresh:true,hardwareQualified:true,watchdogOK:true,usb_mV:5000,ts_mV:380,slopeOK:true}
 if(!permit(good)||permit({})||permit({...good,fresh:false})||permit({...good,hardwareQualified:false}))throw Error("gate")
 for(let t=-20;t<=65;t+=.1){
   for(let u of [36.5,39.5])for(let tol of [.99,1.01])for(let mv of [-10,10]){
     if((t<=10||t>=45)&&permit({...good,charging:true,ts_mV:u*resistance(t)*tol/1000+mv}))throw Error("window")
   }
 }
 console.log('charger-only nominal cold/hot C',temperature(1007.5/38*1000),temperature(115/38*1000))
 console.log('ISET-only mA bounds',285/20.2,315/19.8)
 console.log('Simulated permit screening passed. Not an MCU driver.')
}
