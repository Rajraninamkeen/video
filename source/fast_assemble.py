#!/usr/bin/env python3
"""Fast frame-accurate assembler — 1280x720 @ 30fps.

Key optimizations vs anim_video per-frame LANCZOS:
  1) pre-build 40 (zoom) / 0.17->0.83 pan crops tables per scene → per frame
     only a crop of a ready crop (cheap NEAREST-ish resize via BILINEAR)
  2) static → base frame reused (no copy)
  3) scene boundaries from sample-exact audio timeline (no drift)
  4) progress bar + fade overlay drawn once per scene where possible
"""
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image

sys.path.insert(0, "/home/user/video-skill/video-skill/scripts")
from make_video import _FFMPEGWriter

W, H = 1280, 720
FPS = 30

def wav_n(p):
    with wave.open(str(p), "rb") as w:
        return w.getnframes(), w.getframerate()

def ease(x):
    return 1 - (1 - x) ** 3

def load(path):
    img = Image.open(path).convert("RGB")
    if img.size != (W, H):
        img = img.resize((W, H), Image.LANCZOS)
    return img

def build_tables(base, effect, n_frames):
    """Return list of frames (or 'base') per frame index."""
    if effect == "static":
        return ["base"] * n_frames
    frames = []
    if effect in ("zoom", "fade"):
        N = 48
        crops = []
        for k in range(N + 1):
            p = ease(k / N)
            s = 1.0 + 0.06 * p
            cw, ch = int(W / s), int(H / s)
            x0, y0 = (W - cw) // 2, (H - ch) // 2
            crops.append(base.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR))
        for i in range(n_frames):
            p = i / max(n_frames - 1, 1)
            frames.append(crops[min(int(ease(p) * N), N)])
        if effect == "fade":
            # overlay black alpha ramp on first 15 frames
            from PIL import ImageDraw
            for i in range(min(15, n_frames)):
                img = frames[i].copy()
                blk = Image.new("RGB", (W, H), (0, 0, 0))
                a = i / 15
                frames[i] = Image.blend(blk, img, a)
    elif effect == "pan":
        N = 48
        s = 1.06
        cw, ch = int(W / s), int(H / s)
        crops = []
        for k in range(N + 1):
            p = ease(k / N)
            x0 = int((W - cw) * (0.17 + 0.66 * p))
            y0 = (H - ch) // 2
            crops.append(base.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR))
        for i in range(n_frames):
            p = i / max(n_frames - 1, 1)
            frames.append(crops[min(int(ease(p) * N), N)])
    else:
        frames = ["base"] * n_frames
    return frames

def main():
    spec = [l.split() for l in Path(__import__("os").environ.get("SPEC","spec/spec_final.txt")).read_text().splitlines() if l.strip()]
    scenes = []
    for parts in spec:
        img, eff, aud = parts[0], parts[1], parts[2]
        n, r = wav_n(aud)
        scenes.append({"img": img, "eff": eff, "aud": aud, "n": n, "rate": r})
    rate = scenes[0]["rate"]
    assert all(s["rate"] == rate for s in scenes)

    cum = 0
    for s in scenes:
        s["f0"] = round(cum / rate * FPS)
        cum += s["n"]
        s["f1"] = round(cum / rate * FPS)
    total_frames = round(cum / rate * FPS)
    total_sec = cum / rate
    print(f"{len(scenes)} scenes · {total_sec:.1f}s · {total_frames} frames")

    out = Path(__import__("os").environ.get("OUT","final/video_raw.mp4"))
    out.parent.mkdir(exist_ok=True)
    tmp = out.with_name("video_raw_v.mp4")

    # per-scene frame tables (memory ok: ~48 crops × 2.7MB ≈ 130MB per scene transient)
    with _FFMPEGWriter(str(tmp), FPS, (W, H)) as wr:
        for si, s in enumerate(scenes):
            nf = s["f1"] - s["f0"]
            base = load(s["img"])
            table = build_tables(base, s["eff"], nf)
            for i in range(nf):
                fr = base if table[i] == "base" else table[i]
                # progress bar (bottom, full-video progress)
                if i % 6 == 0:
                    fr = fr.copy()
                    from PIL import ImageDraw
                    d = ImageDraw.Draw(fr)
                    p = (s["f0"] + i) / total_frames
                    d.rectangle([0, H - 6, W, H], fill=(24, 22, 44))
                    d.rectangle([0, H - 6, int(W * p), H], fill=(16, 185, 129))
                wr.append(fr)
            print(f"  scene {si+1:02d} done ({nf} frames, {s['eff']})", flush=True)

    # concat audio (same params verified)
    narr = out.with_name("narr.wav")
    params_set = False
    with wave.open(str(narr), "wb") as dst:
        for s in scenes:
            with wave.open(s["aud"], "rb") as src:
                if not params_set:
                    dst.setparams(src.getparams()); params_set = True
                dst.writeframes(src.readframes(src.getnframes()))

    import imageio_ffmpeg
    r = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-i", str(tmp), "-i", str(narr),
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
                        "-shortest", "-movflags", "+faststart", str(out)],
                       capture_output=True, text=True)
    tmp.unlink(missing_ok=True)
    narr.unlink(missing_ok=True)
    if r.returncode:
        print(r.stderr[-500:]); return 1
    print(f"wrote {out} — {out.stat().st_size//1024//1024} MB")
    return 0

if __name__ == "__main__":
    sys.exit(main())
