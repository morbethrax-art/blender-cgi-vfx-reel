"""Shared helpers for the headless Blender (bpy) demo scenes."""
import bpy, math


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def render_settings(scene, frames, res=(1280, 720), samples=40, out="frames/f_"):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.fps = 24
    scene.frame_start, scene.frame_end = 1, frames
    scene.render.filepath = out
    scene.render.image_settings.file_format = "PNG"
    scene.render.use_overwrite = False  # resume-safe: skip frames already on disk
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"


def material(name, color=(0.8, 0.8, 0.8), metallic=0.0, rough=0.4,
             transmission=0.0, emission=None, strength=0.0, ior=1.45, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = transmission
    b.inputs["IOR"].default_value = ior
    b.inputs["Coat Weight"].default_value = coat
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def assign(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def smooth(obj, bevel=0.0, segments=4, subsurf=0):
    bpy.context.view_layer.objects.active = obj
    if bevel:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width, mod.segments = bevel, segments
    if subsurf:
        mod = obj.modifiers.new("Sub", "SUBSURF")
        mod.levels = mod.render_levels = subsurf
    for p in obj.data.polygons:
        p.use_smooth = True


def area_light(loc, rot, energy, size=2.0, color=(1, 1, 1)):
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot)
    l = bpy.context.object
    l.data.energy, l.data.size, l.data.color = energy, size, color
    return l


def world(color=(0.02, 0.02, 0.025), strength=1.0):
    w = bpy.data.worlds.new("W")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = strength
    bpy.context.scene.world = w


def sweep_backdrop(color=(0.05, 0.05, 0.06), rough=0.6, size=30):
    """Curved studio cyclorama."""
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0))
    p = bpy.context.object
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=30)
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in p.data.vertices:
        if v.co.y > 2:
            d = v.co.y - 2
            v.co.z = d * d * 0.18
    smooth(p)
    assign(p, material("Backdrop", color, rough=rough))
    return p


def camera(loc, target=(0, 0, 0), lens=50):
    bpy.ops.object.empty_add(location=target)
    tgt = bpy.context.object
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object
    cam.data.lens = lens
    c = cam.constraints.new("TRACK_TO")
    c.target = tgt
    c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    bpy.context.scene.camera = cam
    return cam, tgt


def orbit(cam_parent_loc, radius, height, frames, start_angle=-90, sweep=360, lens=50, target=(0, 0, 0)):
    """Camera parented to a rotating empty for a clean orbit."""
    bpy.ops.object.empty_add(location=cam_parent_loc)
    pivot = bpy.context.object
    a = math.radians(start_angle)
    cam, tgt = camera((radius * math.cos(a), radius * math.sin(a), height), target, lens)
    cam.parent = pivot
    pivot.rotation_euler = (0, 0, 0)
    pivot.keyframe_insert("rotation_euler", frame=1)
    pivot.rotation_euler = (0, 0, math.radians(sweep))
    pivot.keyframe_insert("rotation_euler", frame=frames + 1)
    linear(pivot)
    return cam, pivot


def linear(obj):
    ad = obj.animation_data
    if ad and ad.action:
        try:
            for fc in ad.action.fcurves:
                for k in fc.keyframe_points:
                    k.interpolation = "LINEAR"
        except AttributeError:  # Blender 5 layered actions
            for layer in ad.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            for k in fc.keyframe_points:
                                k.interpolation = "LINEAR"
