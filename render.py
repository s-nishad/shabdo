"""Render the vertical lyric animation and its standalone audio track."""

import argparse
import subprocess
from functools import lru_cache
from math import cos, exp, pi, sin
from pathlib import Path
from random import Random

from PIL import Image

import music
from art import (
    BLUE,
    CREAM,
    GOLD,
    INK,
    RED,
    H,
    Pen,
    S,
    W,
    background,
    football,
    goal,
    lettering,
    player,
)
from lyrics import BAR, DURATION, LINES

FPS = 24
PAPER = background()
NET = goal()
COLORS = {"red": RED, "blue": BLUE, "both": GOLD}


def clamp(t):
    return max(0, min(1, t))


def ease(t):
    return clamp(t) ** 2 * (3 - 2 * clamp(t))


def scale(img, zoom):
    if zoom == 1:
        return img
    return img.resize(
        (round(img.width * zoom), round(img.height * zoom)), Image.Resampling.BILINEAR
    )


@lru_cache(None)
def card(text, answer, speaker):
    if not answer:
        return lettering(text, 95, 538, INK, 5, CREAM)
    label = lettering(text, 154, 565, COLORS[speaker], 7)
    p = Pen(label.width / S + 32, label.height / S + 42)
    x, y = p.img.width // 2 - label.width // 2, 17
    mask = label.getchannel("A")
    for dx, dy in [
        (0, -7),
        (0, 20),
        (-7, 6),
        (7, 6),
        (-5, 15),
        (5, 15),
        (-5, -5),
        (5, -5),
    ]:
        p.img.paste(CREAM, (x + dx, y + dy), mask)
    p.img.paste(INK, (x, y + 12), mask)
    p.img.alpha_composite(label, (x, y))
    return p.img.rotate(3, expand=True, resample=Image.Resampling.BICUBIC)


def pop(t):
    return 1 - 0.32 * exp(-t * 7) * cos(t * 10)


def titles(p, bar, beat):
    call, reply, at, first, second = LINES[bar]
    t = beat - at
    y = 325 - 88 * ease((t + 0.38) / 0.5)
    p.paste(scale(card(call, False, first), pop(beat)), 360, y)
    if t < 0:
        for x, d in [(252, 1), (360, -1), (468, 1)]:
            p.star(x, 460 + d * 8 * sin(beat * pi), 13, INK if d < 0 else RED)
        return
    label = card(reply, True, second)
    if label.width < 400 * S:
        for side in [-1, 1]:
            for k in [-1, 0, 1]:
                dx = 34 * sin(t * pi) * exp(-t)
                p.line(
                    [
                        (360 + side * (198 + dx), 414 + k * 38),
                        (360 + side * (246 + dx - abs(k) * 15), 414 + k * 69),
                    ],
                    INK,
                    8,
                )
    p.paste(scale(label, pop(t)), 360, 418 + 4 * sin(pi * t))


def ball_position(b):
    # x, centre height, scale. A pass to Boltu, then a misdirected kick.
    if b < 66:
        x = 360 + 34 * sin(pi * b / 4)
        return x, 1056 - 77 * abs(sin(pi * b / 2)), 0.79
    if b < 68:
        t = (b - 66) / 2
        return 394 - 96 * t, 1056 - 162 * sin(t * pi), 0.8
    if b < 76:
        return 298 + 15 * sin((b - 68) * pi / 4), 1056 - 23 * abs(sin(pi * b)), 0.8
    if b < 82:
        t = (b - 76) / 6
        height = (
            1056 - 163 * ease((t - 0.65) / 0.35) - abs(sin(t * 4 * pi)) * 94 * (1 - t)
        )
        return 298 + 360 * sin(t * pi) - 147 * t, height, 0.8 - 0.36 * t
    return (
        151 + 13 * sin((b - 82) * 6) * exp(82 - b),
        893 - 20 * abs(sin((b - 82) * 5)) * exp(82 - b),
        0.44,
    )


def frame(seconds):
    b = seconds * 4 / BAR
    bar = min(int(b / 4), len(LINES) - 1)
    beat = b - bar * 4
    _, _, at, first, second = LINES[bar]
    speaker = first if beat < at else second
    p = Pen(720, 1280)
    p.img.paste(PAPER)
    shift = ease((b - 76) / 4)
    p.paste(NET, 360 - 202 * shift, 836)
    x, y, size = ball_position(b)
    if b >= 81.9:
        p.paste(scale(football(12), size), x, y)
    for side in ("red", "blue"):
        red = side == "red"
        active = speaker in [side, "both"]
        bounce = abs(sin(pi * b)) * (23 if active else 6)
        dx = (171 + 134 * shift) if red else (549 + 13 * shift)
        dx += 5 * sin(b * pi * 0.5)
        pose = "normal"
        if (not red and 65.84 < b < 66.62) or (red and 75.85 < b < 76.68):
            pose = "kick"
        elif active and (bar in [5, 11, 16, 18] or bar >= 20 and not red):
            pose = "up"
        blink = (b + (1 if red else 0)) % 5.5 < 0.22
        mouth = "sing" if active and b % 1 < 0.65 else "smile"
        if bar == 5 or 80 < b < 83:
            mouth = "oops"
        if red and b >= 83:
            mouth = "sad" if not active or b % 1 > 0.52 else "oops"
        avatar = player(side, mouth, blink, pose)
        p.oval(dx, 1115, 115 - bounce, 18, "#1c916b")
        p.paste(avatar, dx, 900 - bounce)
        if active and not blink:
            sign = 1 if red else -1
            for j in range(3):
                ax = dx + sign * (70 + 29 * j)
                ay = 684 + 17 * j - bounce
                p.line([(ax, ay), (ax + sign * (10 + 9 * j), ay - 29 + 6 * j)], INK, 6)
    if b < 81.9:
        p.oval(
            x, 1119 - 184 * ease((b - 79.9) / 2.1), 47 * size + 4, 10 * size, "#167c62"
        )
        ball = scale(football(int((b * 72 if b < 78 else -b * 126) % 72)), size)
        p.paste(ball, x, y)
    titles(p, bar, beat)
    if 82 <= b < 87 or b >= 98:
        rng = Random(46)
        t = b - 82 if b < 87 else b - 98
        for _ in range(85):
            x0 = rng.uniform(-70, 790)
            y0 = rng.uniform(-1050, 200)
            color = rng.choice([RED, BLUE, GOLD, CREAM])
            y = y0 + 365 * t
            if 560 < y < 1270:
                x = x0 + 45 * sin(t * 4 + x0)
                p.line(
                    [(x, y), (x + 9 * cos(t * 5 + y0), y + 13 * sin(t * 4 + y0))],
                    color,
                    6,
                )
    return p.img.convert("RGB")


def render(folder):
    folder.mkdir(exist_ok=True, parents=True)
    wav = folder / "bol-de-poltu.wav"
    music.render(wav)
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(wav),
            "-b:a",
            "256k",
            str(folder / "bol-de-poltu.mp3"),
        ],
        check=True,
    )
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-i",
        str(wav),
        "-c:v",
        "libx264",
        "-crf",
        "17",
        "-preset",
        "veryfast",
        "-threads",
        "3",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        str(folder / "bol-de-poltu.mp4"),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as ff:
        for i in range(round(DURATION * FPS)):
            ff.stdin.write(frame(i / FPS).tobytes())
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError("ffmpeg could not encode the animation")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("output"))
    args = parser.parse_args()
    render(args.out)
