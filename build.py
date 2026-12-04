# Build site/index.html from data/examples.json and data/results.json. Downloads example photos and map tiles once.
import json, math, os, urllib.request, html
UA = {"User-Agent": "satloc-research/0.1"}
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def h(a, b, c, d):
    a, b, c, d = map(math.radians, (a, b, c, d))
    return 12742 * math.asin(min(1, math.sqrt(math.sin((c-a)/2)**2 + math.cos(a)*math.cos(c)*math.sin((d-b)/2)**2)))
def get(url, path, magic):
    if not os.path.exists(path):
        data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
        assert data.startswith(magic), path
        open(path, "wb").write(data)
    return path[len("site/"):]
def px(lat, lon, z):
    n = 256 * 2**z; s = math.sin(math.radians(lat))
    return (lon + 180) / 360 * n, (0.5 - math.log((1+s)/(1-s)) / (4*math.pi)) * n
def mapdiv(T, G, W=560, H=420):
    z = next(z for z in range(15, 0, -1) if max(abs(a-b) for a, b in zip(px(*T, z), px(*G, z))) < min(W, H) / 2)
    (tx, ty), (gx, gy) = px(*T, z), px(*G, z); ox, oy = (tx+gx)/2 - W/2, (ty+gy)/2 - H/2
    os.makedirs("site/tiles", exist_ok=True)
    imgs = "".join(f'<img alt="" src="{get(f"https://tile.openstreetmap.org/{z}/{X % 2**z}/{Y}.png", f"site/tiles/{z}_{X % 2**z}_{Y}.png", bytes([0x89]) + b"PNG")}" style="left:{100*(X*256-ox)/W:.2f}%;top:{100*(Y*256-oy)/H:.2f}%;width:{25600/W:.2f}%">'
                   for X in range(int(ox//256), int((ox+W)//256)+1) for Y in range(int(oy//256), int((oy+H)//256)+1))
    t, g = (round(tx-ox), round(ty-oy)), (round(gx-ox), round(gy-oy))
    svg = (f'<svg viewBox="0 0 {W} {H}" aria-hidden=true><line x1={g[0]} y1={g[1]} x2={t[0]} y2={t[1]} stroke="#191919" stroke-dasharray="4 3" stroke-width=1.5 />'
           f'<circle cx={t[0]} cy={t[1]} r=7 fill="#22c55e" stroke="#fff" stroke-width=2 /><circle cx={g[0]} cy={g[1]} r=7 fill="#ef4444" stroke="#fff" stroke-width=2 /></svg>')
    return f'<div class=map style="aspect-ratio:{W}/{H}">{imgs}{svg}<span class=osm>© OpenStreetMap</span></div>'
def km(x): return f"{x:.1f} km" if x < 100 else f"{x:,.0f} km"
R = json.load(open("data/results.json"))
E = {e["id"]: e for e in json.load(open("data/examples.json"))}
os.makedirs("site/img", exist_ok=True)
for e in E.values(): e["src"] = get(e["thumb"], f"site/img/{e['id']}.jpg", b"\xff\xd8"); e["d"] = h(*e["truth"], *e["guess"])
hero = E["c2026_0076_204228957"]
LABEL = {"c2026_0039_204211392": "Leeds, UK", "c2026_0446_183730241": "Naha, Japan", "c2026_0089_204210196": "Sierre, Switzerland",
         "c2026_0320_196227743": "Kaiu, Estonia", "c2026_0185_189999838": "Djougou, Benin", "c2026_0170_204196315": "Rio Grande do Norte, Brazil"}
tiles = "".join(f'<figure><img src="{E[k]["src"]}" alt="{l}" loading=lazy><figcaption><b>{km(E[k]["d"])}</b> {l}</figcaption></figure>' for k, l in LABEL.items())
credits = "; ".join(f'<a href="{e["page"]}">{html.escape(e["artist"])}</a>, {html.escape(e["license"])}' for k, e in E.items() if k == hero["id"] or k in LABEL)
t = R["table"]
rows = "".join(f'<tr><td>{html.escape(r["name"])}</td><td>{r["median"]}</td><td>{r["pct"][1]}%</td><td>{r["pct"][3]}%</td></tr>' for r in t)
page = f"""<!DOCTYPE html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Where was this photo taken?</title><meta name=description content="A model reads one photo and places it on the map. {R["headline"]} median error on Im2GPS3k.">
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#fcfcfc;color:#191919;font:16px/1.55 Inter,-apple-system,BlinkMacSystemFont,system-ui,sans-serif;-webkit-font-smoothing:antialiased}}
main{{max-width:1080px;margin:0 auto;padding:0 28px}}a{{color:inherit}}
nav{{display:flex;justify-content:space-between;padding:22px 0;font-size:14px}}nav a{{text-decoration:none;color:#6b6b6b}}
h1{{font-size:clamp(36px,5.2vw,58px);line-height:1.08;letter-spacing:-.025em;font-weight:500;margin:96px 0 18px}}
h2{{font-size:30px;letter-spacing:-.02em;font-weight:500;margin:0 0 6px}}
p.sub{{color:#6b6b6b;font-size:18px;margin:0;max-width:560px}}
.hero{{margin:56px 0 0;background:#ececea;padding:clamp(16px,4vw,48px);display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.hero>img,.map{{width:100%;aspect-ratio:4/3;object-fit:cover;display:block}}
.map{{position:relative;overflow:hidden;background:#e4e4e2}}.map img{{position:absolute;height:auto;filter:grayscale(1) contrast(.85) brightness(1.06)}}.map svg{{position:absolute;inset:0;width:100%;height:100%}}
.osm{{position:absolute;right:6px;bottom:3px;font-size:10px;color:#8a8a8a}}
.cap{{display:flex;justify-content:space-between;gap:24px;font-size:14px;color:#6b6b6b;margin:14px 0 0}}.cap b{{color:#191919;font-weight:500}}
section{{margin-top:120px}}.row{{display:flex;justify-content:space-between;align-items:end;gap:32px;margin-bottom:28px}}.row p{{color:#6b6b6b;margin:0;max-width:360px;font-size:15px}}
.tiles{{display:grid;grid-template-columns:repeat(3,1fr);gap:28px 16px}}figure{{margin:0}}figure img{{width:100%;aspect-ratio:4/3;object-fit:cover;display:block;background:#ececea}}
figcaption{{font-size:14px;color:#6b6b6b;margin-top:10px}}figcaption b{{color:#191919;font-weight:500;margin-right:6px}}
table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:15px}}td,th{{padding:13px 0;border-top:1px solid #e8e8e8;text-align:right}}td:first-child,th:first-child{{text-align:left}}
th{{font-weight:400;color:#8a8a8a;font-size:13px;border-top:0}}tr:nth-child(2) td{{font-weight:500}}td{{color:#191919}}tr:nth-child(n+3) td{{color:#6b6b6b}}
footer{{margin:120px 0 48px;padding-top:20px;border-top:1px solid #e8e8e8;font-size:12px;color:#8a8a8a;line-height:1.7}}
@media(max-width:720px){{.hero{{grid-template-columns:1fr}}.tiles{{grid-template-columns:1fr 1fr}}.row{{display:block}}.row p{{margin-top:8px}}h1{{margin-top:56px}}}}
</style>
<main>
<nav><span>Abhay Godavarthy</span><span></span></nav>
<h1>Where was this photo taken?</h1>
<p class=sub>A model reads one photo, with no metadata or search, and puts a pin on the map. Median error on Im2GPS3k: {R["headline"]}.</p>
<div class=hero><img src="{hero["src"]}" alt="Heritage plaque in Tongzhou, Beijing">{mapdiv(hero["truth"], hero["guess"])}</div>
<p class=cap><span>“{html.escape(hero["why"])}”</span><span><b>{km(hero["d"])}</b> off</span></p>
<section><div class=row><h2>Photos from 2026</h2><p>Uploaded to Wikimedia Commons this year, after the benchmarks were made.</p></div><div class=tiles>{tiles}</div></section>
<section><div class=row><h2>Im2GPS3k</h2><p>{R["n"]:,} photos. Share of guesses within 25 and 750 km of the true spot.</p></div>
<table><tr><th>Method</th><th>Median</th><th>25 km</th><th>750 km</th></tr>{rows}</table></section>
<footer>GeoRanker scored all 3,000 photos; we scored the {R["n"]:,} still online. Second look: low-confidence photos re-read at 3× size.<br>Photos via Wikimedia Commons: {credits}. Maps © OpenStreetMap contributors.</footer>
</main></html>"""
open("site/index.html", "w").write(page); print("ok", len(LABEL) + 1, "photos")
