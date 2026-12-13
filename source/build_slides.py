#!/usr/bin/env python3
"""Build 27 slides (1280x720) for 'Linux for Hackers EP05 — Process Management'.
Visual identity recreated from reference Short: indigo starfield bg, white bold
typography, colored label pills, macOS-style terminal with real captured output.
Hindi: Noto Sans Devanagari. All terminal text = real lab captures.
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FLAGS = {"term": False, "notes": False, "title": False}
REG = {"term": [], "notes": [], "title": None}

W, H = 1280, 720
TOP = (18, 12, 56)        # starfield top
BOT = (40, 16, 66)        # starfield bottom
TEXT = (240, 246, 252)
MUTED = (154, 164, 196)
DIM = (110, 120, 150)
GREEN = (52, 211, 153)
CYAN = (56, 189, 248)
YELLOW = (251, 211, 141)
RED = (251, 113, 133)
VIOLET = (167, 139, 250)
BLUE = (96, 165, 250)
ORANGE = (251, 146, 60)
TEAL = (45, 212, 191)
PINK = (244, 114, 182)
PANEL = (24, 20, 48)
PANEL2 = (32, 26, 62)
TERM_BG = (8, 9, 17)
TERM_BAR = (36, 32, 64)
WHITE = (255, 255, 255)

FONTS = Path("/home/user/linux-video/fonts")
OUT = Path("/home/user/linux-video/slides")
OUT.mkdir(exist_ok=True)
LAB = Path("/home/user/linux-video/lab")

import matplotlib
MPL = Path(matplotlib.__file__).parent / "mpl-data" / "fonts" / "ttf"

_hb = str(FONTS / "NotoSansDevanagari.ttf")
if not Path(_hb).exists():
    _hb = str(MPL / "DejaVuSans-Bold.ttf")
HINDI_BOLD = _hb

def F(path, size):
    return ImageFont.truetype(path, size)

def hb(s):  # hindi bold-ish (Noto variable font wght default ~400; use bigger sizes)
    return F(HINDI_BOLD, s)

def bd(s):  # latin bold
    return F(str(MPL / "DejaVuSans-Bold.ttf"), s)

def rg(s):
    return F(str(MPL / "DejaVuSans.ttf"), s)

def mono(s):
    return F(str(MPL / "DejaVuSansMono.ttf"), s)

def mono_b(s):
    return F(str(MPL / "DejaVuSansMono-Bold.ttf"), s)

# ---------------- background (starfield, cached) ----------------
_BG = None
def bg_base():
    global _BG
    if _BG is not None:
        return _BG.copy()
    img = Image.new("RGB", (W, H), TOP)
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        r = int(TOP[0] + (BOT[0] - TOP[0]) * t)
        g = int(TOP[1] + (BOT[1] - TOP[1]) * t)
        b = int(TOP[2] + (BOT[2] - TOP[2]) * t)
        for x in range(W):
            px[x, y] = (r, g, b)
    # soft violet blobs
    import numpy as np
    a = np.asarray(img, dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    for cx, cy, rad, col, amp in [
        (1080, 80, 420, (90, 50, 200), 0.28),
        (120, 640, 460, (70, 30, 160), 0.30),
        (640, 360, 700, (30, 20, 90), 0.18),
    ]:
        d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / (rad ** 2)
        wgt = np.exp(-d2)[..., None] * amp
        a = a * (1 - wgt) + np.array(col, dtype=np.float32) * wgt
    img = Image.fromarray(a.clip(0, 255).astype("uint8"))
    # stars
    rnd = random.Random(42)
    d = ImageDraw.Draw(img)
    for _ in range(190):
        x = rnd.randrange(W); y = rnd.randrange(H)
        s = rnd.choice([1, 1, 1, 2, 2, 3])
        c = rnd.choice([(255, 255, 255), (220, 230, 255), (190, 200, 255), (255, 240, 220)])
        a_ = 120 + rnd.randrange(120)
        col = tuple(int(v * a_ / 255) for v in c)
        if s == 1:
            d.point((x, y), fill=col)
        else:
            d.ellipse([x, y, x + s, y + s], fill=col)
    for _ in range(9):  # sparkle crosses
        x = rnd.randrange(60, W - 60); y = rnd.randrange(40, H - 40)
        ln = rnd.choice([5, 7, 9])
        d.line([x - ln, y, x + ln, y], fill=(230, 235, 255), width=1)
        d.line([x, y - ln, x, y + ln], fill=(230, 235, 255), width=1)
    _BG = img
    return img.copy()

# ---------------- helpers ----------------
def text_w(d, s, fnt):
    box = d.textbbox((0, 0), s, font=fnt)
    return box[2] - box[0]

def wrap(d, text, fnt, maxw):
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if text_w(d, t, fnt) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

def draw_wrap(d, text, fnt, x, y, maxw, fill, lh=None):
    lh = lh or int(fnt.size * 1.42)
    for i, ln in enumerate(wrap(d, text, fnt, maxw)):
        d.text((x, y + i * lh), ln, font=fnt, fill=fill)
    return y + len(wrap(d, text, fnt, maxw)) * lh

def pill(d, x, y, txt, fill, fg, fnt=None, pad=14, h=None, r=None):
    fnt = fnt or bd(20)
    tw = text_w(d, txt, fnt)
    h = h or int(fnt.size * 2.0)
    r = r or h // 2
    d.rounded_rectangle([x, y, x + tw + pad * 2, y + h], r, fill=fill)
    bb = d.textbbox((0, 0), txt, font=fnt)
    d.text((x + pad, y + (h - (bb[3] - bb[1])) // 2 - bb[1]), txt, font=fnt, fill=fg)
    return tw + pad * 2


def mix(d, x, y, s, size, fill, base="hb"):
    """Draw a line in Hindi font, splitting out chars the Hindi font lacks
    (→ etc.) and rendering those with DejaVu at the same size."""
    fhin = hb(size)
    flat = bd(int(size * 0.92))
    cur = ""
    cx = x
    for ch in s:
        need_latin = ch == "→"
        if need_latin:
            if cur:
                d.text((cx, y), cur, font=fhin, fill=fill)
                cx += text_w(d, cur, fhin)
                cur = ""
            # draw arrow centered vertically
            d.text((cx + 2, y - 2), ch, font=flat, fill=fill)
            cx += text_w(d, ch, flat) + 4
        else:
            cur += ch
    if cur:
        d.text((cx, y), cur, font=fhin, fill=fill)
    return cx + (text_w(d, cur, fhin) if cur else 0)

def base(idx, kicker=None, kicker_col=VIOLET, title=None, title_size=44, total=27):
    img = bg_base()
    d = ImageDraw.Draw(img)
    # top hairline
    d.rectangle([0, 0, W, 3], fill=(124, 58, 237))
    y = 34
    if kicker:
        w = pill(d, 60, y, kicker, (124, 58, 237, 255), WHITE, fnt=hb(17), pad=13, h=30)
    if title:
        ty = y + (46 if kicker else 0)
        if FLAGS["title"]:
            REG["title"] = {"x": 60, "y": ty, "size": title_size, "text": title}
        else:
            d.text((60, ty), title, font=hb(title_size), fill=TEXT)
            d.line([60, ty + title_size + 22, 60 + 200, ty + title_size + 22], fill=VIOLET, width=4)
    # footer
    d.rounded_rectangle([60, H - 52, 346, H - 18], 8, fill=PANEL2)
    d.text((76, H - 47), "LINUX FOR HACKERS", font=bd(16), fill=GREEN)
    d.text((282, H - 46), "EP 04", font=bd(16), fill=MUTED)
    d.text((W - 132, H - 48), f"{idx:02d}/{total:02d}", font=mono(19), fill=MUTED)
    return img, d

def terminal(d, lines, x=60, y=150, w=760, title="$ bash — process lab",
             fs=None, hl=None, min_h=None, lh_extra=16):
    """macOS-style terminal. lines: list of str. '$ ' cmd, '# ' muted, '! ' yellow.
    hl: list of (substr, color) highlight replacements (applies to output+cmd)."""
    hl = hl or []
    pad_x = 22
    usable = w - pad_x * 2
    if fs is None:
        fs = 23
        while fs >= 15:
            fnt_ = mono(fs)
            if all(text_w(d, strip_prefix(ln), fnt_) <= usable for ln in lines):
                break
            fs -= 1
    fnt = mono(fs)
    lh = fs + 13
    h = 54 + lh * len(lines) + 18
    if min_h:
        h = max(h, min_h)
    if FLAGS["term"]:
        REG["term"].append({"x": x, "y": y, "w": w, "h": h, "fs": fs,
                            "lines": lines, "title": title,
                            "hl": [list(hh) for hh in hl]})
        return y + h
    d.rounded_rectangle([x, y, x + w, y + h], 12, fill=TERM_BG, outline=(60, 54, 100), width=1)
    d.rounded_rectangle([x, y, x + w, y + 40], 12, fill=TERM_BAR)
    d.rectangle([x, y + 26, x + w, y + 40], fill=TERM_BAR)
    for i, c in enumerate([RED, YELLOW, GREEN]):
        d.ellipse([x + 16 + i * 24, y + 13, x + 28 + i * 24, y + 25], fill=c)
    import re as _re
    if _re.search(r"[\u0900-\u097F]", title):
        d.text((x + w - text_w(d, title, hb(15)) - 18, y + 11), title, font=hb(15), fill=MUTED)
    else:
        d.text((x + w - text_w(d, title, mono(15)) - 18, y + 11), title, font=mono(15), fill=MUTED)
    yy = y + 54
    for ln in lines:
        if ln.startswith("$"):
            d.text((x + pad_x, yy), "$", font=mono_b(fs), fill=GREEN)
            draw_hl(d, ln[1:].strip(), x + pad_x + text_w(d, "$ ", mono(fs)), yy, fnt, TEXT, hl)
        elif ln.startswith("#"):
            d.text((x + pad_x, yy), ln, font=fnt, fill=DIM)
        elif ln.startswith("! "):
            d.text((x + pad_x, yy), ln, font=fnt, fill=YELLOW)
        else:
            draw_hl(d, ln, x + pad_x, yy, fnt, CYAN, hl)
        yy += lh
    return y + h

def strip_prefix(ln):
    return ln[1:].strip() if ln.startswith("$") else ln

def draw_hl(d, s, x, y, fnt, base_col, hl):
    """draw with substring highlights, splitting left to right"""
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

def note_card(d, x, y, w, lines, color=VIOLET, title=None, h=None):
    """lines: list of (text, font, color)"""
    pad = 20
    if h is None:
        hh = pad * 2 + (38 if title else 0) + 10
        for txt, fnt, col in lines:
            hh += int(fnt.size * 1.6)
        h = hh
    if FLAGS["notes"]:
        REG["notes"].append({"x": x, "y": y, "w": w, "h": h})
        return y + h
    d.rounded_rectangle([x, y, x + w, y + h], 12, fill=PANEL, outline=(70, 60, 120), width=1)
    d.rectangle([x, y, x + 6, y + h], fill=color)
    yy = y + pad
    if title:
        d.text((x + pad + 8, yy), title, font=hb(21), fill=color)
        yy += 36
    for txt, fnt, col in lines:
        if "→" in txt and fnt.size >= 16 and fnt.path == HINDI_BOLD:
            mix(d, x + pad + 8, yy, txt, fnt.size, col)
        else:
            d.text((x + pad + 8, yy), txt, font=fnt, fill=col)
        yy += int(fnt.size * 1.5)
    return y + h

def keycap(d, x, y, key, label, color=CYAN, kw=64, kh=44):
    d.rounded_rectangle([x, y, x + kw, y + kh], 8, fill=(30, 26, 58), outline=color, width=2)
    fnt = mono_b(20)
    tw = text_w(d, key, fnt)
    d.text((x + (kw - tw) // 2, y + (kh - 20) // 2 - 3), key, font=fnt, fill=color)
    d.text((x + kw + 14, y + 10), label, font=hb(20), fill=TEXT)

def load_txt(name, n=None):
    lines = [l.rstrip() for l in (LAB / name).read_text(encoding="utf-8").splitlines()]
    lines = [l for l in lines if l.strip()]
    return lines[:n] if n else lines

def canvas_label(d, x, y, txt, col=MUTED, size=17):
    d.text((x, y), txt, font=hb(size), fill=col)

# ======================= SCENES =======================

def s01_intro(idx=1):
    img = bg_base()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 3], fill=(124, 58, 237))
    # pill row
    pill(d, 60, 62, "LINUX FOR HACKERS", GREEN, (10, 30, 20), fnt=bd(19), pad=16, h=36)
    pill(d, 316, 62, "EPISODE 04", MUTED, (24, 22, 40), fnt=bd(19), pad=16, h=36)
    # big title
    d.text((60, 148), "Process", font=bd(96), fill=WHITE)
    d.text((60, 258), "Management", font=bd(96), fill=WHITE)
    d.text((64, 388), "प्रोसेस मैनेजमेंट — लिनक्स की असली ताकत", font=hb(40), fill=VIOLET)
    d.text((64, 452), "ps  ·  top  ·  htop  ·  kill  ·  signals  ·  jobs", font=mono(24), fill=CYAN)
    # right planet-ish process ring
    cx, cy = 1040, 420
    d.ellipse([cx - 150, cy - 150, cx + 150, cy + 150], fill=(30, 24, 66), outline=VIOLET, width=3)
    d.ellipse([cx - 100, cy - 100, cx + 100, cy + 100], fill=(24, 18, 54), outline=(90, 70, 170), width=2)
    for ang, name in [(-60, "PID"), (30, "PPID"), (120, "STAT"), (210, "SIG")]:
        import math
        px = cx + 125 * math.cos(math.radians(ang))
        py = cy + 125 * math.sin(math.radians(ang))
        w = pill(d, px - text_w(d, name, bd(17)) // 2 - 12, py - 15, name, (124, 58, 237), WHITE, fnt=bd(17), pad=12, h=30)
        px += 0
    d.text((cx - 52, cy - 16), "bash", font=mono_b(26), fill=GREEN)
    d.text((cx - 70, cy + 22), "root@linux", font=mono(15), fill=MUTED)
    # bottom row
    d.text((64, 560), "रीयल टर्मिनल  ·  असली आउटपुट  ·  हिंदी में आसान भाषा", font=hb(26), fill=TEXT)
    d.rounded_rectangle([60, H - 52, 346, H - 18], 8, fill=PANEL2)
    d.text((76, H - 47), "LINUX FOR HACKERS", font=bd(16), fill=GREEN)
    d.text((282, H - 46), "EP 04", font=bd(16), fill=MUTED)
    d.text((W - 132, H - 48), "01/27", font=mono(19), fill=MUTED)
    return img

def s02(idx=2):
    img, d = base(idx, "परिचय", VIOLET, "लिनक्स के अंदर: एक अनदेखा शहर")
    d.text((60, 170), "सिस्टम चालू होते ही पहला प्रोसेस जन्म लेता है —", font=hb(30), fill=TEXT)
    y = 224
    steps = [("PID 1", "systemd", GREEN), ("", "sshd", CYAN), ("", "bash", VIOLET), ("", "aapka command", YELLOW)]
    x = 60
    for i, (p, n, c) in enumerate(steps):
        w = pill(d, x, y, n, (36, 30, 70), c, fnt=bd(24), pad=22, h=52)
        if p:
            d.text((x + 10, y - 30), p, font=mono_b(17), fill=c)
        x += w + 8
        if i < 3:
            d.text((x + 2, y + 12), "→", font=bd(26), fill=MUTED)
            x += 44
    note_card(d, 60, 330, 560, [
        ("हर प्रोसेस का एक बाप होता है —", hb(24), TEXT),
        ("सिवाय PID 1 के। वही पूरे शहर", hb(24), TEXT),
        ("का मेयर है: systemd।", hb(24), VIOLET),
    ], color=GREEN, title="याद रखिए")
    note_card(d, 650, 330, 570, [
        ("कोई प्रोग्राम स्लो हो, पोर्ट ब्लॉक हो", hb(22), TEXT),
        ("या सर्विस क्रैश हो — जवाब हमेशा", hb(22), TEXT),
        ("प्रोसेस की दुनिया में मिलता है।", hb(22), CYAN),
    ], color=CYAN, title="हैकर की सोच")
    d.text((60, 540), "आज हम इसी शहर में घूमेंगे — देखेंगे, समझेंगे, और काबू करेंगे।", font=hb(26), fill=MUTED)
    return img

def s03(idx=3):
    img, d = base(idx, "प्रोसेस क्या है?", VIOLET, "प्रोग्राम vs प्रोसेस")
    note_card(d, 60, 168, 280, [
        ("डिस्क पर पड़ी बाइनरी", hb(19), MUTED),
        ("./server", mono(22), TEXT),
        ("सोया हुआ · बेजान", hb(21), MUTED),
    ], color=MUTED, title="प्रोग्राम")
    d.text((352, 240), "→", font=bd(40), fill=VIOLET)
    note_card(d, 400, 168, 300, [
        ("रैम + CPU में ज़िंदा", hb(19), MUTED),
        ("अपनी PID, मेमोरी, स्टेट", hb(19), MUTED),
        ("चल रहा · साँस ले रहा", hb(21), GREEN),
    ], color=GREEN, title="प्रोसेस")
    note_card(d, 60, 400, 400, [
        ("एक प्रोग्राम → कई प्रोसेस", hb(22), TEXT),
        ("10 टर्मिनल → 10 bash", hb(19), CYAN),
        ("हर एक की अपनी PID", hb(19), MUTED),
    ], color=YELLOW, title="ध्यान दीजिए")
    note_card(d, 490, 400, 730, [
        ("CPU एक बार में एक ही काम करती है, पर इतनी तेज़ी से", hb(23), TEXT),
        ("प्रोसेस बदलती है कि लगता है सब साथ चल रहा है —", hb(23), TEXT),
        ("इसे टाइम शेयरिंग कहते हैं।", hb(23), VIOLET),
    ], color=VIOLET, title="टाइम शेयरिंग")
    return img

def s04(idx=4):
    img, d = base(idx, "पहचान", VIOLET, "PID और PPID — हर प्रोसेस की जन्मपत्री")
    t = terminal(d, [
        "$ echo $$",
        "4127",
        "$ ps -o pid,ppid,stat,cmd -p 7105",
        "    PID    PPID STAT CMD",
        "   7105    7104 S    python3 -c 'import time; time.sleep(20)'",
        "$ ps -o pid,ppid,stat,cmd -p 7104",
        "    PID    PPID STAT CMD",
        "   7104    7099 S    /bin/bash ./ppid_demo.sh",
    ], y=160, w=770, hl=[("7104", YELLOW), ("7099", ORANGE), ("PPID", VIOLET), ("4127", GREEN)])
    note_card(d, 860, 160, 360, [
        ("PID — अपनी ID", hb(22), GREEN),
        ("PPID — पैरेंट की ID", hb(22), YELLOW),
        ("echo $$ → shell की PID", hb(17), CYAN),
        ("PID 1 = systemd, ट्री की जड़", hb(18), VIOLET),
    ], color=GREEN, title="दो ID याद रखिए")
    d.text((60, 560), "bash (7099) -> bash (7104) -> python (7105) — यही चेन ऊपर तक जाती है", font=hb(24), fill=MUTED)
    return img

def s05(idx=5):
    img, d = base(idx, "STAT कॉलम", VIOLET, "प्रोसेस की 5 हालतें")
    rows = [("R", "Running", "CPU पर चल रही", GREEN),
            ("S", "Sleeping", "इंतज़ार में (keyboard, timer)", CYAN),
            ("D", "Disk sleep", "uninterruptible — सिग्नल भी नहीं", YELLOW),
            ("T", "Stopped", "Ctrl+Z से रुकी हुई", ORANGE),
            ("Z", "Zombie", "मरी, पर पैरेंट ने खबर नहीं पढ़ी", RED)]
    y = 168
    for code, nm, desc, c in rows:
        d.rounded_rectangle([60, y, 660, y + 58], 10, fill=PANEL)
        d.rounded_rectangle([60, y, 124, y + 58], 10, fill=(c[0] // 4 + 18, c[1] // 4 + 14, c[2] // 4 + 40))
        d.text((82, y + 10), code, font=mono_b(30), fill=c)
        d.text((146, y + 6), nm, font=bd(22), fill=TEXT)
        d.text((146, y + 34), desc, font=hb(18), fill=MUTED)
        y += 68
    zomb = load_txt("14-zombie.txt", 3)
    zomb[0] = '$ ps -eo pid,ppid,stat,cmd | grep zombie'
    zomb = [z.replace(' | grep -v grep', '') for z in zomb]
    terminal(d, zomb, x=680, y=168, w=540, title="$ real capture — zombie")
    note_card(d, 680, 320, 540, [
        ("Zombie RAM नहीं खाती, पर PID टेबल", hb(20), TEXT),
        ("में जगह रोकती है। इलाज — पैरेंट को", hb(20), TEXT),
        ("रीस्टार्ट करो / सिग्नल भेजो।", hb(20), RED),
    ], color=RED, title="ज़ॉम्बी से बचो")
    return img

def s06(idx=6):
    img, d = base(idx, "Foreground / Background", VIOLET, "& लगाओ — काम पीछे, प्रॉम्प्ट आगे")
    t1 = terminal(d, load_txt("13-jobs.txt", 7), y=160, w=600, title="$ jobs — real capture",
                  hl=[("[1]", GREEN), ("[2]", YELLOW), ("Running", CYAN), ("Terminated", RED), ("^C", RED)])
    note_card(d, 700, 160, 520, [
        ("cmd & -> background जॉब", hb(19), GREEN),
        ("jobs -> चल रही जॉब्स की लिस्ट", hb(19), TEXT),
        ("Ctrl+Z -> pause + background", hb(19), YELLOW),
        ("bg / fg -> चलाओ / वापस लाओ", hb(19), CYAN),
        ("कमांड का आगे-पीछे होना ही", hb(20), MUTED),
        ("job control है।", hb(20), MUTED),
    ], color=YELLOW, title="जॉब कंट्रोल — 4 शॉर्टकट")
    return img

def s07(idx=7):
    img, d = base(idx, "ps", VIOLET, "ps — सिस्टम की फोटो")
    terminal(d, load_txt("03-ps-aux.txt", 8), y=160, w=800, title="$ ps aux — real capture",
             hl=[("root", ORANGE), ("Ss", GREEN), ("S ", CYAN), ("[kthreadd]", MUTED)])
    note_card(d, 890, 160, 330, [
        ("a — सबके प्रोसेस", hb(18), TEXT),
        ("u — यूज़र फॉर्मेट", hb(18), TEXT),
        ("x — जिनका TTY नहीं", hb(18), TEXT),
        ("ps = snapshot", hb(21), VIOLET),
        ("TOP = live", hb(21), CYAN),
    ], color=VIOLET, title="ps aux का मतलब")
    d.text((60, 560), "ps -ef · full format, UID समेत | आगे: pipe + grep", font=hb(23), fill=MUTED)
    return img

def s08(idx=8):
    img, d = base(idx, "ps aux — कॉलम", VIOLET, "ps aux की 11 चीज़ें — असली पावर")
    cols = [("USER", "किसका", ORANGE), ("PID", "पहचान", GREEN), ("%CPU", "CPU हिस्सा", CYAN),
            ("%MEM", "RAM हिस्सा", CYAN), ("VSZ", "virtual", MUTED), ("RSS", "real RAM", MUTED),
            ("TTY", "टर्मिनल?", MUTED), ("STAT", "स्टेट", GREEN), ("START", "कब से", YELLOW),
            ("TIME", "CPU time", YELLOW), ("COMMAND", "कमांड", VIOLET)]
    x, y = 60, 170
    for i, (k, v, c) in enumerate(cols):
        w = max(text_w(d, k, mono_b(19)), text_w(d, v, hb(17))) + 44
        if x + w > 1230:
            x = 60; y += 76
        d.rounded_rectangle([x, y, x + w, y + 62], 10, fill=PANEL)
        d.text((x + 14, y + 8), k, font=mono_b(19), fill=c)
        d.text((x + 14, y + 34), v, font=hb(17), fill=MUTED)
        x += w + 14
    note_card(d, 60, y + 84, 1170, [
        ("हैकर की नज़र: पहले STAT → फिर %CPU → फिर %MEM। जो रैम का 90% खा रहा है, वही सिस्टम", hb(21), TEXT),
        ("को धीमा कर रहा है — अगले स्लाइड में उसे लाइव पकड़ेंगे (top)।", hb(21), CYAN),
    ], color=CYAN, title="पढ़ने का तरीका")
    return img

def s09(idx=9):
    img, d = base(idx, "Process Tree", VIOLET, "कौन किसका बाप — ps --forest")
    terminal(d, load_txt("05-forest.txt", 9), y=160, w=720, title="$ ps -eo pid,ppid,stat,cmd --forest",
             hl=[("\\_", VIOLET), ("[kthreadd]", MUTED), ("I<", YELLOW)])
    note_card(d, 810, 160, 410, [
        ("PPID का पूरा रिश्ता", hb(22), GREEN),
        ("पेड़ की शक्ल में", hb(22), GREEN),
        ("[ ] वाले = kernel प्रोसेस", hb(17), YELLOW),
        ("कोई टर्मिनल नहीं", hb(18), MUTED),
    ], color=GREEN)
    pst = [ln[:44] for ln in load_txt("11-pstree.txt", 5)]
    t2 = terminal(d, pst, x=810, y=352, w=410, title="$ pstree -p", fs=13,
                  hl=[("systemd", GREEN), ("(1)", YELLOW)])
    d.text((60, 560), "जब भी सस्पिशियस प्रोसेस दिखे — pstree से उसका पूरा खानदान देखिए।", font=hb(25), fill=TEXT)
    return img

def s10(idx=10):
    img, d = base(idx, "top", VIOLET, "top — लाइव मॉनिटर")
    terminal(d, load_txt("21-top-mem.txt", 9), y=160, w=790, title="$ top -b -n 1 — real capture",
             fs=19, hl=[("load average", YELLOW), ("Tasks:", GREEN), ("zombie", RED), ("95.2 id", CYAN)])
    note_card(d, 880, 160, 340, [
        ("load average 1/5/15 min", mono(15), YELLOW),
        ("tasks: running/sleep", hb(18), TEXT),
        ("%CPU, %MEM bars", hb(18), TEXT),
        ("सबसे ऊपर = सबसे भारी", hb(18), RED),
        ("q → बाहर", hb(18), MUTED),
    ], color=YELLOW, title="क्या देखें")
    d.text((60, 560), "सिस्टम स्लो? सबसे पहले top खोलिए — चोर रंगे हाथ।", font=hb(25), fill=TEXT)
    return img

def s11(idx=11):
    img, d = base(idx, "top शॉर्टकट", VIOLET, "5 कीज़ — और आप डैशबोर्ड के बादशाह")
    keys = [("1", "हर CPU कोर अलग", CYAN), ("M", "RAM से सॉर्ट", GREEN),
            ("P", "CPU से सॉर्ट", YELLOW), ("k", "PID देकर kill", RED), ("q", "बाहर निकलो", MUTED)]
    y = 178
    for k, lab, c in keys:
        keycap(d, 60, y, k, lab, c, kw=60, kh=46)
        y += 78
    note_card(d, 560, 178, 660, [
        ("r -> nice बदलो   ·   c -> पूरा कमांड", hb(19), TEXT),
        ("top के अंदर सब लाइव है —", hb(22), CYAN),
        ("ps + kill + renice तीनों एक जगह।", hb(22), CYAN),
    ], color=CYAN, title="बोनस")
    note_card(d, 560, 400, 660, [
        ("Ctrl+C -> SIGINT (बंद)", hb(19), RED),
        ("Ctrl+Z -> SIGSTOP (पॉज़)", hb(19), YELLOW),
        ("jobs -> नंबर देखो", hb(19), GREEN),
    ], color=RED, title="टर्मिनल कंट्रोल")
    d.text((60, 560), "यही पाँच कीज़ रट लीजिए — इंटरव्यू में भी पूछी जाती हैं।", font=hb(25), fill=MUTED)
    return img

def s12(idx=12):
    img, d = base(idx, "PID खोजें", VIOLET, "pgrep · pidof · top -p — नाम से पहचान तक")
    t = terminal(d, [
        "$ pgrep -a sleep",
        "4006 sleep 300",
        "4007 sleep 301",
        "4008 sleep 302",
        "$ pidof python3",
        "460 495 496",
        "$ top -p 460",
        "# only PID 460 live — baaki sab hidden",
    ], y=160, w=640, title="नाम से PID — real capture",
        hl=[("4006", GREEN), ("4007", GREEN), ("4008", GREEN), ("460", YELLOW), ("495", YELLOW), ("496", YELLOW)])
    note_card(d, 740, 160, 480, [
        ("pgrep -a -> PID + कमांड", hb(18), CYAN),
        ("pidof -> program की सारी PID", hb(18), TEXT),
        ("top -p -> एक प्रोसेस पर ज़ूम", hb(18), VIOLET),
        ("क्रम: पहचानो → फैसला करो", hb(20), GREEN),
    ], color=GREEN, title="तीन कमांड, एक काम")
    return img

def s13(idx=13):
    img, d = base(idx, "htop", VIOLET, "htop — top का रंगीन, स्मार्ट भाई")
    # frame mock of htop
    x, y, w, h = 60, 160, 760, 380
    d.rounded_rectangle([x, y, x + w, y + h], 12, fill=TERM_BG, outline=(60, 54, 100), width=1)
    d.rounded_rectangle([x, y, x + w, y + 38], 12, fill=TERM_BAR)
    for i, c in enumerate([RED, YELLOW, GREEN]):
        d.ellipse([x + 16 + i * 24, y + 12, x + 28 + i * 24, y + 24], fill=c)
    d.text((x + w - 120, y + 10), "htop", font=mono(15), fill=MUTED)
    # core bars
    bx = x + 16
    for i in range(2):
        d.text((bx, y + 48), f"{i}", font=mono(14), fill=MUTED)
        d.rectangle([bx + 18, y + 48, bx + 300, y + 60], fill=(30, 44, 50))
        d.rectangle([bx + 18, y + 48, bx + 18 + 96, y + 60], fill=GREEN)
        d.rectangle([bx + 118, y + 48, bx + 178, y + 60], fill=RED)
        d.rectangle([bx + 182, y + 48, bx + 232, y + 60], fill=CYAN)
        bx += 330
    d.text((x + 16, y + 70), "Mem[||||||||       407M/1.94G]", font=mono(15), fill=GREEN)
    d.text((x + 420, y + 70), "Swp[0K/0K]", font=mono(15), fill=MUTED)
    hdr = "  PID USER      PRI  NI  VIRT   RES   S  CPU%  MEM%   TIME+  Command"
    d.text((x + 12, y + 100), hdr, font=mono_b(15), fill=MUTED)
    # real values from captured htop run (12-htop.txt)
    rows = [("1", "root", "23672", "4828", "S", "0.2", "0:00.25", "/sbin/init"),
            ("300", "root", "36652", "4088", "S", "0.2", "0:00.12", "systemd-journald"),
            ("338", "systemd-ne", "20792", "1444", "S", "0.1", "0:00.03", "systemd-networkd"),
            ("460", "root", "256336", "80600", "S", "0.0", "0:02.04", "python3 jupyter-serv"),
            ("495", "root", "171576", "48292", "S", "0.0", "0:01.19", "python /root/.server")]
    for i, (p, u, virt, res, st, c, t, cmd) in enumerate(rows):
        yy = y + 126 + i * 22
        d.text((x + 12, yy), f"{p:>4} {u:<12} {20:>3} {0:>3} {virt:>7} {res:>6}   {st} {float(c):5.1f}  {0.2:4.1f}  {t}  {cmd}",
               font=mono(13), fill=CYAN if i else TEXT)
    # F-key bar
    fkeys = [("F1Help", MUTED), ("F3Search", CYAN), ("F6SortBy", YELLOW), ("F9Kill", RED), ("F10Quit", MUTED)]
    fx = x + 12
    for nm, c in fkeys:
        d.rounded_rectangle([fx, y + h - 30, fx + 88, y + h - 8], 4, fill=(30, 28, 52))
        d.text((fx + 6, y + h - 27), nm, font=mono(12), fill=c)
        fx += 96
    note_card(d, 850, 160, 370, [
        ("F3 → search", mono(17), CYAN),
        ("F6 → sort menu", mono(17), YELLOW),
        ("F9 → kill menu", mono(17), RED),
        ("F7/F8 → nice −/+", mono(17), TEXT),
        ("arrow keys → scroll", mono(17), MUTED),
    ], color=CYAN, title="इंटरेक्टिव जादू")
    d.text((60, 566), "sudo apt install htop  —", font=mono(20), fill=MUTED)
    d.text((60 + text_w(d, "sudo apt install htop  — ", mono(20)), 561), "एक बार इंस्टॉल, आजीवन मज़ा।", font=hb(21), fill=MUTED)
    return img

def s14(idx=14):
    img, d = base(idx, "सिग्नल्स", VIOLET, "Linux Signals — प्रोसेस से बातचीत का तरीका")
    d.text((60, 162), "सिग्नल = सॉफ्टवेयर इंटरप्ट (कर्नेल से प्रोसेस को सूचना)", font=hb(26), fill=MUTED)
    rows = [("SIGTERM", "15", "विनम्र अनुरोध — साफ बंद हो", GREEN),
            ("SIGKILL", "9", "नो रहम — फौरन खत्म", RED),
            ("SIGINT", "2", "Ctrl+C — interrupt", YELLOW),
            ("SIGSTOP", "19", "फ्रीज़ (Ctrl+Z)", CYAN),
            ("SIGCONT", "18", "फ्रीज़ से वापस चालू", VIOLET),
            ("SIGHUP", "1", "टर्मिनल बंद — रीलोड/एग्ज़िट", ORANGE)]
    y = 218
    for nm, num, desc, c in rows:
        d.rounded_rectangle([60, y, 610, y + 56], 10, fill=PANEL)
        d.text((80, y + 12), nm, font=mono_b(23), fill=c)
        wnum = pill(d, 260, y + 13, num, (c[0] // 4, c[1] // 4, c[2] // 4 + 30), c, fnt=mono_b(19), pad=12, h=30)
        d.text((320, y + 14), desc, font=hb(20), fill=TEXT)
        y += 64
    t = terminal(d, load_txt("06-kill-l.txt", 4), x=640, y=218, w=580, title="$ kill -l — real list",
                 fs=17, hl=[("9) SIGKILL", RED), ("15) SIGTERM", GREEN), ("2) SIGINT", YELLOW), ("19) SIGSTOP", CYAN)])
    return img

def s15(idx=15):
    img, d = base(idx, "kill", VIOLET, "kill — नाम गलत, काम सही: ये डाकिया है")
    t = terminal(d, [
        "$ ./trap_demo.sh &",
        "[1] 6543",
        "$ kill -TERM 6543",
        "$ cat /tmp/trap2.out",
        "process ready, PID=6543",
        "! SIGTERM mila! cleanup ho raha hai... exit 0",
    ], y=160, w=700, title="$ real capture — signal delivery",
        hl=[("SIGTERM mila", GREEN), ("[1] 6543", YELLOW), ("6543", YELLOW)])
    note_card(d, 790, 160, 430, [
        ("kill PID → SIGTERM भेजो", hb(18), GREEN),
        ("kill -9 PID → SIGKILL", mono(17), RED),
        ("kill -15 PID → SIGTERM नाम से", hb(18), CYAN),
        ("पहले 15, फिर 9", hb(23), YELLOW),
    ], color=GREEN, title="तीन तरीके")
    d.text((60, 555), "दूसरे यूज़र की प्रोसेस? sudo चाहिए। यही सिस्टम की सुरक्षा है।", font=hb(24), fill=MUTED)
    return img

def s16(idx=16):
    img, d = base(idx, "graceful vs force", VIOLET, "पहले 15, फिर 9 — यही SOP है")
    # ladder
    steps = [("1", "SIGTERM भेजो", "kill PID", GREEN),
             ("2", "इंतज़ार करो", "exit? खत्म — OK", YELLOW),
             ("3", "फिर भी ज़िंदा?", "kill -9 PID", RED)]
    y = 190
    for num, t1, t2, c in steps:
        d.ellipse([70, y, 130, y + 60], fill=(c[0] // 4 + 16, c[1] // 4 + 12, c[2] // 4 + 36), outline=c, width=3)
        d.text((92, y + 10), num, font=bd(26), fill=c)
        d.text((160, y + 4), t1, font=hb(28), fill=TEXT)
        if any('\u0900' <= ch <= '\u097F' for ch in t2):
            d.text((160, y + 36), t2, font=hb(18), fill=MUTED)
        else:
            d.text((160, y + 36), t2, font=mono(18), fill=MUTED)
        if num != "3":
            d.line([100, y + 62, 100, y + 96], fill=MUTED, width=2)
        y += 104
    note_card(d, 620, 190, 600, [
        ("डेटाबेस चल रहा हो और kill -9", hb(24), RED),
        ("कर दिया — डेटा करप्ट हो सकता है।", hb(24), RED),
        ("SIGTERM प्रोसेस को फाइनल काम", hb(22), TEXT),
        ("लिखने का मौका देता है।", hb(22), TEXT),
        ("SIGKILL किसी भी हालत में रोका नहीं जा सकता।", hb(22), MUTED),
    ], color=RED, title="क्यों मायने रखता है")
    return img

def s17(idx=17):
    img, d = base(idx, "killall", VIOLET, "killall — नाम से, एक बार में सब")
    t = terminal(d, load_txt("10-killall.txt", 10), y=160, w=660,
                 title="$ killall sleep — real capture",
                 hl=[("4006", GREEN), ("4007", GREEN), ("4008", GREEN), ("(koi", YELLOW)])
    note_card(d, 750, 160, 470, [
        ("killall नाम से मारता है,", hb(19), TEXT),
        ("इसलिए ज़रूरी सर्विस भी जा सकती है।", hb(19), TEXT),
        ("पहले pgrep -a से झाँको,", hb(20), GREEN),
        ("फिर killall।", hb(20), GREEN),
        ("pkill -f script.py -> pattern से", hb(17), CYAN),
    ], color=YELLOW, title="सावधानी")
    return img

def s18(idx=18):
    img, d = base(idx, "trap", VIOLET, "trap — सिग्नल पकड़ने का जाल")
    t = terminal(d, [
        "$ cat trap_demo.sh",
        "trap 'echo \"SIGTERM mila! cleanup ho raha hai... exit 0\"' TERM",
        "echo \"process ready, PID=$$\"",
        "while true; do sleep 1; done",
        "$ ./trap_demo.sh &   # chalao",
        "$ kill -TERM <PID>   # signal bhejo",
    ], y=160, w=740, title="$ shell script — signal handler", fs=17,
        hl=[("trap", VIOLET), ("SIGTERM mila", GREEN), ("TERM", YELLOW)])
    note_card(d, 830, 160, 390, [
        ("trap = जब सिग्नल आए, ये करो", hb(20), TEXT),
        ("सर्वर shutdown पर data", hb(20), MUTED),
        ("save — यही pattern है", hb(20), CYAN),
        ("TERM पर न मरे? शायद trap है!", hb(19), YELLOW),
    ], color=VIOLET, title="कब काम आता है")
    d.text((60, 555), "और अगर जान-बूझकर ignore हो — तो SIGKILL ही अंतिम उपाय।", font=hb(24), fill=MUTED)
    return img

def s19(idx=19):
    img, d = base(idx, "nice / renice", VIOLET, "प्रायोरिटी — किसे पहले CPU मिले?")
    t = terminal(d, load_txt("16-renice.txt", 9), y=160, w=700, title="$ nice + renice — real capture",
                 hl=[("5", YELLOW), ("15", GREEN), ("old priority", VIOLET)])
    note_card(d, 790, 160, 430, [
        ("niceness: −20 → +19", mono(18), TEXT),
        ("कम नंबर = ज़्यादा प्रायोरिटी", hb(20), GREEN),
        ("डिफ़ॉल्ट = 0", hb(18), MUTED),
        ("भारी backup को nice − करो", hb(18), CYAN),
        ("→ UI बिल्कुल स्मूथ", hb(18), CYAN),
    ], color=GREEN, title="niceness स्केल")
    return img

def s20(idx=20):
    img, d = base(idx, "jobs", VIOLET, "Job Control — एक टर्मिनल, कई काम")
    jl = load_txt("13-jobs.txt", 10)
    t = terminal(d, jl, y=160, w=640, title="$ jobs · fg · kill %n",
                 hl=[("[1]", GREEN), ("[2]", YELLOW), ("Running", CYAN), ("Terminated", RED), ("^C", RED)])
    keys = [("Ctrl+C", "SIGINT — बंद", RED), ("Ctrl+Z", "SIGSTOP — पॉज़", YELLOW),
            ("bg", "पीछे चालू", GREEN), ("fg", "सामने लाओ", CYAN), ("jobs", "लिस्ट देखो", VIOLET)]
    y = 168
    for k, lab, c in keys:
        keycap(d, 730, y, k, lab, c, kw=110, kh=46)
        y += 74
    d.text((60, 620), "जॉब नंबर सिर्फ आपकी शेल का है — असली पहचान अभी भी PID है।", font=hb(22), fill=MUTED)
    return img

def s21(idx=21):
    img, d = base(idx, "ज़िंदगी की कहानी", VIOLET, "एक प्रोसेस की पूरी जर्नी")
    # fork -> exec -> run -> exit
    stages = [("fork()", "पैरेंट ने जन्म दिया", "child PID नई", GREEN),
              ("exec()", "प्रोग्राम लोड हुआ", "top par aaya", CYAN),
              ("running", "CPU पर चला", "R / S state", YELLOW),
              ("exit()", "काम खत्म", "Z → पैरेंट ने पढ़ा", ORANGE),
              ("reaped", "एंट्री हटी", "PID free", VIOLET)]
    x = 60
    for i, (nm, d1, d2, c) in enumerate(stages):
        d.rounded_rectangle([x, 190, x + 210, 330], 14, fill=PANEL, outline=c, width=2)
        d.text((x + 20, 206), nm, font=mono_b(26), fill=c)
        d.text((x + 20, 252), d1, font=hb(19), fill=TEXT)
        if "→" in d2:
            mix(d, x + 20, 288, d2, 16, MUTED)
        else:
            d.text((x + 20, 288), d2, font=hb(16), fill=MUTED)
        x += 236
        if i < 4:
            d.text((x - 22, 244), "→", font=bd(24), fill=MUTED)
    note_card(d, 60, 380, 560, [
        ("मरने से पहले प्रोसेस अपना exit", hb(21), TEXT),
        ("status पैरेंट को सौंपती है।", hb(21), TEXT),
        ("पैरेंट नहीं पढ़ता → ज़ॉम्बी (Z)।", hb(21), RED),
    ], color=RED, title="exit की कहानी")
    note_card(d, 650, 380, 570, [
        ("बाप मर जाए → बच्चा अनाथ", hb(21), TEXT),
        ("re-parenting: PID 1 systemd", hb(21), CYAN),
        ("उन्हें गोद ले लेता है।", hb(21), CYAN),
    ], color=CYAN, title="अनाथ बच्चे")
    return img

def s22(idx=22, silent=True):
    img, d = base(idx, "Playbook", VIOLET, "हैंग सिस्टम की जाँच — 5 स्टेप फ्लोचार्ट")
    steps = [("1", "top खोलो", "सबसे ऊपर वाला प्रोसेस देखो", GREEN),
             ("2", "ps aux + PPID", "नाम · जनक पहचानो", CYAN),
             ("3", "kill -15", "विनम्र अनुरोध", YELLOW),
             ("4", "kill -9", "फिर भी ज़िंदा? फोर्स", RED),
             ("5", "pgrep से तस्दीक", "Z दिखे → पैरेंट ठीक करो", VIOLET)]
    x, y = 60, 180
    for i, (n, t1, t2, c) in enumerate(steps):
        d.rounded_rectangle([x, y, x + 216, y + 300], 16, fill=PANEL, outline=(70, 60, 120))
        d.rectangle([x, y, x + 216, y + 8], fill=c)
        d.ellipse([x + 20, y + 26, x + 66, y + 72], fill=(c[0] // 4, c[1] // 4, c[2] // 4 + 30))
        d.text((x + 36, y + 34), n, font=bd(24), fill=c)
        if any('\u0900' <= ch <= '\u097F' for ch in t1):
            d.text((x + 20, y + 92), t1, font=hb(21), fill=TEXT)
        else:
            d.text((x + 20, y + 92), t1, font=mono_b(21), fill=TEXT)
        for j, ln in enumerate(wrap(d, t2, hb(18), 180)):
            if "→" in ln:
                mix(d, x + 20, y + 136 + j * 28, ln, 18, MUTED)
            else:
                d.text((x + 20, y + 136 + j * 28), ln, font=hb(18), fill=MUTED)
        x += 236
        if i < 4:
            d.text((x - 20, y + 130), "→", font=bd(26), fill=MUTED)
    d.text((60, 520), "यही 5 कदम — इंटरव्यू हो या सर्वर, आप पहले हल ढूँढने वाले होंगे।", font=hb(26), fill=MUTED)
    return img

def s23(idx=23):
    img, d = base(idx, "Health Check", VIOLET, "चार कमांड — पूरे सिस्टम का हाल")
    t = terminal(d, load_txt("19-dashboard.txt", 14), y=160, w=760, title="$ dashboard — real capture",
                 fs=18, hl=[("load average", YELLOW), ("Mem:", GREEN), ("Swap:", MUTED), ("33%", CYAN), ("2", CYAN)])
    note_card(d, 850, 160, 370, [
        ("uptime -> कब से चालू", hb(17), YELLOW),
        ("free -h -> रैम हिसाब", hb(17), GREEN),
        ("df -h -> डिस्क भरी?", hb(17), CYAN),
        ("nproc -> CPU कोर", hb(17), VIOLET),
        ("vmstat 1 -> live stats", hb(17), MUTED),
    ], color=GREEN, title="चार कमांड")
    d.text((60, 560), "सिस्टम अजीब लगे? पहले यही चार चलाइए।", font=hb(25), fill=TEXT)
    return img

def s24(idx=24):
    img, d = base(idx, "इंटरव्यू", VIOLET, "6 सवाल जो हर इंटरव्यू में आते हैं")
    qa = [("प्रोसेस vs थ्रेड?", "अलग मेमोरी vs शेयर मेमोरी", GREEN),
          ("TERM vs KILL?", "विनम्र बंद vs जबरदस्ती", RED),
          ("ज़ॉम्बी क्या है?", "मरी, पर reaped नहीं — Z state", YELLOW),
          ("सारी प्रोसेस कैसे देखें?", "ps aux / top", CYAN),
          ("डिफ़ॉल्ट nice value?", "0", VIOLET),
          ("प्रोसेस पॉज़ कैसे करें?", "SIGSTOP / Ctrl+Z → SIGCONT", ORANGE)]
    y = 170
    for i, (q, a, c) in enumerate(qa):
        col = i % 2
        row = i // 2
        x = 60 + col * 600
        yy = y + row * 132
        d.rounded_rectangle([x, yy, x + 570, yy + 112], 12, fill=PANEL, outline=(70, 60, 120))
        d.rectangle([x, yy, x + 6, yy + 112], fill=c)
        d.text((x + 22, yy + 12), f"Q{i+1}. {q}", font=hb(21), fill=TEXT)
        if "→" in a:
            mix(d, x + 22, yy + 52, a, 18, c)
        else:
            d.text((x + 22, yy + 52), a, font=hb(18), fill=c)
    d.text((60, 560), "इन 6 जवाबों के साथ पहला राउंड पार। (और अगले स्लाइड में ज़रूरी बोनस)", font=hb(23), fill=MUTED)
    return img

def s25(idx=25):
    img, d = base(idx, "Revision", VIOLET, "10 सेकंड का रिवीज़न")
    rows = [("प्रोसेस", "चलता हुआ प्रोग्राम", GREEN), ("PID / PPID", "अपनी ID / बाप की ID", CYAN),
            ("ps", "फोटो (snapshot)", YELLOW), ("top / htop", "लाइव फिल्म", VIOLET),
            ("STAT", "R · S · D · T · Z", ORANGE), ("SIGTERM / SIGKILL", "विनम्र / दरिंदा", RED),
            ("kill / killall", "PID से / नाम से", GREEN), ("pgrep / pkill", "पहचान पहले, वार बाद में", CYAN),
            ("jobs / bg / fg", "पॉज़, प्ले, सामने", YELLOW), ("nice / renice", "−20 से +19", VIOLET)]
    y = 168
    for i, (k, v, c) in enumerate(rows):
        x = 60 + (i % 2) * 600
        yy = y + (i // 2) * 74
        d.rounded_rectangle([x, yy, x + 570, yy + 60], 10, fill=PANEL)
        if any('\u0900' <= ch <= '\u097F' for ch in k):
            d.text((x + 18, yy + 8), k, font=hb(20), fill=c)
        else:
            d.text((x + 18, yy + 8), k, font=mono_b(20), fill=c)
        d.text((x + 18, yy + 34), v, font=hb(17), fill=MUTED)
    return img

def s26(idx=26):
    img, d = base(idx, "Homework", VIOLET, "अब आपकी बारी — 5 असाइनमेंट")
    items = [("1", "ps aux | less चलाओ — 5 सस्पिशियस प्रोसेस ढूँढो", GREEN),
             ("2", "sleep 300 & चलाओ → jobs → kill %1", CYAN),
             ("3", "htop खोलो → F9 दबाओ → एक बार में किल करो", YELLOW),
             ("4", "top में 1, M, P दबाकर फर्क देखो", ORANGE),
             ("5", "सोचो: /proc के अंदर आखिर है क्या? (अगली कड़ी)", VIOLET)]
    y = 175
    for num, t1, c in items:
        d.ellipse([70, y, 122, y + 52], fill=(c[0] // 4 + 16, c[1] // 4 + 12, c[2] // 4 + 36), outline=c, width=2)
        d.text((88, y + 8), num, font=bd(24), fill=c)
        if "→" in t1:
            mix(d, 146, y + 12, t1, 23, TEXT)
        else:
            d.text((146, y + 12), t1, font=hb(23), fill=TEXT)
        y += 76
    note_card(d, 760, 175, 460, [
        ("हैकर वो नहीं जो सब जानता है,", hb(22), TEXT),
        ("हैकर वो है जो सिस्टम से", hb(22), TEXT),
        ("सही सवाल पूछता है।", hb(22), VIOLET),
    ], color=VIOLET, title="याद रखना")
    return img

def s27(idx=27):
    img = bg_base()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 3], fill=(124, 58, 237))
    d.rounded_rectangle([60, 120, W - 60, 560], 20, fill=PANEL, outline=(90, 76, 160), width=1)
    d.rectangle([60, 120, W - 60, 132], fill=GREEN)
    d.text((100, 168), "अगली कड़ी", font=hb(30), fill=MUTED)
    d.text((100, 224), "/proc", font=bd(72), fill=WHITE)
    d.text((100 + text_w(d, "/proc ", bd(72)), 232), "फ़ाइल सिस्टम", font=hb(62), fill=WHITE)
    d.text((104, 320), "जहाँ कर्नेल आपसे सीधे बात करता है —", font=hb(30), fill=MUTED)
    d.text((104, 364), "हर प्रोसेस की आत्मा, फ़ाइलों की शक्ल में।", font=hb(30), fill=CYAN)
    d.text((104, 440), "LIKE  ·  SUBSCRIBE  ·  अगली वीडियो में मिलते हैं", font=hb(30), fill=GREEN)
    d.text((104, 492), "$", font=mono(26), fill=GREEN)
    d.text((132, 486), "हैप्प हैकिंग!", font=hb(26), fill=VIOLET)
    d.rounded_rectangle([60, H - 52, 346, H - 18], 8, fill=PANEL2)
    d.text((76, H - 47), "LINUX FOR HACKERS", font=bd(16), fill=GREEN)
    d.text((282, H - 46), "EP 04", font=bd(16), fill=MUTED)
    d.text((W - 132, H - 48), "27/27", font=mono(19), fill=MUTED)
    return img

SCENES = [(1, s01_intro), (2, s02), (3, s03), (4, s04), (5, s05), (6, s06), (7, s07),
          (8, s08), (9, s09), (10, s10), (11, s11), (12, s12), (13, s13), (14, s14),
          (15, s15), (16, s16), (17, s17), (18, s18), (19, s19), (20, s20), (21, s21),
          (22, s22), (23, s23), (24, s24), (25, s25), (26, s26), (27, s27)]

if __name__ == "__main__":
    import sys
    import json
    from pathlib import Path as _P
    if FLAGS is not None and "--layers" in sys.argv:
        base_dir = _P("/home/user/linux-video/slides_base")
        base_dir.mkdir(exist_ok=True)
        for idx, fn in SCENES:
            # full pass
            FLAGS.update(term=False, notes=False, title=False)
            REG.update(term=[], notes=[], title=None)
            img = fn(idx)
            img.save(OUT / f"scene{idx:02d}.png", "PNG")
            # base pass (suppress animated elements)
            FLAGS.update(term=True, notes=True, title=True)
            REG.update(term=[], notes=[], title=None)
            img2 = fn(idx)
            img2.save(base_dir / f"scene{idx:02d}_base.png", "PNG")
            (base_dir / f"scene{idx:02d}.json").write_text(json.dumps({
                "title": REG["title"], "terms": REG["term"], "notes": REG["notes"]}))
            print(f"layers done {idx:02d}: {len(REG['term'])} terms, {len(REG['notes'])} notes")
        sys.exit(0)
    only = [int(a) for a in sys.argv[1:]] if len(sys.argv) > 1 else None
    for idx, fn in SCENES:
        if only and idx not in only:
            continue
        img = fn(idx)
        img.save(OUT / f"scene{idx:02d}.png", "PNG")
        print(f"wrote scene{idx:02d}.png")
