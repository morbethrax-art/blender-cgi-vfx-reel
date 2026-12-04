"""Demo 6 (VFX) - Particle effect: an energy orb pulls glowing sparks into a swirling vortex (particle system + force fields)."""
import os, sys, math, bpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import *

FRAMES = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 120
s = reset()
render_settings(s, FRAMES, res=(960, 540), samples=16, out=os.path.join(HERE, "out", "06", "f_"))
world((0.002, 0.002, 0.006), 1)
s.view_settings.look = "AgX - Punchy"

bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -2))
assign(bpy.context.object, material("Floor", (0.01, 0.01, 0.015), rough=0.15, coat=1.0))

# Core orb with pulsing emission
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45, segments=48, ring_count=24, location=(0, 0, 0.5))
orb = bpy.context.object; smooth(orb)
om = material("Orb", (0.1, 0.3, 1.0), emission=(0.15, 0.4, 1.0), strength=4)
assign(orb, om)
e = om.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f, v in ((1, 1.5), (30, 4), (60, 2), (90, 5), (FRAMES, 3)):
    e.default_value = v; e.keyframe_insert("default_value", frame=f)
bpy.ops.object.light_add(type="POINT", location=(0, 0, 0.5))
pl = bpy.context.object; pl.data.energy = 150; pl.data.color = (0.4, 0.65, 1.0); pl.data.shadow_soft_size = 0.4

# Emitter: a wide ring below/around the orb
bpy.ops.mesh.primitive_torus_add(major_radius=5, minor_radius=0.6, location=(0, 0, 0))
emitter = bpy.context.object
emitter.show_instancer_for_render = False
ps = emitter.modifiers.new("Sparks", "PARTICLE_SYSTEM").particle_system.settings
ps.count = 2500
ps.frame_start, ps.frame_end = 1, FRAMES - 10
ps.lifetime, ps.lifetime_random = 70, 0.5
ps.normal_factor = 0.4
ps.factor_random = 0.6
ps.effector_weights.gravity = 0.0
ps.render_type = "OBJECT"
ps.particle_size, ps.size_random = 0.035, 0.7

# Instance object: tiny emissive spark (warm/cool mix via two systems would be heavier; use one bright colour)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1, location=(0, 0, -50))
spark = bpy.context.object
assign(spark, material("Spark", (0, 0, 0), emission=(1.0, 0.45, 0.1), strength=14))
ps.instance_object = spark

# Second system: blue sparks from the same emitter
ps2 = emitter.modifiers.new("Sparks2", "PARTICLE_SYSTEM").particle_system.settings
for attr in ("frame_start", "frame_end", "lifetime", "lifetime_random", "normal_factor", "factor_random",
             "particle_size", "size_random"):
    setattr(ps2, attr, getattr(ps, attr))
ps2.count, ps2.render_type = 1500, "OBJECT"
ps2.effector_weights.gravity = 0.0
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1, location=(0, 0, -50))
spark2 = bpy.context.object
assign(spark2, material("Spark2", (0, 0, 0), emission=(0.2, 0.5, 1.0), strength=14))
ps2.instance_object = spark2

# Force fields: vortex spin + inward pull + a little turbulence
for ftype, strength, extra in (("VORTEX", 6.0, {}), ("FORCE", -4.0, {"falloff_type": "SPHERE"}),
                               ("TURBULENCE", 1.5, {"size": 1.5})):
    bpy.ops.object.effector_add(type=ftype, location=(0, 0, 0.5))
    fld = bpy.context.object.field
    fld.strength = strength
    for k, v in extra.items():
        setattr(fld, k, v)

bpy.ops.ptcache.bake_all(bake=True)
s.render.use_motion_blur = True
s.render.motion_blur_shutter = 1.0

cam, tgt = camera((0, -11, 3.2), (0, 0, 0.4), lens=35)
cam.keyframe_insert("location", frame=1)
cam.location = (2.5, -9, 2.0); cam.keyframe_insert("location", frame=FRAMES)
bpy.ops.render.render(animation=True)
