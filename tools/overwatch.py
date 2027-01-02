"""Offline Overwatch experiment. Requires ffmpeg, numpy and opencv-python-headless.

Finds the player's eliminations, assists and deaths, and how a match ended, from the picture alone.
`clip/overwatch.blood` does the same in Phial: keep the numbers in both alike.
"""

import argparse
import csv
import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np

# With four a second a notice that shows shortly was found or not by chance.
FPS = 8

# Where the notices are, and where the result is said, in a picture 720 high.
NOTICES = (480, 610, 440, 840)
RESULT = (240, 440, 400, 880)
# The bars of a kill cam: nearly black from side to side, above and below.
ABOVE = (3, 8, 40, 980)
BELOW = (712, 717, 40, 1240)
SIDE = 21

# The signs in front of a notice, drawn by hand from plain shapes: how bright each place is, 0 to f.
SKULL = """
000000000000000000000 000000000000000000000 000000000000000000000
000221000000000132000 001474333333333573100 00027acdddddddca61000
00003befffffffeb30000 00003cfffffffffc30000 00014dfffffffffd51000
00016deefffffeed61000 00017dc9cefec9cd71000 00015cd87dfd77cc51000
000027ddceeecdd820000 000015dffeceffd510000 000028cefecefec620000
0002787befefeb8851000 00277325cfffc52584100 002631016cdc720145100
000100001333100011000 000000000000000000000 000000000000000000000
"""
HALF_SKULL = """
000000000000000000000 000000000000000000000 000000001100000000000
000000003b62100000000 000000137eeea30000000 000014678efffd5000000
000147779effffd300000 000377779effffe600000 000477779efffde810000
000375779effb8e710000 000164469efc6be500000 000057569efedfd200000
000026779effffa100000 000004779effec4000000 000001679eff920000000
000000268efe400000000 000000027eeb100000000 000000003aa2000000000
000000000210000000000 000000000000000000000 000000000000000000000
"""
WARNING = """
fffffffffffffffffffff fffffffffffffffffffff fffffffffffffffffffff
fffffffffedffffffffff ffffffffeb8dfffffffff ffffffffd63aeffffffff
fffffffe9226dffffffff fffffffc5265aefffffff ffffffe922a55cfffffff
ffffffc412a429effffff fffffe82029414cffffff fffffc400283028efffff
ffffd7100142004cfffff ffffb30002730017effff fffd710001630003bffff
fffb4211123211138efff fffc988888888888aefff fffeeeeeeeeeeeeeeffff
fffffffffffffffffffff fffffffffffffffffffff fffffffffffffffffffff
"""


def sign(text):
    return np.array([[int(c, 16) * 17 for c in row] for row in text.split()], np.uint8)


SIGNS = {"kill": sign(SKULL), "assist": sign(HALF_SKULL), "death": sign(WARNING)}
# How far from the left a sign can begin. A notice is centred, so this is how long its words are.
SPAN = {"kill": (95, 186), "assist": (80, 175), "death": (55, 135)}
ALIKE = 0.8
TOP = 18
# In how many looks a notice counts. In two or three that follow each other the scenery can look like one by chance.
TIMES = 4


def frames(path):
    # Normalize by height, retaining the middle of wide displays. Use timestamps
    # rather than frame numbers so dropped capture frames don't shift the marks.
    command = [
        "ffmpeg",
        "-nostdin",
        "-loglevel",
        "error",
        "-threads",
        "4",
        "-i",
        str(path),
        "-an",
        "-vf",
        f"fps={FPS},scale=-2:720:flags=area,crop=1280:720",
        "-pix_fmt",
        "bgr24",
        "-f",
        "rawvideo",
        "-",
    ]
    with subprocess.Popen(command, stdout=subprocess.PIPE) as process:
        while data := process.stdout.read(720 * 1280 * 3):
            yield np.frombuffer(data, np.uint8).reshape(720, 1280, 3)
        if process.wait():
            raise RuntimeError("ffmpeg could not decode the recording")


def cut(frame, place):
    top, bottom, left, right = place
    return frame[top:bottom, left:right]


def candidates(gray):
    """Where a sign may be: cheap to ask, and true of few places."""
    g = gray.astype(int)
    h, w = g.shape[0] - SIDE + 1, g.shape[1] - SIDE + 1
    wide = np.pad(g, 2, mode="edge")
    at = lambda y, x: wide[2 + y : 2 + y + h, 2 + x : 2 + x + w]
    pill = at(10, -2)
    even = abs(at(4, -2) - at(16, -2)) <= 40
    return even & (abs(at(8, 10) - pill) >= 40), even & (pill >= 130) & (pill - at(16, 10) >= 40)


def notices(crop):
    """The notices in the crop: kind, place, the shape of the words and whether a number is behind them."""
    gray = cv.cvtColor(crop, cv.COLOR_BGR2GRAY)
    marked, dark = candidates(gray)
    score = np.full(marked.shape, -1.0, np.float32)
    kind = np.zeros(marked.shape, np.uint8)
    for index, (name, mask) in enumerate(SIGNS.items()):
        # On a light colour the game writes dark, so a sign may be the other way round.
        alike = cv.matchTemplate(gray, mask, cv.TM_CCOEFF_NORMED)
        alike = np.where(dark, alike, -1) if name == "death" else np.where(marked, abs(alike), -1)
        left, right = SPAN[name]
        alike[:, :left] = alike[:, right:] = -1
        alike[:TOP] = -1
        kind[alike > score] = index
        score = np.maximum(score, alike)
    found = []
    while True:
        _, best, _, (x, y) = cv.minMaxLoc(score)
        if best < ALIKE:
            return found
        name = list(SIGNS)[kind[y, x]]
        score[max(0, y - 9) : y + 10, max(0, x - 9) : x + 10] = -1
        line = read(crop, gray, name, x, y)
        if line is not None:
            found.append((name, x, y, *line))


def read(crop, gray, kind, x, y):
    """The shape of a notice's words, when they are those of this kind."""
    width = gray.shape[1]
    left = crop[y + 2 : y + 19, x - 3 : x + 1].reshape(-1, 3).mean(0)
    right = crop[y + 2 : y + 19, width - 1 - x : width + 3 - x].reshape(-1, 3).mean(0)
    apart = abs(left - right).max()
    pill = float(left @ [0.114, 0.587, 0.299])
    band = gray[y + 5 : y + 16, x + SIDE : width - x]
    if kind == "death":
        if left.min() < 140 or right.min() < 140 or apart > 45:
            return None
        ink = band < pill - 70
    else:
        face = float(gray[y + 6 : y + 10, x + 9 : x + 13].mean())
        if abs(face - pill) < 50 or apart > 90:
            return None
        ink = band > (face + pill) / 2 if face > pill else band < (face + pill) / 2
    ink = ink.sum(0).astype(int)
    used = np.flatnonzero(ink)
    if len(used) < 12:
        return None
    # A notice is centred: its words end as far from the middle as its sign begins.
    if abs(used[-1] - (width - 26 - 2 * x)) > 4:
        return None
    gaps = [(int(a) + 1, int(b - a) - 1) for a, b in zip(used, used[1:]) if b - a > 3]
    wide = [i for i, (_, size) in enumerate(gaps) if size >= 9]
    if kind == "death":
        fits = len(gaps) >= 2 and not wide
    elif len(wide) > 1:
        fits = False
    else:
        # Behind a wide gap is the share of the damage, when the player has that on. "ELIMINATED SOMEBODY'S MECH" is
        # longer than any name. How many gaps there are says nothing: a 1 in a name makes some of its own.
        length = (gaps[wide[0]][0] if wide else int(used[-1]) + 1) - int(used[0])
        small = gaps[: wide[0]] if wide else gaps
        fits = length <= 115 if kind == "kill" else 1 <= len(small) and length <= 150
    return (ink[used[0] : used[-1] + 1], bool(wide)) if fits else None


def barred(above, below):
    """Whether this is a kill cam: somebody else's view, with their notices."""
    blocks = np.array_split(above.max(2), 3, axis=1) + np.array_split(below.max(2), 4, axis=1)
    return max(float(b.mean()) for b in blocks) < 36


def same(a, b):
    """Whether two notices have the same words, a few columns to either side. How much ink there is says nothing: it
    changes with what is behind the letters."""
    best = -1.0
    for shift in range(-2, 3):
        p, q = (a[shift:], b) if shift >= 0 else (a, b[-shift:])
        n = max(len(p), len(q))
        p, q = (np.pad(v, (0, n - len(v))).astype(np.float64) for v in (p, q))
        p, q = p - p.mean(), q - q.mean()
        best = max(best, float(p @ q) / max(1e-6, float(np.sqrt((p @ p) * (q @ q)))))
    return best


# ---- The result ---------------------------------------------------------------------------------

# Slanted, narrow capitals: how wide each is, and its strokes in a box of 1 by 1.
LETTERS = {
    "V": (8.0, [(0, 0, 0.42, 1), (0.42, 1, 1, 0)]),
    "I": (5.6, [(0.5, 0, 0.5, 1)]),
    "C": (7.25, [(1, 0.3, 1, 0.12), (1, 0.12, 0.8, 0), (0.8, 0, 0.2, 0), (0.2, 0, 0, 0.12), (0, 0.12, 0, 0.88), (0, 0.88, 0.2, 1), (0.2, 1, 0.8, 1), (0.8, 1, 1, 0.88), (1, 0.88, 1, 0.7)]),
    "T": (9.5, [(0, 0, 1, 0), (0.5, 0, 0.5, 1)]),
    "O": (9.5, [(0.2, 0, 0.8, 0), (0.8, 0, 1, 0.12), (1, 0.12, 1, 0.88), (1, 0.88, 0.8, 1), (0.8, 1, 0.2, 1), (0.2, 1, 0, 0.88), (0, 0.88, 0, 0.12), (0, 0.12, 0.2, 0)]),
    "R": (9.5, [(0, 1, 0, 0), (0, 0, 0.8, 0), (0.8, 0, 1, 0.12), (1, 0.12, 1, 0.42), (1, 0.42, 0.8, 0.54), (0.8, 0.54, 0, 0.54), (0.5, 0.54, 1, 1)]),
    "Y": (9.75, [(0, 0, 0.5, 0.55), (0.5, 0.55, 1, 0), (0.5, 0.55, 0.5, 1)]),
    "!": (3.0, [(0.5, 0, 0.5, 0.66), (0.5, 0.9, 0.5, 1)]),
    "D": (9.5, [(0, 0, 0.75, 0), (0.75, 0, 1, 0.14), (1, 0.14, 1, 0.86), (1, 0.86, 0.75, 1), (0.75, 1, 0, 1), (0, 1, 0, 0)]),
    "E": (7.0, [(1, 0, 0, 0), (0, 0, 0, 1), (0, 1, 1, 1), (0, 0.5, 0.85, 0.5)]),
    "F": (7.0, [(1, 0, 0, 0), (0, 0, 0, 1), (0, 0.5, 0.85, 0.5)]),
    "A": (9.5, [(0, 1, 0.5, 0), (0.5, 0, 1, 1), (0.2, 0.7, 0.8, 0.7)]),
}
LINE = {"gap": 3.1, "thick": 3.9, "slant": 5.25}
TALL = 25.0
SIZES = (0.9, 0.94, 0.98, 1.02, 1.06)


def drawn(text, size):
    """A word as the game writes it, at a quarter of 720p: by how far each place is from a stroke."""
    gap, thick, slant = LINE["gap"], LINE["thick"], LINE["slant"]
    wide = 4 + thick + sum(LETTERS[c][0] for c in text) + gap * (len(text) - 1) + slant
    w, h = int(wide * size + 0.5), int((TALL + 2) * size + 0.5)
    xs, ys = np.meshgrid(np.arange(w) + 0.5, np.arange(h) + 0.5)
    near = np.full((h, w), 99.0)
    x = 2 + thick / 2
    for c in text:
        across, strokes = LETTERS[c]
        for u0, v0, u1, v1 in strokes:
            ax, bx = ((x + u * across + slant * (1 - v)) * size for u, v in ((u0, v0), (u1, v1)))
            ay, by = ((1 + thick / 2 + v * (TALL - thick)) * size for v in (v0, v1))
            dx, dy = bx - ax, by - ay
            along = np.clip(((xs - ax) * dx + (ys - ay) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1)
            near = np.minimum(near, np.hypot(xs - ax - along * dx, ys - ay - along * dy))
        x += across + gap
    return (np.clip(thick * size / 2 + 0.5 - near, 0, 1) * 255).astype(np.uint8)


WORDS = {"victory": [drawn("VICTORY!", s) for s in SIZES], "defeat": [drawn("DEFEAT!", s) for s in SIZES]}
SAID = 0.5


def small(crop):
    """The brightest channel at a quarter of the size. The words take the colour of a team, whatever it is set to."""
    return cv.resize(crop, None, fx=0.25, fy=0.25, interpolation=cv.INTER_AREA).max(2)


def said(gray):
    """How the match ended, when the picture says so, and how sure that is."""
    best = ("", 0.0)
    for name, words in WORDS.items():
        for word in words:
            # The words are centred, so only a few columns are worth a look.
            left = (gray.shape[1] - word.shape[1]) // 2
            part = gray[:, max(0, left - 6) : left + word.shape[1] + 6]
            score = float(cv.matchTemplate(part, word, cv.TM_CCOEFF_NORMED).max())
            if score > best[1]:
                best = (name, score)
    return best


# ---- From one picture to the next ---------------------------------------------------------------


class Eyes:
    """What was seen so far. A notice counts when `TIMES` looks have it, and once."""

    def __init__(self):
        self.tick = -1
        self.lines = []
        self.word = None
        self.ended = self.died = -1000
        self.numbers = False

    def own(self, kind, number):
        """Whether an elimination or assist is the player's own, and not one of whom they watch."""
        # The Play of the Game follows the result.
        if self.tick - self.ended < 45 * FPS:
            return False
        if kind == "kill" and not number:
            # Others' never have the number. Without it a player who has it on did nothing, and for one who has it
            # off it cannot be told from a teammate's while they are dead and watch.
            return not self.numbers and not 3.5 * FPS < self.tick - self.died < 11 * FPS
        return True

    def known(self, notice):
        """The notice with the same words, when there was one."""
        kind, x, _, words, _ = notice
        alike = [(same(words, t[2]), i) for i, t in enumerate(self.lines) if t[0] == kind and abs(t[1] - x) <= 3]
        best = max(alike, default=(0, 0))
        return self.lines[best[1]] if best[0] > 0.6 else None

    def look(self, notice_crop, result_gray, watching=False):
        self.tick += 1
        out, now = [], []
        seen = [] if watching else notices(notice_crop)
        olds = [self.known(n) for n in seen]
        for i, (kind, x, y, _, _) in enumerate(seen):
            # A new notice pushes the others down. So one that stays where it was is the same, whatever its words look
            # like with something bright behind them.
            if olds[i] is None:
                there = [t for t in self.lines if t[0] == kind and abs(t[1] - x) <= 2 and abs(t[6] - y) <= 2]
                olds[i] = next((t for t in there if self.tick - t[3] == 1 and not any(t is o for o in olds)), None)
        for (kind, x, y, words, number), old in zip(seen, olds):
            # Two that look like the same one cannot both be it.
            if not any(t is old for t in self.lines):
                now.append((kind, x, words, self.tick, self.tick, 1, y))
                continue
            self.lines = [t for t in self.lines if t is not old]
            if old[5] + 1 == TIMES:
                self.numbers |= number and kind == "kill"
                if kind == "death" or self.own(kind, number):
                    out.append((old[4] / FPS, kind))
                if kind == "death":
                    self.died = old[4]
            now.append((kind, x, words, self.tick, old[4], old[5] + 1, y))
        self.lines = now + [t for t in self.lines if self.tick - t[3] <= FPS]
        # Two a second are enough to find a result, and the next one tells whether it stays: who opens the
        # scoreboard at once covers it after less than a second.
        if self.tick % (FPS // 2) == 0 or self.word:
            name, score = said(result_gray)
            name = name if score >= SAID else None
            if name and name == self.word and self.tick - self.ended > 60 * FPS:
                self.ended = self.tick
                out.append(((self.tick - 1) / FPS, name))
            self.word = name
        return out


def events(samples):
    eyes = Eyes()
    for frame in samples:
        watching = barred(cut(frame, ABOVE), cut(frame, BELOW))
        yield from eyes.look(cut(frame, NOTICES), small(cut(frame, RESULT)), watching)


def compare(detected, expected, tolerance=1.0):
    """Match each manual label at most once, in chronological order."""
    remaining = sorted(expected)
    extra = []
    for time, kind in sorted(detected):
        for label in remaining:
            if label[1] == kind and abs(time - label[0]) <= tolerance:
                remaining.remove(label)
                break
        else:
            extra.append((time, kind))
    return remaining, extra


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("--labels", type=Path, help="Manual CSV with seconds,event columns")
    args = parser.parse_args()
    detected = list(events(frames(args.recording)))
    print("seconds,event")
    for time, kind in detected:
        print(f"{time:.2f},{kind}")
    if args.labels:
        with args.labels.open(encoding="utf-8-sig", newline="") as file:
            expected = [(float(row["seconds"]), row["event"]) for row in csv.DictReader(file)]
        missed, extra = compare(detected, expected)
        for kind in sorted({k for _, k in expected + detected}):
            total = sum(k == kind for _, k in expected)
            hits = total - sum(k == kind for _, k in missed)
            false = sum(k == kind for _, k in extra)
            print(f"{kind}: {hits}/{total} matched, {false} extra", file=sys.stderr)
        if missed or extra:
            print(f"Missed {missed}, extra {extra}", file=sys.stderr)
            raise SystemExit(1)


if __name__ == "__main__":
    main()
