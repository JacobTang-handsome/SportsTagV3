// SportTag V3.3B fit study only. mm. +Y antenna, -Y USB, +Z module.
// Print unpowered dummies only. No seal, fastener or impact rating.
$fn=180;
part="exploded"; // assembled | exploded | cup | tray | lid | receiver | dummy
module box(x,y,z,w,d,h){translate([x,y,z+h/2])cube([w,d,h],center=true);}
module disk(r,z,h){translate([0,0,z])cylinder(r=r,h=h);}
module keyslot(z,h){box(15.15,0,z,1.9,3.4,h);}
module cup(){
 difference(){
  union(){
   difference(){
    disk(15.2,0,15.35);
    disk(12.88,1,15);
    disk(13.55,9.25,7);
   }
   // Edge supports, including two beyond USB's outer legs. Avoid central IMU.
   for(a=[-60,-120,0,180,55,125])
    rotate([0,0,a])translate([12.68,0,1])cylinder(r=.84,h=3.95);
  }
  box(0,-12.6,1.16,10.35,8,4.1);
  keyslot(0,15.5);
 }
}
// removable thin shims on both USB side walls, after measuring shell.
// No force on solder tabs. Use a factory centering fixture for permanent bonding.
module guides(){
 for(s=[-1,1])box(s*4.95,-11.76,0.95,.56,1.4,2.1);
}
module tray(){
 difference(){
  union(){
   disk(13.35,9.25,.7);
   // Discrete stops, not a pressure fit. Flex tail exits left.
   for(x=[-1,1])for(y=[-.2,-7.7])box(x*8.16,y,9.95,.6,2,2);
   for(y=[-10.77,4.07])box(0,y,9.95,7,.6,2);
  }
  box(-10,-4.2,9.1,3.8,4.2,1.2);
 }
}
module lid(){
 difference(){
  disk(15.2,15.35,1.1);
  keyslot(15.34,1.3);
  // Raised datum would be felt by the user. Here a recessed arrow.
  translate([0,0,16.22])linear_extrude(.3)polygon([[-1,10],[0,12],[1,10]]);
 }
}
module receiver(){
 difference(){
  union(){
   difference(){disk(17,-1.6,15);disk(15.36,0,15);}
   box(15,0,0,1.2,3.06,13.4);
  }
  box(0,-15,1.05,12.6,7,4.4);
  disk(9,-2,3);
 }
}
module dummy(){box(0,-3.35,9.95,15,13.5,4.3);}
module board(){
 color("#1d7255")disk(12.7,4.95,1);
 color("silver")box(0,3,5.95,10,16,2.2);
 color("orange")box(0,0,4.05,3,2.5,.9);
 color("#353839")box(-6.7,1.95,2.7,5.3,5.3,2.25);
 color("silver")box(0,-9.6,1.65,8.94,6.8,3.3);
 color("#393939")box(8.12,0,5.95,1.5,3,1.3);
}
if(part=="cup"){cup();guides();}
else if(part=="tray")tray();
else if(part=="dummy")dummy();
else if(part=="lid")lid();
else if(part=="receiver")receiver();
else {
 s=part=="exploded"?12:0;
 color("#444648",.55)translate([0,0,-s])receiver();
 color("#313844",.5){cup();guides();}
 translate([0,0,s])board();
 translate([0,0,2*s])color("ivory")tray();
 translate([0,0,3*s])color("#92a1ab")dummy();
 translate([0,0,4*s])color("white")lid();
}
