import os
import random
import asyncio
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
            "एक दिन उसे पैसों से भरा बैग मिला।",
            "उसने बैग उसके असली मालिक को लौटा दिया।",
            "मालिक ने उसकी ईमानदारी की तारीफ की।",
            "सीख: ईमानदारी सबसे बड़ी दौलत है।"
        ]
    },
    {
        "title": "जादुई पेड़",
        "lines": [
            "एक जंगल में छोटा सा पेड़ था।",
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
            "चींटी के पास खाने के लिए खाना था।",
            "सीख: मेहनत कभी बेकार नहीं जाती।"
        ]
    }
]


def run_command(command):
    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print("COMMAND FAILED:")
        print(" ".join(command))
        print(result.stderr)
        raise RuntimeError("Video generation failed")

    return result


def get_font(size):
    paths = [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]

    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()


async def create_voice(text, filename):
    voice = edge_tts.Communicate(text, VOICE)
    await voice.save(filename)


def get_duration(filename):
    result = run_command([
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        filename
    ])

    return float(result.stdout.strip())


def draw_scene(title, line, index):
    img = Image.new("RGB", (W, H), (30, 40, 85))
    d = ImageDraw.Draw(img)

    # Background
    d.rectangle((0, 900, W, H), fill=(40, 125, 75))
    d.ellipse((520, 100, 650, 230), fill=(255, 215, 100))

    # Clouds
    d.ellipse((70, 170, 220, 240), fill="white")
    d.ellipse((140, 145, 280, 240), fill="white")

    # Character
    cx = 360
    cy = 620 + (index % 2) * 12

    # Body
    d.rounded_rectangle(
        (cx - 105, cy + 100, cx + 105, cy + 390),
        radius=55,
        fill=(115, 85, 225)
    )

    # Face
    d.ellipse(
        (cx - 125, cy - 150, cx + 125, cy + 120),
        fill=(255, 190, 135),
        outline=(55, 35, 30),
        width=5
    )

    # Hair
    d.arc(
        (cx - 125, cy - 170, cx + 125, cy + 65),
        180, 360,
        fill=(35, 25, 20),
        width=28
    )

    # Eyes
    d.ellipse((cx - 65, cy - 50, cx - 25, cy - 5), fill="white")
    d.ellipse((cx + 25, cy - 50, cx + 65, cy - 5), fill="white")
    d.ellipse((cx - 48, cy - 35, cx - 30, cy - 10), fill="black")
    d.ellipse((cx + 42, cy - 35, cx + 60, cy - 10), fill="black")

    # Smile
    d.arc(
        (cx - 45, cy + 5, cx + 45, cy + 75),
        0, 180,
        fill=(100, 30, 30),
        width=6
    )

    # Story title
    d.rounded_rectangle(
        (30, 40, 690, 125),
        radius=25,
        fill=(90, 60, 180)
    )
    d.text((55, 62), title, font=get_font(38), fill="white")

    # Subtitle background
    d.rounded_rectangle(
        (25, 1010, 695, 1220),
        radius=25,
        fill=(10, 10, 20)
    )

    # Subtitle wrapping
    words = line.split()
    lines = []
    current = ""

    for word in words:
        test = (current + " " + word).strip()

        if d.textbbox((0, 0), test, font=get_font(32))[2] < 600:
            current = test
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    y = 1060

    for subtitle in lines[:3]:
        d.text((55, y), subtitle, font=get_font(32), fill="white")
        y += 48

    return img


def make_video():
    os.makedirs("output", exist_ok=True)

    story = random.choice(STORIES)
    print("Selected story:", story["title"])

    audio_files = []
    durations = []

    # Generate Hindi narration
    for i, line in enumerate(story["lines"]):
        audio = f"output/audio_{i}.mp3"

        asyncio.run(create_voice(line, audio))

        audio_files.append(audio)
        durations.append(get_duration(audio))

    # Generate cartoon images
    for i, line in enumerate(story["lines"]):
        img = draw_scene(story["title"], line, i)
        img.save(f"output/frame_{i}.png")

    # Make individual video scenes
    scene_files = []

    for i, duration in enumerate(durations):
        scene = f"output/scene_{i}.mp4"
        frame = f"output/frame_{i}.png"

        run_command([
            "ffmpeg", "-y",
            "-loop", "1",
            "-framerate", str(FPS),
            "-i", frame,
            "-t", str(duration),
            "-vf", "scale=720:1280,format=yuv420p",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-r", str(FPS),
            "-an",
            scene
        ])

        scene_files.append(scene)

    # Join all video scenes
    with open("output/scenes.txt", "w", encoding="utf-8") as f:
        for scene in scene_files:
            path = os.path.abspath(scene)
            f.write(f"file '{path}'\n")

    run_command([
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", "output/scenes.txt",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-pix_fmt", "yuv420p",
        "-an",
        "output/video.mp4"
    ])

    # Join narration
    with open("output/audio.txt", "w", encoding="utf-8") as f:
        for audio in audio_files:
            path = os.path.abspath(audio)
            f.write(f"file '{path}'\n")

    run_command([
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", "output/audio.txt",
        "-c:a", "libmp3lame",
        "output/voice.mp3"
    ])

    # Add narration to video
    run_command([
        "ffmpeg", "-y",
        "-i", "output/video.mp4",
        "-i", "output/voice.mp3",
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        "-movflags", "+faststart",
        "output/cartoon_short.mp4"
    ])

    print("SUCCESS! Video created.")
    print("output/cartoon_short.mp4")


if __name__ == "__main__":
    make_video()
