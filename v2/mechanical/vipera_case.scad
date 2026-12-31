// Nocte Vipera R2.0 EVT -- parametric, millimeters.
// Positive Z is toward the room; Z=25 is the finished ceiling plane.
// Export: openscad -o Vipera_Cassette.stl -D 'part="cassette"' vipera_case.scad
// Export: openscad -o Vipera_Cover.stl -D 'part="cover"' vipera_case.scad
$fn=120;
part="cassette"; // cassette, cover, assembly, adapter67
D=58.6; depth=25; wall=1.5; floor_t=1.6;
rim_d=60.0; cover_d=56.7; opening=57.15; front_t=1.5;
pcb_top=depth-6.0; pcb_bottom=pcb_top-1.0; // 19,18
magnet_d=5.0; magnet_h=2.0;
magnet_pts=[[24,0],[-24,0],[0,24]]; // stay away from antenna at Y=-25.55
module cylinder_at(x,y,z,d,h){translate([x,y,z]) cylinder(d=d,h=h);}
module cassette(){
 difference(){
  union(){
   // shell, rim and cover seat. Rim requires a 0.8mm rebate or plaster leveling.
   difference(){
    union(){cylinder(d=D,h=depth-0.8);translate([0,0,depth-0.8])cylinder(d=rim_d,h=0.8);}
    translate([0,0,floor_t])cylinder(d=D-2*wall,h=depth-floor_t+0.1);
    // open front counterbore for the removable disk
    translate([0,0,depth-front_t])cylinder(d=opening,h=front_t+0.1);
   }
   translate([0,0,depth-front_t-0.65])difference(){cylinder(d=D-0.4,h=.65);cylinder(d=54.8,h=.66);}
   // PCB screw bosses and lateral reinforcing ribs. M2 self-tapping or M2 tapped pilot.
   for(x=[-19,19]){
    cylinder_at(x,0,floor_t,5.6,pcb_bottom-floor_t);
    translate([x>0?x:x-8.8,-1.2,floor_t]) cube([8.8,2.4,pcb_bottom-floor_t]);
   }
   // Cantilevered magnet seats above the board, built with short triangulated ribs.
   for(m=magnet_pts){
    cylinder_at(m[0],m[1],19.5,8,2.45);
    hull(){
      cylinder_at(m[0],m[1],20.5,7.8,1.45);
      cylinder_at(m[0]*1.12,m[1]*1.12,19.1,3.8,2.85);
    }
   }
   // tether eye on front interior wall, away from optical aperture and RF antenna
   hull(){cylinder_at(-23,11,19.5,5,3.8);cylinder_at(-25.5,12.2,19.5,3.8,3.8);}
  }
  for(x=[-19,19])cylinder_at(x,0,pcb_bottom-5.0,1.65,5.1);
  // 6 x 0.8 mm steel disks seated flush in the three ledges
  for(m=magnet_pts)cylinder_at(m[0],m[1],21.05,6.25,1.0);
  // cable inlet on back, keep below electronics; cable tied to a separate strain relief
  cylinder_at(-15,10,-0.1,7.5,floor_t+0.2);
  for(y=[7.2,12.8]) cylinder_at(-20,y,-.1,2.1,floor_t+.2);
  // horizontal side cable exit option (plug unused opening)
  translate([-4,26.8,3.0])cube([8,4,4]);
  translate([-23,11-3,21.4])rotate([-90,0,0])cylinder(d=1.6,h=6);
 }
}
module cover(){
 // Printed visible side down: local Z=0 corresponds to finished ceiling surface.
 difference(){
  union(){
   cylinder(d=cover_d,h=front_t);
   for(m=magnet_pts)cylinder_at(m[0],m[1],front_t-.02,7.4,1.52);
   cylinder_at(-18,17,front_t-.02,4.8,1.65);
  }
  // 10.3-mm open hole around Ø9.3-mm metal can. No normal glass/plastic over IR aperture.
  translate([0,0,-.05]) cylinder(d1=11.2,d2=10.4,h=front_t+.1);
  // magnet pockets from inner side; retain 0.8-mm printable face skin
  for(m=magnet_pts)cylinder_at(m[0],m[1],.80,magnet_d+.25,2.35);
  translate([-18-3,17,2.1])rotate([0,90,0])cylinder(d=1.6,h=6);
  // small edge service notch for a plastic spudger; no tool near sensor lens
  translate([-3,cover_d/2-1.1,.65])cube([6,2,1.8]);
 }
}
module adapter67(){
 // Optional trim for a 67mm / 30mm commercial box. Fit-check internal bosses before printing.
 // 71.8 mm flange, body supports the same cassette, trim plane is flush.
 difference(){
  union(){cylinder(d=65.5,h=5.0);translate([0,0,5])cylinder(d=71.8,h=.8);}
  translate([0,0,-.1])cylinder(d=59.1,h=6);
 }
}
module pcb_dummy(){
 // D-flat ø50 PCB. Face side upwards; simple envelope components, not electrical models.
 color("#1c735f")translate([0,0,pcb_bottom])difference(){
  cylinder(d=50,h=1);
  translate([-30,-30,-.1])cube([60,8.75,1.2]);
  for(x=[-19,19])cylinder_at(x,0,-.1,2.2,1.2);
 }
 color("#3d193c")cylinder_at(0,0,pcb_top,9.3,5.7);
 color("#b9c1c6")translate([-7.7,-25.55,pcb_top])cube([15.4,20.5,2.4]);
 color("#151719")translate([-5.75,9.45,pcb_bottom-10.2])cube([11.5,7.55,10.2]);
 color("#74848b")cylinder_at(-11.5,4.5,pcb_bottom-7.7,6.3,7.7);
}
if(part=="cassette")cassette();
if(part=="cover")cover();
if(part=="adapter67")adapter67();
if(part=="assembly"){
 color([.88,.9,.88,.40])cassette();pcb_dummy();
 // Mirror only Z (X/Y stay aligned with cassette).
 color([.98,.97,.94,.85])translate([0,0,depth])mirror([0,0,1])cover();
}
