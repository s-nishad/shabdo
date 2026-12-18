"""Synthesize a short stereo backing track from the score, without samples."""

import wave
from math import tau

import numpy as np

from lyrics import BPM, DURATION, LINES

SR = 44100
BEAT = 60 / BPM
sin = np.sin
exp = np.exp
rng = np.random.default_rng(18)
mix = np.zeros((round(SR * DURATION), 2))


def time(length):
    return np.arange(round(SR * length)) / SR


def add(beat, sound, volume, pan=0):
    start = round(beat * BEAT * SR)
    part = mix[start : start + len(sound)]
    part += (volume * sound[: len(part), None]) * np.sqrt([1 - pan, 1 + pan])


def noise(t):
    return rng.normal(0, 1, t.size)


def drum(beat, high=False, volume=1):
    t = time(0.5)
    root = 197 if high else 68
    phase = tau * (root * t + (1 - exp(-t * 36)) * 2.6)
    skin = sin(phase) + 0.36 * sin(1.51 * phase) + 0.23 * sin(2.07 * phase)
    slap = noise(t) * exp(-t * 128)
    add(
        beat,
        skin * exp(-t * (17 if high else 10)) + 0.3 * slap,
        volume * (0.29 if high else 0.48),
        0.18 if high else -0.05,
    )


def clap(beat, volume=1):
    for i in range(4):
        t = time(0.23)
        sound = noise(t)
        sound = sound - np.roll(sound, 3)
        add(
            beat + 0.019 * i,
            sound * exp(-t * (23 if i == 3 else 134)),
            0.064 * volume,
            (-1) ** i * 0.45,
        )


def shake(beat, volume):
    t = time(0.12)
    sand = np.diff(noise(t), prepend=0)
    add(beat, sand * exp(-t * 46) * (1 - exp(-t * 620)), 0.038 * volume, -0.48)


def note(beat, midi, kind, volume, length=0.5, pan=0):
    t = time(length * BEAT + 0.22)
    hz = 440 * 2 ** ((midi - 69) / 12)
    p = tau * hz * t
    gate = exp(-42 * np.maximum(0, t - length * BEAT))
    if kind == "flute":
        p += 0.28 * sin(tau * 5.5 * t) * (1 - exp(-7 * t)) - 2.8 * (1 - exp(-96 * t))
        sound = sin(p) + 0.18 * sin(2 * p) + 0.085 * sin(3 * p) + 0.022 * noise(t)
        sound *= (1 - exp(-54 * t)) * (0.7 + 0.3 * exp(-8 * t)) * gate
    elif kind == "bass":
        sound = (sin(p) + 0.34 * sin(2 * p) + 0.14 * sin(3 * p)) * exp(-3 * t) * gate
    else:
        # Paired, slightly detuned strings; upper partials decay first.
        sound = sum(
            sin(p * h + 0.12 * h) * exp(-(3 + h * 2) * t) / h for h in range(1, 10)
        )
        sound += 0.65 * sin(p * 1.004) * exp(-6 * t)
        sound += 0.15 * noise(t) * exp(-100 * t)
        sound *= gate
    add(beat, sound * (1 - exp(-540 * t)), volume, pan)


def whistle(beat):
    t = time(0.52)
    p = tau * 1660 * t + 7 * sin(23 * t) + 0.65 * sin(114 * t)
    add(beat, (sin(p) + 0.38 * sin(p * 1.05)) * np.sin(np.pi * t / 0.52) ** 2, 0.063)


def cheer(beat):
    t = time(2.5)
    for side in (-0.68, 0.68):
        crowd = np.zeros_like(t)
        for _ in range(48):
            hz = rng.uniform(230, 610)
            p = tau * hz * (t - rng.uniform(0.015, 0.05) * np.cos(3 * t)) + rng.uniform(
                0, 6
            )
            crowd += sin(p) + 0.36 * sin(2 * p) + 0.5 * noise(t)
        add(beat, crowd * (1 - exp(-11 * t)) * exp(-1.5 * t), 0.018, side)


# D major pentatonic. The answering phrase echoes the first two notes.
scale = [62, 64, 66, 69, 71, 74, 76, 78, 81]
motifs = [
    [
        (0, 3, 0.65),
        (0.75, 4, 0.25),
        (1, 5, 0.6),
        (2, 5, 0.35),
        (2.5, 4, 0.35),
        (3, 3, 0.75),
    ],
    [(0, 2, 0.45), (0.5, 1, 0.34), (1, 0, 0.75), (2, 3, 1.25)],
    [
        (0, 2, 0.4),
        (0.5, 3, 0.38),
        (1, 4, 0.8),
        (2, 5, 0.4),
        (2.5, 6, 0.35),
        (3, 7, 0.78),
    ],
    [
        (0, 5, 0.7),
        (0.75, 4, 0.25),
        (1, 3, 0.52),
        (2, 2, 0.4),
        (2.5, 1, 0.35),
        (3, 0, 0.94),
    ],
]
chords = {
    "D": (38, [62, 66, 69]),
    "G": (43, [59, 62, 67]),
    "A": (45, [61, 64, 69]),
    "B": (47, [59, 62, 66]),
}
progression = "DADDGADBGADADBGADGDADDGAD"


def score():
    for bar, (_, _, answer, _, _) in enumerate(LINES):
        b = bar * 4
        root, chord = chords[progression[bar]]
        hook = 12 <= bar <= 19
        if bar == 20:
            drum(b)
            whistle(b + 1.75)
            cheer(b + 2)
            for i in range(3):
                note(b + 2 + 0.22 * i, [69, 74, 78][i], "flute", 0.15, 1.5)
            continue
        if bar == 24:
            drum(b)
            for i, m in enumerate([62, 66, 69, 74]):
                note(b + 2 + i * 0.25, m, "pluck", 0.18, 1.2)
            for dt in (2, 2.75, 4):
                drum(b + dt)
                clap(b + dt)
            note(b + 4, 38, "bass", 0.35, 1)
            note(b + 4, 74, "flute", 0.18, 1)
            continue
        for dt in [0, 1.55, 2, 3.55] if hook else [0, 2]:
            drum(b + dt, volume=1 if dt % 1 == 0 else 0.6)
            note(b + dt, root + (7 if dt % 1 else 0), "bass", 0.26, 0.72)
        for dt in [1, 3]:
            clap(b + dt, 0.95 if bar > 1 else 0.45)
            drum(b + dt, True)
        for dt in [0.55, 2.55, 3.78] if hook else [2.55]:
            drum(b + dt, True, 0.53)
        for dt in range(8):
            shake(b + dt * 0.5 + 0.035 * (dt % 2), 1 if dt % 2 else 0.5)
        for dt in [0.55, 1.55, 2.55, 3.55]:
            for i, m in enumerate(chord):
                note(b + dt + 0.018 * i, m, "pluck", 0.056, 0.35, -0.4)
        if hook or bar in (0, 5, 11):
            for dt, degree, length in motifs[bar % 4]:
                note(b + dt, scale[degree], "flute", 0.136, length, 0.18)
        else:
            for dt, degree in [(0, 2), (0.55, 3), (1, 4)]:
                note(b + dt, scale[degree], "pluck", 0.098, 0.4, 0.42)
            for dt, degree in [
                (0, 5 if bar % 2 else 4),
                (0.5, 3),
                (1, 2 if bar % 2 else 0),
            ]:
                note(b + answer + dt, scale[degree], "flute", 0.143, 0.44, 0.24)
        if bar in (5, 11, 16, 19, 23):
            for i in range(4):
                drum(b + 3 + i * 0.25, i % 2 == 1, 0.62 + i * 0.11)
    whistle(4 * 11 + 2.8)


def render(path):
    score()
    for delay, gain in [(0.13, 0.06), (0.375, 0.097), (0.75, 0.05)]:
        n = round(delay * SR)
        mix[n:] += gain * mix[:-n, ::-1]
    audio = np.tanh(1.42 * mix) * 0.81
    audio[-SR // 3 :] *= np.linspace(1, 0, SR // 3)[:, None]
    with wave.open(str(path), "wb") as wav:
        wav.setparams((2, 2, SR, 0, "NONE", ""))
        wav.writeframes((audio * 32767).astype("<i2").tobytes())
