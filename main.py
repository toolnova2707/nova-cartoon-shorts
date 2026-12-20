import asyncio
import subprocess
import math
import mathutils
from pathlib import Path

import edge_tts

ROOT = Path(__file__).parent
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

VOICE = "hi-IN-MadhurNeural"
FPS = 12

STORIES = [
    {
        "title": "Cheenti aur Tiddi - Part 1",
        "text": "Ek hare bhare jungle mein ek chhoti si cheenti rehti thi. Woh roz subah uthkar khana jama karti thi. Usi jungle mein ek tiddi bhi rehti thi. Tiddi sara din gaane gaati aur masti karti thi. Ek din usne cheenti ko dekha aur hanskar boli, itni mehnat kyun karti ho? Cheenti ne kaha, aane wale samay ke liye taiyari zaroori hai. Lekin tiddi uski baat sunkar phir gaane lagi."
    },
    {
        "title": "Cheenti aur Tiddi - Part 2",
        "text": "Din beetne lage aur jungle mein thandi hawa chalne lagi. Cheenti apne ghar mein khana jama kar chuki thi. Lekin tiddi ab bhi gaane aur khelne mein lagi thi. Ek shaam aasman mein kaale baadal chha gaye. Tez hawa chalne lagi aur baarish shuru ho gayi. Tiddi ko ehsaas hua ki usne khane ka koi intezam nahi kiya."
    },
    {
        "title": "Cheenti aur Tiddi - Part 3",
        "text": "Baarish lagataar ho rahi thi. Tiddi ko bahut bhook lagi thi. Woh cheenti ke ghar ke darwaze par pahunchi. Usne darwaza khatkhataya. Cheenti bahar aayi toh tiddi ne kaha, mujhe maaf kar do. Maine tumhari baat nahi maani. Kya tum meri madad kar sakti ho? Cheenti ne uski baat suni aur use andar bula liya."
    },
    {
        "title": "Cheenti aur Tiddi - Part 4",
        "text": "Cheenti ne tiddi ko khana diya aur aaram karne ki jagah di. Tiddi ko apni galti samajh aa gayi. Usne wada kiya ki ab woh bhi mehnat karegi. Agli subah dono ne milkar khana jama kiya. Ab dono achhe dost ban gaye the. Tiddi ne seekha ki kal ki taiyari karna bhi zaroori hai. Kahani ki seekh: samay par mehnat karna zaroori hai."
    }
]

BLENDER_SCRIPT = r'''
import bpy
import math
import mathutils

part = __PART__
frames = __FRAMES__

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

def mat(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    return m

GREEN = mat("Leaf Green", (0.08, 0.42, 0.10))
DARKGREEN = mat("Dark Green", (0.02, 0.22, 0.05))
RED = mat("Ant Red", (0.75, 0.10, 0.06))
BROWN = mat("Wood Brown", (0.30, 0.12, 0.05))
YELLOW = mat("Grasshopper", (0.65, 0.80, 0.12))
WHITE = mat("White", (1, 1, 1))
BLACK = mat("Black", (0.01, 0.01, 0.01))
BLUE = mat("Rain Blue", (0.15, 0.30, 0.65))
ORANGE = mat("Orange", (1, 0.48, 0.04))
GROUND = mat("Ground", (0.12, 0.32, 0.10))

def sphere(name, loc, scale, material, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16, ring_count=12, location=loc
    )
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o

def cylinder(name, loc, radius, depth, material):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=12, radius=radius, depth=depth, location=loc
    )
    o = bpy.context.object
    o.name = name
    o.data.materials.append(material)
    return o

def tree(x, y, size):
    cylinder("Tree trunk", (x, y, 1.2*size), 0.2*size, 2.4*size, BROWN)
    sphere("Tree leaves", (x, y, 2.8*size),
           (0.9*size, 0.8*size, 1.1*size), GREEN)
    sphere("Tree top", (x, y, 3.6*size),
           (0.65*size, 0.6*size, 0.7*size), DARKGREEN)

def character(name, x, is_ant):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location.x = x

    if is_ant:
        body = RED
        sphere("Ant body", (0, 0, 1), (0.45, 0.34, 0.34), body, root)
        sphere("Ant middle", (0.48, 0, 1.12),
               (0.24, 0.24, 0.24), RED, root)
        sphere("Ant head", (0.82, 0, 1.4),
               (0.34, 0.3, 0.34), RED, root)
        legmat = BROWN
    else:
        sphere("Tiddi body", (0, 0, 1.1),
               (0.55, 0.3, 0.3), YELLOW, root)
        sphere("Tiddi head", (0.52, 0, 1.4),
               (0.34, 0.3, 0.34), GREEN, root)
        legmat = GREEN

    for side in [-1, 1]:
        sphere("Eye white", (0.95 if is_ant else 0.63,
               -0.26, 1.5 + side*0.08),
               (0.12, 0.07, 0.13), WHITE, root)
        sphere("Eye pupil", (1.0 if is_ant else 0.68,
               -0.32, 1.5 + side*0.08),
               (0.05, 0.035, 0.06), BLACK, root)

    for i in range(3):
        cylinder("Leg", (0.15 + i*0.22, 0.25, 0.5),
                 0.045, 0.75, legmat)
        cylinder("Leg", (0.15 + i*0.22, -0.25, 0.5),
                 0.045, 0.75, legmat)

    return root

# Ground
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
bpy.context.object.data.materials.append(GROUND)

# Forest
tree(-5, 2, 1.2)
tree(-3, 3, 0.8)
tree(3, 3, 1.1)
tree(5, 1, 0.9)

# House
cylinder("Ant house", (4, -0.5, 0.65), 0.8, 1.3, BROWN)
bpy.ops.mesh.primitive_cone_add(
    vertices=12, radius1=1.1, depth=1.0, location=(4, -0.5, 1.8)
)
bpy.context.object.data.materials.append(RED)

# Food
for i in range(8):
    sphere("Food", (-2.5 + i*0.18, -0.8, 0.2),
           (0.12, 0.12, 0.12), ORANGE)

# Characters
ant = character("Ant character", -3.5, True)
tiddi = character("Grasshopper character", 2.8, False)

# Sun
sun = sphere("Sun", (-4, 3, 7), (0.8, 0.8, 0.8), ORANGE)

# Rain clouds in later episodes
if part >= 2:
    for i in range(12):
        sphere("Rain cloud", (-4 + i*0.7, 3, 6),
               (0.7, 0.5, 0.4), BLUE)

# Character movement
for frame, x in [
    (1, -3.5), (frames//3, -1.5),
    (frames*2//3, 1.0), (frames, 2.5)
]:
    ant.location.x = x
    ant.keyframe_insert(data_path="location", frame=frame)

for frame, x in [
    (1, 2.8), (frames//3, 2.0),
    (frames*2//3, 0.5), (frames, -1.5)
]:
    tiddi.location.x = x
    tiddi.keyframe_insert(data_path="location", frame=frame)

# Jumping animation
for frame in range(1, frames, 36):
    tiddi.location.z = 0.4
    tiddi.keyframe_insert(data_path="location", frame=frame)
    tiddi.location.z = 0
    tiddi.keyframe_insert(
        data_path="location", frame=min(frame+18, frames)
    )

# Camera
bpy.ops.object.camera_add(location=(0, -16, 7))
camera = bpy.context.object
camera.data.type = "ORTHO"
camera.data.ortho_scale = 11
direction = mathutils.Vector((0, 0, 2.5)) - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
bpy.context.scene.camera = camera

# Lighting
bpy.ops.object.light_add(type="AREA", location=(-4, -7, 10))
light = bpy.context.object
light.data.energy = 1500
light.data.shape = "DISK"
light.data.size = 8

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 360
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.fps = 12
scene.frame_start = 1
scene.frame_end = frames
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
scene.render.filepath = "__VIDEO__"
scene.view_settings.view_transform = "Standard"

for obj in bpy.data.objects:
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for key in fc.keyframe_points:
                key.interpolation = "BEZIER"

bpy.ops.render.render(animation=True)
'''

async def make_voice(text, path):
    tts = edge_tts.Communicate(
        text,
        VOICE,
        rate="+5%"
    )
    await tts.save(str(path))

def run(command):
    print("Running:", " ".join(map(str, command)))
    result = subprocess.run(
        command,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT
    )
    print(result.stdout[-12000:])

    if result.returncode != 0:
        raise RuntimeError("Command failed. See log above.")

def create_episode(index, story):
    print("Creating:", story["title"])

    audio = OUT / f"voice_{index:02d}.mp3"
    silent = OUT / f"silent_{index:02d}.mp4"
    final = OUT / f"episode_{index:02d}.mp4"
    script = ROOT / f"scene_{index:02d}.py"

    asyncio.run(make_voice(story["text"], audio))

    frames = FPS * 55

    code = (
        BLENDER_SCRIPT
        .replace("__PART__", str(index))
        .replace("__FRAMES__", str(frames))
        .replace("__VIDEO__", str(silent))
    )

    script.write_text(code, encoding="utf-8")

    run([
        "blender", "-b", "--python", str(script)
    ])

    if not silent.exists() or silent.stat().st_size < 10000:
        raise RuntimeError("Blender video missing or empty.")

    if not audio.exists() or audio.stat().st_size < 1000:
        raise RuntimeError("Hindi voice file missing or empty.")

    # Re-encode video instead of stream-copying it.
    run([
        "ffmpeg", "-y",
        "-i", str(silent),
        "-i", str(audio),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "28",
        "-pix_fmt", "yuv420p",
        "-r", str(FPS),
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        "-movflags", "+faststart",
        str(final)
    ])

    if not final.exists() or final.stat().st_size < 10000:
        raise RuntimeError("Final episode was not created.")

    silent.unlink(missing_ok=True)
    audio.unlink(missing_ok=True)
    script.unlink(missing_ok=True)

    print("Episode ready:", final)

def main():
    for index, story in enumerate(STORIES, start=1):
        create_episode(index, story)

    print("All episodes successfully created!")

if __name__ == "__main__":
    main()
