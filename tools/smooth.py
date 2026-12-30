"""Measures whether recording stays smooth while clips are saved: python tools/smooth.py [LOAD] [FORMAT]

Starts out/Phial.exe with settings of its own, shows a moving picture in a window and plays a steady
tone. It makes a recording, presses for three clips that overlap meanwhile, then saves one that spans
them all, and looks at that one and at the recording.
LOAD is how many processes keep the processor busy; as many as there are cores is a hard test. FORMAT is hybrid_mp4, mp4
or mkv.
Needs ffmpeg, ffplay and numpy. It puts the settings back and leaves nothing behind.

Good: 60 frames a second, no late frames, answers within a second, and no odd sound. Other programs
that play something show up as odd sound too.
On a screen of 120 Hz ffplay itself shows only some 57 pictures a second, so compare with a build of main there. Phial
records the screen of the window in front: with that on another screen the picture stands still, and few are counted.
"""
import ctypes, glob, json, mmap, os, shutil, struct, subprocess, sys, tempfile, threading, time
import numpy as np

load = int(sys.argv[1]) if len(sys.argv) > 1 else 0
file_format = sys.argv[2] if len(sys.argv) > 2 else ""
SECONDS = 14
HIGH = 0x80
CLIP = 0x8001
RECORD = 0x8008
user = ctypes.windll.user32
user.FindWindowExW.argtypes = [ctypes.c_void_p] * 2 + [ctypes.c_wchar_p] * 2
user.FindWindowExW.restype = ctypes.c_void_p
user.PostMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint64, ctypes.c_uint64]
recorder = lambda: user.FindWindowExW(None, None, "PhialRecorder", None)

if recorder():
    sys.exit("Phial is already running. Quit it first.")
work = tempfile.mkdtemp(prefix="phial-smooth-")
# As win/identity.blood has it.
name = "Phial Dev" if os.path.exists("out/dev.json") else "Phial"
settings = os.path.join(os.environ["APPDATA"], name, "settings.json")
before = open(settings, "rb").read() if os.path.exists(settings) else None
os.makedirs(os.path.dirname(settings), exist_ok=True)
json.dump({"seconds": 120, "autostart": False, "hotkeys": [], "folder": work, "file_format": file_format}, open(settings, "w"))
out = lambda *a: subprocess.run(a, capture_output=True).stdout
started = []


def look(name, path):
    """Whether every picture is there and in time, and nothing but the tone is heard."""
    times = np.sort([float(x) for x in out("ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "packet=pts_time", "-of", "csv=p=0", path).decode().replace(",", "").split()])
    gaps = np.diff(times) * 1000
    print(f"{name}: {len(times) / (times[-1] - times[0]):.1f} frames a second, {(gaps > 20).sum()} late, the worst {gaps.max():.0f} ms")
    heard = np.frombuffer(out("ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"), "<f4")
    t = np.arange(2400) / 48000
    wave = np.stack([np.sin(2 * np.pi * 440 * t), np.cos(2 * np.pi * 440 * t)], 1)
    odd = []
    for i in range(0, len(heard) - 2400, 2400):
        x = heard[i:i + 2400]
        rest = abs(x - wave @ np.linalg.lstsq(wave, x, rcond=None)[0]).max()
        if rest > 0.01:
            odd.append((round(i / 48000, 2), round(float(rest), 3)))
    print(f"{name}: odd sound at", odd[:40] or "no time", f"of {len(heard) / 48000:.1f} s")


try:
    picture = "testsrc2=size=1280x720:rate=60,noise=alls=60:allf=t"
    tone = "aevalsrc=0.28*sin(2*PI*440*t):s=48000"
    started.append(subprocess.Popen(["ffplay", "-v", "quiet", "-f", "lavfi", "-left", "100", "-top", "100", picture], creationflags=HIGH))
    started.append(subprocess.Popen(["ffplay", "-v", "quiet", "-nodisp", "-f", "lavfi", tone], creationflags=HIGH))
    phial = subprocess.Popen([os.path.join("out", "Phial.exe"), "--background"])
    time.sleep(4)
    started += [subprocess.Popen([sys.executable, "-c", "while 1: pass"]) for _ in range(load)]
    user.PostMessageW(recorder(), RECORD, 0, 1)
    time.sleep(SECONDS + 3)
    page = mmap.mmap(-1, 4096, "Local\\PhialStatus", access=mmap.ACCESS_READ)
    answered = lambda: struct.unpack_from("<Q", page, 32)[0]
    number = int(time.time() * 1000)
    waits, presses = {}, []

    def press(k, seconds):
        start = time.perf_counter()
        presses.append(start)
        user.PostMessageW(recorder(), CLIP, number + k, seconds)

        def wait():
            while answered() < number + k and time.perf_counter() - start < 60:
                time.sleep(0.005)
            waits[k] = round(time.perf_counter() - start, 2)
        t = threading.Thread(target=wait)
        t.start()
        return t

    threads = []
    for k in range(3):
        threads.append(press(k, SECONDS))
        time.sleep(1.5)
    [t.join() for t in threads]
    time.sleep(3)
    press(3, SECONDS).join()
    clip = max(glob.glob(work + "/*/*.m[pk][4v]"), key=os.path.getmtime)
    user.PostMessageW(recorder(), RECORD, 0, 2)
    time.sleep(5)
    recording = max(glob.glob(work + "/*/*.m[pk][4v]"), key=os.path.getmtime)
    if recording == clip:
        sys.exit("The recording was not finished.")
    print("answered after", [waits[k] for k in sorted(waits)], "s")
    print("clips were asked for at", [round(presses[-1] - p, 2) for p in presses[:-1]], "s before the end of the last")
    look("clip", clip)
    look("recording", recording)
finally:
    for p in started:
        p.kill()
    subprocess.run([os.path.join("out", "Phial.exe"), "quit"])
    time.sleep(2)
    if before is None:
        os.remove(settings)
    else:
        open(settings, "wb").write(before)
    shutil.rmtree(work, ignore_errors=True)
