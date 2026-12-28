// Envelope screen only. See mount.scad. mm, no deformation model.
const gaps = {
  pcb_radial:12.88-12.7,
  max_pack_to_tray_edge:13.35-Math.hypot(15/2,13.5/2+3.35),
  max_pack_to_lid:15.35-9.95-4.3,
  module_to_tray:9.25-5.95-2.2,
  pack_to_antenna_notch:4.1-(13.5/2-3.35),
  guide_to_usb_side:4.95-.28-8.94/2,
  usb_to_floor:1.65-1,
  imu_to_floor:4.05-1,
  flash_body_to_notch_x:6.7-5.3/2-.5,
  flash_body_to_cap:7.2-1.95-5.3/2,
  flash_body_to_cavity:12.88-Math.hypot(6.7+5.3/2,1.95+5.3/2),
  support_to_USB_hole_x:12.68/2-.84-4.32-1.1/2,
  key_clearance_per_side:(3.4-3.06)/2,
  key_tip_to_groove:15-.6-(15.15-1.9/2)
}
for(let [name,d] of Object.entries(gaps)){
 if(!(d>0))throw Error(name)
 console.log(name,d.toFixed(3))
}
console.log("nominal key half play deg excluding centering slack",Math.atan(.17/14.4)*180/Math.PI)
