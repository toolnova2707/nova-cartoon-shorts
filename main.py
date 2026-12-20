import os
import math
import subprocess
import random
from pathlib import Path

OUTPUT = Path("output")
OUTPUT.mkdir(exist_ok=True)

VIDEO = OUTPUT / "nova_cinematic_test.mp4"
SCENE = Path("scene.py")
RAW = OUTPUT / "silent.mp4"
AUDIO = OUTPUT / "voice.mp3"

def run(cmd):
    subprocess.run(cmd, check=True)

def make_scene():
    blender_code = r'''
import bpy, math
from mathutils import Vector

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 16
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_end = 576
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.filepath = "output/silent.mp4"

def material(name, color, rough=0.8):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.roughness=rough
    return m

green=material("Grass",(0.08,0.32,0.07))
dark=material("Ant",(0.12,0.035,0.02))
lime=material("Grasshopper",(0.25,0.65,0.08))
red=material("Flower",(0.9,0.12,0.2))
sky=material("Sky",(0.12,0.35,0.62))
brown=material("Soil",(0.18,0.09,0.035))
white=material("Eyes",(1,1,1))
black=material("Pupils",(0.01,0.01,0.01))

def ball(name, loc, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, location=loc)
    o=bpy.context.object
    o.name=name
    o.scale=scale
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o

def cube(name, loc, scale, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object
    o.name=name
    o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    return o

def cylinder(name, a, b, radius, mat):
    mid=(Vector(a)+Vector(b))/2
    d=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=radius, depth=d.length, location=mid)
    o=bpy.context.object
    o.rotation_mode='QUATERNION'
    o.rotation_quaternion=d.to_track_quat('Z','Y')
    o.data.materials.append(mat)
    return o

# World and floor
scene.world.color=(0.08,0.08,0.08)
cube("Earth",(0,0,-0.4),(30,30,0.8),brown)
cube("Grass",(0,0,0.05),(30,30,0.15),green)

# Background trees
for x in [-6,-4,4,6]:
    cylinder("Tree trunk",(x,5,0),(x,5,2.5),0.25,brown)
    ball("Tree top",(x,5,3),(1.3,1.2,1.5),green)

# Flowers
for x in [-4,3,5]:
    cylinder("Stem",(x,1,0),(x,1,0.9),0.06,green)
    ball("Flower",(x,1,1),(0.35,0.35,0.25),red)

def ant():
    parts=[]
    parts.append(ball("Ant body",(-1,0,1),(0.42,0.32,0.35),dark))
    parts.append(ball("Ant chest",(-0.45,0,1.1),(0.28,0.3,0.3),dark))
    parts.append(ball("Ant head",(0.05,0,1.2),(0.38,0.34,0.38),dark))
    for y in [-0.18,0.18]:
        ball("Eye",(0.25,y,1.38),(0.12,0.09,0.13),white)
        ball("Pupil",(0.31,y*1.25,1.39),(0.05,0.04,0.06),black)
    for y in [-1,1]:
        cylinder("Antenna",(0.05,y*0.2,1.5),(0.25,y*0.35,1.9),0.035,dark)
        for z in [0.9,1.1]:
            cylinder("Leg",(-0.5,y*0.18,z),(-0.8,y*0.45,z-0.3),0.045,dark)
            cylinder("Leg",(-0.8,y*0.45,z-0.3),(-1,y*0.5,z-0.45),0.04,dark)
    return parts

def hopper():
    ball("Hopper body",(1,0,1.4),(0.7,0.28,0.3),lime)
    ball("Hopper head",(1.65,0,1.55),(0.32,0.3,0.32),lime)
    for y in [-0.18,0.18]:
        ball("Hopper eye",(1.78,y,1.7),(0.1,0.08,0.12),white)
        ball("Pupil",(1.83,y*1.3,1.71),(0.04,0.03,0.05),black)
        cylinder("Long leg",(0.8,y,1.3),(0.4,y*2,0.35),0.07,lime)
        cylinder("Long leg",(0.4,y*2,0.35),(1.1,y*2,0.12),0.05,lime)
    cylinder("Antenna",(1.7,0,1.8),(1.85,0.1,2.2),0.025,lime)
    ball("Wing",(0.9,-0.28,1.65),(0.55,0.1,0.16),material("Wing",(0.55,0.8,0.25)))

ant()
hopper()

# Camera
bpy.ops.object.camera_add(location=(0,-12,5))
cam=bpy.context.object
scene.camera=cam
cam.data.lens=42

def look_at(obj, target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()

# Three cinematic camera shots
shots=[
    (1,190,(0,-12,5),(0,0,1)),
    (191,380,(-2,-8,3),(-0.5,0,1.2)),
    (381,576,(2,-7,3.5),(0.5,0,1.2))
]
for start,end,pos,target in shots:
    cam.location=pos
    look_at(cam,target)
    cam.keyframe_insert(data_path="location",frame=start)
    cam.keyframe_insert(data_path="rotation_euler",frame=start)
    cam.location=(pos[0]+0.4,pos[1]+0.3,pos[2]+0.1)
    look_at(cam,target)
    cam.keyframe_insert(data_path="location",frame=end)
    cam.keyframe_insert(data_path="rotation_euler",frame=end)

# Lighting
bpy.ops.object.light_add(type='AREA', location=(-4,-5,9))
light=bpy.context.object
light.data.energy=1500
light.data.shape='DISK'
light.data.size=7
look_at(light,(0,0,0))

scene.view_settings.view_transform='Standard'
scene.render.image_settings.color_mode='RGB'
scene.frame_set(1)
bpy.ops.render.render(animation=True)
'''
    SCENE.write_text(blender_code)

def main():
    make_scene()

    run(["blender", "-b", "--python", str(SCENE)])

    narration = (
        "Ek hare bhare jungle mein ek mehnati cheenti rehti thi. "
        "Woh roz apne liye khana jama karti thi. "
        "Ek din uski mulaqat ek masti karne wali tiddi se hui. "
        "Tiddi hanskar boli, itni mehnat kyun? "
        "Cheenti ne kaha, mushkil waqt kabhi bhi aa sakta hai!"
    )

    try:
        run([
            "edge-tts",
            "--voice", "hi-IN-MadhurNeural",
            "--text", narration,
            "--write-media", str(AUDIO)
        ])
    except Exception as e:
        raise RuntimeError("Hindi voice generate nahi hui: " + str(e))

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
    print("VIDEO READY:", VIDEO)

if __name__ == "__main__":
    main()
