import os
import sys
import glob
import subprocess
from pathlib import Path

ROOT = Path.cwd()
OUTPUT = ROOT / "output"
OUTPUT.mkdir(exist_ok=True)

VIDEO = OUTPUT / "nova_cinematic_test.mp4"
AUDIO = OUTPUT / "voice.mp3"
RAW = OUTPUT / "silent.mp4"
BLENDER_SCRIPT = ROOT / "scene.py"


def run(command):
    subprocess.run(command, check=True)


def create_blender_script():
    code = r'''
import bpy
import os
from mathutils import Vector

out = os.path.abspath("output")
os.makedirs(out, exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene

# Compatible render engine
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
if "BLENDER_EEVEE_NEXT" in engines:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
else:
    scene.render.engine = "BLENDER_EEVEE"

scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 480

scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
scene.render.filepath = os.path.join(out, "silent")

def mat(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    return m

grass = mat("Green grass", (0.08, 0.3, 0.06))
soil = mat("Earth", (0.18, 0.08, 0.035))
antmat = mat("Ant dark brown", (0.12, 0.025, 0.015))
hoppermat = mat("Grasshopper green", (0.3, 0.75, 0.08))
white = mat("Eyes white", (1, 1, 1))
black = mat("Pupils", (0.01, 0.01, 0.01))
flower = mat("Pink flowers", (0.9, 0.08, 0.25))

def ball(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16, ring_count=12, location=loc
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return obj

def cube(name, loc, scale, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(
        location=False, rotation=False, scale=True
    )
    obj.data.materials.append(material)
    return obj

def rod(name, a, b, radius, material):
    direction = Vector(b) - Vector(a)
    middle = (Vector(a) + Vector(b)) / 2
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=10,
        radius=radius,
        depth=direction.length,
        location=middle
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    obj.data.materials.append(material)
    return obj

# Environment
cube("Ground", (0, 0, -0.35), (25, 25, 0.7), soil)
cube("Grass layer", (0, 0, 0.03), (25, 25, 0.12), grass)

for x in [-6, -4, 4, 6]:
    rod("Tree trunk", (x, 5, 0), (x, 5, 2.7), 0.25, soil)
    ball("Tree crown", (x, 5, 3), (1.2, 1.2, 1.4), grass)

for x in [-4, 3, 5]:
    rod("Flower stem", (x, 1, 0), (x, 1, 0.8), 0.04, grass)
    ball("Flower", (x, 1, 0.9), (0.3, 0.3, 0.18), flower)

# Ant character
ball("Ant abdomen", (-1.2, 0, 1), (0.42, 0.32, 0.35), antmat)
ball("Ant middle", (-0.55, 0, 1.1), (0.28, 0.28, 0.3), antmat)
ball("Ant head", (0, 0, 1.2), (0.36, 0.34, 0.36), antmat)

for y in [-0.2, 0.2]:
    ball("Ant eye", (0.2, y, 1.35), (0.11, 0.09, 0.12), white)
    ball("Ant pupil", (0.27, y * 1.3, 1.36), (0.045, 0.04, 0.05), black)

for y in [-1, 1]:
    rod("Ant antenna", (0, y * 0.18, 1.5), (0.25, y * 0.28, 1.9), 0.035, antmat)
    rod("Ant leg", (-0.5, y * 0.18, 0.95), (-0.8, y * 0.4, 0.5), 0.045, antmat)
    rod("Ant leg", (-0.8, y * 0.4, 0.5), (-1, y * 0.45, 0.15), 0.04, antmat)
    rod("Ant leg", (-0.6, y * 0.18, 0.95), (-0.4, y * 0.4, 0.5), 0.045, antmat)

# Grasshopper character
ball("Hopper body", (1.2, 0, 1.35), (0.65, 0.28, 0.28), hoppermat)
ball("Hopper head", (1.8, 0, 1.5), (0.32, 0.3, 0.32), hoppermat)

for y in [-0.2, 0.2]:
    ball("Hopper eye", (1.9, y, 1.65), (0.1, 0.08, 0.12), white)
    ball("Hopper pupil", (1.95, y * 1.3, 1.66), (0.04, 0.035, 0.05), black)
    rod("Hopper leg", (1, y, 1.2), (0.55, y * 2, 0.35), 0.065, hoppermat)
    rod("Hopper leg", (0.55, y * 2, 0.35), (1.1, y * 2, 0.12), 0.045, hoppermat)

rod("Hopper antenna", (1.8, 0, 1.8), (2, 0.1, 2.2), 0.025, hoppermat)
ball("Hopper wing", (1.1, -0.27, 1.6), (0.5, 0.08, 0.14), grass)

# Camera
bpy.ops.object.camera_add(location=(0, -11, 4))
camera = bpy.context.object
scene.camera = camera
camera.data.lens = 42

def aim(obj, target):
    obj.rotation_euler = (
        Vector(target) - obj.location
    ).to_track_quat("-Z", "Y").to_euler()

# Camera movements and changing shots
shots = [
    (1, 160, (0, -12, 4.5), (0, 0, 1)),
    (161, 320, (-2, -8, 2.8), (-0.5, 0, 1.2)),
    (321, 480, (2, -8, 3), (0.8, 0, 1.3))
]

for start, end, pos, target in shots:
    camera.location = pos
    aim(camera, target)
    camera.keyframe_insert(data_path="location", frame=start)
    camera.keyframe_insert(data_path="rotation_euler", frame=start)

    camera.location = (pos[0] + 0.3, pos[1] + 0.3, pos[2] + 0.1)
    aim(camera, target)
    camera.keyframe_insert(data_path="location", frame=end)
    camera.keyframe_insert(data_path="rotation_euler", frame=end)

# Lighting
bpy.ops.object.light_add(type="AREA", location=(-4, -5, 8))
light = bpy.context.object
light.data.energy = 1500
light.data.shape = "DISK"
light.data.size = 7
aim(light, (0, 0, 0))

scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = os.path.join(out, "silent")
scene.frame_set(1)

print("Starting animation render...")
bpy.ops.render.render(animation=True)

# Verify Blender created a video
candidates = [
    os.path.join(out, f)
    for f in os.listdir(out)
    if f.startswith("silent") and f.endswith(".mp4")
]
if not candidates:
    raise RuntimeError("Blender render finished but silent MP4 was not found.")

candidates.sort(key=os.path.getsize, reverse=True)
final_silent = os.path.join(out, "silent.mp4")
if candidates[0] != final_silent:
    os.replace(candidates[0], final_silent)

if os.path.getsize(final_silent) < 10000:
    raise RuntimeError("Rendered video is unexpectedly small.")

print("BLENDER VIDEO READY:", final_silent)
'''
    BLENDER_SCRIPT.write_text(code, encoding="utf-8")


def main():
    create_blender_script()

    print("Checking Blender...")
    run(["blender", "--version"])

    print("Rendering 3D cartoon...")
    run(["blender", "-b", "--python", str(BLENDER_SCRIPT)])

    if not RAW.exists():
        raise RuntimeError("Blender did not create output/silent.mp4")

    print("Creating Hindi narration...")
    narration = (
        "Ek hare bhare jungle mein ek mehnati cheenti rehti thi. "
        "Woh roz apne liye khana jama karti thi. "
        "Ek din uski mulaqat ek masti karne wali tiddi se hui. "
        "Tiddi hanskar boli, itni mehnat kyun? "
        "Cheenti ne kaha, mushkil waqt kabhi bhi aa sakta hai!"
    )

    run([
        sys.executable, "-m", "edge_tts",
        "--voice", "hi-IN-MadhurNeural",
        "--text", narration,
        "--write-media", str(AUDIO)
    ])

    if not AUDIO.exists():
        raise RuntimeError("Hindi voice file was not created")

    print("Combining video and voice...")
    run([
        "ffmpeg", "-y",
        "-i", str(RAW),
        "-i", str(AUDIO),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-shortest",
        "-movflags", "+faststart",
        str(VIDEO)
    ])

    if not VIDEO.exists() or VIDEO.stat().st_size < 10000:
        raise RuntimeError("Final video was not created correctly")

    print("SUCCESS:", VIDEO)


if __name__ == "__main__":
    main()
