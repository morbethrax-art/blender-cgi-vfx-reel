"""Demo 3 - Abstract procedural motion: a grid of glowing pillars driven by an interference wave (seamless loop)."""
import os, sys, math, colorsys, bpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import *

FRAMES = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 96
N = 16
s = reset()
render_settings(s, FRAMES, res=(960, 540), samples=24, out=os.path.join(HERE, "out", "03", "f_"))
world((0.004, 0.004, 0.008), 1)

bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
assign(bpy.context.object, material("Floor", (0.01, 0.01, 0.015), rough=0.12, coat=1.0))

# One base pillar mesh, linked copies; each gets its own material for colour
bpy.ops.mesh.primitive_cube_add(size=1)
base = bpy.context.object
smooth(base, bevel=0.06, segments=3)
base.location.z = -50

for i in range(N):
    for j in range(N):
        x, y = (i - N / 2 + 0.5) * 1.15, (j - N / 2 + 0.5) * 1.15
        o = base.copy()
        o.data = base.data
        o.location = (x, y, 0)
        s.collection.objects.link(o)
        r = math.hypot(x, y)
        hue = (0.72 - r * 0.025) % 1.0
        col = colorsys.hsv_to_rgb(hue, 1.0, 1.0)
        mat = material(f"P{i}_{j}", (0.02, 0.02, 0.03), rough=0.25, emission=col, strength=0.0)
        o.data = base.data.copy()
        assign(o, mat)
        emit = mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        # interference of a radial wave and a diagonal wave; integer cycles over the loop => seamless
        for f in range(1, FRAMES + 1, 4):
            t = 2 * math.pi * (f - 1) / FRAMES
            h = 0.5 * (math.sin(r * 0.55 - t * 2) + math.sin((x + y) * 0.35 - t)) + 1.0
            o.scale = (0.9, 0.9, 0.4 + h * 2.2)
            o.location.z = o.scale.z / 2
            o.keyframe_insert("scale", frame=f)
            o.keyframe_insert("location", frame=f)
            emit.default_value = max(0.0, h - 1.1) ** 1.5 * 4
            emit.keyframe_insert("default_value", frame=f)

area_light((0, 0, 14), (0, 0, 0), 120, 12, (0.6, 0.7, 1.0))
orbit((0, 0, 0), 20, 7, FRAMES, start_angle=-60, sweep=90, lens=32, target=(0, 0, 1.2))
bpy.ops.render.render(animation=True)
