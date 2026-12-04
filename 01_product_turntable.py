"""Demo 1 - Product turntable: luxury perfume bottle, studio lighting, 360° turntable spin."""
import os, sys, math, bpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import *

FRAMES = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 96
s = reset()
render_settings(s, FRAMES, samples=24, res=(960, 540), out=os.path.join(HERE, "out", "01", "f_"))
world((0.01, 0.01, 0.012), 1)
sweep_backdrop((0.012, 0.01, 0.014), rough=0.3)

# Pedestal: dark marble-ish cylinder
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.25, depth=0.35, location=(0, 0, 0.175))
ped = bpy.context.object
smooth(ped, bevel=0.03, segments=4)
assign(ped, material("Pedestal", (0.015, 0.015, 0.018), rough=0.15, coat=1.0))

# Bottle body: beveled rounded box in tinted glass
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.35 + 0.75))
body = bpy.context.object
body.scale = (0.95, 0.55, 1.5)
bpy.ops.object.transform_apply(scale=True)
smooth(body, bevel=0.18, segments=8)
assign(body, material("Glass", (1.0, 0.72, 0.55), rough=0.02, transmission=1.0, ior=1.5))

# Inner liquid
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.35 + 0.62))
liq = bpy.context.object
liq.scale = (0.8, 0.4, 1.1)
bpy.ops.object.transform_apply(scale=True)
smooth(liq, bevel=0.12, segments=6)
assign(liq, material("Liquid", (1.0, 0.45, 0.15), rough=0.0, transmission=1.0, ior=1.33))

# Neck + gold cap
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.16, depth=0.18, location=(0, 0, 1.94))
neck = bpy.context.object
smooth(neck, bevel=0.02)
gold = material("Gold", (1.0, 0.72, 0.35), metallic=1.0, rough=0.18)
assign(neck, gold)
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.34, depth=0.55, location=(0, 0, 2.3))
cap = bpy.context.object
smooth(cap, bevel=0.04, segments=3)
assign(cap, gold)

# Gold label plate
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.285, 1.1))
lab = bpy.context.object
lab.scale = (0.5, 0.01, 0.16)
bpy.ops.object.transform_apply(scale=True)
smooth(lab, bevel=0.005)
assign(lab, gold)

# Lighting: key, rim, fill + warm accent strip
area_light((-3, -3, 4), (math.radians(50), 0, math.radians(-45)), 600, 3)
area_light((3.5, 2.5, 3), (math.radians(-60), 0, math.radians(-125)), 900, 1.5, (1.0, 0.85, 0.7))
area_light((4, -2, 1.5), (math.radians(80), 0, math.radians(60)), 200, 4, (0.7, 0.8, 1.0))
area_light((0, 4, 5), (math.radians(-35), 0, 0), 150, 6)

# True turntable: the product spins on its pedestal, the camera stays in front of the backdrop
bpy.ops.object.empty_add(location=(0, 0, 0))
spin = bpy.context.object
for o in (ped, body, liq, neck, cap, lab):
    o.parent = spin
spin.rotation_euler = (0, 0, 0); spin.keyframe_insert("rotation_euler", frame=1)
spin.rotation_euler = (0, 0, math.radians(360)); spin.keyframe_insert("rotation_euler", frame=FRAMES + 1)
linear(spin)
cam, tgt = camera((0, -7.5, 2.6), (0, 0, 1.3), lens=50)
cam.keyframe_insert("location", frame=1)
cam.location = (0.6, -7.0, 2.3); cam.keyframe_insert("location", frame=FRAMES)
bpy.ops.render.render(animation=True)
