// SportTag Core EVT-A | mm | F side up, USB at -Y, RF at +Y.
// openscad -D 'part="ring"' -o ring.stl assembly.scad
$fn=144;
part="exploded"; // assembled, exploded, ring, shoe, band, wall
gap=.2;
module block(x,y,z,w,d,h){translate([x,y,z+h/2])cube([w,d,h],center=true);}
module innards(){
 color("#18564a") translate([0,0,4.95])cylinder(d=25.4,h=1);
 color("silver")block(0,3,5.95,10,16,2.1);
 color("#222728")block(8,0,5.95,3,2.5,.83);
 color("#34383d")block(0,1.7,2.75,5.3,5.3,2.2);
 color("gainsboro")block(0,-9.6,1.65,8.94,6.8,3.3);
 for(x=[-7,7.6])color("#283033")block(x,-3.5,3.6,3,3,1.35);
 // Installed envelope includes battery protection tail, insulation and adhesive.
 color("#b6c5c6")block(0,-2,8.4,14,12,3.2);
}
module core(s){
 color("#293238")import("Cup.stl");
 translate([0,0,s])innards();
 translate([0,0,s*2])color("#ecebe4")import("Lid.stl");
 translate([0,0,-s])color("#434947",.75)import("Boot.stl");
}
module ears(h){
 cylinder(d=33.8,h=h);
 for(a=[0,120,240])rotate([0,0,a])translate([17.8,0])cylinder(d=6.8,h=h);
}
module bolts(h,diam){
 for(a=[0,120,240])rotate([0,0,a])translate([17.8,0,-1])cylinder(d=diam,h=h+2);
}
module ring(){
 // At assembly Z=13.2. Thin compliant shims take up axial tolerance.
 difference(){
  ears(1.8);translate([0,0,-1])cylinder(d=21.8,h=4);bolts(2,2.4);
 }
 // Short indexing tooth, with clearance to the blind pocket in the lid.
 block(-12,0,-.42,1.15,2.6,.55);
}
module shoe(){
 difference(){
  ears(2.4);
  bolts(3,2.4);
  translate([0,0,-1])cylinder(d=17.5,h=5);
 }
}
module wall(){
 difference(){
  ears(13.95);
  translate([0,0,-1])cylinder(d=30.1+gap*2,h=16);
  bolts(15,2.4);
  // Upper locating shoulder for the rigid cup.
  // Body clearance is taken up with a split elastomer liner.
 }
}
// Bench saddle for interchangeable strap lengths, not a high-speed retention rating.
module band(){
 difference(){
  union(){shoe();for(y=[-18,18])block(0,y,0,17,8,2.4);}
  for(y=[-18,18])block(0,y,-1,12.8,3.2,5);
 }
}
if(part=="ring")ring();
else if(part=="shoe")shoe();
else if(part=="wall")wall();
else if(part=="band")band();
else {
 s=part=="exploded"?10:0;
 core(s);
 color("#656e70")translate([0,0,-3.15-2*s])band();
 color("#4a5354",.55)translate([0,0,-.75-2*s])wall();
 color("#292e32")translate([0,0,13.2+3*s])ring();
}
// Alternative bench shoes. Fit over the measured butt end, using elastomer liners.
// Profile is defined by external caliper readings plus sleeve clearance.
module socket(w,d,h,count){
 difference(){
  union(){
   shoe();
   cylinder(d=max(w,d)+4,h=2.4);
   translate([0,0,-h])linear_extrude(h+.25)
    offset(r=2.0)scale([w/2,d/2])circle(r=1,$fn=count);
  }
  translate([0,0,-h-1])linear_extrude(h+1.01)
    offset(r=.3)scale([w/2,d/2])circle(r=1,$fn=count);
  translate([0,0,.25])bolts(3,2.4);
  // Two transverse slots for a secondary webbing loop.
  for(i=[-1,1])block(i*w/2,0,-h+3,7,10,2);
 }
}
if(part=="baseball")socket(49,49,13,128);
if(part=="tennis")socket(35,32,15,8);
if(part=="badminton")socket(28,26,15,8);
