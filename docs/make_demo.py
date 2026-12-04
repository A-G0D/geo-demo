# Render docs/demo.gif, the one README visual: headline on top, a turning carousel of the best examples below.
import glob, math, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build  # rebuilds site/ and gives us E, R, mapdiv
B = os.path.expanduser("~/Library/Caches/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-mac-arm64/chrome-headless-shell")
RED, GREEN, INK, MUTE, BG = "#ff5c5c", "#34c77b", "#1f1d1a", "#9a9184", "#f7f3ec"

def shoot(html, out, w, h):
    open("site/_demo.html", "w").write("<!DOCTYPE html><meta charset=utf-8>" + html)
    with tempfile.TemporaryDirectory() as p:
        subprocess.run([B, "--headless", f"--user-data-dir={p}", "--hide-scrollbars", "--force-device-scale-factor=2", f"--window-size={w},{h}",
                        "--screenshot=" + os.path.abspath(out), "file://" + os.path.abspath("site/_demo.html")], check=True, capture_output=True)
    os.remove("site/_demo.html")

def pin(x, y, c): return f'<g transform="translate({x} {y}) scale(1.5)"><path d="M0 0c-5-8-12-13-12-21a12 12 0 1 1 24 0c0 8-7 13-12 21z" fill="{c}" stroke="#fff" stroke-width="2.5"/><circle cy="-21" r="4.5" fill="#fff"/></g>'
BIGPIN = lambda s, c=RED: f'<svg viewBox="0 0 28 38" width={s}><path d="M14 37C8 28 1 23 1 14a13 13 0 1 1 26 0c0 9-7 14-13 23z" fill="{c}"/><circle cx=14 cy=14 r=5.5 fill="#fff"/></svg>'
MARK = '<svg viewBox="0 0 16 16" width=46 fill="#24292f"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>'

LABEL = {"c2026_0039_204211392": "Leeds", "c2026_0446_183730241": "Naha", "c2026_0076_204228957": "Beijing", "c2026_0089_204210196": "Sierre"}  # every example that landed within 25 km
assert sorted(LABEL) == sorted(k for k, e in build.E.items() if e["d"] < 25), "LABEL must be exactly the examples within 25 km"
def dist(d): return f"{d*1000:.0f} m" if d < 1 else f"{d:.1f} km"
def cute_map(e):  # drawn at 400x300 and scaled down by CSS
    m = build.mapdiv(e["truth"], e["guess"], 400, 300)
    t, g = [tuple(map(int, p)) for p in re.findall(r"<circle cx=(-?\d+) cy=(-?\d+)", m)]
    return re.sub(r"<circle.*?</svg>", pin(*t, GREEN) + pin(*g, RED) + "</svg>", m, flags=re.S)
ORDER = sorted(LABEL, key=lambda k: build.E[k]["d"])
CARDS = [f'<img class=ph src="{build.E[k]["src"]}">{cute_map(build.E[k])}<div class=row><span>{LABEL[k]}</span><b>{dist(build.E[k]["d"])}</b></div>' for k in ORDER]
N, W, H, CW, GAP, STEPS, HOLD, GW = len(CARDS), 1000, 800, 560, 45, 9, 1.4, 880  # GAP: degrees between cards; GW: README column width
R = round(CW / 2 / math.tan(math.radians(GAP / 2))) + 70
HEAD = (f'<div class=hd><h1>FIND.<br>ANY PHOTO.<br>ANYWHERE{BIGPIN(31)}<small>(kinda)</small></h1><p>median miss <b>{build.R["headline"]}</b></p>'
        f'<div class=g>{MARK}<div><b>geo-demo</b><span>Abhay Godavarthy</span></div></div></div>')
def frame(p):  # p = which card faces front, fractional while turning
    out = ""
    for i, c in enumerate(CARDS):
        a = ((i - p + N / 2) % N - N / 2) * GAP
        if abs(a) < 88: out += f'<div class=c style="transform:rotateY({a:.3f}deg) translateZ({R}px);opacity:{max(0, 1-abs(a)/80):.3f}">{c}</div>'
    return f'<div class=f>{HEAD}<div class=st><div class=ring>{out}</div><div class=key>{BIGPIN(15)}guess{BIGPIN(15, GREEN)}truth</div></div></div>'
ease = lambda t: t * t * (3 - 2 * t)
CSS = f"""<style>*{{box-sizing:border-box}}body{{margin:0;background:{BG};color:{INK};font:600 26px/1 -apple-system,BlinkMacSystemFont,Inter,sans-serif}}
.f{{width:{W}px;height:{H}px;overflow:hidden}}.hd{{height:400px;padding:46px 54px 0;position:relative}}
h1{{margin:0;font-size:108px;font-weight:900;letter-spacing:-.045em;line-height:.93;white-space:nowrap}}h1 svg{{margin-left:7px}}h1 small{{font-size:54px;font-weight:700;color:{MUTE};letter-spacing:-.03em;margin-left:18px}}
p{{margin:24px 0 0;color:{MUTE};font-weight:500;font-size:24px}}p b{{color:{INK};font-weight:700}}
.g{{position:absolute;right:54px;top:50px;display:flex;align-items:center;gap:16px;background:#e6e4df;border-radius:20px;padding:16px 26px 16px 18px}}.g b{{display:block;font-size:27px;font-weight:800;letter-spacing:-.03em;margin-bottom:6px}}.g span{{color:#6f6a62;font-weight:500;font-size:17px}}
.st{{height:400px;position:relative;perspective:1700px}}.ring{{position:absolute;left:50%;top:176px;width:0;height:0;transform-style:preserve-3d;transform:translateZ(-{R}px)}}
.c{{position:absolute;left:-{CW//2}px;top:-140px;width:{CW}px;background:#fff;border-radius:26px;padding:12px;display:grid;grid-template-columns:1fr 1fr;gap:0 12px;backface-visibility:hidden}}
.ph,.map{{width:262px;height:196px;object-fit:cover;display:block;border-radius:16px}}.map{{position:relative;overflow:hidden;aspect-ratio:auto!important}}
.map img{{position:absolute;height:auto;filter:saturate(.35) brightness(1.05)}}.map svg{{position:absolute;inset:0;width:100%;height:100%;overflow:visible}}.osm{{position:absolute;right:8px;bottom:5px;font:500 9px sans-serif;color:#999}}
.row{{grid-column:1/3;display:flex;justify-content:space-between;align-items:center;padding:14px 8px 4px}}.row span{{color:{MUTE};font-weight:500}}.row b{{padding:8px 16px;border-radius:999px;font-size:24px;background:#e9f8f0;color:#1f9d5c}}
.key{{position:absolute;left:0;right:0;bottom:22px;text-align:center;font-weight:500;font-size:19px;color:{MUTE}}}.key svg{{margin:0 7px 0 26px;vertical-align:-3px}}
</style>"""
with tempfile.TemporaryDirectory() as tmp:
    for k in range(N):  # one tall screenshot per card: the hold frame, then the turn to the next card
        shoot(CSS + "".join(frame(k + ease(s / STEPS)) for s in range(STEPS)), f"{tmp}/page_{k}.png", W, H * STEPS)
    run = lambda *a: subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *a], check=True)
    run("-i", f"{tmp}/page_%d.png", "-vf", f"untile=1x{STEPS},scale={GW}:{H*GW//W}:flags=lanczos", "-start_number", "0", f"{tmp}/f_%03d.png")
    frames = sorted(glob.glob(f"{tmp}/f_*.png")); assert len(frames) == N * STEPS, len(frames)
    lst = "".join(f"file '{f}'\nduration {HOLD if i % STEPS == 0 else 0.04}\n" for i, f in enumerate(frames)) + f"file '{frames[-1]}'\n"
    open(f"{tmp}/list.txt", "w").write(lst)
    run("-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt", "-fps_mode", "vfr", "-loop", "0",
        "-vf", "split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle", "docs/demo.gif")
mb = os.path.getsize("docs/demo.gif") / 1e6; assert mb < 9, f"demo.gif is {mb:.1f} MB, too big for a README"
print(f"docs/demo.gif ({mb:.1f} MB)")
