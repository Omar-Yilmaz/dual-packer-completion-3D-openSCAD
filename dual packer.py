from solid import *
from solid.utils import *

# ==========================================
# 1. CONFIGURATION
# ==========================================
CONFIG = {
    'leg_offset': 18.0,
    'leg_radius': 10.0,
    'body_radius': 35.0,
    'bore_radius': 8.0,  # ID radius (creates 2mm wall thickness)

    # Colors
    'c_gold': "Gold",
    'c_orange': "orange",
    'c_black': "Black",
    'c_ring': "DarkGoldenrod",
    'c_grey': "DarkGrey"
}


# ==========================================
# 2. COMPONENTS
# ==========================================

def create_bottom_legs():
    """
    Creates the two unequal length legs at the bottom.
    """
    # 1. Bottom Left Leg (Solid) - Height 40
    left_leg = translate([-CONFIG['leg_offset'], 0, 0])(
        color(CONFIG['c_gold'])(
            cylinder(h=40, r=CONFIG['leg_radius'])
        )
    )

    # 2. Bottom Right Leg (Solid) - Height 70
    right_leg = translate([CONFIG['leg_offset'], 0, 0])(
        color(CONFIG['c_gold'])(
            cylinder(h=70, r=CONFIG['leg_radius'])
        )
    )

    return union()(left_leg, right_leg)


def create_central_packer_structure():
    """
    The main body section starting at Z=40.
    Includes the main cylinder, grooves, slips, and rings.
    """
    # A. Main Gold Body with Groove Cuts
    # Grooves at Z=63 (h=4) and Z=39 (h=4) relative to body start
    main_body_geo = difference()(
        cylinder(h=90.0, r=CONFIG['body_radius']),
        translate([0, 0, 63.0])(cylinder(h=4.0, r=36.0)),  # Cut 1
        translate([0, 0, 39.0])(cylinder(h=4.0, r=37.0))  # Cut 2
    )
    main_body = color(CONFIG['c_gold'])(main_body_geo)

    # B. Orange Filler Rings (filling the cuts)
    orange_rings = color(CONFIG['c_orange'])(
        union()(
            translate([0, 0, 63.0])(cylinder(h=4.0, r=32.0)),
            translate([0, 0, 39.0])(cylinder(h=4.0, r=32.0))
        )
    )

    # C. Black Slips (4x Cubes)
    # Located at Z=48 relative to body start
    slip_cube = translate([32.5, -6.0, 0])(cube([5, 12, 10]))
    slips = color(CONFIG['c_black'])(
        translate([0, 0, 48.0])(
            union()(
                rotate(a=0, v=[0, 0, 1])(slip_cube),
                rotate(a=90, v=[0, 0, 1])(slip_cube),
                rotate(a=180, v=[0, 0, 1])(slip_cube),
                rotate(a=270, v=[0, 0, 1])(slip_cube)
            )
        )
    )

    # D. DarkGoldenrod Thin Rings
    # Located at Z=74 and Z=30
    def thin_ring():
        return difference()(
            cylinder(h=1.5, r=35.1),
            cylinder(h=1.5, r=34.5)
        )

    thin_rings = color(CONFIG['c_ring'])(
        union()(
            translate([0, 0, 74.0])(thin_ring()),
            translate([0, 0, 30.0])(thin_ring())
        )
    )

    # E. Grey Sealing Ring (Top of section)
    # Located at Z=120 (absolute from 0, so 80 from body start? No, original was relative to Z=40?
    # Checking original: The Grey ring translate was absolute [0,0,120] inside the union.
    # The union was translated by 40? No, the union was inside the translate(40).
    # Wait, in the original SCAD:
    # translate([0,0,40]) { union() { ... } }
    # translate([0,0,120]) { ... }
    # These were siblings.
    # So the Grey Ring is at absolute Z=120.

    # Let's adjust this function to return the "Main Body Section" components (Z=40 to Z=130ish)
    # The Main Body starts at Z=40.

    packer_main_assembly = translate([0, 0, 40])(
        union()(
            main_body,
            orange_rings,
            slips,
            thin_rings
        )
    )

    # F. Grey Ring (Z=120)
    grey_ring = translate([0, 0, 120.0])(
        color(CONFIG['c_grey'])(
            cylinder(h=15.0, r=37.5)
        )
    )

    # G. Top Gold Ring (Z=135)
    top_gold_ring = translate([0, 0, 135.0])(
        color(CONFIG['c_gold'])(
            cylinder(h=10.0, r=35.0)
        )
    )

    return union()(packer_main_assembly, grey_ring, top_gold_ring)


def create_top_rods():
    """
    The top connection rods starting at Z=145.
    """
    # Left Rod
    left_rod = translate([-CONFIG['leg_offset'], 0, 0])(
        union()(
            color(CONFIG['c_gold'])(cylinder(h=80, r=CONFIG['leg_radius'])),
            translate([0, 0, 80])(
                color(CONFIG['c_gold'])(cylinder(h=15, r=12.0))
            )
        )
    )

    # Right Rod
    right_rod = translate([CONFIG['leg_offset'], 0, 0])(
        union()(
            color(CONFIG['c_gold'])(cylinder(h=50, r=CONFIG['leg_radius'])),
            translate([0, 0, 50])(
                color(CONFIG['c_gold'])(cylinder(h=15, r=12.0))
            )
        )
    )

    return translate([0, 0, 145.0])(
        union()(left_rod, right_rod)
    )


# ==========================================
# 3. ASSEMBLY
# ==========================================
def assemble_dual_packer():
    # 1. Solid Geometry Union
    solid_tool = union()(
        create_bottom_legs(),
        create_central_packer_structure(),
        create_top_rods()
    )

    # 2. Hollow Bores (The Dual Tubing Paths)
    # Left Tubing Hollow
    left_bore = translate([-CONFIG['leg_offset'], 0, -1])(
        cylinder(h=300, r=CONFIG['bore_radius'])
    )

    # Right Tubing Hollow
    right_bore = translate([CONFIG['leg_offset'], 0, -1])(
        cylinder(h=300, r=CONFIG['bore_radius'])
    )

    # 3. Final Cut
    final_assembly = difference()(
        solid_tool,
        left_bore,
        right_bore
    )

    return final_assembly


# ==========================================
# 4. RENDER
# ==========================================
if __name__ == "__main__":
    out_file = "dual_packer_generated.scad"
    print(f"Generating Dual Packer model to {out_file}...")

    design = assemble_dual_packer()
    scad_render_to_file(design, out_file)

    print("Done! Open the .scad file to view.")