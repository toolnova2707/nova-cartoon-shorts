import os
import sys
import json
import asyncio
import subprocess
from pathlib import Path

import edge_tts

ROOT = Path(__file__).parent
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

VOICE = "hi-IN-MadhurNeural"
FPS = 12
WIDTH = 360
HEIGHT = 640

STORIES = [
    {
        "title": "Cheenti aur Tiddi - Part 1",
        "text": "Ek hare bhare jungle mein ek chhoti si cheenti rehti thi. Woh roz subah uthkar khana jama karti thi. Usi jungle mein ek tiddi bhi rehti thi. Tiddi sara din gaane gaati aur masti karti. Ek din usne cheenti ko dekha aur hanskar boli, are cheenti, itni mehnat kyun karti ho? Abhi toh mausam kitna suhana hai. Cheenti ne muskurakar jawab diya, aane wale samay ke liye taiyari zaroori hai. Lekin tiddi uski baat sunkar phir gaane lagi."
    },
    {
        "title": "Cheenti aur Tiddi - Part 2",
        "text": "Din beetne lage aur jungle mein thandi hawa chalne lagi. Cheenti apne ghar mein khana jama kar chuki thi. Usne apne ghar ko bhi surakshit bana liya tha. Lekin tiddi ab bhi gaane aur khelne mein lagi thi. Ek shaam aasman mein kaale baadal chha gaye. Tez hawa chalne lagi aur baarish shuru ho gayi. Tiddi ko pehli baar ehsaas hua ki usne khane ka koi intezam nahi kiya. Woh pareshaan hokar cheenti ke ghar ki taraf chal padi."
    },
    {
        "title": "Cheenti aur Tiddi - Part 3",
        "text": "Baarish lagataar ho rahi thi. Tiddi thand se kaanp rahi thi aur use bahut bhook lagi thi. Woh cheenti ke chhote se ghar ke darwaze par pahunchi. Usne dheere se darwaza khatkhataya. Cheenti bahar aayi toh tiddi ne kaha, mujhe maaf kar do. Maine tumhari baat nahi maani. Mere paas khane ko kuch nahi hai. Kya tum meri madad kar sakti ho? Cheenti ne tiddi ki baat dhyan se suni aur use andar bula liya."
    },
    {
        "title": "Cheenti aur Tiddi - Part 4",
        "text": "Cheenti ne tiddi ko garam khana diya aur use aaram karne ki jagah di. Tiddi ko apni galti samajh aa gayi. Usne wada kiya ki ab woh bhi mehnat karegi aur mushkil samay ke liye taiyari karegi. Agli subah dono ne milkar khana jama kiya aur jungle ko saaf kiya. Ab dono achhe dost ban gaye the. Tiddi ne seekha ki sirf aaj ke maze ke baare mein nahi, kal ki taiyari ke baare mein bhi sochna chahiye. Kahani ki seekh: samay par mehnat karna zaroori hai."
    }
]


BLENDER_SCRIPT = r'''
import bpy
import math
import os

part = __PART__
frames = __FRAMES__
fps = 12

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

def material(name, color, roughness=0.8):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.roughness = roughness
    return m

GREEN = material("Leaf Green", (0.12, 0.48, 0.12))
DARK_GREEN = material("Dark Green", (0.04, 0.25, 0.08))
RED = material("Ant Red", (0.75, 0.12, 0.08))
DARK_RED = material("Ant Dark", (0.35, 0.04, 0.03))
YELLOW = material("Grasshopper Yellow", (0.65, 0.8, 0.12))
WOOD = material("Tree Brown", (0.28, 0.12, 0.05))
GROUND = material("Ground", (0.18, 0.38, 0.12))
WHITE = material("Eye White", (1, 1, 1))
BLACK = material("Eye Black", (0.01, 0.01, 0.01))
BLUE = material("Rain Blue", (0.15, 0.35, 0.7))
ORANGE = material("Sun Orange", (1, 0.55, 0.08))

def uv(name, loc, scale, mat, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16, ring_count=12, location=loc
    )
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o

def cylinder(name, loc, radius, depth, mat, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=12, radius=radius, depth=depth, location=loc
    )
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o

def cone(name, loc, radius, depth, mat):
    bpy.ops.mesh.primitive_cone_add(
        vertices=12, radius1=radius, radius2=0, depth=depth,
        location=loc
    )
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    return o

def make_tree(x, y, size=1):
    cylinder("Tree trunk", (x, y, 1.2*size),
             0.22*size, 2.4*size, WOOD)
    uv("Tree leaves", (x, y, 2.7*size),
       (1.0*size, 0.8*size, 1.2*size), GREEN)
    uv("Tree leaves top", (x, y, 3.5*size),
       (0.7*size, 0.65*size, 0.8*size), DARK_GREEN)

def make_character(name, x, mat, ant=False):
    root = bpy.data.objects.new(name + " movement", None)
    bpy.context.collection.objects.link(root)
    root.location = (x, 0, 0)

    if ant:
        uv("Ant body", (0, 0, 1.0), (0.48, 0.35, 0.38), RED, root)
        uv("Ant middle", (0.48, 0, 1.12), (0.25, 0.25, 0.25), DARK_RED, root)
        uv("Ant head", (0.82, 0, 1.42), (0.38, 0.32, 0.34), RED, root)
        for side in [-1, 1]:
            uv("Ant eye", (0.94, -0.27, 1.53 + side*0.08),
               (0.12, 0.08, 0.13), WHITE, root)
            uv("Ant pupil", (0.98, -0.34, 1.54 + side*0.08),
               (0.05, 0.035, 0.06), BLACK, root)
            cylinder("Ant leg", (0.25, side*0.3, 0.65),
                     0.045, 0.75, DARK_RED, root)
            cylinder("Ant leg", (0.65, side*0.3, 0.65),
                     0.045, 0.75, DARK_RED, root)
        for side in [-1, 1]:
            cylinder("Ant antenna", (0.9, side*0.12, 1.88),
                     0.025, 0.55, DARK_RED, root)
    else:
        uv("Grasshopper body", (0, 0, 1.15),
           (0.55, 0.3, 0.32), YELLOW, root)
        uv("Grasshopper head", (0.5, 0, 1.45),
           (0.34, 0.3, 0.35), GREEN, root)
        for side in [-1, 1]:
            uv("Grasshopper eye", (0.62, -0.25, 1.55+side*0.07),
               (0.12, 0.08, 0.13), WHITE, root)
            uv("Grasshopper pupil", (0.66, -0.31, 1.56+side*0.07),
               (0.05, 0.035, 0.06), BLACK, root)
            cylinder("Grasshopper leg", (-0.1, side*0.25, 0.65),
                     0.06, 0.9, GREEN, root)

    return root

# Ground and forest
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
bpy.context.object.data.materials.append(GROUND)

make_tree(-5, 2, 1.3)
make_tree(-2.8, 3, 0.9)
make_tree(3.4, 2.8, 1.2)
make_tree(5.5, 1.5, 1.0)

# Small mushrooms
for x in [-2, 2.4, 4.5]:
    cylinder("Mushroom stem", (x, -0.5, 0.25),
             0.12, 0.5, WHITE)
    uv("Mushroom cap", (x, -0.5, 0.53),
       (0.28, 0.25, 0.13), RED)

# Characters
ant = make_character("Ant", -3.5, RED, True)
grasshopper = make_character("Grasshopper", 2.8, GREEN, False)

# Food pieces
for i in range(6):
    uv("Food berry", (-2.8 + i*0.18, -0.7, 0.25),
       (0.12, 0.12, 0.12), ORANGE)

# Small house
cylinder("House base", (4, -0.4, 0.7), 0.9, 1.4, WOOD)
cone("House roof", (4, -0.4, 1.9), 1.25, 1.2, RED)

# Sun and weather
sun = uv("Sun", (-4, 3, 7), (0.9, 0.9, 0.9), ORANGE)

if part >= 2:
    for i in range(14):
        uv("Rain cloud", (-5 + i*0.75, 3, 6.0),
           (0.75, 0.55, 0.4), BLUE)

# Animate characters through the story
for frame, x in [(1, -3.5), (frames//3, -1.4),
                 (frames*2//3, 1.0), (frames, 2.5)]:
    ant.location.x = x
    ant.keyframe_insert(data_path="location", frame=frame)

for frame, x in [(1, 2.8), (frames//3, 2.1),
                 (frames*2//3, 0.8), (frames, -1.2)]:
    grasshopper.location.x = x
    grasshopper.keyframe_insert(data_path="location", frame=frame)

# Jumping motion for the grasshopper
for frame in range(1, frames, 36):
    grasshopper.location.z = 0.35
    grasshopper.keyframe_insert(data_path="location", frame=frame)
    grasshopper.location.z = 0
    grasshopper.keyframe_insert(data_path="location", frame=min(frame+18, frames))

# Camera
bpy.ops.object.camera_add(location=(0, -16, 7))
camera = bpy.context.object
camera.data.type = "ORTHO"
camera.data.ortho_scale = 11
direction = mathutils.Vector((0, 0, 2.6)) - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
bpy.context.scene.camera = camera

# Lighting
bpy.ops.object.light_add(type="AREA", location=(-4, -7, 10))
light = bpy.context.object
light.data.energy = 1500
light.data.shape = "DISK"
light.data.size = 8

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
scene.render.resolution_x = 360
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.fps = fps
scene.frame_start = 1
scene.frame_end = frames
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.filepath = "__VIDEO__"
scene.render.film_transparent = False

scene.world.color = (0.18, 0.18, 0.18)
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"

# Smooth animation
for obj in bpy.data.objects:
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for key in fc.keyframe_points:
                key.interpolation = "BEZIER"

bpy.ops.render.render(animation=True)
'''

async def make_voice(text, path):
    tts = edge_tts.Communicate(text, VOICE, rate="+5%")
    await tts.save(str(path))

def run(command):
    subprocess.run(command, check=True)

def create_episode(index, story):
    print("Creating:", story["title"])

    audio = OUT / f"voice_{index:02d}.mp3"
    video = OUT / f"silent_{index:02d}.mp4"
    final = OUT / f"episode_{index:02d}.mp4"
    script = ROOT / f"scene_{index:02d}.py"

    asyncio.run(make_voice(story["text"], audio))

    # 55-second animation at 12 FPS
    frames = FPS * 55
    blender_code = (
        BLENDER_SCRIPT
        .replace("__PART__", str(index))
        .replace("__FRAMES__", str(frames))
        .replace("__VIDEO__", str(video))
    )
    script.write_text(blender_code, encoding="utf-8")

    run([
        "blender", "-b", "--python", str(script)
    ])

    run([
        "ffmpeg", "-y",
        "-i", str(video),
        "-i", str(audio),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        "-movflags", "+faststart",
        str(final)
    ])

    video.unlink(missing_ok=True)
    audio.unlink(missing_ok=True)
    script.unlink(missing_ok=True)
    print("Finished:", final)

def main():
    for index, story in enumerate(STORIES, start=1):
        create_episode(index, story)

    print("All 4 cartoon episodes generated!")

if __name__ == "__main__":
    main()
