"""Runs on a GitHub Actions machine for press.py: one share of a job (python3 work.py K), or the finished film (python3 work.py film).
job.json says what: words from voice takes, test pictures, or a stretch of the film encoded as one piece."""
import base64
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

J, OUT = json.loads(Path("job.json").read_text()), Path("out")
SR = 48000


def sh(*a: str) -> None:
    subprocess.run(a, check=True)


def pip(*a: str) -> None:
    sh(sys.executable, "-m", "pip", "install", "-q", *a)


def apt(*a: str) -> None:
    sh("sudo", "apt-get", "update", "-qq")
    sh("sudo", "apt-get", "install", "-y", "-qq", "--no-install-recommends", *a)


def hear(names: list[str]) -> None:
    pip("faster-whisper==1.2.1", "av==15.1.0")
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=os.cpu_count())
    for n in names:
        segs, _ = m.transcribe(n, word_timestamps=True, language="en")
        (OUT / f"{Path(n).stem}.json").write_text(json.dumps([(w.word, w.start, w.end) for s in segs for w in s.words]))


def draw(frames: list[int], page: str, where: Path) -> None:
    """The look's canvas (or, over a modelled look, its words) at these frames, in headless Chrome, served over http so 3D looks can load three.js as a module."""
    from playwright.sync_api import sync_playwright
    clip, errs = json.loads(Path("clip.json").read_text()), []
    where.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        pg = pw.chromium.launch(executable_path=shutil.which("google-chrome"), args=["--allow-file-access-from-files", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]).new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        import functools
        import http.server
        import threading
        web = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Quiet", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory="."))
        threading.Thread(target=web.serve_forever, daemon=True).start()
        pg.goto(f"http://127.0.0.1:{web.server_port}/{page}")
        pg.evaluate("async (r) => { await Promise.all([...document.fonts].map((f) => f.load())); if (window.ready) await window.ready; load(r); }", clip)
        import time
        t0 = time.time()
        for i in frames:
            (where / f"{i:05d}.png").write_bytes(base64.b64decode(pg.evaluate("(t) => paint(t).toDataURL('image/png').split(',')[1]", i / clip["fps"])))
            if errs:
                raise SystemExit("; ".join(errs[:3]))
        print(f"{(time.time() - t0) / len(frames):.2f} seconds a frame", flush=True)
        web.shutdown()


def model(spans: list[list[int]], scale: int, samples: int) -> None:
    sh(sys.executable, "stage.py", ".", J["look"], json.dumps(spans), str(scale), str(samples))


def ffmpeg(*a: str) -> None:
    import imageio_ffmpeg
    sh(imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-v", "error", "-y", *a)


def setup() -> None:
    """The machine's own Chrome draws; ffmpeg comes as a static build from PyPI."""
    pip("playwright==1.61.0", "pillow==12.0.0", "imageio-ffmpeg==0.6.0")
    if J["gl"]:
        sh("npm", "install", "-s", "--no-save", "--prefix", "/tmp/gl", "three@0.169.0")
        shutil.copy("/tmp/gl/node_modules/three/build/three.module.min.js", "three.module.min.js")
        shutil.copytree("/tmp/gl/node_modules/three/examples/jsm", "jsm", dirs_exist_ok=True)
    if J["deep"]:
        apt("libxi6", "libxxf86vm1", "libxfixes3", "libxrender1", "libxkbcommon0", "libgl1", "libegl1", "libsm6", "libice6", "libgomp1")
        pip("bpy==4.2.0", "numpy<2", "--extra-index-url", "https://download.blender.org/pypi/")


def share(k: int) -> None:
    s = J["shares"][k]
    OUT.mkdir(exist_ok=True)
    if J["kind"] == "hear":
        return hear(s)
    setup()
    frames = [i for a, b in s for i in range(a, b)]
    if J["deep"]:
        model(s, J["scale"], J["samples"])
    draw(frames, "page.html", Path("cap" if J["deep"] else "pic"))
    if J["kind"] == "stills":
        from PIL import Image
        for i in frames:
            im = Image.open(f"pic/{i:05d}.png").convert("RGBA")
            if J["deep"]:
                im.alpha_composite(Image.open(f"cap/{i:05d}.png").convert("RGBA").resize(im.size))
            im.convert("RGB").save(OUT / f"{i:05d}.jpg", quality=92)
        return
    (a, b), fps = s[0], str(J["fps"])
    ins = ["-framerate", fps, "-start_number", str(a), "-i", "pic/%05d.png"] + (["-framerate", fps, "-start_number", str(a), "-i", "cap/%05d.png"] if J["deep"] else [])
    look = "[0]eq=saturation=1.14:contrast=1.03,noise=c0s=4:c0f=t+u[a];[a][1]overlay,format=yuv420p[v]" if J["deep"] else "[0]format=yuv420p[v]"  # a little grain, so dark gradients do not band
    ffmpeg(*ins, "-frames:v", str(b - a), "-filter_complex", look, "-map", "[v]", "-c:v", "libx264", "-crf", "17", "-maxrate", "16M", "-bufsize", "32M", "-r", fps, str(OUT / f"{k:03d}.mp4"))


def film() -> None:
    """Joins the pieces and lays the sound under them."""
    Path("film").mkdir()
    Path("list.txt").write_text("".join(f"file 'out/{p.name}'\n" for p in sorted(OUT.glob("*.mp4"))))
    pip("imageio-ffmpeg==0.6.0")
    ffmpeg("-f", "concat", "-safe", "0", "-i", "list.txt", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "sound.f32",
       "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", "film/film.mp4")
    ffmpeg("-ss", "0.9", "-i", "film/film.mp4", "-frames:v", "1", "-q:v", "3", "film/film.jpg")


if __name__ == "__main__":
    film() if sys.argv[1] == "film" else share(int(sys.argv[1]))
