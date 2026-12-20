import asyncio
import math
import os
import shutil
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import edge_tts

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
FRAMES = OUT / "frames"

W, H = 720, 1280
FPS = 12
VOICE = "hi-IN-MadhurNeural"

STORY = (
    "Ek hare bhare jungle mein ek mehnati cheenti rehti thi. "
    "Woh roz apne liye khana jama karti thi. "
    "Ek tiddi din bhar gaati aur masti karti thi. "
    "Cheenti ne use samjhaya, lekin tiddi nahi maani. "
    "Phir ek din jungle mein tez baarish shuru ho gayi. "
    "Tiddi ko ab apni galti ka ehsaas hua."
)

SCENES = [
    "Ek jungle mein rehti thi ek mehnati cheenti",
    "Cheenti roz apne liye khana jama karti",
    "Tiddi gaati aur masti karti rehti",
    "Phir jungle mein tez baarish shuru hui",
    "Tiddi ko apni galti ka ehsaas hua"
]

def run(args):
    subprocess.run(args, check=True, cwd=ROOT)

def get_font(size, bold=False):
    paths = [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"
        if bold else
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]
    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

FONT = get_font(35, True)
SMALL = get_font(25, True)

def background(frame, rainy=False):
    img = Image.new("RGB", (W, H))
    pix = img.load()

    for y in range(H):
        t = y / H
        if rainy:
            c = (
                int(28 + 20*t),
                int(55 + 25*t),
                int(90 + 20*t)
            )
        else:
            c = (
                int(75 - 25*t),
                int(155 - 40*t),
                int(205 - 35*t)
            )
        for x in range(W):
            pix[x, y] = c

    d = ImageDraw.Draw(img)

    # Sun
    if not rainy:
        d.ellipse((530, 100, 640, 210), fill=(255, 210, 90))

    # Forest trees
    for x, height in [(45, 360), (160, 440), (550, 400), (660, 350)]:
        d.rectangle(
            (x-18, H-height, x+18, H-180),
            fill=(95, 60, 35)
        )
        for ox, oy, r in [(0,0,90),(-35,40,65),(40,45,70)]:
            cy = H-height+oy
            d.ellipse(
                (x+ox-r, cy-r, x+ox+r, cy+r),
                fill=(25, 105, 50)
            )

    d.rectangle((0, H-220, W, H), fill=(45, 105, 48))

    # Grass details
    for x in range(0, W, 28):
        d.line(
            (x, H-215, x-8, H-235),
            fill=(95, 160, 65),
            width=4
        )

    if rainy:
        for i in range(75):
            x = (i*97 + frame*13) % W
            y = (i*53 + frame*29) % H
            d.line((x,y,x-10,y+28), fill=(165,205,235), width=3)

    return img

def draw_ant(d, x, y, step):
    # Animated walking legs
    swing = math.sin(step * 0.5) * 13

    for side in [-1, 1]:
        for i in range(3):
            lx = x - 15 + i*18
            d.line(
                (lx, y+15, lx-18+side*swing, y+52),
                fill=(80, 30, 20), width=7
            )
            d.line(
                (lx-18+side*swing, y+52,
                 lx-28+side*swing, y+75),
                fill=(80, 30, 20), width=6
            )

    # Body
    d.ellipse((x-65,y-5,x-5,y+55), fill=(145,55,35))
    d.ellipse((x-15,y+5,x+22,y+45), fill=(120,40,25))
    d.ellipse((x+10,y-10,x+70,y+50), fill=(155,65,40))

    # Eyes
    d.ellipse((x+43,y+1,x+54,y+13), fill="white")
    d.ellipse((x+47,y+3,x+52,y+10), fill="black")

    # Antennae
    d.line((x+35,y-7,x+25,y-38), fill=(60,30,20), width=5)
    d.line((x+48,y-8,x+55,y-38), fill=(60,30,20), width=5)

def draw_hopper(d, x, y, step):
    jump = abs(math.sin(step*0.15))*24

    y -= int(jump)

    # Legs
    d.line((x-30,y+20,x-75,y+65), fill=(25,80,20), width=10)
    d.line((x-75,y+65,x-5,y+90), fill=(25,80,20), width=7)
    d.line((x+10,y+20,x+40,y+75), fill=(25,80,20), width=8)

    # Body and head
    d.ellipse((x-65,y-10,x+45,y+45), fill=(75,175,55))
    d.ellipse((x+25,y-35,x+90,y+35), fill=(90,190,60))
    d.ellipse((x+58,y-25,x+73,y-9), fill="white")
    d.ellipse((x+64,y-22,x+71,y-11), fill="black")

    # Antennae
    d.line((x+55,y-32,x+45,y-70), fill=(35,100,25), width=4)
    d.line((x+72,y-32,x+88,y-68), fill=(35,100,25), width=4)

def draw_caption(img, text):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        (35, 75, W-35, 190),
        radius=24,
        fill=(10, 20, 25)
    )
    box = d.textbbox((0,0), text, font=SMALL)
    text_w = box[2]-box[0]
    d.text(
        ((W-text_w)//2, 112),
        text,
        font=SMALL,
        fill="white"
    )

def make_frame(frame, total):
    scene_duration = total / len(SCENES)
    scene = min(int(frame / scene_duration), len(SCENES)-1)
    local = frame - scene*scene_duration

    rainy = scene >= 3
    img = background(frame, rainy)
    d = ImageDraw.Draw(img)

    # Character positions change by scene
    ant_x = int(190 + 140*math.sin(local/scene_duration*math.pi))
    hopper_x = int(500 - 80*math.sin(local/scene_duration*math.pi))

    if scene == 0:
        draw_ant(d, ant_x, 920, frame)
        draw_hopper(d, hopper_x, 920, frame)
    elif scene == 1:
        draw_ant(d, ant_x, 920, frame)
        d.ellipse((ant_x-100, 1000, ant_x-55, 1040),
                  fill=(170,120,55))
    elif scene == 2:
        draw_ant(d, 170, 920, frame)
        draw_hopper(d, hopper_x, 920, frame)
    elif scene == 3:
        draw_ant(d, 190, 920, frame)
        draw_hopper(d, 500, 920, frame)
    else:
        draw_ant(d, 230, 920, frame)
        draw_hopper(d, 460, 920, frame)

    draw_caption(img, SCENES[scene])
    return img

async def make_voice():
    audio = OUT / "voice.mp3"
    tts = edge_tts.Communicate(STORY, VOICE)
    await tts.save(str(audio))
    if not audio.exists() or audio.stat().st_size < 1000:
        raise RuntimeError("Voice generation failed")
    return audio

def duration_seconds(ffprobe, audio):
    result = subprocess.run(
        [
            ffprobe, "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(audio)
        ],
        capture_output=True, text=True, check=True
    )
    return float(result.stdout.strip())

def main():
    OUT.mkdir(exist_ok=True)
    if FRAMES.exists():
        shutil.rmtree(FRAMES)
    FRAMES.mkdir(parents=True)

    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise RuntimeError("FFmpeg or FFprobe is missing")

    print("Generating Hindi voice...")
    audio = asyncio.run(make_voice())

    duration = duration_seconds(ffprobe, audio)
    total = max(1, math.ceil(duration * FPS))

    print("Rendering animated scenes:", total, "frames")

    for frame in range(total):
        img = make_frame(frame, total)
        img.save(FRAMES / f"frame_{frame:05d}.jpg", quality=88)

        if frame % 24 == 0:
            print("Rendered", frame, "/", total)

    video = OUT / "NOVA_CINEMATIC_SHORT.mp4"

    print("Creating final MP4...")
    subprocess.run(
        [
            ffmpeg, "-y",
            "-framerate", str(FPS),
            "-i", str(FRAMES / "frame_%05d.jpg"),
            "-i", str(audio),
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-crf", "25",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "128k",
            "-shortest",
            "-movflags", "+faststart",
            str(video)
        ],
        check=True
    )

    if not video.exists() or video.stat().st_size < 10000:
        raise RuntimeError("Final video was not generated")

    print("SUCCESS:", video)

if __name__ == "__main__":
    main()
