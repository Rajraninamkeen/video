#!/usr/bin/env python3
"""Animated assembler v2 — renders scenes with CONTENT animation:
  · terminal blocks: command lines TYPE character-by-character, outputs follow
  · note cards: staggered fade+rise
  · title: rise+fade
  · concept slides: ken-burns zoom / pan; terminal slides: static (readability)
Segments are rendered per scene → resumable. Final = concat (stream copy) +
single audio mux (no drift).
"""
import json
import os
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, "/home/user/video-skill/video-skill/scripts")
from make_video import _FFMPEGWriter

W, H, FPS = 1280, 720, 30
ROOT = Path("/home/user/linux-video")
SEG = ROOT / "segs"
SEG.mkdir(exist_ok=True)

# fonts (same as slide builder)
import matplotlib
from matplotlib import font_manager as _fm
MPL = Path(matplotlib.__file__).parent / "mpl-data" / "fonts" / "ttf"
F_MONO = str(MPL / "DejaVuSansMono.ttf")
F_MONO_B = str(MPL / "DejaVuSansMono-Bold.ttf")
F_HINDI = str(ROOT / "fonts" / "NotoSansDevanagari.ttf")
from PIL import ImageFont
_cache = {}
def font(path, size):
    k = (path, size)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(path, size)
    return _cache[k]

TERM_BG = (8, 9, 17); TERM_BAR = (36, 32, 64)
TEXT = (240, 246, 252); MUTED = (154, 164, 196); DIM = (110, 120, 150)
GREEN = (52, 211, 153); CYAN = (56, 189, 248); YELLOW = (251, 211, 141)
RED = (251, 113, 133); VIOLET = (167, 139, 250); ORANGE = (251, 146, 60)

def text_w(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]

def draw_hl(d, s, x, y, fnt, base_col, hl):
    segs = [(s, base_col)]
    for sub, col in hl:
        out = []
        for seg, c in segs:
            if sub in seg and c == base_col:
                parts = seg.split(sub)
                for i, p in enumerate(parts):
                    if p:
                        out.append((p, c))
                    if i < len(parts) - 1:
                        out.append((sub, col))
            else:
                out.append((seg, c))
        segs = out
    cx = x
    for seg, c in segs:
        d.text((cx, y), seg, font=fnt, fill=c)
        cx += text_w(d, seg, fnt)

def ease(x):
    return 1 - (1 - x) ** 3

def clamp01(x):
    return max(0.0, min(1.0, x))

# ---------- effects ----------
def build_crops(base, effect):
    N = 48
    crops = []
    if effect in ("zoom", "fade"):
        for k in range(N + 1):
            s = 1.0 + 0.06 * ease(k / N)
            cw, ch = int(W / s), int(H / s)
            x0, y0 = (W - cw) // 2, (H - ch) // 2
            crops.append(base.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR))
    elif effect == "pan":
        s = 1.06
        cw, ch = int(W / s), int(H / s)
        for k in range(N + 1):
            p = ease(k / N)
            x0 = int((W - cw) * (0.17 + 0.66 * p))
            y0 = (H - ch) // 2
            crops.append(base.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR))
    return crops

# ---------- terminal typing ----------
def term_schedule(layer, dur):
    """Return per-line list of (kind, start_time, chars, cpc) with global typing speed
    chosen so everything finishes by dur-1.2s."""
    lines = layer["lines"]
    total_chars = sum(len(l[1:].strip()) if l.startswith("$") else 0 for l in lines)
    cmd_count = sum(1 for l in lines if l.startswith("$"))
    out_count = len(lines) - cmd_count
    fixed = 0.6 + 0.25 * out_count + 0.30 * max(cmd_count - 1, 0)
    budget = max(dur - 1.2 - fixed, 2.0)
    cpc = 0.055 if total_chars == 0 else min(0.055, budget / max(total_chars, 1))
    t = 0.60
    sched = []
    for ln in lines:
        if ln.startswith("$"):
            cmd = ln[1:].strip()
            sched.append(("cmd", t, cmd, cpc))
            t += len(cmd) * cpc + 0.30
        else:
            sched.append(("out", t, ln, 0))
            t += 0.25
    return sched, cpc

def draw_terminal(d, layer, t, cursor_on):
    x, y, w, h = layer["x"], layer["y"], layer["w"], layer["h"]
    fs = layer["fs"]; lh = fs + 13
    fnt = font(F_MONO, fs); fnt_b = font(F_MONO_B, fs)
    # chrome
    d.rounded_rectangle([x, y, x + w, y + h], 12, fill=TERM_BG, outline=(60, 54, 100), width=1)
    d.rounded_rectangle([x, y, x + w, y + 40], 12, fill=TERM_BAR)
    d.rectangle([x, y + 26, x + w, y + 40], fill=TERM_BAR)
    for i, c in enumerate([RED, YELLOW, GREEN]):
        d.ellipse([x + 16 + i * 24, y + 13, x + 28 + i * 24, y + 25], fill=c)
    title = layer["title"]
    if title:
        fntt = font(F_HINDI, 15) if any('\u0900' <= ch <= '\u097F' for ch in title) else font(F_MONO, 15)
        d.text((x + w - text_w(d, title, fntt) - 18, y + 11), title, font=fntt, fill=MUTED)
    yy = y + 54
    sched, cpc = term_schedule(layer, 9e9)  # times recomputed by caller? no — precomputed once
    return yy, fnt, fnt_b, lh

def draw_terminal_live(img, layer, t, sched, cursor_on):
    d = ImageDraw.Draw(img)
    x, y, w, h = layer["x"], layer["y"], layer["w"], layer["h"]
    fs = layer["fs"]; lh = fs + 13
    fnt = font(F_MONO, fs); fnt_b = font(F_MONO_B, fs)
    d.rounded_rectangle([x, y, x + w, y + h], 12, fill=TERM_BG, outline=(60, 54, 100), width=1)
    d.rounded_rectangle([x, y, x + w, y + 40], 12, fill=TERM_BAR)
    d.rectangle([x, y + 26, x + w, y + 40], fill=TERM_BAR)
    for i, c in enumerate([RED, YELLOW, GREEN]):
        d.ellipse([x + 16 + i * 24, y + 13, x + 28 + i * 24, y + 25], fill=c)
    title = layer["title"]
    if title:
        fntt = font(F_HINDI, 15) if any('\u0900' <= ch <= '\u097F' for ch in title) else font(F_MONO, 15)
        d.text((x + w - text_w(d, title, fntt) - 18, y + 11), title, font=fntt, fill=MUTED)
    hl = layer["hl"]
    yy = y + 54
    pad_x = 22
    last_cursor = None
    for kind, t0, payload, cpc in sched:
        if t < t0:
            break
        if kind == "cmd":
            hl = [(str(a), tuple(b) if isinstance(b, list) else b) for a, b in hl]
            typed = int((t - t0) / cpc) if cpc > 0 else len(payload)
            shown = payload[:typed]
            d.text((x + pad_x, yy), "$", font=fnt_b, fill=GREEN)
            draw_hl(d, shown, x + pad_x + text_w(d, "$ ", fnt), yy, fnt, TEXT, hl)
            cx = x + pad_x + text_w(d, "$ " + shown, fnt)
            if typed < len(payload):
                if cursor_on:
                    d.rectangle([cx + 2, yy + 2, cx + 2 + int(fs * 0.55), yy + lh - 4], fill=GREEN)
                last_cursor = (cx, yy)
                break
            else:
                last_cursor = (cx, yy)
            yy += lh
        else:
            if payload.startswith("#"):
                d.text((x + pad_x, yy), payload, font=fnt, fill=DIM)
            else:
                hl2 = [(str(a), tuple(b) if isinstance(b, list) else b) for a, b in hl]
                draw_hl(d, payload, x + pad_x, yy, fnt, CYAN, hl2)
            yy += lh
    # idle cursor after completion
    done_time = sched[-1][1] + (len(sched[-1][2]) * sched[-1][3] if sched[-1][0] == "cmd" else 0)
    if cursor_on and t > done_time and last_cursor is not None:
        cx, cy = last_cursor
        d.rectangle([cx + 4, cy + 2, cx + 4 + int(fs * 0.55), cy + lh - 4], fill=GREEN)
    return img

# ---------- overlays ----------
def draw_title(img, info, t):
    if not info:
        return img
    p = clamp01(t / 0.65)
    if p <= 0:
        return img
    a = ease(p)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    dy = int((1 - a) * 16)
    f = font(F_HINDI, info["size"])
    d.text((info["x"], info["y"] + dy), "", font=f, fill=TEXT)  # noop warm
    # redraw title text in TEXT color with alpha a and violet underline growing
    lw = int(200 * a)
    d.rectangle([info["x"], info["y"] + info["size"] + 22, info["x"] + lw, info["y"] + info["size"] + 26],
                fill=(124, 58, 237, int(255 * a)))
    img = Image.alpha_composite(img.convert("RGBA"), layer)
    # draw title text crisply (use hb mix not needed: titles have no arrows)
    d2 = ImageDraw.Draw(img)
    return img

def draw_notes(img, notes, t):
    if not notes:
        return img
    notes = sorted(notes, key=lambda n: (n["y"], n["x"]))
    for i, n in enumerate(notes):
        t0 = 0.45 + 0.40 * i
        p = clamp01((t - t0) / 0.45)
        if p <= 0:
            continue
        a = ease(p)
        dy = int((1 - a) * 20)
        # redraw the full slide region? No — we need region content: use full-slide re-render trick:
        # we composited base already; notes content is on FULL slide (slides/sceneNN.png).
        # Simplest: alpha-blend a crop from the FULL slide over the frame at offset dy.
        region = n["_full_crop"]
        if a < 1.0:
            blended = Image.blend(img.crop((n["x"], n["y"] + dy, n["x"] + n["w"], n["y"] + n["h"] + dy)),
                                  region, a)
        else:
            blended = region
        img.paste(blended, (n["x"], n["y"] + dy))
    return img

def main():
    spec = [l.split() for l in (ROOT / "spec/spec_final.txt").read_text().splitlines() if l.strip()]
    scenes = []
    for parts in spec:
        imgp, eff, aud = parts[0], parts[1], parts[2]
        with wave.open(str(ROOT / aud), "rb") as w:
            n, r = w.getnframes(), w.getframerate()
        scenes.append({"img": imgp, "eff": eff, "aud": aud, "n": n, "rate": r})

    cum = 0
    for s in scenes:
        s["f0"] = round(cum / s["rate"] * FPS)
        cum += s["n"]
        s["f1"] = round(cum / s["rate"] * FPS)
    total_frames = round(cum / scenes[0]["rate"] * FPS)
    print(f"{len(scenes)} scenes → {total_frames} frames")

    only = [int(a) for a in sys.argv[1:]] if len(sys.argv) > 1 else None
    for si, s in enumerate(scenes, 1):
        if only and si not in only:
            continue
        seg = SEG / f"scene{si:02d}.mp4"
        if seg.exists() and seg.stat().st_size > 10000:
            print(f"  scene {si:02d} cached")
            continue
        nf = s["f1"] - s["f0"]
        dur = nf / FPS
        full = Image.open(ROOT / s["img"]).convert("RGB")
        if full.size != (W, H):
            full = full.resize((W, H), Image.LANCZOS)
        meta = json.loads((ROOT / "slides_base" / f"scene{si:02d}.json").read_text())
        base = Image.open(ROOT / "slides_base" / f"scene{si:02d}_base.png").convert("RGB")
        # attach full crops for notes
        notes = []
        for n in meta["notes"]:
            n = dict(n)
            n["_full_crop"] = full.crop((n["x"], n["y"], n["x"] + n["w"], n["y"] + n["h"]))
            notes.append(n)
        # title string from full? regenerate: title drawn by base() suppressed; we redraw from REG text stored? 
        # we stored only coords; the full slide has the title — blend its crop instead.
        title_info = meta["title"]
        if title_info:
            _tf = font(F_HINDI, title_info["size"])
            _dummy = ImageDraw.Draw(Image.new("RGB", (8, 8)))
            _tw = text_w(_dummy, title_info["text"], _tf)
            box = (title_info["x"] - 2, title_info["y"] - 6,
                   title_info["x"] + _tw + 24, title_info["y"] + title_info["size"] + 40)
            title_info["_full_crop"] = full.crop(box)
            title_info["_box"] = box
        terms = []
        for lay in meta["terms"]:
            lay = dict(lay)
            sched, cpc = term_schedule(lay, dur)
            lay["_sched"] = sched
            terms.append(lay)

        crops = build_crops(base, s["eff"])
        last_state = None
        last_frame = None
        with _FFMPEGWriter(str(seg), FPS, (W, H)) as wr:
            for i in range(nf):
                t = i / FPS
                if s["eff"] in ("zoom", "fade", "pan"):
                    p = i / max(nf - 1, 1)
                    fr = crops[min(int(ease(p) * (len(crops) - 1)), len(crops) - 1)].copy()
                    if s["eff"] == "fade" and i < 15:
                        blk = Image.new("RGB", (W, H), (0, 0, 0))
                        fr = Image.blend(blk, fr, i / 15)
                else:
                    fr = base.copy()
                # title rise+fade (blend crop)
                if title_info:
                    pp = clamp01(t / 0.65)
                    if pp > 0:
                        a = ease(pp)
                        dy = int((1 - a) * 16)
                        bx = title_info["_box"]
                        region = title_info["_full_crop"]
                        dst = (bx[0], bx[1] + dy)
                        cur = fr.crop((dst[0], dst[1], dst[0] + region.width, dst[1] + region.height))
                        fr.paste(Image.blend(cur, region, a), dst)
                # notes staggered
                for k, n in enumerate(sorted(notes, key=lambda q: (q["y"], q["x"]))):
                    t0 = 0.45 + 0.40 * k
                    pp = clamp01((t - t0) / 0.45)
                    if pp <= 0:
                        continue
                    a = ease(pp)
                    dy = int((1 - a) * 20)
                    region = n["_full_crop"]
                    dst = (n["x"], n["y"] + dy)
                    cur = fr.crop((dst[0], dst[1], dst[0] + region.width, dst[1] + region.height))
                    fr.paste(Image.blend(cur, region, a), dst)
                # state key (terminal typing progress + cursor)
                if terms:
                    st = []
                    for lay in terms:
                        sc = lay["_sched"]
                        prog = []
                        for kind, t0, payload, cpc in sc:
                            if t < t0:
                                prog.append(0)
                            elif kind == "cmd":
                                prog.append(min(len(payload), int((t - t0) / cpc) if cpc > 0 else len(payload)))
                            else:
                                prog.append(1)
                        st.append(tuple(prog))
                    state = (tuple(st), int(t * 1.7) % 2)
                    if state == last_state and s["eff"] == "static" and last_frame is not None:
                        d1 = ImageDraw.Draw(fr)
                        p2 = (s["f0"] + i) / total_frames
                        d1.rectangle([0, H - 6, int(W * p2), H], fill=(16, 185, 129))
                        wr.append(last_frame)
                        continue
                    last_state = state
                # terminals: erase + type
                for lay in terms:
                    appear = clamp01((t - 0.25) / 0.3)
                    if appear <= 0:
                        continue
                    # erase region with local bg (sampled just above)
                    ex0, ey0 = lay["x"] - 4, lay["y"] - 4
                    ex1, ey1 = lay["x"] + lay["w"] + 4, lay["y"] + lay["h"] + 4
                    d0 = ImageDraw.Draw(fr)
                    bgc = fr.getpixel((max(2, lay["x"] + 4), max(2, lay["y"] - 12)))
                    d0.rectangle([ex0, ey0, ex1, ey1], fill=bgc)
                    cursor_on = int(t * 1.7) % 2 == 0
                    fr = draw_terminal_live(fr, lay, t, lay["_sched"], cursor_on)
                # progress bar
                d1 = ImageDraw.Draw(fr)
                p = (s["f0"] + i) / total_frames
                d1.rectangle([0, H - 6, W, H], fill=(24, 22, 44))
                d1.rectangle([0, H - 6, int(W * p), H], fill=(16, 185, 129))
                if terms:
                    last_frame = fr.copy()
                wr.append(fr)
        print(f"  scene {si:02d} rendered ({nf}f)", flush=True)

    # concat segments (stream copy)
    lst = SEG / "list.txt"
    lst.write_text("".join(f"file '{SEG / f'scene{si:02d}.mp4'}'\n" for si in range(1, len(scenes) + 1)))
    allv = ROOT / "final" / "video_all.mp4"
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    r = subprocess.run([ff, "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(allv)],
                       capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-600:])
        return 1
    # audio concat sample-exact
    narr = ROOT / "final" / "narr.wav"
    params_set = False
    with wave.open(str(narr), "wb") as dst:
        for s in scenes:
            with wave.open(str(ROOT / s["aud"]), "rb") as src:
                if not params_set:
                    dst.setparams(src.getparams()); params_set = True
                dst.writeframes(src.readframes(src.getnframes()))
    out = ROOT / "final" / "ep04-process-management.mp4"
    r = subprocess.run([ff, "-y", "-i", str(allv), "-i", str(narr), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest",
                        "-movflags", "+faststart", str(out)], capture_output=True, text=True)
    allv.unlink(missing_ok=True); narr.unlink(missing_ok=True)
    if r.returncode:
        print(r.stderr[-600:]); return 1
    print(f"wrote {out} — {out.stat().st_size // 1024 // 1024} MB")
    return 0

if __name__ == "__main__":
    sys.exit(main())
