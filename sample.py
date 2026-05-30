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

# 1. Build the outer boundary profile (natively in CadQuery)
# Using threePointArc with precise midpoints derived mathematically from DXF bulges:
# - Curve 1 (bulge +0.317 - swapped): Midpoint (1.307, 9.660)
# - Curve 2 (bulge -0.174 - swapped): Midpoint (20.359, 13.347)
outer_profile = (
    cq.Workplane("XY")
    .lineTo(0.0, left_wall_height)                                  # Left vertical wall
    .threePointArc((1.307, 9.660), (3.965, 11.164))                # First curved wall
    .lineTo(13.262, 11.164)                                         # Horizontal flat segment
    .threePointArc((20.359, 13.347), (width, total_height))         # Second curved wall
    .lineTo(width, 0.0)                                             # Right vertical wall
    .close()
)

# 2. Build the inner boundary profile offset inwards by the wall thickness (15 cm)
# Isolated into an independent Workplane chain to prevent CadQuery context sharing conflicts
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

# 3. Extrude both profiles vertically by the wall height (1.5 m)
outer_solid = outer_profile.extrude(wall_height)
inner_solid = inner_profile.extrude(wall_height)

# 4. Subtract the inner solid to leave a clean, hollowed boundary wall with curved sides
final_model = outer_solid.cut(inner_solid)

# Register the model with the CadQuery server for live 3D preview
try:
    from cq_server.ui import show_object
    show_object(final_model)
except ImportError:
    pass

# Export as STEP file for production
try:
    cq.exporters.export(final_model, "sample_bracket.step")
    print("Curved boundary wall model exported successfully to 'sample_bracket.step'")
except Exception as e:
    print(f"Export failed: {e}")