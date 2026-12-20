import asyncio
import random
import os
import math
import subprocess
import edge_tts

from PIL import Image, ImageDraw, ImageFont

W, H = 720, 1280
FPS = 24
VOICE = "hi-IN-MadhurNeural"

STORIES = [
    {
        "title": "ईमानदार लड़का",
        "lines": [
            "एक गांव में रोहन नाम का लड़का रहता था।",
            "एक दिन उसे रास्ते में पैसों से भरा बैग मिला।",
            "उसने बैग उसके असली मालिक को लौटा दिया।",
            "मालिक ने उसकी ईमानदारी की खूब तारीफ की।",
            "सीख: ईमानदारी सबसे बड़ी दौलत है।"
        ]
    },
    {
        "title": "जादुई पेड़",
        "lines": [
            "एक जंगल में एक छोटा सा पेड़ था।",
            "कोई भी उसे पानी नहीं देता था।",
            "एक बच्ची रोज उसे पानी देने लगी।",
            "कुछ दिनों बाद पेड़ पर सुंदर फल आ गए।",
            "सीख: छोटी कोशिश बड़ा बदलाव लाती है।"
        ]
    },
    {
        "title": "मेहनती चींटी",
        "lines": [
            "एक चींटी रोज मेहनत से खाना जमा करती थी।",
            "टिड्डा उसका मजाक उड़ाता था।",
            "फिर सर्दियों का मौसम आ गया।",
            "चींटी के पास खाने के लिए सब कुछ था।",
            "सीख: मेहनत कभी बेकार नहीं जाती।"
        ]
    }
]

def font(size):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"
    ]
    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def draw_scene(index, total):
    img = Image.new("RGB", (W, H), (22, 30, 65))
    d = ImageDraw.Draw(img)

    # Background
    d.rectangle((0, 900, W, H), fill=(35, 100, 70))
    d.ellipse((520, 100, 650, 230), fill=(255, 215, 100))

    # Clouds
    d.ellipse((80, 160, 220, 230), fill=(235, 240, 255))
    d.ellipse((150, 140, 290, 230), fill=(235, 240, 255))

    # Cartoon character
    bounce = int(12 * math.sin(index * 1.5))
    cx, cy = 360, 650 + bounce

    # Body
    d.rounded_rectangle(
        (cx-110, cy+100, cx+110, cy+390),
        radius=55, fill=(110, 90, 230)
    )

    # Head
    d.ellipse(
        (cx-125, cy-150, cx+125, cy+120),
        fill=(255, 190, 135), outline=(60, 40, 35), width=5
    )

    # Hair
    d.arc((cx-125, cy-170, cx+125, cy+50),
          180, 360, fill=(35, 25, 20), width=28)

    # Eyes
    d.ellipse((cx-65, cy-50, cx-25, cy-5), fill="white")
    d.ellipse((cx+25, cy-50, cx+65, cy-5), fill="white")
    d.ellipse((cx-48, cy-35, cx-30, cy-10), fill="black")
    d.ellipse((cx+42, cy-35, cx+60, cy-10), fill="black")

    # Smile
    d.arc((cx-45, cy+5, cx+45, cy+75),
          0, 180, fill=(100, 30, 30), width=6)

    # Story title
    d.rounded_rectangle((35, 45, 685, 125),
                        radius=25, fill=(90, 60, 180))
    d.text((65, 65), "HINDI CARTOON STORY",
           font=font(32), fill="white")

    return img

async def create_voice(text, filename):
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(filename)

def make_video():
    story = random.choice(STORIES)
    os.makedirs("output", exist_ok=True)

    audio_files = []
    clips = []

    for i, line in enumerate(story["lines"]):
        audio = f"output/audio_{i}.mp3"
        asyncio.run(create_voice(line, audio))
        audio_files.append(audio)

    with open("output/voice.txt", "w", encoding="utf-8") as f:
        f.write("file '" + os.path.abspath(audio_files[0]) + "'\n")
        for audio in audio_files[1:]:
            f.write("file '" + os.path.abspath(audio) + "'\n")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", "output/voice.txt", "-c:a", "libmp3lame",
        "output/voice.mp3"
    ], check=True)

    for i, line in enumerate(story["lines"]):
        img = draw_scene(i, len(story["lines"]))
        draw = ImageDraw.Draw(img)

        # Subtitle background
        draw.rounded_rectangle(
            (35, 1030, 685, 1200),
            radius=25, fill=(0, 0, 0)
        )

        # Hindi subtitle
        draw.text((65, 1080), line,
                  font=font(32), fill="white")

        img.save(f"output/frame_{i}.png")

    # Create a simple slideshow video
    with open("output/images.txt", "w", encoding="utf-8") as f:
        for i in range(len(story["lines"])):
            f.write(f"file '{os.path.abspath(f'output/frame_{i}.png')}'\n")
            f.write("duration 4\n")
        f.write(f"file '{os.path.abspath(f'output/frame_{len(story['lines'])-1}.png')}'\n")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", "output/images.txt",
        "-vf", f"fps={FPS},scale=720:1280,format=yuv420p",
        "-t", "20", "output/cartoon_short.mp4"
    ], check=True)

    print("Video created:", story["title"])

if __name__ == "__main__":
    make_video()
