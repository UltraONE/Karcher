// WV50 assembly study. Millimetres. Dimensions at the pole interface are provisional.
// Keep this file beside Karcher-WV50-fit-v5.stl.
$fn = 72;
angle = 0;
assert(angle == -20 || angle == 0 || angle == 20);                  // allowed index positions: -20, 0, 20 degrees
pole_diameter = 28;         // placeholder, actual insertion geometry to verify
socket_length = 56;
pivot = [0,-63,-21];
pin_radius = 26;

module shell_geometry() {
    translate([-3,-27,37.5]) {
        intersection() {
            import("Karcher-WV50-fit-v5.stl");
            translate([-24,-25,-1]) cube([48,50,14]);
        }
        translate([-51,0,0]) intersection() {
            import("Karcher-WV50-fit-v5.stl");
            translate([26,-25,-1]) cube([50,50,14]);
        }
    }
}

module primary_clamp() {
    difference() {
        union() {
            shell_geometry();
            for (x = [-27,21], y = [-30,-26])
                translate([x-4,y,37.5]) cube([8,3,12]);
        }
        for (x = [-27,21])
            translate([x,-25,43.5]) rotate([90,0,0])
                cylinder(h=14,d=4.3,center=true);
    }
}

module transverse_hole(x,y,z,length=46,diameter=4.3) {
    translate([x,y,z]) rotate([0,90,0])
        cylinder(h=length,d=diameter,center=true);
}

module rail() {
    difference() {
        union() {
            translate([-12,-53,-20]) cube([24,12,69]);
            translate([-15,-54,-6]) cube([30,14,12]);
            translate([-12,-53,37.5]) cube([24,9,12]);
            for (side = [-1,1])
                hull() {
                    translate([side*14,-48,-24]) cube([8,8,14],center=true);
                    translate([side*15,pivot.y,pivot.z]) rotate([0,90,0])
                        cylinder(h=6,d=61,center=true);
                }
        }
        transverse_hole(0,pivot.y,pivot.z,54,5.3);
        for (index=[-20,0,20])
            transverse_hole(0,pivot.y+pin_radius*sin(index),
                pivot.z-pin_radius*cos(index),54,4.3);
    }
}

module rotating_socket() {
    translate(pivot) rotate([angle,0,0]) difference() {
        union() {
            hull() {
                rotate([0,90,0]) cylinder(h=22,d=18,center=true);
                translate([0,0,-29]) cube([22,15,16],center=true);
            }
            translate([0,0,-34-socket_length])
                cylinder(h=socket_length,d=pole_diameter+10);
        }
        transverse_hole(0,0,0,34,5.3);
        transverse_hole(0,0,-pin_radius,34,4.3);
        translate([0,0,-35-socket_length])
            cylinder(h=socket_length-5,d=pole_diameter);
        translate([-4,-22,-76]) cube([8,14,15]);
    }
}

color("#273746") primary_clamp();
color("#315574") rail();
color("#388a85") rotating_socket();
