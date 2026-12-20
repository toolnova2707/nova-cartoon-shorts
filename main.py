import os
import sys
import shutil
import asyncio
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"
FRAMES = OUTPUT / "frames"
BLENDER_SCRIPT = ROOT / "blender_scene.py"

WIDTH = 720
HEIGHT = 1280
FPS = 12
TOTAL_FRAMES = 288  # 24 seconds

VOICE = "hi-IN-MadhurNeural"

STORY = (
    "Ek hare bhare jungle mein ek mehnati cheenti rehti thi. "
    "Woh roz apne liye khana jama karti thi. "
    "Wahin ek tiddi din bhar gaati aur masti karti thi. "
    "Cheenti ne use samjhaya, lekin tiddi hans kar taal gayi. "
    "Kuch hi din baad jungle mein tez baarish shuru ho gayi. "
    "Ab tiddi ko apni galti ka ehsaas hone laga."
)


def run(command):
    print("\nRUNNING:", " ".join(map(str, command)))
    subprocess.run(command, cwd=ROOT, check=True)


def make_blender_script():
    script = r'''
import bpy
import math
import os
from mathutils import Vector

# Clean scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.fps = 12
scene.frame_start = 1
scene.frame_end = 288

# Render PNG sequence, not Blender video output
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"
scene.render.use_file_extension = True
scene.render.filepath = os.path.abspath("output/frames/frame_")

# Color management
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"
scene.view_settings.exposure = 0
scene.view_settings.gamma = 1

def material(name, color, roughness=0.65):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = roughness
    return m

green = material("Ant body red brown", (0.48, 0.12, 0.055))
dark = material("Dark details", (0.055, 0.025, 0.02))
eye = material("Eyes", (0.015, 0.012, 0.01))
white = material("Eye shine", (1.0, 0.95, 0.8))
grass = material("Grasshopper green", (0.18, 0.55, 0.12))
light_green = material("Grasshopper belly", (0.48, 0.75, 0.19))
ground_mat = material("Forest floor", (0.12, 0.25, 0.095))
leaf_mat = material("Leaves", (0.08, 0.34, 0.12))
trunk_mat = material("Tree trunks", (0.25, 0.12, 0.055))
stone_mat = material("Warm stones", (0.32, 0.30, 0.22))
flower_mat = material("Flower yellow", (1.0, 0.65, 0.08))

def sphere(name, location, scale, mat, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24, ring_count=16, location=location
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if parent:
        obj.parent = parent
    return obj

def cylinder_between(name, a, b, radius, mat, parent=None):
    mid = (Vector(a) + Vector(b)) / 2
    direction = Vector(b) - Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=12, radius=radius, depth=direction.length, location=mid
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj

def create_ant():
    root = bpy.data.objects.new("ANT animated character", None)
    scene.collection.objects.link(root)

    sphere("Ant abdomen", (-0.48, 0, 1.0), (0.42, 0.34, 0.32), green, root)
    sphere("Ant middle", (0.0, 0, 1.0), (0.22, 0.22, 0.20), green, root)
    sphere("Ant head", (0.35, 0, 1.12), (0.30, 0.28, 0.29), green, root)

    for side in [-1, 1]:
        sphere("Ant eye", (0.48, side * 0.235, 1.24),
               (0.075, 0.045, 0.09), eye, root)
        sphere("Eye sparkle", (0.50, side * 0.272, 1.27),
               (0.022, 0.015, 0.025), white, root)

        cylinder_between("Antenna", (0.42, side*0.12, 1.35),
                         (0.55, side*0.18, 1.62), 0.025, dark, root)
        sphere("Antenna tip", (0.55, side*0.18, 1.62),
               (0.045, 0.045, 0.045), dark, root)

        for i in range(3):
            x = -0.25 + i * 0.25
            cylinder_between("Ant upper leg",
                (x, side*0.15, 0.92), (x-0.12, side*0.43, 0.72),
                0.035, dark, root)
            cylinder_between("Ant lower leg",
                (x-0.12, side*0.43, 0.72), (x+0.04, side*0.52, 0.12),
                0.028, dark, root)

    return root

def create_grasshopper():
    root = bpy.data.objects.new("GRASSHOPPER animated character", None)
    scene.collection.objects.link(root)

    sphere("Grasshopper long body", (0, 0, 1.15),
           (0.65, 0.23, 0.24), grass, root)
    sphere("Grasshopper head", (0.55, 0, 1.35),
           (0.27, 0.25, 0.28), grass, root)
    sphere("Grasshopper belly", (0.0, -0.02, 0.99),
           (0.47, 0.20, 0.12), light_green, root)

    for side in [-1, 1]:
        sphere("Grasshopper eye", (0.65, side*0.21, 1.48),
               (0.09, 0.055, 0.11), eye, root)
        sphere("Grasshopper eye shine", (0.67, side*0.255, 1.52),
               (0.025, 0.014, 0.03), white, root)

        cylinder_between("Antenna", (0.65, side*0.10, 1.60),
                         (0.72, side*0.16, 1.95), 0.018, dark, root)

        # Large folded back legs
        cylinder_between("Hopper thigh", (-0.25, side*0.16, 1.12),
                         (-0.55, side*0.40, 0.78), 0.09, grass, root)
        cylinder_between("Hopper shin", (-0.55, side*0.40, 0.78),
                         (0.10, side*0.48, 0.10), 0.045, grass, root)

        # Front legs
        cylinder_between("Hopper front leg", (0.40, side*0.14, 1.05),
                         (0.55, side*0.28, 0.12), 0.035, grass, root)

    return root

# Forest floor
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
floor = bpy.context.object
floor.name = "Forest floor"
floor.data.materials.append(ground_mat)

# Trees and bushes
for x, y, h in [(-3, 2, 3.5), (3, 3, 4), (-3, -1, 3), (3, -2, 3.5)]:
    cylinder_between("Tree trunk", (x,y,0), (x,y,h), 0.22, trunk_mat)
    sphere("Tree crown", (x,y,h+0.45), (1.0,0.9,1.1), leaf_mat)
    sphere("Tree crown detail", (x+0.45,y-0.1,h+0.85),
           (0.65,0.65,0.7), leaf_mat)

# Rocks and flowers
for x, y in [(-1.8,-0.8), (1.8,0.5), (-2.2,1.5), (2.0,-1.3)]:
    sphere("Forest rock", (x,y,0.12), (0.35,0.28,0.18), stone_mat)

for x, y in [(-1.5,0.4), (1.5,-0.5), (0.9,1.4)]:
    cylinder_between("Flower stem", (x,y,0), (x,y,0.42), 0.025, leaf_mat)
    sphere("Flower", (x,y,0.48), (0.13,0.13,0.12), flower_mat)

ant = create_ant()
hopper = create_grasshopper()

# Character starting positions
ant.location = (-1.0, -0.7, 0)
hopper.location = (1.0, 0.2, 0)

# Ant walking / moving
for frame, x in [(1,-1.7), (90,-0.7), (180,-0.2), (288,-0.7)]:
    ant.location.x = x
    ant.keyframe_insert(data_path="location", frame=frame)

# Grasshopper bounces slightly
for frame, z in [(1,0), (55,0.25), (100,0), (160,0.20), (210,0), (288,0)]:
    hopper.location.z = z
    hopper.keyframe_insert(data_path="location", frame=frame)

# Camera
bpy.ops.object.camera_add(location=(0, -8.5, 5.2))
camera = bpy.context.object
camera.name = "Cinematic camera"
target = Vector((0, 0, 1.1))
camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.lens = 42
scene.camera = camera

# Slow cinematic camera movement
for frame, loc in [
    (1, (0,-8.5,5.2)),
    (100, (-0.6,-7.6,4.7)),
    (190, (0.5,-7.0,4.4)),
    (288, (0,-7.5,4.8))
]:
    camera.location = loc
    camera.keyframe_insert(data_path="location", frame=frame)

# Lighting
bpy.ops.object.light_add(type="AREA", location=(-3,-4,7))
key = bpy.context.object
key.data.energy = 950
key.data.shape = "DISK"
key.data.size = 6

bpy.ops.object.light_add(type="AREA", location=(4,2,5))
fill = bpy.context.object
fill.data.energy = 500
fill.data.size = 5

# World lighting
world = bpy.data.worlds.new("Forest sky") if not bpy.data.worlds else bpy.data.worlds[0]
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.12,0.18,0.28,1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6

# Depth of field / camera focus
camera.data.dof.use_dof = True
camera.data.dof.focus_object = ant
camera.data.dof.aperture_fstop = 5.6

# Smooth animation
for obj in [ant, hopper, camera]:
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for keyframe in fc.keyframe_points:
                keyframe.interpolation = "BEZIER"

os.makedirs("output/frames", exist_ok=True)
scene.frame_set(1)
bpy.ops.render.render(animation=True)
'''
    BLENDER_SCRIPT.write_text(script, encoding="utf-8")


async def create_voice():
    import edge_tts
    audio_path = OUTPUT / "voice.mp3"
    communicate = edge_tts.Communicate(STORY, VOICE)
    await communicate.save(str(audio_path))
    if not audio_path.exists() or audio_path.stat().st_size < 1000:
        raise RuntimeError("Hindi voice audio was not created.")
    return audio_path


def main():
    OUTPUT.mkdir(exist_ok=True)
    if FRAMES.exists():
        shutil.rmtree(FRAMES)
    FRAMES.mkdir(parents=True)

    blender = shutil.which("blender")
    ffmpeg = shutil.which("ffmpeg")

    if not blender:
        raise RuntimeError("Blender is not installed.")
    if not ffmpeg:
        raise RuntimeError("FFmpeg is not installed.")

    print("Creating Hindi narration...")
    audio_path = asyncio.run(create_voice())

    print("Preparing Blender scene...")
    make_blender_script()

    print("Rendering 3D cartoon frames...")
    run([blender, "-b", "--python", str(BLENDER_SCRIPT)])

    first_frame = FRAMES / "frame_0001.png"
    if not first_frame.exists():
        raise RuntimeError("Blender did not create PNG frames.")

    print("Converting frames into MP4...")
    silent_video = OUTPUT / "silent.mp4"

    run([
        ffmpeg, "-y",
        "-framerate", str(FPS),
        "-start_number", "1",
        "-i", str(FRAMES / "frame_%04d.png"),
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-pix_fmt", "yuv420p",
        str(silent_video)
    ])

    final_video = OUTPUT / "NOVA_Cinematic_Test.mp4"
    print("Adding Hindi narration...")

    run([
        ffmpeg, "-y",
        "-i", str(silent_video),
        "-i", str(audio_path),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        "-movflags", "+faststart",
        str(final_video)
    ])

    if not final_video.exists() or final_video.stat().st_size < 10000:
        raise RuntimeError("Final MP4 was not created correctly.")

    print("\nSUCCESS! Your video is ready:")
    print(final_video)


if __name__ == "__main__":
    main()
