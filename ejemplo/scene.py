"""PULSO: cinco segundos de ejemplo para probar luces, cámaras, cortes y movimiento. Reemplázalo por tu video.

build(scene, root, fmt) corre una vez dentro de Blender. root es la carpeta del video (un Path) y fmt es
"16x9", "9x16", "4x5" o "1x1". Tiene que dejar listos el tamaño, los cuadros por segundo, el primer y el
último cuadro, el motor de render y una cámara activa.
"""
from math import radians, sin, cos, pi
import bpy
from bpy_extras import anim_utils
from mathutils import Vector


def material(name, color, metal=0, rough=.34):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*color, 1)
    shader = m.node_tree.nodes.get("Principled BSDF")
    for field, val in [("Base Color", m.diffuse_color), ("Metallic", metal), ("Roughness", rough)]:
        shader.inputs[field].default_value = val
    return m


def finish(o, name, mat, bevel=0, parent=None):
    o.name = name
    o.parent = parent
    o.data.materials.append(mat)
    if bevel:
        edge = o.modifiers.new("Edge catch", "BEVEL")
        edge.width, edge.segments, edge.harden_normals = bevel, 4, True
        o.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    return o


def block(name, xyz, dims, mat, bevel=0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=xyz)
    o = bpy.context.object
    for v in o.data.vertices:
        for i in range(3):
            v.co[i] *= dims[i]
    return finish(o, name, mat, bevel, parent)


def disc(name, xyz, radius, depth, mat, bevel=.01, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=160, radius=radius, depth=depth, location=xyz)
    o = bpy.context.object
    for f in o.data.polygons:
        f.use_smooth = len(f.vertices) == 4
    return finish(o, name, mat, bevel, parent)


def label(body, x, y, z, size, mat, align="CENTER"):
    bpy.ops.object.text_add(location=(x, y, z))
    o = bpy.context.object
    t = o.data
    t.body, t.size, t.align_x, t.align_y = body, size, align, "CENTER"
    t.space_character = 1.08
    t.offset = size * .012
    t.extrude = .001
    return finish(o, body, mat)


def key(obj, attr, value, frame, interp="BEZIER", ease="AUTO"):
    """Pone un keyframe. interp da el carácter del movimiento desde este cuadro hasta el siguiente:
    BEZIER, LINEAR, CONSTANT (salta), EXPO o QUART (frena fuerte), BACK (se pasa y vuelve), BOUNCE. ease: EASE_IN, EASE_OUT.
    """
    setattr(obj, attr, value)
    obj.keyframe_insert(data_path=attr, frame=frame)
    owner = obj.id_data
    path = attr if obj == owner else obj.path_from_id(attr)
    anim = owner.animation_data
    for curve in anim_utils.action_get_channelbag_for_slot(anim.action, anim.action_slot).fcurves:
        if curve.data_path == path:
            for k in curve.keyframe_points:
                if abs(k.co.x - frame) < .01:
                    k.interpolation, k.easing = interp, ease


def aim(xyz, target):
    return (Vector(target) - Vector(xyz)).to_track_quat("-Z", "Y").to_euler()


def softbox(name, xyz, power, color, width, height):
    bpy.ops.object.light_add(type="AREA", location=xyz)
    o = bpy.context.object
    o.name, o.data.shape, o.data.energy = name, "RECTANGLE", power
    o.data.size, o.data.size_y, o.data.color = width, height, color
    o.rotation_euler = aim(xyz, (0, 0, 0))
    return o


def build(scene, root, fmt):
    r = scene.render
    r.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.cycles.seed = 23
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y = {"16x9": (1920, 1080), "9x16": (1080, 1920),
                                      "4x5": (1080, 1350), "1x1": (1080, 1080)}[fmt]
    r.resolution_percentage, r.fps, r.fps_base = 100, 24, 1
    r.use_motion_blur, r.motion_blur_shutter = True, .32
    scene.frame_start, scene.frame_end = 1, 120
    scene.world = bpy.data.worlds.new("Dusk")
    scene.world.color = (.23, .25, .3)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    enamel = material("Warm porcelain", (.72, .67, .54), .16, .38)
    dark = material("Graphite", (.019, .022, .027), .4, .31)
    ink = material("Printed carbon", (.008, .009, .013))
    alloy = material("Machined silver", (.47, .48, .5), .92, .23)
    red = material("Vermilion", (.76, .04, .004), .23, .32)
    milky = material("Inset ivory", (.95, .91, .8), .1)
    desk = material("Warm slate", (.09, .075, .064), .08, .62)
    block("Table", (0, 0, -.73), (200, 200, .2), desk)
    block("Chassis", (0, 0, -.36), (6.24, 4.16, .54), dark, .21)
    block("Faceplate", (0, 0, -.14), (6.28, 4.2, .34), enamel, .145)
    for x in (-2.84, 2.84):
        for y in (-1.8, 1.8):
            disc("Recess", (x, y, .032), .083, .01, dark, .004)
            disc("Bolt", (x, y, .037), .071, .015, alloy, .006)
            slot = block("Slot", (x, y, .045), (.092, .015, .004), ink)
            slot.rotation_euler.z = x + y

    cx = .95
    disc("Seat", (cx, 0, .05), 1.32, .07, ink, .024)
    disc("Silver ring", (cx, 0, .09), 1.28, .06, alloy, .02)
    disc("Gasket", (cx, 0, .14), 1.22, .09, dark, .026)
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(cx, 0, 0))
    dial = bpy.context.object
    dial.name = "Perilla: girar para subir"
    disc("Grip", (0, 0, .445), 1.11, .55, red, .06, dial)
    for i in range(100):
        a = 2 * pi * i / 100
        grip = block("Flute", (1.112 * sin(a), 1.112 * cos(a), .442),
                     (.038, .039, .43), red, .012, dial)
        grip.rotation_euler.z = -a
    disc("Crown", (0, 0, .71), 1.04, .043, red, .021, dial)
    block("Index inlay", (0, .79, .735), (.067, .443, .015), milky, .007, dial)
    for i in range(51):
        a = radians(-125 + i * 5)
        big = i % 5 == 0
        radius = 1.475 if big else 1.44
        tick = block("Scale", (cx + radius * sin(a), radius * cos(a), .034),
                     (.037 if big else .017, .18 if big else .085, .005), ink)
        tick.rotation_euler.z = -a
        if big:
            label(str(i // 5), cx + 1.73 * sin(a), 1.73 * cos(a), .034, .165, ink)
    label("NIVEL", cx, -1.59, .034, .183, ink)
    label("PULSO", -2.56, .83, .034, .51, ink, "LEFT")
    label("S I N T E T I Z A D O R", -2.535, .45, .034, .12, ink, "LEFT")
    block("Meter housing", (-1.69, -.105, .053), (1.78, .45, .08), dark, .036)
    for i in range(12):
        x = -2.43 + i * .134
        m = material(f"Meter {i+1:02}", (.062, .043, .022), .06, .25)
        sh = m.node_tree.nodes.get("Principled BSDF")
        sh.inputs["Emission Color"].default_value = (1, .13 if i > 8 else .48, .018, 1)
        power = sh.inputs["Emission Strength"]
        for f, level in [(1, 1), (22, 2), (37, 5), (51, 4), (61, 8), (73, 6), (85, 11),
                         (94, 8), (103, 10), (112, 8), (120, 9)]:
            key(power, "default_value", 4.0 if i < level else .008, f)
        block("Meter glass", (x, -.105, .095), (.088, .29, .024), m, .011)
    for i in range(14):
        block("Vent", (-2.48 + i * .12, -.97, .032), (.044, .65, .013), ink, .006)
    for f, deg in [(1, 112), (20, 98), (37, 18), (48, 26), (61, -41), (72, -28),
                   (85, -89), (93, -73), (101, -75), (120, -75)]:
        key(dial, "rotation_euler", (0, 0, radians(deg)), f)

    softbox("Key", (-4.7, -3.2, 6.4), 690, (1, .9, .76), 4.3, 3)
    softbox("Rim", (3.6, 4.5, 3.5), 365, (.89, .94, 1), 5, .8)
    strip = softbox("Travelling reflection", (-3, 2, 2.4), 180, (1, .69, .46), .55, 3)
    for f, x in [(1, -3.4), (41, .5), (84, 4.6), (120, 5.3)]:
        pos = (x, 2, 2.4)
        key(strip, "location", pos, f)
        key(strip, "rotation_euler", aim(pos, (cx, 0, .4)), f)

    # Each hard cut switches cameras. Subframe sampling stays in the correct shot.
    shots = {1: "Macro", 37: "Meter", 61: "Dial to full instrument"}
    aspect = r.resolution_x / r.resolution_y
    portrait = aspect < 1
    wide = max(7.55, 4.96 * aspect)
    for f, focus, width, tilt, roll, aperture in [
        (1, (.36, -.43, .65), 2.15 if portrait else 2.37, 59, -24, .55),
        (21, (.78, -.14, .68), 2.87, 50, -14, .7),
        (36, (.97, .43, .56), 3.20, 28, 4, 1.25),
        (37, (-1.70, -.125, .10), 2.32 if portrait else 1.35, 43, -14, 1.05),
        (60, (-1.65, -.105, .10), 2.7 if portrait else 2.3, 26, 0, 1.1),
        (61, (1.02, .5, .57), 3.04, 25, 9, 1.35),
        (71, (.90, .37, .42), 3.48, 21, 7, 1.5),
        (85, (0, 0, .12), wide, 14, -3, 3.5),
        (120, (0, 0, .12), wide * .968, 10, 0, 4)]:
        if f in shots:
            bpy.ops.object.camera_add()
            cam = bpy.context.object
            cam.name = shots[f]
            cam.data.lens, cam.data.sensor_fit = 54, "HORIZONTAL"
            cam.data.dof.use_dof = True
            scene.timeline_markers.new(shots[f], frame=f).camera = cam
            if f == 1:
                scene.camera = cam
        d = width * cam.data.lens / cam.data.sensor_width
        t, z = radians(tilt), radians(roll)
        eye = Vector(focus) + Vector((sin(t)*sin(z), -sin(t)*cos(z), cos(t))) * d
        key(cam, "location", eye, f)
        key(cam, "rotation_euler", (t, 0, z), f)
        key(cam.data.dof, "focus_distance", d, f)
        key(cam.data.dof, "aperture_fstop", aperture, f)
    scene.timeline_markers.new("Full instrument", frame=85)
    scene.frame_set(1)
