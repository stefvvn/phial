"""Checks hybrid recordings with real media: python tools/hybrid.py

ffmpeg makes ten seconds of H.264 and of HEVC with three sounds. The writer of recordings (`clip/tape.blood`) takes
them in the pieces the recorder writes, and leaves these of each: one that is still growing and was cut off in
the middle of a piece, that one finished as Phial does at its next start, one that was stopped as usual, and that one as MKV. ffmpeg
then has to find the frames of the source in all of them, and Windows has to open the finished ones and show pictures
from anywhere in them. Needs ffmpeg and ffprobe. It opens no window, and leaves its files in out/hybrid.
"""
import json, pathlib, shutil, struct, subprocess, sys

root = pathlib.Path(__file__).resolve().parent.parent
work = root / "out" / "hybrid"
SECONDS, FPS = 10, 60

PROBE = r'''
/// Takes the frames of a film in the pieces the recorder writes. Made by tools/hybrid.py.
namespace probe

fn moov_of(d: [u8]) -> [u8] {
    let at: u64 = 0
    while clip.box_at(d, at) is .Some((kind, head, size)) {
        if kind == "moov" { return d[at + head..at + size] }
        at += size
    }
    d[0..0]
}

fn finished(whole: [u8], move t: clip.Tape) -> Vec<u8> {
    let f = whole[0..t.size].to_vec()
    let end = t.end()
    let .Some(e) = (move t).finish(end) else { return [] }
    f.push_bytes(e.moov)
    for i in 0..e.length.len() { f[e.at + i] = e.length[i] }
    f
}

/// The same film as Matroska.
fn as_mkv(d: [u8]) -> Vec<u8> {
    let m = try { clip.parse(moov_of(d))? } catch { clip.BadMovie { .. } => return [] }
    let (head, started) = clip.mkv_start(m)
    let mux = move started
    let out = head.bytes.clone()
    let ready: Vec<clip.MkvCluster> = []
    for p in m.order() {
        let c = m.streams[p.stream].chunks[p.chunk]
        let data: Vec<u8> = if c.silent { [] } else { d[c.offset..c.offset + c.bytes].to_vec() }
        if !mux.chunk(m, p, data, mut ready) { return [] }
        for k in ready { out.push_bytes(k.header()); out.push_bytes(k.body) }
        ready.clear()
    }
    let end = mux.finish(mut ready)
    for k in ready { out.push_bytes(k.header()); out.push_bytes(k.body) }
    out.push_bytes(end.cues)
    for p in end.patches { for i in 0..p.value.len() { out[p.at + i] = p.value[i] } }
    out
}

fn make(name: str) needs { std.sys.Fs } fails { std.sys.IoError } {
    let d = std.sys.Fs.read("${name}.mp4")?
    // What tools/hybrid.py found in it: the size, the parameter sets, and of each stream its packets.
    let x = std.sys.Fs.read("${name}.index")?
    let f = clip.Format { width: clip.be32(x, 0), height: clip.be32(x, 4), hevc: name == "hevc" }
    let at: u64 = 12
    for _ in 0..clip.be32(x, 8) {
        let n = clip.be32(x, at).to_u64()
        f.params.push(x[at + 4..at + 4 + n].to_vec())
        at += 4 + n
    }
    let file = clip.tape_head(f, b"\x11\x90", 0, false, true, true)
    let .Some(opened) = clip.Tape.open(file) else { return }
    let t = move opened
    // Blocks as in the ring: pictures from one keyframe to the next, sound in seconds.
    let blocks: Vec<(clip.Part, clip.Block)> = []
    for i in 0..4u64 {
        let part: clip.Part = match i { 0 => .Picture, 1 => .Mix, 2 => .Game, _ => .Voice }
        let every: u64 = if i == 0 { 60 } else { 47 }
        let b = clip.Block { start: 0 }
        let n = clip.be32(x, at)
        at += 4
        for _ in 0..n {
            let s = clip.Sample { at: clip.be64(x, at).to_i64(), size: clip.be32(x, at + 8) }
            let from = clip.be64(x, at + 12)
            at += 20
            if b.samples.len() == every { blocks.push((part, move b)); b = clip.Block { start: s.at } }
            b.samples.push(s)
            b.data.push_bytes(d[from..from + s.size.to_u64()])
        }
        blocks.push((part, move b))
    }
    blocks.sort_by_key({ b => b.1.start })
    let count: u32 = 0
    for (part, b) in blocks {
        count += 1
        let piece: Vec<u8> = []
        clip.hybrid_piece(part, b, 0, count, mut piece)
        let _ = t.take(piece)
        file.push_bytes(piece)
        if count % 5 == 0 {
            let note = t.dressed(clip.tape_note("Probe", "", []))
            let _ = t.take(note)
            file.push_bytes(note)
        }
    }
    let done = finished(file, t)
    std.sys.Fs.write("${name}-done.mkv", as_mkv(done))?
    std.sys.Fs.write("${name}-done.mp4", done)?
    let cut = file[0..file.len() * 7 / 10].to_vec()
    std.sys.Fs.write("${name}-cut.mp4", cut.clone())?
    let .Some(left) = clip.Tape.open(cut) else { return }
    let t = move left
    loop {
        let .Some(next) = clip.tape_next(cut[t.size..std.num.min(t.size + clip.PIECE_START, cut.len())]) else { break }
        if t.size + next.1 > cut.len() { break }
        if !t.take(cut[t.size..t.size + next.0]) { break }
    }
    std.sys.Fs.write("${name}-mended.mp4", finished(cut, t))?
}

pub fn main() -> u8 {
    provide { std.sys.Host } {
        try { make("h264")?; make("hevc")?; 0 } catch { std.sys.IoError { .. } => 3 }
    }
}
'''

WINDOWS = r'''
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[void][Windows.Media.Editing.MediaClip, Windows.Media.Editing, ContentType=WindowsRuntime]
[void][Windows.Media.Editing.MediaComposition, Windows.Media.Editing, ContentType=WindowsRuntime]
[void][Windows.Storage.StorageFile, Windows.Storage, ContentType=WindowsRuntime]
$generic = [System.WindowsRuntimeSystemExtensions].GetMethods() | ? { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | select -First 1
function Wait-For($op, $type) { $t = $generic.MakeGenericMethod($type).Invoke($null, @($op)); if (-not $t.Wait(20000)) { throw 'timed out' }; $t.Result }
foreach ($f in $args) {
  try {
    $file = Wait-For ([Windows.Storage.StorageFile]::GetFileFromPathAsync($f)) ([Windows.Storage.StorageFile])
    $clip = Wait-For ([Windows.Media.Editing.MediaClip]::CreateFromFileAsync($file)) ([Windows.Media.Editing.MediaClip])
    $c = New-Object Windows.Media.Editing.MediaComposition
    [void][System.Collections.Generic.ICollection`1].MakeGenericType([Windows.Media.Editing.MediaClip]).GetMethod('Add').Invoke($c.Clips, @($clip))
    $sizes = foreach ($p in 0.05, 0.5, 0.95) {
      $at = [TimeSpan]::FromSeconds($clip.OriginalDuration.TotalSeconds * $p)
      (Wait-For ($c.GetThumbnailAsync($at, 160, 90, 'NearestFrame')) ([Windows.Graphics.Imaging.ImageStream, Windows.Graphics.Imaging, ContentType=WindowsRuntime])).Size
    }
    '{0}|{1}|{2}' -f (Split-Path $f -Leaf), $clip.OriginalDuration.TotalSeconds, ($sizes -join ',')
  } catch { '{0}|failed|{1}' -f (Split-Path $f -Leaf), $_.Exception.Message }
}
'''


def run(*args, **more):
    return subprocess.run([str(a) for a in args], check=True, capture_output=True, text=True, cwd=work, **more)


def frames(name, stream, cut=False):
    """What each frame of a stream decodes to, without its time. Only a file that is cut off may complain, of its end."""
    out = run("ffmpeg", "-v", "error", *[] if cut else ["-xerror"], "-i", name, "-map", f"0:{stream}", "-f", "framemd5", "-")
    if out.stderr.strip() and not cut:
        raise SystemExit(f"{name}, stream {stream}: {out.stderr.strip()[:400]}")
    lines = [l.split(",") for l in out.stdout.splitlines() if l and l[0] != "#"]
    return [l[5].strip() for l in lines]


def times(name, stream):
    out = run("ffprobe", "-v", "error", "-select_streams", stream, "-show_entries", "packet=pts_time", "-of", "json", name)
    return [float(p["pts_time"]) for p in json.loads(out.stdout)["packets"]]


def index(name):
    """What is in a file of ffmpeg's: Phial reads only its own."""
    raw = (work / f"{name}.mp4").read_bytes()
    at = raw.index(b"hvcC" if name == "hevc" else b"avcC") + 4
    params = []
    def take(at, n):
        for _ in range(n):
            size = int.from_bytes(raw[at : at + 2], "big")
            params.append(raw[at + 2 : at + 2 + size])
            at += 2 + size
        return at
    if name == "hevc":
        kinds, at = raw[at + 22], at + 23
        for _ in range(kinds):
            at = take(at + 3, int.from_bytes(raw[at + 1 : at + 3], "big"))
    else:
        at = take(at + 6, raw[at + 5] & 31)
        take(at + 1, raw[at])
    out = struct.pack(">III", 640, 360, len(params)) + b"".join(struct.pack(">I", len(p)) + p for p in params)
    for i in range(4):
        found = json.loads(run("ffprobe", "-v", "error", "-select_streams", i, "-show_entries", "packet=pos,size", "-of", "json", f"{name}.mp4").stdout)["packets"]
        step = 10_000_000 / FPS if i == 0 else 1024 * 10_000_000 / 48_000
        out += struct.pack(">I", len(found)) + b"".join(struct.pack(">qIQ", int(k * step), int(p["size"]), int(p["pos"])) for k, p in enumerate(found))
    (work / f"{name}.index").write_bytes(out)


def main():
    shutil.rmtree(work, ignore_errors=True)
    (work / "probe").mkdir(parents=True)
    shutil.copytree(root / "clip", work / "clip")
    (work / "workspace.blood").write_text('Workspace { members: ["clip", "probe"] }\n')
    (work / "probe" / "package.blood").write_text('Package { name: "probe", entry: "probe.main", deps: [Dep { name: "clip" }] }\n')
    (work / "probe" / "main.blood").write_text(PROBE)
    for name, codec in [("h264", ["libx264", "-preset", "veryfast"]), ("hevc", ["libx265", "-preset", "ultrafast", "-tag:v", "hvc1", "-x265-params", "log-level=error:bframes=0:keyint=60:min-keyint=60:scenecut=0:open-gop=0"])]:
        run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s=640x360:r={FPS}:d={SECONDS}", *[x for hz in (440, 660, 880) for x in ("-f", "lavfi", "-i", f"sine={hz}:r=48000:d={SECONDS}")],
            "-map", "0", "-map", "1", "-map", "2", "-map", "3", "-c:v", *codec, "-pix_fmt", "yuv420p", "-bf", "0", "-g", 60, "-keyint_min", 60, "-sc_threshold", 0, "-c:a", "aac", "-ac", 2, f"{name}.mp4")
        index(name)
    run("blood", "build", "probe.main", "-o", "probe.exe")
    run(work / "probe.exe")
    wrong = 0
    ok = lambda good: "ok" if good else "WRONG"
    for name in ("h264", "hevc"):
        source = [frames(f"{name}.mp4", i) for i in range(4)]
        for kind, ending in (("cut", "mp4"), ("mended", "mp4"), ("done", "mp4"), ("done", "mkv")):
            file = f"{name}-{kind}.{ending}"
            tell = []
            for i in range(4):
                got = frames(file, i, kind == "cut")
                least = len(source[i]) if kind == "done" else len(source[i]) * 6 // 10
                # A film that was cut off ends sooner. Sound may differ where it starts, and where Phial fills in
                # silence up to the last picture: as it falls silent, and the silence itself.
                same = got == source[i][: len(got)] if i == 0 else len(set(got) - set(source[i])) <= 3
                at = times(file, i)
                even = max(b - a for a, b in zip(at, at[1:])) < 0.03 and at[0] < 0.05
                good = same and even and len(got) >= least - 3
                wrong += not good
                tell.append(f"{len(got)}/{len(source[i])} {ok(good)}")
            print(f"{file:18} frames {', '.join(tell)}")
    names = [f"{n}-{k}" for n in ("h264", "hevc") for k in ("done.mp4", "mended.mp4", "done.mkv")]
    script = work / "windows.ps1"
    script.write_text(WINDOWS)
    out = run("powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", script, *[work / n for n in names])
    for line in out.stdout.splitlines():
        name, length, sizes = line.split("|", 2)
        good = length != "failed" and float(length) > (9.9 if "done" in name else 5.5) and all(int(s) > 0 for s in sizes.split(","))
        wrong += not good
        print(f"Windows {name:18} {length} s, pictures of {sizes} bytes {ok(good)}")
    if len(out.stdout.splitlines()) != len(names):
        wrong += 1
    sys.exit(1 if wrong else 0)


main()
