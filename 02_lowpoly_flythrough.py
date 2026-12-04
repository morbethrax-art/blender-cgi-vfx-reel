"""Demo 2 - Procedural low-poly landscape at golden hour with a camera flythrough."""
import os, sys, math, random, bpy
from mathutils import Vector, noise
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import *

FRAMES = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 120
random.seed(7)
s = reset()
render_settings(s, FRAMES, res=(960, 540), samples=20, out=os.path.join(HERE, "out", "02", "f_"))
s.view_settings.look = "AgX - Punchy"
s.view_settings.exposure = -0.9

# Sky: physical sky at golden hour
w = bpy.data.worlds.new("Sky"); w.use_nodes = True; s.world = w
nt = w.node_tree
sky = nt.nodes.new("ShaderNodeTexSky")
try:
    sky.sky_type = "NISHITA"
except TypeError:
    pass
for attr, val in (("sun_elevation", math.radians(7)), ("sun_rotation", math.radians(200)), ("altitude", 300)):
    if hasattr(sky, attr):
        setattr(sky, attr, val)
nt.links.new(sky.outputs[0], nt.nodes["Background"].inputs[0])
nt.nodes["Background"].inputs[1].default_value = 0.35

def height(x, y):
    h = noise.fractal(Vector((x * 0.06, y * 0.06, 0.3)), 0.6, 2.0, 4) * 4.0
    valley = math.exp(-((x * 0.12) ** 2)) * 3.2          # river valley along the Y axis
    return max(h + 1.6 - valley + abs(x) * 0.05, -0.6)

# Terrain
bpy.ops.mesh.primitive_grid_add(x_subdivisions=90, y_subdivisions=140, size=1, location=(0, 0, 0))
terrain = bpy.context.object
terrain.scale = (70, 110, 1)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
for v in terrain.data.vertices:
    v.co.z = height(v.co.x, v.co.y)
for p in terrain.data.polygons:
    p.use_smooth = False  # faceted low-poly look

# Vertex-height based colours via a colour ramp on Z
m = bpy.data.materials.new("Terrain"); m.use_nodes = True
n = m.node_tree.nodes; l = m.node_tree.links
geo = n.new("ShaderNodeNewGeometry"); sep = n.new("ShaderNodeSeparateXYZ")
mr = n.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.6; mr.inputs["From Max"].default_value = 6
ramp = n.new("ShaderNodeValToRGB")
cr = ramp.color_ramp
cr.elements[0].position, cr.elements[0].color = 0.0, (0.76, 0.66, 0.42, 1)   # sand
cr.elements[1].position, cr.elements[1].color = 1.0, (0.92, 0.92, 0.95, 1)   # snow
for pos, col in ((0.12, (0.25, 0.48, 0.16, 1)), (0.45, (0.16, 0.33, 0.12, 1)), (0.7, (0.42, 0.36, 0.3, 1))):
    e = cr.elements.new(pos); e.color = col
l.new(geo.outputs["Position"], sep.inputs[0]); l.new(sep.outputs["Z"], mr.inputs["Value"])
l.new(mr.outputs["Result"], ramp.inputs["Fac"])
bsdf = n["Principled BSDF"]; bsdf.inputs["Roughness"].default_value = 0.9
l.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
assign(terrain, m)

# Water
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.15))
water = bpy.context.object; water.scale = (70, 110, 1)
assign(water, material("Water", (0.05, 0.25, 0.35), rough=0.05, coat=0.5))

# Low-poly trees (shared meshes, linked duplicates = cheap)
leaf = material("Leaves", (0.12, 0.38, 0.1), rough=0.8)
leaf2 = material("Leaves2", (0.3, 0.45, 0.08), rough=0.8)
bark = material("Bark", (0.25, 0.14, 0.07), rough=0.9)
bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.9, depth=2.4, location=(0, 0, 0)); cone = bpy.context.object
assign(cone, leaf)
bpy.ops.mesh.primitive_cylinder_add(vertices=5, radius=0.15, depth=1.0); trunk = bpy.context.object
assign(trunk, bark)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0); blob = bpy.context.object
assign(blob, leaf2)
for o in (cone, trunk, blob):
    o.location = (0, 0, -100)

placed = 0
while placed < 420:
    x, y = random.uniform(-32, 32), random.uniform(-50, 50)
    z = height(x, y)
    if 0.3 < z < 4.2:
        sc = random.uniform(0.6, 1.4)
        t = trunk.copy(); t.location = (x, y, z + 0.5 * sc); t.scale = (sc,) * 3
        top = (cone if random.random() < 0.65 else blob).copy()
        top.location = (x, y, z + (1.9 if top.data == cone.data else 1.5) * sc)
        top.scale = (sc,) * 3 if top.data == cone.data else (0.8 * sc, 0.8 * sc, 0.9 * sc)
        top.rotation_euler.z = random.uniform(0, 6.28)
        s.collection.objects.link(t); s.collection.objects.link(top)
        placed += 1

# Rocks
rock = material("Rock", (0.35, 0.33, 0.32), rough=0.9)
for _ in range(80):
    x, y = random.uniform(-30, 30), random.uniform(-50, 50)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(0.2, 0.7), location=(x, y, height(x, y)))
    r = bpy.context.object; r.scale.z = 0.6; assign(r, rock)

# Sun light matching the sky
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(83), 0, math.radians(200)))
sun = bpy.context.object; sun.data.energy = 2.6; sun.data.color = (1.0, 0.72, 0.45); sun.data.angle = math.radians(2)

# Camera: fly low along the river valley, slight bank, look slightly ahead
cam, tgt = camera((0, -48, 3.2), (0, -38, 2.0), lens=28)
for f, (cx, cy, cz, tx, ty, tz) in {1: (0, -48, 3.2, 1, -38, 2.0), FRAMES // 2: (3, -12, 4.0, 1, -2, 2.4),
                                    FRAMES: (-2, 22, 6.5, 0, 34, 3.5)}.items():
    cam.location = (cx, cy, cz); cam.keyframe_insert("location", frame=f)
    tgt.location = (tx, ty, tz); tgt.keyframe_insert("location", frame=f)
s.render.film_transparent = False
bpy.ops.render.render(animation=True)
