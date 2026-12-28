// Unpowered fit study B1. Uses the unchanged V3.3B baseline. Units mm.
// OpenSCAD -D 'part="cup"' etc. Not a retention, seal or impact design.
use <mount.scad>
$fn=180;
part="exploded"; // cup | tray | assembled | exploded | section
module guided_cup(){
 union(){
  difference(){
   cup();
   // J1 vertical insertion path. Remove from the inner wall only above USB.
   box(0,-12.175,5.20,9.70,2.35,10.25);
  }
  // Internal tray key at -X, outside the PCB insertion circle.
  box(-13.405,0,9.25,.89,2.80,5.85);
  guides();
 }
}
module indexed_tray(){
 difference(){
  union(){
   disk(13.35,9.25,.7);
   for(x=[-1,1])for(y=[-.6,-8.1])box(x*8.16,y,9.95,.6,2,2);
   box(0,-11.17,9.95,7,.6,2);
   box(0,3.67,9.95,10,.6,2);
  }
  box(-10,-4.6,9.1,3.8,4.2,1.2);
  box(-13.20,0,9.1,1.20,3.04,1.1);
 }
}
module stack(s){
 color("#445566",.45)translate([0,0,-s])receiver();
 color("#325166",.55)guided_cup();
 translate([0,0,s])board();
 color("ivory")translate([0,0,2*s])indexed_tray();
 color("#edbe61")translate([0,-.4,3*s])dummy();
 color("white",.6)translate([0,0,4*s])lid();
}
if(part=="cup")guided_cup();
else if(part=="tray")indexed_tray();
else if(part=="section")intersection(){stack(0);translate([-22,-22,-3])cube([22,44,22]);}
else if(part=="assembled")stack(0);
else if(part=="exploded")stack(12);
else assert(false,"invalid part");
