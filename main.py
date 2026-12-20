import bpy
import math
import os
from mathutils import Vector

# NOVA 3D CINEMATIC TEST
# Output: output/NOVA_3D_TEST.mp4

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"

scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 90

scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"

scene.render.resolution_percentage = 50

scene.world.color = (0.025, 0.04, 0.07)

def material(name, color, metallic=0, roughness=0.55):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

green = material("Forest Green", (0.035, 0.22, 0.055))
leaf = material("Leaf Green", (0.08, 0.38, 0.07))
red = material("Ant Red", (0.55, 0.075, 0.035))
dark = material("Ant Dark", (0.12, 0.025, 0.015))
grass = material("Grasshopper Green", (0.20, 0.55, 0.08))
eye = material("Eyes", (0.005, 0.005, 0.005))
white = material("Eye White", (0.95, 0.95, 0.85))
brown = material("Tree Bark", (0.16, 0.065, 0.025))

def uv_sphere(name, location, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32,
        ring_count=20,
        location=location
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj

def cylinder(name, start, end, radius, mat):
    direction = Vector(end) - Vector(start)
    midpoint = (Vector(start) + Vector(end)) / 2
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=radius,
        depth=direction.length,
        location=midpoint
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    obj.data.materials.append(mat)
    return obj

# Forest floor
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
ground = bpy.context.object
ground.name = "Forest Ground"
ground.data.materials.append(green)

# Trees
for x, y, height in [
    (-5, 5, 7), (5, 6, 8), (-6, -2, 6),
    (6, -3, 7), (-3, 10, 9), (4, 12, 8)
]:
    cylinder(
        "Tree Trunk",
        (x, y, 0),
        (x, y, height),
        0.35,
        brown
    )
    for z in [height - 1, height, height + 1]:
        uv_sphere(
            "Tree Crown",
            (x, y, z),
            (1.7, 1.7, 1.5),
            leaf
        )

# Ant character
ant_x = -1.4
ant_y = 0

uv_sphere("Ant Head", (ant_x + 0.55, ant_y, 1.15), (0.48, 0.43, 0.43), red)
uv_sphere("Ant Thorax", (ant_x, ant_y, 1.05), (0.35, 0.34, 0.35), dark)
uv_sphere("Ant Abdomen", (ant_x - 0.62, ant_y, 1.1), (0.58, 0.48, 0.45), red)

for side in [-1, 1]:
    uv_sphere(
        "Ant Eye",
        (ant_x + 0.82, side * 0.28, 1.30),
        (0.13, 0.12, 0.15),
        white
    )
    uv_sphere(
        "Ant Pupil",
        (ant_x + 0.91, side * 0.32, 1.30),
        (0.055, 0.055, 0.07),
        eye
    )
    cylinder(
        "Ant Antenna",
        (ant_x + 0.55, side * 0.18, 1.5),
        (ant_x + 0.35, side * 0.3, 1.95),
        0.035,
        dark
    )

    for i in range(3):
        start = (ant_x - 0.05, side * 0.2, 1.0)
        end = (ant_x - 0.35 + i * 0.2, side * 0.7, 0.45)
        cylinder("Ant Leg", start, end, 0.055, dark)

# Grasshopper character
gx, gy = 1.5, 0

uv_sphere("Grasshopper Body", (gx, gy, 1.1), (0.8, 0.3, 0.28), grass)
uv_sphere("Grasshopper Head", (gx + 0.72, gy, 1.35), (0.38, 0.34, 0.38), grass)
uv_sphere("Grasshopper Wing", (gx, -0.15, 1.35), (0.55, 0.18, 0.12), leaf)

for side in [-1, 1]:
    uv_sphere(
        "Grasshopper Eye",
        (gx + 0.88, side * 0.25, 1.48),
        (0.13, 0.10, 0.15),
        white
    )
    uv_sphere(
        "Grasshopper Pupil",
        (gx + 0.96, side * 0.29, 1.48),
        (0.05, 0.04, 0.07),
        eye
    )
    cylinder(
        "Grasshopper Antenna",
        (gx + 0.75, side * 0.12, 1.7),
        (gx + 0.5, side * 0.25, 2.2),
        0.025,
        grass
    )
    cylinder(
        "Grasshopper Leg",
        (gx - 0.15, side * 0.2, 1.0),
        (gx - 0.7, side * 0.65, 0.35),
        0.07,
        grass
    )

# Cinematic lighting
bpy.ops.object.light_add(type="AREA", location=(0, -5, 9))
key = bpy.context.object
key.name = "Cinematic Key Light"
key.data.energy = 1800
key.data.shape = "DISK"
key.data.size = 8
key.rotation_euler = (math.radians(25), 0, 0)

bpy.ops.object.light_add(type="AREA", location=(-5, 3, 5))
fill = bpy.context.object
fill.data.energy = 900
fill.data.color = (0.25, 0.55, 1.0)
fill.data.size = 6

bpy.ops.object.light_add(type="AREA", location=(4, 4, 6))
rim = bpy.context.object
rim.data.energy = 1500
rim.data.color = (1.0, 0.55, 0.18)
rim.data.size = 5

# Camera
bpy.ops.object.camera_add(location=(0, -10, 4.2))
camera = bpy.context.object
scene.camera = camera
camera.data.lens = 42

target = Vector((0, 0, 1.1))
direction = target - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

camera.location.x = -0.5
camera.keyframe_insert(data_path="location", frame=1)
camera.location.x = 0.5
camera.keyframe_insert(data_path="location", frame=90)

# Camera focus
camera.data.dof.use_dof = True
camera.data.dof.focus_distance = 10
camera.data.dof.aperture_fstop = 4

# Animation
for obj in bpy.data.objects:
    if obj.name in ["Ant Head", "Grasshopper Head"]:
        original = obj.location.copy()
        obj.location.z = original.z - 0.08
        obj.keyframe_insert(data_path="location", frame=1)
        obj.location.z = original.z + 0.08
        obj.keyframe_insert(data_path="location", frame=45)
        obj.location.z = original.z - 0.08
        obj.keyframe_insert(data_path="location", frame=90)

# Render settings
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = "//frame_"
scene.render.resolution_percentage = 50
scene.render.film_transparent = False

scene.view_settings.view_transform = "AgX"

# Output folders
root = os.getcwd()
output = os.path.join(root, "output")
os.makedirs(output, exist_ok=True)

scene.render.filepath = os.path.join(output, "frame_")
scene.render.image_settings.file_format = "PNG"

print("NOVA 3D SCENE READY")
print("Rendering frames...")

bpy.ops.render.render(animation=True)

print("3D RENDER COMPLETE")
