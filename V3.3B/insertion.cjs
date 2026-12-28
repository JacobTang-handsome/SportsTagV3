// Nominal screening only, no tilt, compliance, solder, overmould or tolerances.
const assert=require('node:assert/strict')
const corner=Math.hypot(4.47,9.6+3.4) // J1 KiCad STEP front vertices
const gaps={
 baseline_upper:13.55-corner,
 baseline_lower:12.88-corner,
 trial_side:9.70/2-4.47,
 trial_front:13.35-13,
 trial_join:5.26-5.20,
 trial_wall_above_window:15.2-Math.hypot(13.35,9.70/2),
 key_to_board:12.96-12.7,
 key_to_tray_slot_radial:12.96-12.60,
 key_to_tray_slot_side:(3.04-2.8)/2,
 key_to_lid:15.35-(9.25+5.85),
 trial_cell_corner:13.35-Math.hypot(7.5,10.5),
 trial_stop_corner:13.35-Math.hypot(8.46,9.1)
}
for(const [name,value] of Object.entries(gaps)){
 console.log(name,value.toFixed(3))
 if(name.startsWith('baseline_'))assert(value<0)
 else assert(value>0)
}
// Key side slop + tray clearance + cell stop clearance at +Y. Conservative screen.
const rotation=Math.atan((gaps.key_to_tray_slot_side+.20)/12.96)
const extent=3.0*Math.cos(rotation)+(7.5+.36)*Math.sin(rotation)
const screen=4.1-extent-.2-.37-.18 // include PCB radial float
console.log('trial pack +Y screen mm excl. pack yaw, wiring and production tolerances',screen.toFixed(3))
assert(screen>0)
