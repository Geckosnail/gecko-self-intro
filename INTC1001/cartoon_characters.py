# Blender Python Script: Cartoon Boy & Girl Holding Hands
# Generated for Blender 3.6+ / 4.0+
# Run in Blender Scripting workspace

import bpy
import math
from mathutils import Vector

# ============================================
# 1. 清理场景
# ============================================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for material in bpy.data.materials:
    bpy.data.materials.remove(material)

# ============================================
# 2. 材质定义
# ============================================
def create_material(name, color, roughness=0.6):
    """创建基础材质"""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs['Base Color'].default_value = (*color, 1.0)
    bsdf.inputs['Roughness'].default_value = roughness
    return mat

# 颜色定义 (基于原图)
MAT_SKIN_GIRL = create_material("Skin_Girl", (1.0, 0.85, 0.75))
MAT_SKIN_BOY = create_material("Skin_Boy", (1.0, 0.87, 0.78))
MAT_HAIR_GIRL = create_material("Hair_Girl_Dark", (0.25, 0.15, 0.12))
MAT_HAIR_BOY = create_material("Hair_Boy_Brown", (0.45, 0.28, 0.18))
MAT_HELMET_YELLOW = create_material("Helmet_Yellow", (0.95, 0.85, 0.2))
MAT_HELMET_GREEN = create_material("Helmet_Green", (0.4, 0.7, 0.3))
MAT_SHIRT_WHITE = create_material("Shirt_White", (0.98, 0.98, 0.95))
MAT_COLLAR_GREEN = create_material("Collar_Green", (0.35, 0.65, 0.3))
MAT_SKIRT_DARK = create_material("Skirt_Dark", (0.25, 0.28, 0.32))
MAT_SHORTS_DARK = create_material("Shorts_Dark", (0.25, 0.28, 0.32))
MAT_SHOES_BROWN = create_material("Shoes_Brown", (0.5, 0.35, 0.25))
MAT_SHOES_GREEN = create_material("Shoes_Green", (0.4, 0.65, 0.35))
MAT_SOLE_WHITE = create_material("Sole_White", (0.95, 0.95, 0.92))
MAT_BACKPACK_GREEN = create_material("Backpack_Green", (0.35, 0.6, 0.3))
MAT_BLUSH = create_material("Blush", (1.0, 0.6, 0.55))

# ============================================
# 3. 基础几何体创建函数
# ============================================
def create_uv_sphere(name, location, scale, material, segments=32):
    """创建UV球体"""
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=segments, 
        ring_count=16,
        location=location
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        obj.data.materials.append(material)
    return obj

def create_cube(name, location, scale, material, bevel=0.0):
    """创建立方体（可选圆角）"""
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = obj.modifiers.new(name="Bevel", type='BEVEL')
        mod.width = bevel
        mod.segments = 3
    if material:
        obj.data.materials.append(material)
    return obj

def create_cylinder(name, location, radius, depth, material, vertices=32):
    """创建圆柱体"""
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=depth,
        location=location
    )
    obj = bpy.context.active_object
    obj.name = name
    if material:
        obj.data.materials.append(material)
    return obj

def create_torus(name, location, major_radius, minor_radius, material):
    """创建圆环（用于头盔边缘等）"""
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major_radius,
        minor_radius=minor_radius,
        major_segments=32,
        minor_segments=16,
        location=location
    )
    obj = bpy.context.active_object
    obj.name = name
    if material:
        obj.data.materials.append(material)
    return obj

# ============================================
# 4. 创建女孩 (左侧)
# ============================================
girl_collection = bpy.data.collections.new("Girl")
bpy.context.scene.collection.children.link(girl_collection)

def move_to_collection(obj, collection):
    """移动对象到指定集合"""
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    collection.objects.link(obj)

# --- 女孩身体 ---
# 躯干 (白色上衣)
girl_torso = create_uv_sphere(
    "Girl_Torso",
    location=(-0.8, 0, 2.2),
    scale=(0.35, 0.28, 0.45),
    material=MAT_SHIRT_WHITE
)
move_to_collection(girl_torso, girl_collection)

# 裙子 (深色百褶裙 - 用圆锥近似)
bpy.ops.mesh.primitive_cone_add(
    vertices=32,
    radius1=0.42,  # 裙摆大
    radius2=0.28,  # 腰部小
    depth=0.5,
    location=(-0.8, 0, 1.55)
)
girl_skirt = bpy.context.active_object
girl_skirt.name = "Girl_Skirt"
girl_skirt.data.materials.append(MAT_SKIRT_DARK)
move_to_collection(girl_skirt, girl_collection)

# --- 女孩头部 ---
# 头
girl_head = create_uv_sphere(
    "Girl_Head",
    location=(-0.8, 0, 3.0),
    scale=(0.32, 0.30, 0.32),
    material=MAT_SKIN_GIRL
)
move_to_collection(girl_head, girl_collection)

# 头发 (后半部分 - 深色)
girl_hair_back = create_uv_sphere(
    "Girl_Hair_Back",
    location=(-0.8, -0.05, 3.05),
    scale=(0.34, 0.32, 0.30),
    material=MAT_HAIR_GIRL
)
move_to_collection(girl_hair_back, girl_collection)

# 刘海 (前面几缕)
for i, (x_offset, z_offset, rot) in enumerate([
    (-0.15, 0.25, -20), (0, 0.28, 0), (0.15, 0.25, 20)
]):
    bpy.ops.mesh.primitive_cone_add(
        vertices=16,
        radius1=0.08,
        radius2=0.02,
        depth=0.25,
        location=(-0.8 + x_offset, 0.22, 3.2 + z_offset)
    )
    bang = bpy.context.active_object
    bang.name = f"Girl_Bang_{i}"
    bang.rotation_euler[0] = math.radians(rot)
    bang.data.materials.append(MAT_HAIR_GIRL)
    move_to_collection(bang, girl_collection)

# --- 头盔 (黄绿条纹) ---
# 头盔主体 (黄色)
bpy.ops.mesh.primitive_uv_sphere_add(
    segments=32,
    ring_count=16,
    location=(-0.8, 0, 3.15)
)
girl_helmet = bpy.context.active_object
girl_helmet.name = "Girl_Helmet"
girl_helmet.scale = (0.38, 0.36, 0.35)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
girl_helmet.data.materials.append(MAT_HELMET_YELLOW)
move_to_collection(girl_helmet, girl_collection)

# 头盔绿色条纹 (中间)
bpy.ops.mesh.primitive_torus_add(
    major_radius=0.36,
    minor_radius=0.06,
    major_segments=32,
    minor_segments=16,
    location=(-0.8, 0, 3.15),
    rotation=(math.pi/2, 0, 0)
)
helmet_stripe = bpy.context.active_object
helmet_stripe.name = "Girl_Helmet_Stripe"
helmet_stripe.scale = (1, 1, 0.8)
helmet_stripe.data.materials.append(MAT_HELMET_GREEN)
move_to_collection(helmet_stripe, girl_collection)

# 头盔边缘 (帽檐)
bpy.ops.mesh.primitive_torus_add(
    major_radius=0.38,
    minor_radius=0.04,
    major_segments=32,
    minor_segments=16,
    location=(-0.8, 0, 2.95),
    rotation=(math.pi/2, 0, 0)
)
helmet_rim = bpy.context.active_object
helmet_rim.name = "Girl_Helmet_Rim"
helmet_rim.data.materials.append(MAT_HELMET_YELLOW)
move_to_collection(helmet_rim, girl_collection)

# --- 女孩手臂 ---
# 左臂 (自然下垂)
bpy.ops.mesh.primitive_cylinder_add(
    vertices=16,
    radius=0.08,
    depth=0.6,
    location=(-1.15, 0, 2.0)
)
girl_arm_l = bpy.context.active_object
girl_arm_l.name = "Girl_Arm_L"
girl_arm_l.rotation_euler[0] = math.radians(10)
girl_arm_l.data.materials.append(MAT_SKIN_GIRL)
move_to_collection(girl_arm_l, girl_collection)

# 右臂 (伸出牵手 - 向男孩方向)
bpy.ops.mesh.primitive_cylinder_add(
    vertices=16,
    radius=0.08,
    depth=0.7,
    location=(-0.45, 0.1, 2.0)
)
girl_arm_r = bpy.context.active_object
girl_arm_r.name = "Girl_Arm_R"
girl_arm_r.rotation_euler[1] = math.radians(-70)
girl_arm_r.rotation_euler[2] = math.radians(-10)
girl_arm_r.data.materials.append(MAT_SKIN_GIRL)
move_to_collection(girl_arm_r, girl_collection)

# --- 女孩腿部 ---
# 左腿 (站立)
bpy.ops.mesh.primitive_cylinder_add(
    vertices=16,
    radius=0.09,
    depth=0.7,
    location=(-0.95, 0, 0.85)
)
girl_leg_l = bpy.context.active_object
girl_leg_l.name = "Girl_Leg_L"
girl_leg_l.data.materials.append(MAT_SKIN_GIRL)
move_to_collection(girl_leg_l, girl_collection)

# 右腿 (迈步)
bpy.ops.mesh.primitive_cylinder_add(
    vertices=16,
    radius=0.09,
    depth=0.7,
    location=(-0.65, 0.15, 0.85)
)
girl_leg_r = bpy.context.active_object
girl_leg_r.name = "Girl_Leg_R"
girl_leg_r.rotation_euler[0] = math.radians(-20)
girl_leg_r.data.materials.append(MAT_SKIN_GIRL)
move_to_collection(girl_leg_r, girl_collection)

# --- 女孩鞋子 ---
# 左鞋 (棕色)
bpy.ops.mesh.primitive_uv_sphere_add(
    segments=16,
    ring_count=8,
    location=(-0.95, 0.1, 0.45)
)
girl_shoe_l = bpy.context.active_object
girl_shoe_l.name = "Girl_Shoe_L"
girl_shoe_l.scale = (0.12, 0.18, 0.10)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
girl_shoe_l.data.materials.append(MAT_SHOES_BROWN)
move_to_collection(girl_shoe_l, girl_collection)

# 右鞋
bpy.ops.mesh.primitive_uv_sphere_add(
    segments=16,
    ring_count=8,
    location=(-0.55, 0.3, 0.45)
)
girl_shoe_r = bpy.context.active_object
girl_shoe_r.name = "Girl_Shoe_R"
girl_shoe_r.scale = (0.12, 0.18, 0.10)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
girl_shoe_r.data.materials.append(MAT_SHOES_BROWN)
move_to_collection(girl_shoe_r, girl_collection)

# 袜子 (白色)
for i, (x, y) in enumerate([(-0.95, 0.05), (-0.6, 0.22)]):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=0.095,
        depth=0.15,
        location=(x, y, 0.55)
    )
    sock = bpy.context.active_object
    sock.name = f"Girl_Sock_{i}"
    sock.data.materials.append(MAT_SOLE_WHITE)
    move_to_collection(sock, girl_collection)

# --- 女孩面部细节 ---
# 眼睛 (黑色小球)
for i, x in enumerate([-0.92, -0.68]):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16,
        ring_count=8,
        radius=0.035,
        location=(x, 0.28, 3.05)
    )
    eye = bpy.context.active_object
    eye.name = f"Girl_Eye_{i}"
    eye.data.materials.append(create_material(f"Black_{i}", (0.05, 0.05, 0.05)))
    move_to_collection(eye, girl_collection)

# 腮红 (粉色)
for i, x in enumerate([-1.0, -0.6]):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16,
        ring_count=8,
        radius=0.05,
        location=(x, 0.26, 2.95)
    )
    blush = bpy.context.active_object
    blush.name = f"Girl_Blush_{i}"
    blush.scale = (1, 0.5, 0.7)
    blush.data.materials.append(MAT_BLUSH)
    move_to_collection(blush, girl_collection)

# 微笑 (曲线)
bpy.ops.curve.primitive_bezier_curve_add(location=(-0.8, 0.29, 2.92))
smile = bpy.context.active_object
smile.name = "Girl_Smile"
smile.data.dimensions = '3D'
smile.data.bevel_depth = 0.015
smile.data.materials.append(create_material("Dark_Brown", (0.3, 0.2, 0.15)))
# 调整曲线为微笑形状
smile_points = smile.data.splines[0].bezier_points
smile_points[0].co = (-0.1, 0, 0)
smile_points[0].handle_left_type = 'AUTO'
smile_points[0].handle_right_type = 'AUTO'
smile_points[1].co = (0.1, 0, 0)
smile_points[1].handle_left_type = 'AUTO'
smile_points[1].handle_right_type = 'AUTO'
move_to_collection(smile, girl_collection)

# ============================================
# 5. 创建男孩 (右侧)
# ============================================
boy_collection = bpy.data.collections.new("Boy")
bpy.context.scene.collection.children.link(boy_collection)

# --- 男孩身体 ---
# 躯干 (白色T恤)
boy_torso = create_uv_sphere(
    "Boy_Torso",
    location=(0.8, 0, 2.2),
    scale=(0.38, 0.30, 0.48),
    material=MAT_SHIRT_WHITE
)
move_to_collection(boy_torso, boy_collection)

# 绿色领口
bpy.ops.mesh.primitive_torus_add(
    major_radius=0.15,
    minor_radius=0.04,
    major_segments=24,
    minor_segments=12,
    location=(0.8, 0, 2.65),
    rotation=(math.pi/2, 0, 0)
)
collar = bpy.context.active_object
collar.name = "Boy_Collar"
collar.data.materials.append(MAT_COLLAR_GREEN)
move_to_collection(collar, boy_collection)

# --- 男孩头部 ---
boy_head = create_uv_sphere(
    "Boy_Head",
    location=(0.8, 0, 3.1),
    scale=(0.34, 0.32, 0.34),
    material=MAT_SKIN_BOY
)
move_to_collection(boy_head, boy_collection)

# 头发 (棕色 - 蓬松感)
boy_hair = create_uv_sphere(
    "Boy_Hair",
    location=(0.8, -0.02, 3.25),
    scale=(0.36, 0.34, 0.28),
    material=MAT_HAIR_BOY
)
move_to_collection(boy_hair, boy_collection)

# 额前碎发
for i, (x, y, z) in enumerate([
    (0.65, 0.25, 3.35), (0.8, 0.28, 3.38), (0.95, 0.25, 3.35)
]):
    bpy.ops.mesh.primitive_cone_add(
        vertices=16,
        radius1=0.09,
        radius2=0.02,
        depth=0.2,
        location=(x, y, z)
    )
    hair_lock = bpy.context.active_object
    hair_lock.name = f"Boy_HairLock_{i}"
    hair_lock.rotation_euler[0] = math.radians(-15)
    hair_lock.data.materials.append(MAT_HAIR_BOY)
    move_to_collection(hair_lock, boy_collection)

# --- 男孩短裤 ---
bpy.ops.mesh.primitive_cone_add(
    vertices=32,
    radius1=0.38,
    radius2=0.30,
    depth=0.4,
    location=(0.8, 0, 1.5)
)
boy_shorts = bpy.context.active_object
boy_shorts.name = "Boy_Shorts"
boy_shorts.data.materials.append(MAT_SHORTS_DARK)
move_to_collection(boy_shorts, boy_collection)

# --- 男孩手臂 ---
# 左臂 (伸出牵手)
bpy.ops.mesh.primitive_cylinder_add(
    vertices=16,
    radius=0.085,
    depth=0.7,
    location=(0.45, 0.1, 2.0)
)
boy_arm_l = bpy.context.active_object
boy_arm_l.name = "Boy_Arm_L"
boy_arm_l.rotation_euler[1] = math.radians(70)
boy_arm_l.rotation_euler[2] = math.radians(10)
boy_arm_l.data.materials.append(MAT_SKIN_BOY)
move_to_collection(boy_arm_l, boy_collection)

# 右臂 (自然下垂)
bpy.ops.mesh.primitive_cylinder_add(
    vertices=16,
    radius=0.085,
    depth=0.6,
    location=(1.15, 0, 2.0)
)
boy_arm_r = bpy.context.active_object
boy_arm_r.name = "Boy_Arm_R"
boy_arm_r.rotation_euler[0] = math.radians(-10)
boy_arm_r.data.materials.append(MAT_SKIN_BOY)
move_to_collection(boy_arm_r, boy_collection)

# --- 男孩腿部 ---
# 左腿 (迈步)
bpy.ops.mesh.primitive_cylinder_add(
    vertices=16,
    radius=0.10,
    depth=0.7,
    location=(0.65, 0.15, 0.85)
)
boy_leg_l = bpy.context.active_object
boy_leg_l.name = "Boy_Leg_L"
boy_leg_l.rotation_euler[0] = math.radians(-20)
boy_leg_l.data.materials.append(MAT_SKIN_BOY)
move_to_collection(boy_leg_l, boy_collection)

# 右腿 (站立)
bpy.ops.mesh.primitive_cylinder_add(
    vertices=16,
    radius=0.10,
    depth=0.7,
    location=(0.95, 0, 0.85)
)
boy_leg_r = bpy.context.active_object
boy_leg_r.name = "Boy_Leg_R"
boy_leg_r.data.materials.append(MAT_SKIN_BOY)
move_to_collection(boy_leg_r, boy_collection)

# --- 男孩鞋子 (绿色运动鞋) ---
for i, (x, y) in enumerate([(0.55, 0.3), (0.95, 0.1)]):
    # 鞋身
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16,
        ring_count=8,
        location=(x, y, 0.42)
    )
    shoe = bpy.context.active_object
    shoe.name = f"Boy_Shoe_{i}"
    shoe.scale = (0.13, 0.20, 0.11)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    shoe.data.materials.append(MAT_SHOES_GREEN)
    move_to_collection(shoe, boy_collection)

    # 白色鞋底
    bpy.ops.mesh.primitive_cube_add(
        location=(x, y, 0.35),
        scale=(0.14, 0.21, 0.03)
    )
    sole = bpy.context.active_object
    sole.name = f"Boy_Sole_{i}"
    sole.data.materials.append(MAT_SOLE_WHITE)
    move_to_collection(sole, boy_collection)

# 袜子
for i, (x, y) in enumerate([(0.6, 0.22), (0.95, 0.05)]):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=0.105,
        depth=0.15,
        location=(x, y, 0.52)
    )
    sock = bpy.context.active_object
    sock.name = f"Boy_Sock_{i}"
    sock.data.materials.append(MAT_SOLE_WHITE)
    move_to_collection(sock, boy_collection)

# --- 男孩面部 ---
# 眼睛
for i, x in enumerate([(0.72), (0.88)]):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16,
        ring_count=8,
        radius=0.035,
        location=(x, 0.30, 3.15)
    )
    eye = bpy.context.active_object
    eye.name = f"Boy_Eye_{i}"
    eye.data.materials.append(create_material(f"Black_Boy_{i}", (0.05, 0.05, 0.05)))
    move_to_collection(eye, boy_collection)

# 腮红
for i, x in enumerate([(0.62), (0.98)]):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16,
        ring_count=8,
        radius=0.05,
        location=(x, 0.28, 3.05)
    )
    blush = bpy.context.active_object
    blush.name = f"Boy_Blush_{i}"
    blush.scale = (1, 0.5, 0.7)
    blush.data.materials.append(MAT_BLUSH)
    move_to_collection(blush, boy_collection)

# 微笑
bpy.ops.curve.primitive_bezier_curve_add(location=(0.8, 0.31, 3.02))
boy_smile = bpy.context.active_object
boy_smile.name = "Boy_Smile"
boy_smile.data.dimensions = '3D'
boy_smile.data.bevel_depth = 0.015
boy_smile.data.materials.append(create_material("Dark_Brown_Boy", (0.3, 0.2, 0.15)))
boy_smile_points = boy_smile.data.splines[0].bezier_points
boy_smile_points[0].co = (-0.1, 0, 0)
boy_smile_points[0].handle_left_type = 'AUTO'
boy_smile_points[0].handle_right_type = 'AUTO'
boy_smile_points[1].co = (0.1, 0, 0)
boy_smile_points[1].handle_left_type = 'AUTO'
boy_smile_points[1].handle_right_type = 'AUTO'
move_to_collection(boy_smile, boy_collection)

# --- 男孩背包 (绿色双肩包) ---
# 包体
bpy.ops.mesh.primitive_cube_add(
    location=(0.8, -0.35, 2.2),
    scale=(0.25, 0.15, 0.35)
)
backpack = bpy.context.active_object
backpack.name = "Boy_Backpack"
# 添加圆角
bevel_mod = backpack.modifiers.new(name="Bevel", type='BEVEL')
bevel_mod.width = 0.08
bevel_mod.segments = 3
backpack.data.materials.append(MAT_BACKPACK_GREEN)
move_to_collection(backpack, boy_collection)

# 背包肩带
for i, x in enumerate([(0.65), (0.95)]):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.12,
        minor_radius=0.03,
        major_segments=24,
        minor_segments=12,
        location=(x, -0.15, 2.3),
        rotation=(0, math.pi/2, 0)
    )
    strap = bpy.context.active_object
    strap.name = f"Boy_Backpack_Strap_{i}"
    strap.data.materials.append(MAT_BACKPACK_GREEN)
    move_to_collection(strap, boy_collection)

# ============================================
# 6. 牵手连接点 (两只手相遇)
# ============================================
bpy.ops.mesh.primitive_uv_sphere_add(
    segments=16,
    ring_count=8,
    radius=0.09,
    location=(0, 0.12, 1.85)
)
hand_connect = bpy.context.active_object
hand_connect.name = "Hands_Connected"
hand_connect.scale = (1.2, 0.8, 0.8)
hand_connect.data.materials.append(MAT_SKIN_GIRL)

# ============================================
# 7. 地面
# ============================================
bpy.ops.mesh.primitive_plane_add(
    size=10,
    location=(0, 0, 0)
)
ground = bpy.context.active_object
ground.name = "Ground"
ground_mat = create_material("Ground_Green", (0.6, 0.8, 0.5))
ground.data.materials.append(ground_mat)

# ============================================
# 8. 摄像机设置 (正面视角，类似原图)
# ============================================
bpy.ops.object.camera_add(location=(0, -8, 2.5))
camera = bpy.context.active_object
camera.name = "Camera"

# 看向角色
def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

look_at(camera, (0, 0, 2))
bpy.context.scene.camera = camera

# 设置焦距
camera.data.lens = 50

# ============================================
# 9. 灯光设置
# ============================================
# 主光源 (太阳光)
bpy.ops.object.light_add(
    type='SUN',
    location=(5, -5, 8)
)
sun = bpy.context.active_object
sun.name = "Sun"
sun.data.energy = 3
sun.rotation_euler = (math.radians(45), math.radians(-30), math.radians(45))

# 补光 (环境光)
bpy.ops.object.light_add(
    type='AREA',
    location=(-3, -4, 5)
)
area_light = bpy.context.active_object
area_light.name = "Fill_Light"
area_light.data.energy = 500
area_light.data.size = 5
look_at(area_light, (0, 0, 2))

# 轮廓光 (背光)
bpy.ops.object.light_add(
    type='AREA',
    location=(0, 3, 4)
)
rim_light = bpy.context.active_object
rim_light.name = "Rim_Light"
rim_light.data.energy = 300
rim_light.data.size = 3
rim_light.data.color = (1.0, 0.9, 0.8)
look_at(rim_light, (0, 0, 2))

# ============================================
# 10. 渲染设置
# ============================================
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'  # 适用于 Blender 4.0+
# 如果是 Blender 3.x，请改为 'BLENDER_EEVEE'

scene.render.resolution_x = 800
scene.render.resolution_y = 800
scene.render.resolution_percentage = 100

# 设置输出格式
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = "//cartoon_characters.png"

# 设置透明背景 (可选)
# scene.render.film_transparent = True

# 设置色彩管理
scene.view_settings.look = 'AgX - Medium High Contrast'

# ============================================
# 11. 世界背景 (淡蓝色天空)
# ============================================
world = bpy.data.worlds.new("World") if not bpy.data.worlds else bpy.data.worlds[0]
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = (0.8, 0.9, 1.0, 1.0)
bg.inputs['Strength'].default_value = 0.5

# ============================================
# 12. 选择所有角色部件 (方便整体操作)
# ============================================
bpy.ops.object.select_all(action='DESELECT')
for collection in [girl_collection, boy_collection]:
    for obj in collection.objects:
        obj.select_set(True)

print("=" * 50)
print("✅ 场景生成完成！")
print("=" * 50)
print("📦 包含内容：")
print("  • Girl Collection: 戴头盔的女孩")
print("  • Boy Collection: 背包男孩")
print("  • 手牵手连接点")
print("  • 地面、摄像机、灯光")
print("=" * 50)
print("🎮 操作提示：")
print("  • 按 Numpad 0 切换到摄像机视角")
print("  • 按 F12 渲染图像")
print("  • 可旋转查看360度模型")
print("=" * 50)
