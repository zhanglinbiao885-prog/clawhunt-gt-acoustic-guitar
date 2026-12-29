#!/usr/bin/env python3
"""Procedural acoustic guitar GT for ClawHunt problem 23411.
Original work, generated with Blender Python. No external assets.
All core structure keeps live modifiers (Solidify / Bevel / Boolean / Array)
so the .blend stays editable for task derivation.
Run: blender -b --python build_guitar.py
"""
import bpy, bmesh, math, os
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
BLEND = os.path.join(OUT, "acoustic_guitar_gt.blend")

# ---------- clean scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

COL_BODY = collection("Guitar_Body")
COL_NECK = collection("Guitar_Neck")
COL_HW   = collection("Hardware")
COL_STAND= collection("Stand")
COL_SCENE= collection("Scene_Lighting")

def link(obj, col):
    col.objects.link(obj)
    return obj

# ---------- materials (procedural wood, no image textures) ----------
def wood_mat(name, c_dark, c_light, scale=6.0, rough=0.42):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    tex = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = 'BANDS'; wave.bands_direction = 'X'
    wave.inputs["Scale"].default_value = scale
    wave.inputs["Distortion"].default_value = 1.1
    wave.inputs["Detail"].default_value = 3.0
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9.0
    noise.inputs["Detail"].default_value = 4.0
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'FLOAT'
    mix.inputs[0].default_value = 0.22
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*c_dark, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (*c_light, 1)
    nt.links.new(tex.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], mix.inputs[2])
    nt.links.new(noise.outputs["Fac"], mix.inputs[3])
    nt.links.new(mix.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return m

def plain_mat(name, color, rough=0.5, metallic=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    return m

MAT_SPRUCE   = wood_mat("Spruce_Top",      (0.29,0.155,0.055),(0.41,0.26,0.11), scale=60)
MAT_MAHOGANY = wood_mat("Mahogany_Body",   (0.075,0.024,0.01),(0.17,0.06,0.025), scale=22)
MAT_NECK     = wood_mat("Mahogany_Neck",   (0.09,0.035,0.015),(0.20,0.085,0.04), scale=26)
MAT_ROSEWOOD = wood_mat("Rosewood_Board",  (0.010,0.005,0.003),(0.032,0.016,0.010), scale=30, rough=0.55)
MAT_EBONY    = plain_mat("Ebony_Bridge",   (0.03,0.02,0.015), 0.45)
MAT_BONE     = plain_mat("Bone_NutSaddle", (0.92,0.89,0.80), 0.35)
MAT_CHROME   = plain_mat("Chrome_Hardware",(0.85,0.87,0.90), 0.18, 1.0)
MAT_STEEL    = plain_mat("Steel_Strings",  (0.75,0.72,0.68), 0.30, 1.0)
MAT_BRONZE   = plain_mat("Bronze_Wound",   (0.55,0.35,0.15), 0.35, 1.0)
MAT_BLACK    = plain_mat("Black_Pickguard",(0.015,0.015,0.018), 0.30)
MAT_PEARL    = plain_mat("Pearl_Inlay",    (0.85,0.83,0.78), 0.42)
MAT_DARK     = plain_mat("Soundhole_Dark", (0.01,0.008,0.006), 0.9)
MAT_STAND    = plain_mat("Stand_BlackMetal",(0.02,0.02,0.025), 0.4, 0.6)
MAT_FLOOR    = plain_mat("Studio_Floor",   (0.62,0.63,0.65), 0.85)

# ---------- helpers ----------
def mesh_obj(name, verts, faces, mat, col):
    me = bpy.data.meshes.new(name + "_Mesh")
    me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(name, me)
    if mat: me.materials.append(mat)
    return link(ob, col)

def box(name, loc, dims, mat, col, bevel=0.0, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    ob = bpy.context.active_object; ob.name = name
    ob.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat: ob.data.materials.append(mat)
    if bevel > 0:
        mod = ob.modifiers.new("Bevel", 'BEVEL')
        mod.width = bevel; mod.segments = 3
    for c in list(ob.users_collection): c.objects.unlink(ob)
    return link(ob, col)

def cylinder_between(name, p1, p2, radius, mat, col, verts=20):
    p1, p2 = Vector(p1), Vector(p2)
    mid = (p1 + p2) / 2; d = p2 - p1
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius,
                                        depth=d.length, location=mid)
    ob = bpy.context.active_object; ob.name = name
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = Vector((0,0,1)).rotation_difference(d.normalized())
    if mat: ob.data.materials.append(mat)
    for c in list(ob.users_collection): c.objects.unlink(ob)
    return link(ob, col)

def catmull_rom(points, samples=10):
    pts = [points[0]] + points + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i-1], pts[i], pts[i+1], pts[i+2]
        for s in range(samples):
            t = s / samples; t2, t3 = t*t, t*t*t
            out.append(tuple(0.5*((2*p1[k]) + (-p0[k]+p2[k])*t +
                (2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t2 +
                (-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t3) for k in range(2)))
    out.append(points[-1])
    return out

# ---------- body outline (dreadnought-ish, metres, XZ plane, front = +Y) ----------
BODY_Z0 = 0.14            # bottom of body
half = [  # (x, z) from bottom centre up the right side to top centre
    (0.000, 0.000), (0.120, 0.004), (0.185, 0.030), (0.202, 0.085),
    (0.198, 0.150), (0.172, 0.215), (0.138, 0.265), (0.133, 0.310),
    (0.146, 0.365), (0.150, 0.415), (0.132, 0.465), (0.090, 0.495),
    (0.040, 0.508), (0.000, 0.510),
]
right = catmull_rom(half, 8)
outline = [(x, z + BODY_Z0) for x, z in right]
outline += [(-x, z) for x, z in reversed(outline[1:-1])]

def plate(name, y, thickness, mat, col, bevel_w=0.004):
    verts = [(x, y, z) for x, z in outline]
    ob = mesh_obj(name, verts, [tuple(range(len(verts)))], mat, col)
    sol = ob.modifiers.new("Solidify_Depth", 'SOLIDIFY')
    sol.thickness = thickness; sol.offset = 1.0
    bev = ob.modifiers.new("Bevel_Edge", 'BEVEL')
    bev.width = bevel_w; bev.segments = 3
    return ob

FRONT_Y = 0.055
body = plate("Body_BackAndSides", FRONT_Y - 0.004, 0.106, MAT_MAHOGANY, COL_BODY, 0.006)
top  = plate("Body_SpruceTop",    FRONT_Y,         0.004, MAT_SPRUCE,   COL_BODY, 0.002)

# sound hole: live Boolean with hidden cutter (editable hole size/position)
HOLE_Z = BODY_Z0 + 0.355; HOLE_R = 0.050
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=HOLE_R, depth=0.05,
    location=(0, FRONT_Y, HOLE_Z), rotation=(math.radians(90), 0, 0))
cutter = bpy.context.active_object; cutter.name = "Cutter_Soundhole"
cutter.display_type = 'WIRE'; cutter.hide_render = True
for c in list(cutter.users_collection): c.objects.unlink(cutter)
link(cutter, COL_BODY)
for target in (top, body):
    mod = target.modifiers.new("Boolean_Soundhole", 'BOOLEAN')
    mod.operation = 'DIFFERENCE'; mod.object = cutter
    mod.solver = 'EXACT'

# dark interior disc + rosette rings
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=HOLE_R - 0.001,
    fill_type='NGON', location=(0, FRONT_Y - 0.018, HOLE_Z),
    rotation=(math.radians(90), 0, 0))
disc = bpy.context.active_object; disc.name = "Soundhole_Interior"
disc.data.materials.append(MAT_DARK)
for c in list(disc.users_collection): c.objects.unlink(disc)
link(disc, COL_BODY)

for i, (r, tube, mat) in enumerate([(0.0545, 0.0012, MAT_ROSEWOOD),
                                    (0.0585, 0.0009, MAT_PEARL),
                                    (0.0625, 0.0012, MAT_ROSEWOOD)]):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=tube,
        major_segments=64, minor_segments=10,
        location=(0, FRONT_Y + 0.001, HOLE_Z), rotation=(math.radians(90), 0, 0))
    ring = bpy.context.active_object; ring.name = f"Rosette_Ring_{i+1}"
    ring.scale = (1, 1, 0.45)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ring.data.materials.append(mat)
    for c in list(ring.users_collection): c.objects.unlink(ring)
    link(ring, COL_BODY)

# pickguard (teardrop plate beside sound hole)
pg_half = [(0.0,0.0),(0.045,0.01),(0.062,0.045),(0.055,0.09),(0.028,0.125),(0.0,0.135)]
pg = catmull_rom(pg_half, 8)
pg_outline = [(x * 0.74 + 0.030, z * 0.80 + HOLE_Z - 0.128) for x, z in pg]
pg_outline += [(-x + 0.060, z) for x, z in reversed(pg_outline[1:-1])]
verts = [(x, FRONT_Y + 0.0015, z) for x, z in pg_outline]
guard = mesh_obj("Pickguard", verts, [tuple(range(len(verts)))], MAT_BLACK, COL_BODY)
sol = guard.modifiers.new("Solidify", 'SOLIDIFY'); sol.thickness = 0.0015; sol.offset = -1.0
bev = guard.modifiers.new("Bevel", 'BEVEL'); bev.width = 0.0015; bev.segments = 2

# ---------- neck / fretboard / headstock ----------
NUT_Z = 1.02; BOARD_Z0 = HOLE_Z + 0.045   # board runs over body to sound hole
def tapered_box(name, z0, z1, w0, w1, y_front, depth, mat, col, bevel=0.002):
    yb = y_front - depth
    v = [(-w0/2,yb,z0),(w0/2,yb,z0),(w0/2,y_front,z0),(-w0/2,y_front,z0),
         (-w1/2,yb,z1),(w1/2,yb,z1),(w1/2,y_front,z1),(-w1/2,y_front,z1)]
    f = [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    ob = mesh_obj(name, v, f, mat, col)
    if bevel:
        m = ob.modifiers.new("Bevel", 'BEVEL'); m.width = bevel; m.segments = 2
    return ob

neck = tapered_box("Neck", BODY_Z0 + 0.46, NUT_Z, 0.058, 0.044,
                   FRONT_Y - 0.002, 0.024, MAT_NECK, COL_NECK, 0.006)
heel = box("Neck_Heel", (0, FRONT_Y - 0.045, BODY_Z0 + 0.475),
           (0.056, 0.075, 0.085), MAT_NECK, COL_NECK, bevel=0.012)
board = tapered_box("Fretboard", BOARD_Z0, NUT_Z, 0.058, 0.044,
                    FRONT_Y + 0.006, 0.007, MAT_ROSEWOOD, COL_NECK, 0.0015)
nut = box("Nut", (0, FRONT_Y + 0.008, NUT_Z + 0.002),
          (0.044, 0.006, 0.005), MAT_BONE, COL_HW, bevel=0.001)

head = tapered_box("Headstock", NUT_Z + 0.004, NUT_Z + 0.165, 0.046, 0.062,
                   FRONT_Y - 0.004, 0.016, MAT_NECK, COL_NECK, 0.004)
veneer = tapered_box("Headstock_Veneer", NUT_Z + 0.006, NUT_Z + 0.163, 0.044, 0.060,
                     FRONT_Y + 0.0005, 0.002, MAT_ROSEWOOD, COL_NECK, 0.001)

# frets: ONE fret object + live Array modifier (count is the editable parameter)
FRET_COUNT = 20
fret_span = NUT_Z - (BOARD_Z0 + 0.012)
fret_step = fret_span / FRET_COUNT
bpy.ops.mesh.primitive_cube_add(location=(0, FRONT_Y + 0.0072, NUT_Z - fret_step))
fret = bpy.context.active_object; fret.name = "Frets_Array"
fret.dimensions = (0.052, 0.0016, 0.0018)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
fret.data.materials.append(MAT_CHROME)
arr = fret.modifiers.new("Array_Frets", 'ARRAY')
arr.count = FRET_COUNT
arr.use_relative_offset = False; arr.use_constant_offset = True
arr.constant_offset_displace = (0, 0, -fret_step)
for c in list(fret.users_collection): c.objects.unlink(fret)
link(fret, COL_NECK)

# pearl position markers
for n in (3, 5, 7, 9, 15, 17):
    z = NUT_Z - fret_step * (n - 0.5)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0032, depth=0.0012,
        location=(0, FRONT_Y + 0.0062, z), rotation=(math.radians(90), 0, 0))
    dot = bpy.context.active_object; dot.name = f"Inlay_Fret{n}"
    dot.data.materials.append(MAT_PEARL)
    for c in list(dot.users_collection): c.objects.unlink(dot)
    link(dot, COL_NECK)
for sx in (-0.013, 0.013):  # 12th fret double dot
    z = NUT_Z - fret_step * 11.5
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0032, depth=0.0012,
        location=(sx, FRONT_Y + 0.0062, z), rotation=(math.radians(90), 0, 0))
    dot = bpy.context.active_object; dot.name = "Inlay_Fret12"
    dot.data.materials.append(MAT_PEARL)
    for c in list(dot.users_collection): c.objects.unlink(dot)
    link(dot, COL_NECK)

# side dots omitted; tuners 3+3
tuner_posts = []
for side in (-1, 1):
    for i in range(3):
        z = NUT_Z + 0.038 + i * 0.048
        x = side * 0.020
        post = cylinder_between(f"TunerPost_{'L' if side<0 else 'R'}{i+1}",
            (x, FRONT_Y - 0.012, z), (x, FRONT_Y + 0.014, z), 0.0032, MAT_CHROME, COL_HW)
        tuner_posts.append((side, x, z))
        box(f"TunerHousing_{'L' if side<0 else 'R'}{i+1}",
            (x, FRONT_Y - 0.016, z), (0.016, 0.010, 0.020), MAT_CHROME, COL_HW, bevel=0.003)
        cylinder_between(f"TunerShaft_{'L' if side<0 else 'R'}{i+1}",
            (side * 0.026, FRONT_Y - 0.016, z), (side * 0.046, FRONT_Y - 0.016, z),
            0.0022, MAT_CHROME, COL_HW)
        box(f"TunerButton_{'L' if side<0 else 'R'}{i+1}",
            (side * 0.054, FRONT_Y - 0.016, z), (0.014, 0.005, 0.020),
            MAT_PEARL, COL_HW, bevel=0.002)

# ---------- bridge / saddle / pins ----------
BRIDGE_Z = BODY_Z0 + 0.205
bridge = box("Bridge", (0, FRONT_Y + 0.005, BRIDGE_Z),
             (0.152, 0.010, 0.030), MAT_EBONY, COL_HW, bevel=0.004)
saddle = box("Saddle", (0, FRONT_Y + 0.011, BRIDGE_Z + 0.008),
             (0.072, 0.004, 0.003), MAT_BONE, COL_HW, bevel=0.0008)
STRING_X_BRIDGE = [(-0.0275 + i * 0.011) for i in range(6)]
STRING_X_NUT    = [(-0.0175 + i * 0.007) for i in range(6)]
for i, x in enumerate(STRING_X_BRIDGE):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.0026, depth=0.006,
        location=(x, FRONT_Y + 0.011, BRIDGE_Z - 0.007),
        rotation=(math.radians(90), 0, 0))
    pin = bpy.context.active_object; pin.name = f"BridgePin_{i+1}"
    pin.data.materials.append(MAT_BONE)
    for c in list(pin.users_collection): c.objects.unlink(pin)
    link(pin, COL_HW)

# ---------- strings (curves with bevel, editable paths) ----------
# string i -> tuner: low strings (left of bridge from front) to left posts far->near
post_for_string = [tuner_posts[2], tuner_posts[1], tuner_posts[0],
                   tuner_posts[3], tuner_posts[4], tuner_posts[5]]
for i in range(6):
    cu = bpy.data.curves.new(f"String_{i+1}_Curve", 'CURVE')
    cu.dimensions = '3D'; cu.bevel_depth = 0.00045 + (5 - i) * 0.00012
    cu.bevel_resolution = 3
    sp = cu.splines.new('POLY')
    side, px, pz = post_for_string[i]
    pts = [(STRING_X_BRIDGE[i], FRONT_Y + 0.013, BRIDGE_Z + 0.008),
           (STRING_X_NUT[i],    FRONT_Y + 0.010, NUT_Z + 0.002),
           (px,                 FRONT_Y + 0.010, pz)]
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1.0)
    ob = bpy.data.objects.new(f"String_{i+1}", cu)
    cu.materials.append(MAT_BRONZE if i < 3 else MAT_STEEL)
    link(ob, COL_HW)

# strap buttons
for name, loc in [("StrapButton_Bottom", (0, 0, BODY_Z0 - 0.004)),
                  ("StrapButton_Heel", (0, FRONT_Y - 0.085, BODY_Z0 + 0.49))]:
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.004, depth=0.010,
        location=loc, rotation=(math.radians(90), 0, 0) if "Heel" in name else (0, 0, 0))
    ob = bpy.context.active_object; ob.name = name
    ob.data.materials.append(MAT_CHROME)
    for c in list(ob.users_collection): c.objects.unlink(ob)
    link(ob, COL_HW)

# ---------- A-frame stand ----------
cylinder_between("Stand_Leg_L", (-0.19, 0.10, 0.0), (-0.055, -0.10, 0.52), 0.011, MAT_STAND, COL_STAND)
cylinder_between("Stand_Leg_R", ( 0.19, 0.10, 0.0), ( 0.055, -0.10, 0.52), 0.011, MAT_STAND, COL_STAND)
cylinder_between("Stand_Crossbar", (-0.145, 0.035, 0.20), (0.145, 0.035, 0.20), 0.009, MAT_STAND, COL_STAND)
cylinder_between("Stand_BackPost", (0, -0.10, 0.52), (0, -0.13, 0.78), 0.010, MAT_STAND, COL_STAND)
cylinder_between("Stand_Cradle_L", (-0.145, 0.035, 0.20), (-0.145, 0.115, 0.20), 0.008, MAT_STAND, COL_STAND)
cylinder_between("Stand_Cradle_R", ( 0.145, 0.035, 0.20), ( 0.145, 0.115, 0.20), 0.008, MAT_STAND, COL_STAND)
cylinder_between("Stand_CradleTip_L", (-0.145, 0.115, 0.20), (-0.145, 0.125, 0.26), 0.008, MAT_STAND, COL_STAND)
cylinder_between("Stand_CradleTip_R", ( 0.145, 0.115, 0.20), ( 0.145, 0.125, 0.26), 0.008, MAT_STAND, COL_STAND)
for sx in (-1, 1):
    box(f"Stand_Foot_{'L' if sx<0 else 'R'}", (sx * 0.19, 0.10, 0.008),
        (0.05, 0.09, 0.016), MAT_BLACK, COL_STAND, bevel=0.005)

# ---------- studio: floor, lights, world ----------
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
floor = bpy.context.active_object; floor.name = "Studio_Floor"
floor.data.materials.append(MAT_FLOOR)
for c in list(floor.users_collection): c.objects.unlink(floor)
link(floor, COL_SCENE)

world = bpy.data.worlds.new("Studio_World"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.78, 0.80, 0.83, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.35

def area_light(name, loc, energy, size, target=(0, 0, 0.55)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.shape = 'RECTANGLE'
    ld.size = size; ld.size_y = size * 1.6
    ob = bpy.data.objects.new(name, ld); ob.location = loc
    direction = Vector(target) - Vector(loc)
    ob.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    return link(ob, COL_SCENE)

area_light("Key_Light",  (1.4, 1.8, 1.7), 260, 1.2)
area_light("Fill_Light", (-1.6, 1.4, 0.9), 90, 1.4)
area_light("Rim_Light",  (-0.6, -1.8, 1.9), 220, 0.9)

cam_data = bpy.data.cameras.new("Camera"); cam_data.lens = 55
cam = bpy.data.objects.new("Camera", cam_data)
link(cam, COL_SCENE); scene.camera = cam

def set_cam(loc, target):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

# ---------- embedded README text block ----------
readme = bpy.data.texts.new("README_GT说明")
readme.write(
"""原木民谣吉他静物 GT（Blender 原生工程）
=====================================
内容：云杉面板 + 桃花心木背侧板/琴颈 + 玫瑰木指板，音孔玫瑰圈、
20 品（Array 修改器）、珍珠品记、3+3 弦钮、琴桥/弦枕/弦钉、
六根琴弦（Curve）、A 型支架，影棚灯光与地面。
Blender 版本：4.2 LTS。无动画 / 无 Rig / 无 Simulation / 无 Geometry Nodes。
原生结构：Body_SpruceTop 与 Body_BackAndSides 保留 Solidify+Bevel+
Boolean（音孔切割体 Cutter_Soundhole 在 Guitar_Body 集合内，线框显示、
不参与渲染）；Frets_Array 保留 Array（count=20）；琴弦为可编辑 Curve。
全部材质为程序化节点（Wave+Noise 木纹），无外部贴图、无外部引用。
来源与授权：本工程为原创程序化建模（Blender Python 生成，脚本随交付
提供），无第三方模型/素材；授权覆盖内部评测、分析、AI 模型训练与
改编造题。

示例可拆任务（可出题可验证）：
1. 把指板品丝数量由 20 改为 18 并保持间距均匀——改 Frets_Array 的
   Array count 与 constant offset；验证：统计品丝实例数=18、量测相邻
   品丝间距一致、截图对比。
2. 更换面板木纹色调——改 Spruce_Top 材质 ColorRamp 两端颜色；
   验证：材质节点颜色值读数 + 正面渲染截图对比。
3. 把音孔半径放大 10%——缩放 Cutter_Soundhole；验证：量测音孔直径
   由 0.100m 变为约 0.110m。
""")

# ---------- render settings ----------
scene.render.engine = 'CYCLES'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.cycles.device = 'CPU'
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'

shots = [
    ("screenshot_1_front.png",     (0.0, 2.35, 0.62),  (0, 0, 0.60), 800, 1050),
    ("screenshot_2_three_quarter.png", (1.55, 1.85, 0.95), (0, 0, 0.58), 1000, 1000),
    ("screenshot_3_soundhole_bridge.png", (0.42, 0.85, 0.62), (0.01, 0.03, 0.44), 1000, 800),
    ("screenshot_4_headstock.png", (0.45, 0.80, 1.16), (0, 0, 1.07), 1000, 800),
]
for fname, loc, target, rx, ry in shots:
    set_cam(loc, target)
    scene.render.resolution_x = rx; scene.render.resolution_y = ry
    scene.render.filepath = os.path.join(OUT, fname)
    bpy.ops.render.render(write_still=True)
    print("RENDERED", fname)

# reset camera to hero shot, pack (nothing external), save
set_cam(shots[0][1], shots[0][2])
scene.render.resolution_x, scene.render.resolution_y = 800, 1050
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print("SAVED", BLEND)
print("OBJECTS", len(bpy.data.objects))
for ob in sorted(bpy.data.objects, key=lambda o: o.name):
    mods = ",".join(m.type for m in ob.modifiers) or "-"
    print(f"OBJ {ob.name} type={ob.type} modifiers={mods}")
print("MATERIALS", len(bpy.data.materials))
print("EXTERNAL_IMAGES", [i.name for i in bpy.data.images if i.filepath])
