# Linux for Hackers — EP 04: Process Management (Hindi)

Full 21:29 min Hindi episode — Linux Process Management, reference video style
(indigo starfield UI, white typography, real terminal captures).

## 📁 Contents

| Folder | File | Description |
|---|---|---|
| `video/` | `ep04-process-management.mp4` | **Final episode** — 1280×720 · 30fps · 21:29 · H.264 + AAC |
| `subtitles/` | `ep04-process-management.srt` | Hindi subtitles, 294 cues (upload to YouTube) |
| `thumbnail/` | `thumbnail.jpg` | 1280×720 YouTube thumbnail |
| `upload-kit/` | `YOUTUBE-UPLOAD-EP04.md` | Titles, description, 27 chapters, tags, pinned comment |
| `source/` | `build_slides.py`, `anim_assemble.py`, `fast_assemble.py`, `spec_final.txt` | Slide builder (**2-layer: base + animated components**) + animated assembler (typing terminals, staggered notes) + scene spec |
| `source/narration/` | `scene01..27.txt` | Full narration script (27 scenes) |
| `source/lab-captures/` | `*.txt` | Real terminal captures used in the video (ps, top, htop, zombie, trap, jobs, killall, renice…) |

## 🎞️ Content Animation (v2)

The episode is not just zoom/pan — the slides themselves animate:

| Element | Animation |
|---|---|
| **Terminal blocks** | Commands **type character-by-character** with blinking green cursor; outputs appear progressively after each command |
| **Note cards** | Staggered fade + rise (0.4s apart) |
| **Titles** | Rise + fade in with growing accent underline |
| **Concept slides** | Ken-Burns zoom / pan (2–6% eased) |
| **Progress bar** | Continuous bottom bar for the full episode |

Animation timeline is deterministic (typing speed auto-fits each scene's audio length so text finishes before narration moves on). Terminal typing respects every real capture line-by-line.

## ✅ Quality

- Duration 21:29 (target 20–25 min) · 1280×720 · 30 fps
- Decode clean (0 errors) · loudness −18.9 dB mean / −1.1 dB max
- BGM procedural pad −24 dB under voice
- 100% real terminal output — htop 3.5.3 built from source, real zombie fork demo,
  real pty job-control & trap sessions — no fabricated output
- Hindi rendered with Noto Sans Devanagari (glyph-audited, 0 tofu)

## 🎬 Chapters

```
0:00 Intro
0:43 Linux ke andar: ek andikha shahar
1:27 Program vs Process — kya farq
2:14 PID aur PPID — har process ki janampatri
3:01 STAT column — process ki 5 halatein
3:47 Foreground / Background — & lagao
4:33 ps — system ki photo
5:28 ps aux — 11 columns ki power
6:20 Process tree — ps --forest
7:04 top — live monitor
7:43 top ke 5 shortcuts
8:29 pgrep · pidof · top -p
9:28 htop — rangin, smart bhai
10:23 Linux Signals — process se baatcheet
11:17 kill — naam galat, kaam sahi
12:10 Pehle 15, phir 9 — SOP
13:06 killall — naam se, ek baar me sab
13:53 trap — signal pakadne ka jaal
14:34 nice / renice — priority ka dial
15:24 Job Control — ek terminal, kai kaam
16:08 Ek process ki poori journey
16:56 Hang system ki jaanch — 5 step flowchart
17:46 Health check — char commands
18:38 Interview — 6 sawal
19:27 Revision — 10 second
20:06 Homework — 5 assignments
20:45 Outro — agla episode /proc
```

> ⚠️ Note: This repo contains a GitHub access token used for upload — **rotate/revoke it after use** (Settings → Developer settings → Personal access tokens).
