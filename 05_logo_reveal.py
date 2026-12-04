"""Demo 5 (motion graphics) - 3D title reveal: letters fly in and settle, a light sweep glints across chrome."""
import os, sys, math, random, bpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import *

FRAMES = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 96
TITLE = "ADITYA KUMAR"
SUB = "CGI  ·  VFX  ·  DEVELOPMENT"
random.seed(11)
s = reset()
render_settings(s, FRAMES, res=(960, 540), samples=24, out=os.path.join(HERE, "out", "05", "f_"))
world((0.006, 0.006, 0.01), 1)

chrome = material("Chrome", (0.95, 0.85, 0.7), metallic=1.0, rough=0.12)
accent = material("Accent", (0.02, 0.02, 0.02), emission=(1.0, 0.45, 0.15), strength=8)

bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -1.8))
assign(bpy.context.object, material("Floor", (0.01, 0.01, 0.012), rough=0.2, coat=1.0))

def letter(ch, x):
    cu = bpy.data.curves.new(f"L_{ch}_{x:.2f}", "FONT")
    cu.body = ch
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.extrude, cu.bevel_depth, cu.bevel_resolution = 0.18, 0.025, 3
    cu.size = 1.6
    ob = bpy.data.objects.new(cu.name, cu)
    s.collection.objects.link(ob)
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.location = (x, 0, 0)
    ob.data.materials.append(chrome)
    return ob

# Lay letters out by their real glyph widths (proper spacing for I, M, W...)
GAP, SPACE = 0.14, 0.55
objs = []
for ch in TITLE:
    if ch == " ":
        objs.append(None)
        continue
    ob = letter(ch, 0)
    bpy.context.view_layer.update()
    objs.append(ob)
widths = [o.dimensions.x if o else SPACE for o in objs]
total = sum(widths) + GAP * (len(widths) - 1)
x, xs = -total / 2, []
for w in widths:
    xs.append(x + w / 2)
    x += w + GAP

for i, (ob, x) in enumerate(zip(objs, xs)):
    if ob is None:
        continue
    start = 4 + i * 3
    # fly in from the camera side with a tumble, overshoot, settle
    ob.location = (x + random.uniform(-2, 2), -9, random.uniform(-2, 3))
    ob.rotation_euler = (math.radians(90 + random.uniform(-180, 180)), math.radians(random.uniform(-90, 90)), 0)
    ob.scale = (0.01,) * 3
    for p in ("location", "rotation_euler", "scale"):
        ob.keyframe_insert(p, frame=start)
    ob.location = (x, 0.25, 0.1)
    ob.rotation_euler = (math.radians(95), 0, 0)
    ob.scale = (1.08,) * 3
    for p in ("location", "rotation_euler", "scale"):
        ob.keyframe_insert(p, frame=start + 14)
    ob.location = (x, 0, 0)
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.scale = (1,) * 3
    for p in ("location", "rotation_euler", "scale"):
        ob.keyframe_insert(p, frame=start + 20)

# Subtitle + accent bar grow in after the title lands
sub = bpy.data.curves.new("Sub", "FONT"); sub.body = SUB; sub.align_x = "CENTER"; sub.size = 0.42; sub.extrude = 0.02
so = bpy.data.objects.new("Sub", sub); s.collection.objects.link(so)
so.rotation_euler = (math.radians(90), 0, 0); so.data.materials.append(chrome)
so.location = (0, 0, -1.5); so.keyframe_insert("location", frame=55)
so.location = (0, 0, -1.25); so.keyframe_insert("location", frame=70)
so.scale = (1, 0.001, 1); so.keyframe_insert("scale", frame=55)
so.scale = (1, 1, 1); so.keyframe_insert("scale", frame=70)

bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.85))
bar = bpy.context.object; assign(bar, accent)
bar.scale = (0.001, 0.02, 0.03); bar.keyframe_insert("scale", frame=50)
bar.scale = (total + 0.4, 0.02, 0.03); bar.keyframe_insert("scale", frame=66)

# Lighting: soft key + a narrow bright strip that sweeps across for the glint
area_light((0, -6, 6), (math.radians(45), 0, 0), 250, 8)
# big soft boxes behind the camera: chrome needs bright things to reflect
area_light((0, -30, 6), (math.radians(80), 0, 0), 3000, 25, (1.0, 0.92, 0.85))
area_light((0, -30, -3), (math.radians(100), 0, 0), 800, 25, (0.6, 0.7, 1.0))
area_light((-8, 3, 3), (math.radians(-70), 0, math.radians(-110)), 300, 3, (0.5, 0.7, 1.0))
sweep = area_light((-12, -4, 1.5), (math.radians(90), 0, 0), 2500, 1)
sweep.data.shape, sweep.data.size, sweep.data.size_y = "RECTANGLE", 0.15, 6
sweep.keyframe_insert("location", frame=60)
sweep.location = (12, -4, 1.5); sweep.keyframe_insert("location", frame=FRAMES)
linear(sweep)

# Camera: slow push-in with slight drift
cam, tgt = camera((-1.5, -23.5, 1.8), (0, 0, -0.3), lens=50)
cam.keyframe_insert("location", frame=1)
cam.location = (0.8, -20.5, 1.2); cam.keyframe_insert("location", frame=FRAMES)
s.render.use_motion_blur = True
bpy.ops.render.render(animation=True)
