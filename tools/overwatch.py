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


def events(samples):
    # The icon's horizontal position identifies a line as it moves down.
    # Match each old line once so even two equal-width names can stack.
    tracks = []
    won = playing = finished = played = False
    death_tick = -1000
    for tick, frame in enumerate(samples):
        if played:
            continue
        if replay(frame):
            if playing:
                yield (tick - 1) / FPS, "play"
                played = True
            playing = True
            continue
        playing = False
        if finished:
            continue
        if victory(frame):
            if won:
                yield (tick - 1) / FPS, "victory"
                finished = True
                continue
            won = True
        else:
            won = False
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
