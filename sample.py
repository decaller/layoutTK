import cadquery as cq

# ===============================================
# Parameters derived from parsed DXF layout lahan
# ===============================================
width = 26.30           # Land width (meters)
total_height = 17.80    # Land maximum length/depth (meters)
left_wall_height = 6.90 # Land left vertical boundary length (meters)

# Wall design parameters
wall_thickness = 0.15   # 15 cm standard outdoor brick wall thickness (meters)
wall_height = 1.50      # 1.5 meters boundary wall height (meters)

# Coordinates for the 2D layout path (shifted to start at 0, 0)
pts = [
    (0.0, 0.0),                         # 1. Bottom-left corner
    (0.0, left_wall_height),            # 2. Left-vertical top
    (3.965, 11.164),                    # 3. Top of first curved wall
    (13.262, 11.164),                   # 4. End of horizontal flat middle segment
    (width, total_height),              # 5. Top-right peak (second curved wall)
    (width, 0.0)                        # 6. Bottom-right corner
]

# ===============================================
# 1. LAND BASE & BOUNDARY WALLS
# ===============================================
# A grass green extruded slab representing the land plot
grass_base = (
    cq.Workplane("XY")
    .lineTo(0.0, left_wall_height)
    .threePointArc((1.307, 9.660), (3.965, 11.164))
    .lineTo(13.262, 11.164)
    .threePointArc((20.359, 13.347), (width, total_height))
    .lineTo(width, 0.0)
    .close()
    .extrude(0.1)
)

# Hollow boundary wall around the land layout
outer_profile = (
    cq.Workplane("XY")
    .lineTo(0.0, left_wall_height)
    .threePointArc((1.307, 9.660), (3.965, 11.164))
    .lineTo(13.262, 11.164)
    .threePointArc((20.359, 13.347), (width, total_height))
    .lineTo(width, 0.0)
    .close()
)
inner_profile = (
    cq.Workplane("XY")
    .lineTo(0.0, left_wall_height)
    .threePointArc((1.307, 9.660), (3.965, 11.164))
    .lineTo(13.262, 11.164)
    .threePointArc((20.359, 13.347), (width, total_height))
    .lineTo(width, 0.0)
    .close()
    .offset2D(-wall_thickness, "intersection")
    .wires()
    .toPending()
)
# Extrude inner profile slightly taller and translate down to prevent coplanar face boolean errors in OpenCascade
boundary_wall = outer_profile.extrude(wall_height).cut(inner_profile.extrude(wall_height + 0.20).translate((0.0, 0.0, -0.10)))


# ===============================================
# 2. SCHOOL BUILDING - CONCRETE SLABS
# ===============================================
# Slabs represent the floors/ceilings of each level
slab_width = 18.0
slab_depth = 10.5
slab_thickness = 0.30
mid_x = 17.0
mid_y = 5.75

slabs = []
for z in [0.0, 3.0, 6.0, 9.0, 12.0]:
    slabs.append(cq.Workplane("XY").box(slab_width, slab_depth, slab_thickness).translate((mid_x, mid_y, z + slab_thickness/2.0)))

# ===============================================
# 3. FLOOR-BY-FLOOR ROOM ZONING
# ===============================================

# --- LANTAI 1 (Ground Floor: Lobby, Office, UKS, Kitchen) ---
# Main Lobby with transparent glass facades
lobby = cq.Workplane("XY").box(14.0, slab_depth, 2.70).translate((19.0, mid_y, 1.50 + slab_thickness))
# Administration, UKS, and Kitchen block
admin_block = cq.Workplane("XY").box(4.0, slab_depth, 2.70).translate((10.0, mid_y, 1.50 + slab_thickness))

# --- LANTAI 2 (TK A & Musholla) ---
# 4 classrooms for TK A
tk_a_classrooms = cq.Workplane("XY").box(13.0, slab_depth, 2.70).translate((19.5, mid_y, 4.50 + slab_thickness))
# Musholla (Prayer area - 30 m2)
musholla_walls = cq.Workplane("XY").box(5.0, 6.0, 2.70).translate((10.5, 3.5, 4.50 + slab_thickness))
# Wudu & Sanitasi block
wudu_block = cq.Workplane("XY").box(5.0, 4.5, 2.70).translate((10.5, 8.75, 4.50 + slab_thickness))
# Golden Dome on top of the Musholla roof slab
dome = (
    cq.Workplane("XY")
    .sphere(2.20)
    .cut(cq.Workplane("XY").box(10.0, 10.0, 5.0).translate((0.0, 0.0, -2.50)))
    .translate((10.5, 3.5, 6.0 + slab_thickness))
)

# --- LANTAI 3 (TK B & Staff Room) ---
# 4 classrooms for TK B
tk_b_classrooms = cq.Workplane("XY").box(14.0, slab_depth, 2.70).translate((15.0, mid_y, 7.50 + slab_thickness))
# Staff / Teacher lounge room
staff_room = cq.Workplane("XY").box(4.0, slab_depth, 2.70).translate((24.0, mid_y, 7.50 + slab_thickness))

# --- LANTAI 4 (Library, Multi-purpose Hall, Slanted Roof) ---
# Library & Aula Serbaguna block
library_hall = cq.Workplane("XY").box(slab_width, slab_depth, 2.70).translate((mid_x, mid_y, 10.50 + slab_thickness))

# Premium Slanted Roof with glass skylights
roof = (
    cq.Workplane("XZ")
    .moveTo(8.0, 12.0 + slab_thickness)
    .lineTo(17.0, 14.50 + slab_thickness)
    .lineTo(26.0, 12.0 + slab_thickness)
    .close()
    .extrude(-slab_depth)
    .translate((0.0, 0.50, 0.0))
)

# ===============================================
# 4. OUTDOOR PLAYGROUND (Left Zone: x from 0 to 8)
# ===============================================
# Soft sandpit
sandpit = cq.Workplane("XY").box(3.0, 3.0, 0.20).translate((4.0, 3.0, 0.10 + 0.10))
# Colorful slide platform/tower
slide_tower = cq.Workplane("XY").box(1.2, 1.2, 1.20).translate((4.0, 8.0, 0.60 + 0.10))
# Slanted blue slide ramp
slide_ramp = (
    cq.Workplane("XZ")
    .moveTo(3.40, 0.70)
    .lineTo(2.0, 0.15)
    .lineTo(2.0, 0.0)
    .lineTo(3.40, 0.0)
    .close()
    .extrude(0.80)
    .translate((0.0, 7.60, 0.10))
)

# ===============================================
# 5. ASSEMBLE MODEL WITH COLORS & ALPHA
# ===============================================
model = cq.Assembly()

# Add Land & Walls
model.add(grass_base, name="Grass_Plot", color=cq.Color(0.30, 0.69, 0.31, 1.0))
model.add(boundary_wall, name="Boundary_Wall", color=cq.Color(0.50, 0.50, 0.50, 0.5))

# Add Slabs
for i, s in enumerate(slabs):
    model.add(s, name=f"Slab_{i+1}", color=cq.Color(0.92, 0.94, 0.95, 1.0))

# Add Floor 1
model.add(lobby, name="Lobby_Glass_Facade", color=cq.Color(0.53, 0.81, 0.98, 0.3)) # Transparent glass lobby!
model.add(admin_block, name="Admin_Office_UKS", color=cq.Color(0.95, 0.95, 0.95, 1.0))

# Add Floor 2
model.add(tk_a_classrooms, name="TK_A_Classrooms", color=cq.Color(0.20, 0.60, 1.0, 0.85)) # Vibrant Sky Blue
model.add(musholla_walls, name="Musholla_Walls", color=cq.Color(1.0, 1.0, 1.0, 1.0)) # Clean White
model.add(wudu_block, name="Wudu_Sanitary", color=cq.Color(0.82, 0.92, 0.97, 1.0))
model.add(dome, name="Musholla_Golden_Dome", color=cq.Color(0.95, 0.76, 0.13, 1.0)) # Islamic Gold

# Add Floor 3
model.add(tk_b_classrooms, name="TK_B_Classrooms", color=cq.Color(0.18, 0.80, 0.44, 0.85)) # Vibrant Emerald Green
model.add(staff_room, name="Staff_Lounge", color=cq.Color(0.95, 0.95, 0.95, 1.0))

# Add Floor 4
model.add(library_hall, name="Library_Aula_Hall", color=cq.Color(0.61, 0.35, 0.71, 0.85)) # Warm Amethyst Violet
model.add(roof, name="Slanted_Roof", color=cq.Color(0.20, 0.24, 0.28, 1.0)) # Charcoal Slate Gray

# Add Playground
model.add(sandpit, name="Play_Sandpit", color=cq.Color(0.95, 0.84, 0.58, 1.0))
model.add(slide_tower, name="Slide_Tower", color=cq.Color(0.90, 0.30, 0.22, 1.0)) # Playful Red
model.add(slide_ramp, name="Slide_Ramp", color=cq.Color(0.16, 0.50, 0.73, 1.0)) # Bright Blue

# Register the model with the CadQuery server for live 3D preview
try:
    from cq_server.ui import show_object
    show_object(model)
except ImportError:
    pass

# Export as STEP file for production
try:
    cq.exporters.export(boundary_wall, "sample_bracket.step")
    print("Islamic Kindergarten architectural model compiled successfully.")
except Exception as e:
    print(f"Export failed: {e}")