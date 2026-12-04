"""Demo 4 (VFX) - Rigid-body destruction: a wrecking ball smashes a brick tower (Bullet physics, baked)."""
import os, sys, math, random, bpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import *

FRAMES = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 120
SIM_FRAMES = 120
random.seed(3)
s = reset()
render_settings(s, FRAMES, res=(960, 540), samples=24, out=os.path.join(HERE, "out", "04", "f_"))
world((0.03, 0.035, 0.045), 1)
s.frame_end = max(FRAMES, 1)

bpy.ops.rigidbody.world_add()
rbw = s.rigidbody_world
rbw.point_cache.frame_start, rbw.point_cache.frame_end = 1, SIM_FRAMES
rbw.substeps_per_frame, rbw.solver_iterations = 20, 20

# Ground
bpy.ops.mesh.primitive_plane_add(size=80)
ground = bpy.context.object
assign(ground, material("Concrete", (0.18, 0.18, 0.19), rough=0.85))
bpy.ops.rigidbody.object_add(); ground.rigid_body.type = "PASSIVE"; ground.rigid_body.friction = 0.9

# Brick tower: running-bond pattern, alternating rows
brick_mats = [material(f"Brick{i}", c, rough=0.75) for i, c in
              enumerate([(0.55, 0.18, 0.1), (0.62, 0.22, 0.12), (0.48, 0.15, 0.09), (0.7, 0.3, 0.15)])]
BW, BD, BH = 0.8, 0.4, 0.3
rows, cols = 16, 6
for r in range(rows):
    offset = BW / 2 if r % 2 else 0
    for c in range(cols):
        x = (c - cols / 2 + 0.5) * (BW + 0.02) + offset
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, BH / 2 + r * (BH + 0.002)))
        b = bpy.context.object
        b.scale = (BW, BD, BH)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        smooth(b, bevel=0.02, segments=2)
        assign(b, random.choice(brick_mats))
        bpy.ops.rigidbody.object_add()
        b.rigid_body.mass, b.rigid_body.friction = 3.0, 0.7
        b.rigid_body.collision_shape = "BOX"
        b.rigid_body.use_margin = True
        b.rigid_body.collision_margin = 0.0
        b.rigid_body.use_deactivation = True
        b.rigid_body.use_start_deactivated = False

# Wrecking ball (animated swing, becomes dynamic on impact)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.9, location=(0, -7, 2.4))
ball = bpy.context.object
smooth(ball)
assign(ball, material("Steel", (0.6, 0.6, 0.62), metallic=1.0, rough=0.25))
bpy.ops.rigidbody.object_add()
ball.rigid_body.mass = 40
ball.rigid_body.collision_shape = "SPHERE"
ball.rigid_body.kinematic = True
ball.rigid_body.keyframe_insert("kinematic", frame=1)
ball.keyframe_insert("location", frame=1)
ball.location = (0, -2.2, 2.4)
ball.keyframe_insert("location", frame=20)
ball.rigid_body.kinematic = False
ball.rigid_body.keyframe_insert("kinematic", frame=21)
linear(ball)

# Lighting
area_light((-6, -6, 9), (math.radians(45), 0, math.radians(-45)), 700, 5)
area_light((7, 4, 5), (math.radians(-60), 0, math.radians(-120)), 600, 3, (0.7, 0.8, 1.0))
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(40), 0, math.radians(30)))
bpy.context.object.data.energy = 1.5

# Camera: low hero angle, slow push-in
cam, tgt = camera((9, -12.5, 2.8), (0, 0, 2.3), lens=35)
cam.keyframe_insert("location", frame=1)
cam.location = (7.5, -10.5, 2.3)
cam.keyframe_insert("location", frame=FRAMES)

# Bake physics then render
bpy.ops.ptcache.bake_all(bake=True)
bpy.ops.render.render(animation=True)
