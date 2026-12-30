"""Offline Overwatch HUD experiment. Requires ffmpeg, numpy and opencv-python-headless."""

import argparse
import csv
import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np

FPS = 4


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


def icons():
    # Synthetic masks. No images, player names or text recognition.
    skull = np.zeros((19, 19), np.uint8)
    cv.line(skull, (3, 3), (15, 15), 255, 1)
    cv.line(skull, (3, 15), (15, 3), 255, 1)
    cv.circle(skull, (9, 8), 5, 255, -1)
    skull[11:15, 7:12] = 255
    for x in (6, 10):
        cv.line(skull, (x, 9 if x == 6 else 11), (x + 2, 11 if x == 6 else 9), 0, 1)

    warning = np.full((19, 19), 255, np.uint8)
    cv.fillConvexPoly(warning, np.array([(9, 2), (1, 15), (17, 15)]), 0)
    warning[7:11, 9] = warning[13, 9] = 255
    return [cv.GaussianBlur(mask, (3, 3), 0) for mask in (skull, warning)]


SKULL, WARNING = icons()


def replay(frame):
    # English Play of the Game heading followed by the hero in orange.
    white = cv.inRange(frame[16:41, 28:198], (190, 190, 190), (255, 255, 255))
    orange = cv.inRange(frame[16:41, 202:270], (0, 70, 180), (120, 190, 255))
    return (
        frame[:15, :280].mean() < 80
        and cv.countNonZero(white) > 900
        and cv.countNonZero(orange) > 250
    )


def notices(frame, recently_dead=False):
    # Orange title at the upper left during death spectating and kill cams.
    title = frame[29:50, 28:280]
    orange = cv.inRange(title, (0, 75, 180), (120, 190, 255))
    # Damage dealt before death can still earn credit. During the short
    # respawn window the local HUD shows zero health at the right of the bar.
    zero = frame[596:609, 146:159]
    personal = (
        recently_dead and cv.countNonZero(cv.inRange(zero, (200,) * 3, (255,) * 3)) > 22
    )
    if (
        not personal
        and cv.countNonZero(orange) > 280
        and frame[10:26, 28:280].mean() < 90
    ):
        return []
    frame = frame[:, 440:840]
    hud = frame[490:600]
    gray = cv.cvtColor(hud, cv.COLOR_BGR2GRAY)
    # The kill cam puts a black strip behind its controls.
    if frame[688:709, :80].mean() < 18 and frame[688:709, -80:].mean() < 18:
        return []
    found = []
    # Search only plausible left edges of centred notices. Object messages
    # are generally wider than player notices. Rows are spaced by 22 pixels,
    # with a 30 pixel offset when a multikill heading appears above them.
    for kind, mask, left, right in [
        ("death", WARNING, 35, 126),
        ("kill", SKULL, 115, 185),
    ]:
        scores = cv.matchTemplate(gray, mask, cv.TM_CCOEFF_NORMED)
        for y in (26, 48, 56, 78, 100):
            area = scores[y - 12 : y - 5, left - 9 : right - 9]
            _, score, _, (dx, dy) = cv.minMaxLoc(area)
            if score < 0.76:
                continue
            x, cy = left + dx, y - 3 + dy
            b, g, r = hud[cy - 8 : cy + 9, x - 11 : x + 11].mean(axis=(0, 1))
            if (kind == "kill" and r > g + 35 and r > b + 15) or (
                kind == "death" and min(r, g, b) > 145
            ):
                found.append((kind, x))
    return found


def victory(frame):
    yellow = cv.inRange(frame[310:405, 470:810], (0, 170, 215), (145, 245, 255))
    # Large gold lettering across the centre, with gaps between the strokes.
    return all(0.18 < block.mean() / 255 < 0.75 for block in np.hsplit(yellow, 5))


def objective(frame):
    """Read the word spacing of the English objective strip at 720p."""
    if frame[21:26, 595:685].mean() > 105:
        return None
    ink = frame[29:37, 560:690].min(axis=2) > 150
    if ink.sum() < 180:
        return None
    columns = np.flatnonzero(ink.any(axis=0))
    words = np.split(columns, np.flatnonzero(np.diff(columns) > 3) + 1)
    widths = [int(w[-1] - w[0] + 1) for w in words if len(w) > 2]
    # ROUND COMPLETE is centred and has no countdown alongside it.
    if (
        30 <= columns[0] <= 36
        and 122 <= columns[-1] <= 128
        and len(widths) == 2
        and 35 <= widths[0] <= 42
    ):
        return "round_end"
    timer = cv.inRange(frame[28:39, 680:725], (0, 85, 145), (160, 225, 255))
    if cv.countNonZero(timer) < 25 or len(widths) < 2:
        return None
    # PREPARE TO ATTACK / DEFEND shifts when the clock drops below 10s.
    if 39 <= widths[0] <= 45 and 10 <= widths[1] <= 15:
        return "preparation"
    # ATTACK / DEFEND OBJECTIVE or ESCORT THE PAYLOAD.
    if 34 <= widths[0] <= 42 and (widths[1] >= 46 or 16 <= widths[1] <= 21):
        return "round_start"
    return None


def assembling(frame):
    # The team countdown and the bottom hero button appear together.
    orange = cv.inRange(frame[170:217, 30:95], (0, 110, 190), (155, 225, 255))
    if cv.countNonZero(orange) < 200:
        return False
    button = cv.inRange(frame[640:677, 575:705], (0, 45, 170), (145, 180, 255))
    return (
        cv.countNonZero(button) > 2000
        and (frame[175:187, 45:195].min(axis=2) > 190).sum() > 400
    )


def defeat(frame):
    # Provisional until checked on a loss. Require red lettering against
    # a contrasting background, excluding a full-screen damage flash.
    red = cv.inRange(frame[310:405, 490:790], (0, 0, 185), (150, 125, 255))
    return all(0.18 < block.mean() / 255 < 0.75 for block in np.hsplit(red, 5))


class Match:
    """A single match. Missing HUD frames never end a round."""

    def __init__(self):
        self.phase = "queue"
        self.previous = None

    def cue(self, frame):
        if replay(frame):
            return "play"
        if self.phase == "post_match":
            return None
        if victory(frame):
            return "victory"
        if self.phase == "intermission" and defeat(frame):
            return "defeat"
        if self.phase in ("queue", "intermission") and assembling(frame):
            return "selection"
        return objective(frame)

    def advance(self, cue):
        confirmed = cue and cue == self.previous
        self.previous = cue
        if not confirmed or self.phase == "replay":
            return []
        if self.phase == "post_match" and cue != "play":
            return []
        if cue in ("victory", "defeat", "play"):
            marks = []
            if self.phase != "post_match":
                if self.phase == "active":
                    marks.append("round_end")
                marks.append("match_end")
            self.phase = "replay" if cue == "play" else "post_match"
            return marks + [cue]
        if cue == "selection" and self.phase in ("queue", "intermission"):
            first = self.phase == "queue"
            self.phase = "selection"
            return ["match_start"] if first else []
        if cue == "preparation" and self.phase in (
            "queue",
            "selection",
            "intermission",
        ):
            first = self.phase == "queue"
            self.phase = "preparation"
            return (["match_start"] if first else []) + ["preparation"]
        if cue == "round_start" and self.phase in (
            "queue",
            "selection",
            "preparation",
            "intermission",
        ):
            self.phase = "active"
            return ["round_start"]
        if cue == "round_end" and self.phase == "active":
            self.phase = "intermission"
            return ["round_end"]
        return []


def events(samples):
    # The icon's horizontal position identifies a line as it moves down.
    # Match each old line once so even two equal-width names can stack.
    tracks = []
    match = Match()
    death_tick = -1000
    for tick, frame in enumerate(samples):
        if match.phase == "replay":
            continue
        cue = match.cue(frame)
        for mark in match.advance(cue):
            yield (tick - 1) / FPS, mark
        if match.phase not in ("active", "queue") or cue == "play":
            tracks.clear()
            death_tick = -1000
            continue
        current = []
        for kind, x in notices(frame, tick - death_tick <= 10 * FPS):
            candidates = [t for t in tracks if t[0] == kind and abs(x - t[1]) <= 2]
            if candidates:
                old = min(candidates, key=lambda t: abs(x - t[1]))
                tracks.remove(old)
                if not old[3]:
                    if kind == "death":
                        death_tick = tick
                    yield (tick - 1) / FPS, kind
                current.append((kind, x, tick, True))
            else:
                current.append((kind, x, tick, False))
        tracks = current + [t for t in tracks if t[3] and tick - t[2] <= FPS]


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
    parser.add_argument(
        "--labels", type=Path, help="Manual CSV with seconds,event columns"
    )
    args = parser.parse_args()
    detected = list(events(frames(args.recording)))
    print("seconds,event")
    for time, kind in detected:
        print(f"{time:.2f},{kind}")
    if args.labels:
        with args.labels.open(encoding="utf-8-sig", newline="") as file:
            expected = [
                (float(row["seconds"]), row["event"]) for row in csv.DictReader(file)
            ]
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
