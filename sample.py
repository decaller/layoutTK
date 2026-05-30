import cadquery as cq

# Create a sample bracket with a cylinder hole and filleted edges
width = 50.0
height = 50.0
thickness = 10.0
hole_diameter = 15.0

# Build the base plate
base = cq.Workplane("XY").box(width, height, thickness)

# Add an extruded boss on top of the base plate
boss = base.faces(">Z").workplane().circle(18.0).extrude(20.0)

# Drill a hole straight through the center
bracket = boss.faces(">Z").workplane().hole(hole_diameter)

# Apply a smooth fillet on all vertical edges for premium aesthetics
final_model = bracket.edges("|Z").fillet(3.0)

# Register the model with the CadQuery server for live 3D preview
try:
    from cq_server.ui import show_object
    show_object(final_model)
except ImportError:
    pass
  
# Also export as STEP file
try:
    cq.exporters.export(final_model, "sample_bracket.step")
    print("Model exported successfully to 'sample_bracket.step'")
except Exception as e:
    print(f"Export failed: {e}")    