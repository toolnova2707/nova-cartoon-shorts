import math
import os
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# =========================
# NOVA CINEMATIC SHORTS
# =========================

W, H = 720, 1280
FPS = 12

ROOT = Path(__file__).parent
OUT = ROOT / "output"
FRAMES = OUT / "frames"

OUT.mkdir(exist_ok=True)
FRAMES.mkdir(exist_ok=True)

VIDEO = OUT / "NOVA_CINEMATIC_SHORT.mp4"
VOICE = OUT / "voice.wav"

STORY = [
    "एक घने हरे जंगल में एक मेहनती चींटी रहती थी।",
    "वह हर दिन अपने लिए खाना इकट्ठा करती थी।",
    "वहीं पास में एक तिड्डा गाना गाता और मस्ती करता रहता था।",
    "वह चींटी को देखकर हँसता और कहता, इतना काम क्यों करती हो?",
    "चींटी ने कहा, आने वाले समय के लिए तैयारी करना जरूरी है।",
    "कुछ दिनों बाद जंगल में ठंडी हवाएँ चलने लगीं।",
    "तिड्डे को खाने के लिए कुछ भी नहीं मिला।",
    "वह भूखा और परेशान होकर चींटी के घर पहुँचा।",
    "चींटी ने उसे खाना दिया और समझाया कि मेहनत कभी बेकार नहीं जाती।",
    "उस दिन तिड्डे ने भी मेहनत और तैयारी करना सीख लिया।"
]

CAPTIONS = [
    "एक घने जंगल में...",
    "एक मेहनती चींटी रहती थी।",
    "वह रोज खाना जमा करती थी।",
    "लेकिन तिड्डा बस गाता रहता था!",
    "चींटी ने उसे समझाया...",
    "फिर मौसम बदल गया...",
    "तिड्डे के पास खाना नहीं था!",
    "वह चींटी के घर पहुँचा।",
    "चींटी ने उसकी मदद की।",
    "सीख: मेहनत कभी बेकार नहीं जाती!"
]


def run(command):
    subprocess.run(command, check=True)


def get_font(size):
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    ]

    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass

    return ImageFont.load_default()


FONT_TITLE = get_font(48)
FONT_CAPTION = get_font(34)
FONT_SMALL = get_font(25)


def make_voice():
    print("Generating Hindi narration...")

    engine = shutil.which("espeak-ng")

    if not engine:
        raise RuntimeError("espeak-ng is missing. Check workflow installation.")

    narration = " ".join(STORY)

    run([
        engine,
        "-v", "hi",
        "-s", "138",
        "-p", "48",
        "-a", "170",
        "-w", str(VOICE),
        narration
    ])

    if not VOICE.exists() or VOICE.stat().st_size < 1000:
        raise RuntimeError("Hindi voice file was not generated.")

    print("Hindi narration ready.")


def gradient_background():
    img = Image.new("RGB", (W, H))
    pixels = img.load()

    top = (25, 75, 105)
    bottom = (110, 160, 75)

    for y in range(H):
        t = y / H
        color = tuple(
            int(top[i] * (1 - t) + bottom[i] * t)
            for i in range(3)
        )
        for x in range(W):
            pixels[x, y] = color

    return img


def draw_tree(draw, x, y, scale=1):
    draw.rectangle(
        (x - 18 * scale, y, x + 18 * scale, y + 180 * scale),
        fill=(95, 55, 30)
    )

    for ox, oy, r in [
        (0, -35, 75),
        (-45, 5, 55),
        (45, 5, 55),
        (0, 35, 60)
    ]:
        draw.ellipse(
            (
                x + (ox-r) * scale,
                y + (oy-r) * scale,
                x + (ox+r) * scale,
                y + (oy+r) * scale
            ),
            fill=(30, 115, 48)
        )


def draw_ant(draw, x, y, step=0):
    # Legs
    swing = math.sin(step * 0.18) * 13

    for side in [-1, 1]:
        draw.line(
            (x - 12, y + 20, x - 35, y + 42 + swing * side),
            fill=(35, 20, 18), width=7
        )
        draw.line(
            (x + 10, y + 20, x + 35, y + 42 - swing * side),
            fill=(35, 20, 18), width=7
        )
        draw.line(
            (x, y + 20, x + side * 15, y + 48 + swing),
            fill=(35, 20, 18), width=7
        )

    # Body
    draw.ellipse((x - 45, y - 5, x - 5, y + 35), fill=(155, 45, 30))
    draw.ellipse((x - 8, y + 2, x + 25, y + 32), fill=(190, 55, 35))
    draw.ellipse((x + 18, y - 13, x + 55, y + 22), fill=(180, 45, 30))

    # Eyes
    draw.ellipse((x + 39, y - 5, x + 47, y + 3), fill="white")
    draw.ellipse((x + 43, y - 3, x + 47, y + 1), fill="black")

    # Antennae
    draw.line((x + 37, y - 12, x + 28, y - 35), fill=(40, 20, 15), width=4)
    draw.line((x + 45, y - 12, x + 51, y - 34), fill=(40, 20, 15), width=4)


def draw_grasshopper(draw, x, y, step=0):
    swing = math.sin(step * 0.16) * 12

    # Long legs
    draw.line(
        (x - 5, y + 20, x - 55, y + 70 + swing),
        fill=(30, 90, 35), width=9
    )
    draw.line(
        (x + 8, y + 20, x + 55, y + 65 - swing),
        fill=(30, 90, 35), width=9
    )

    # Body
    draw.ellipse((x - 35, y - 5, x + 38, y + 35), fill=(80, 190, 65))
    draw.ellipse((x + 15, y - 30, x + 58, y + 12), fill=(100, 210, 75))

    # Wing
    draw.ellipse((x - 15, y - 3, x + 35, y + 22), fill=(150, 220, 100))

    # Eye
    draw.ellipse((x + 42, y - 20, x + 51, y - 10), fill="white")
    draw.ellipse((x + 46, y - 18, x + 50, y - 12), fill="black")

    # Antennae
    draw.line((x + 40, y - 27, x + 22, y - 58), fill=(35, 90, 30), width=4)
    draw.line((x + 48, y - 27, x + 58, y - 55), fill=(35, 90, 30), width=4)


def draw_scene(index, frame):
    img = gradient_background()
    draw = ImageDraw.Draw(img)

    # Sun
    draw.ellipse((520, 90, 640, 210), fill=(255, 210, 90))

    # Background trees
    draw_tree(draw, 100, 410, 1.0)
    draw_tree(draw, 620, 390, 0.9)
    draw_tree(draw, 360, 450, 0.7)

    # Ground
    draw.rectangle((0, 870, W, H), fill=(65, 125, 45))

    # Grass
    for x in range(0, W, 35):
        draw.line((x, 900, x - 12, 870), fill=(35, 100, 35), width=5)

    # Small flowers
    for x in [80, 180, 520, 640]:
        draw.ellipse((x, 920, x + 18, 938), fill=(255, 220, 80))
        draw.ellipse((x + 5, 925, x + 13, 933), fill=(255, 120, 80))

    # Characters move according to scene
    ant_x = 180 + int(25 * math.sin(frame * 0.05))
    hopper_x = 510 + int(35 * math.sin(frame * 0.06))

    if index in [0, 1, 2, 3, 4]:
        draw_ant(draw, ant_x, 790, frame)

    if index in [2, 3, 4, 5, 6, 7, 8, 9]:
        draw_grasshopper(draw, hopper_x, 790, frame)

    if index >= 5:
        # Cold weather effect
        for i in range(18):
            sx = (i * 83 + frame * 3) % W
            sy = (i * 97 + frame * 5) % 820
            draw.ellipse((sx, sy, sx + 7, sy + 7), fill=(220, 240, 255))

        # Cooler sky overlay
        overlay = Image.new("RGBA", (W, H), (35, 65, 110, 35))
        img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
        draw = ImageDraw.Draw(img)

    # Scene-specific action
    if index == 7:
        draw.rounded_rectangle(
            (390, 650, 660, 860),
            radius=25,
            fill=(115, 70, 35),
            outline=(70, 40, 20),
            width=8
        )
        draw.rectangle((440, 710, 610, 860), fill=(70, 40, 25))

    # Title
    if index == 0:
        draw.text((35, 55), "CHEENTI AUR TIDDA", font=FONT_TITLE, fill="white",
                  stroke_width=3, stroke_fill=(20, 40, 20))

    # Caption panel
    caption = CAPTIONS[index]
    draw.rounded_rectangle(
        (25, 1040, 695, 1165),
        radius=25,
        fill=(10, 20, 30),
        outline=(255, 220, 100),
        width=3
    )

    box = draw.textbbox((0, 0), caption, font=FONT_CAPTION)
    text_width = box[2] - box[0]
    tx = max(35, (W - text_width) // 2)

    draw.text(
        (tx, 1075),
        caption,
        font=FONT_CAPTION,
        fill=(255, 245, 210),
        stroke_width=1,
        stroke_fill=(0, 0, 0)
    )

    # Small channel branding
    draw.text(
        (25, 1210),
        "NOVA TECH DAILYX 5",
        font=FONT_SMALL,
        fill=(255, 255, 255)
    )

    return img


def get_audio_duration():
    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(VOICE)
        ],
        capture_output=True,
        text=True,
        check=True
    )

    return max(10, float(result.stdout.strip()))


def make_frames(duration):
    print("Creating cinematic animated scenes...")

    total_frames = int(duration * FPS)

    for old in FRAMES.glob("*.jpg"):
        old.unlink()

    for frame in range(total_frames):
        progress = frame / max(1, total_frames)
        index = min(9, int(progress * 10))

        img = draw_scene(index, frame)

        # Gentle camera zoom
        zoom = 1.0 + 0.025 * math.sin(frame * 0.025)
        nw = int(W * zoom)
        nh = int(H * zoom)

        img = img.resize((nw, nh), Image.Resampling.LANCZOS)

        left = (nw - W) // 2
        top = (nh - H) // 2

        img = img.crop((left, top, left + W, top + H))

        img.save(
            FRAMES / f"frame_{frame:05d}.jpg",
            quality=88
        )

        if frame % 60 == 0:
            print(f"Rendered {frame}/{total_frames} frames")


def make_video():
    print("Combining animation and narration...")

    run([
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-start_number", "0",
        "-i", str(FRAMES / "frame_%05d.jpg"),
        "-i", str(VOICE),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-vf", "scale=720:1280,format=yuv420p",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "24",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        "-movflags", "+faststart",
        str(VIDEO)
    ])

    if not VIDEO.exists() or VIDEO.stat().st_size < 10000:
        raise RuntimeError("Final video was not created correctly.")

    print("VIDEO READY:", VIDEO)


def main():
    print("NOVA CINEMATIC SHORTS STARTED")

    make_voice()

    duration = get_audio_duration()
    print("Narration duration:", round(duration, 2), "seconds")

    make_frames(duration)
    make_video()

    print("SUCCESS! Download the video from GitHub Actions Artifacts.")


if __name__ == "__main__":
    main()
