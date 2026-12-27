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


def read(job: tuple[str, dict]) -> str:
    """One recording for pdflab/voice.py: every paragraph read on its own, so the second it starts is known, and checked by
    ear (Whisper): one that drops words is read again, three times at most, and the best kept."""
    import re
    import numpy as np
    import soundfile as sf
    import torch
    from faster_whisper import WhisperModel
    from pocket_tts import TTSModel
    name, w = job
    me = read.__dict__
    if "tts" not in me:
        torch.set_num_threads(2)
        me["tts"], me["voices"], me["ear"] = TTSModel.load_model(), {}, WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=2)
    tts, sr = me["tts"], me["tts"].sample_rate
    if w["voice"] not in me["voices"]:
        me["voices"][w["voice"]] = tts.get_state_for_audio_prompt(w["voice"])
    numbers = set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million and point percent dollars".split())
    plain = lambda s: [x for x in re.findall(r"[a-z]+", s.lower().replace("'", "")) if x not in numbers]
    sound, starts, bad, at = [np.zeros(int(.25 * sr), np.float32)], [], [], .25
    for n, text in enumerate(w["blocks"]):
        want, best = plain(text), (-1., None)
        for _ in range(3):
            y = tts.generate_audio(me["voices"][w["voice"]], text).numpy().astype(np.float32)
            loud = np.flatnonzero(np.abs(y) > .01)
            y = y[max(0, loud[0] - int(.04 * sr)):loud[-1] + int(.12 * sr)] if len(loud) else y
            words, long = len(text.split()), len(y) / sr
            heard = plain(" ".join(s.text for s in me["ear"].transcribe(np.interp(np.arange(0, len(y), sr / 16000), np.arange(len(y)), y).astype(np.float32), beam_size=1, language="en")[0]))
            left, hits = list(heard), 0
            for x in want:
                if x in left:
                    left.remove(x); hits += 1
            score = (hits / len(want) if want else 1.) - max(0, len(left) - 2) / (len(want) + 4)
            if long < .12 * words or long > .75 * words + 3:
                score -= .5
            if score > best[0]:
                best = (score, y)
            if score >= .8 or (len(want) < 4 and score >= .5):
                break
        else:
            bad.append([n, round(best[0], 2)])
        gap = np.zeros(int((.45 if len(text.split()) < 8 else .6) * sr), np.float32)
        starts.append(round(at, 2))
        sound += [best[1], gap]
        at += (len(best[1]) + len(gap)) / sr
    wav = Path(f"{name}.wav")
    sf.write(wav, np.concatenate(sound), sr)
    ffmpeg("-i", str(wav), "-af", "highpass=f=60,loudnorm=I=-17:TP=-1.5:LRA=11", "-ar", str(sr), "-ac", "1", "-c:a", "aac", "-b:a", "40k", "-movflags", "+faststart", f"said/{name}.m4a")
    wav.unlink()
    Path(f"said/{name}.json").write_text(json.dumps({"d": round(at, 2), "t": starts, "bad": bad}))
    return name


def say(names: list[str]) -> None:
    """Words in and sound out are encrypted: this repo is public and the lessons are not."""
    from multiprocessing import get_context
    pip("torch==2.8.0", "--index-url", "https://download.pytorch.org/whl/cpu")
    pip("pocket-tts==4.0.1", "faster-whisper==1.2.1", "av==15.1.0", "soundfile", "imageio-ffmpeg==0.6.0")
    crypt = ["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-pass", "env:VOICE_KEY"]
    script = json.loads(subprocess.run([*crypt, "-d", "-in", "script.enc"], check=True, capture_output=True).stdout)
    Path("said").mkdir()
    with get_context("spawn").Pool(2) as pool:
        for n, _ in enumerate(pool.imap_unordered(read, [(x, script[x]) for x in names]), 1):
            print(n, "of", len(names), flush=True)
    sh("tar", "-cf", "said.tar", "-C", "said", ".")
    sh(*crypt, "-in", "said.tar", "-out", str(OUT / "say.enc"))


def share(k: int) -> None:
    s = J["shares"][k]
    OUT.mkdir(exist_ok=True)
    if J["kind"] == "say":
        return say(J["shares"][k])
    if J["kind"] == "hear":
        return hear(s)
    setup()
    frames = [i for a, b in s for i in range(a, b)]
    if J["kind"] == "snaps":  # the look's own pictures, made once for every share of its film, each machine its part of them
        os.environ["SNAP_PART"] = f"{k}/{len(J['shares'])}"
        model([], J["scale"], J["samples"])
        for f in Path(".").glob("*.exr"):
            shutil.copy(f, OUT / f.name)
        (OUT / "snaps.json").write_text(json.dumps(sorted(f.name for f in OUT.glob("*.exr"))))
        return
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
    look = "[0]scale=1080:1920:flags=lanczos,eq=saturation=1.14:contrast=1.03,noise=c0s=4:c0f=t+u[a];[a][1]overlay,format=yuv420p[v]" if J["deep"] else "[0]format=yuv420p[v]"  # a little grain, so dark gradients do not band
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
