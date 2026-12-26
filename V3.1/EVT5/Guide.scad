// Concept, dimensions in mm. Front view, USB at negative Y.
// Verify probe barrel fit and compressed tip travel before manufacture.
// Use nonconductive plate, fixture spacers and separate PCB nest.
// Keep plate underside above tallest component. Never clamp on U1 or U2.
$fn=64;
bore=1.0; // placeholder, depends on sleeve
h=3;
module hole(x,y,d){translate([x,y,-1])cylinder(d=d,h=h+2);}
difference(){
 translate([-20,-18,0])cube([40,36,h]);
 for(x=[-16,16]) for(y=[-14,14]) hole(x,y,3.3);
 // USB orientation notch
 translate([-4,-19,-1])cube([8,4,h+2]);
 hole(-9.6,-4.8,bore); // TP1 BAT
 hole(-7.0,-5.35,bore); // TP2 GND
 hole(6.85,6.25,bore); // TP3 SWDIO
 hole(9.15,6.25,bore); // TP4 SWCLK
 hole(8.9,4.05,bore); // TP5 RESET
 hole(6.7,2.9,bore); // TP6 VDD
 hole(-9.0,2.0,bore); // TP7 GND
}
