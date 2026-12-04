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
W, H = 250, 300
def mapdiv(T, G):
    z = next(z for z in range(15, 0, -1) if max(abs(a-b) for a, b in zip(px(*T, z), px(*G, z))) < 150)
    (tx, ty), (gx, gy) = px(*T, z), px(*G, z); ox, oy = (tx+gx)/2 - W/2, (ty+gy)/2 - H/2
    os.makedirs("site/tiles", exist_ok=True)
    imgs = "".join(f'<img alt="" src="{get(f"https://tile.openstreetmap.org/{z}/{X % 2**z}/{Y}.png", f"site/tiles/{z}_{X % 2**z}_{Y}.png", bytes([0x89]) + b"PNG")}" style="left:{round(X*256-ox)}px;top:{round(Y*256-oy)}px">'
                   for X in range(int(ox//256), int((ox+W)//256)+1) for Y in range(int(oy//256), int((oy+H)//256)+1))
    t, g = (round(tx-ox), round(ty-oy)), (round(gx-ox), round(gy-oy))
    svg = (f'<svg width={W} height={H} aria-hidden=true><line x1={g[0]} y1={g[1]} x2={t[0]} y2={t[1]} stroke="#fff" stroke-dasharray="4 3" stroke-width=1.5 />'
           f'<circle cx={t[0]} cy={t[1]} r=7 fill="#22c55e" stroke="#0b0b0c" stroke-width=2 /><circle cx={g[0]} cy={g[1]} r=7 fill="#ef4444" stroke="#0b0b0c" stroke-width=2 /></svg>')
    return f'<div class=map>{imgs}{svg}<span class=osm>© OpenStreetMap</span></div>'
def km(x): return f"{x:.1f} km" if x < 100 else f"{x:,.0f} km"
R = json.load(open("data/results.json"))
cards = []
os.makedirs("site/img", exist_ok=True)
for e in json.load(open("data/examples.json")):
    d = h(*e["truth"], *e["guess"]); src = get(e["thumb"], f"site/img/{e['id']}.jpg", b"\xff\xd8")
    name = html.escape(e["title"].removeprefix("File:").rsplit(".", 1)[0])
    cards.append(f'''<figure><div class=pair><img src="{src}" alt="{name}" loading=lazy>{mapdiv(e["truth"], e["guess"])}</div>
<figcaption><b>{km(d)}</b> off<span class=why>“{html.escape(e["why"])}”</span>
<small><a href="{e["page"]}">{name}</a> · {html.escape(e["artist"])} · <a href="{e["license_url"]}">{html.escape(e["license"])}</a></small></figcaption></figure>''')
rows = "".join(f'<tr{" class=us" if r.get("us") else ""}><td>{html.escape(r["name"])}</td><td>{r["median"]}</td>' + "".join(f"<td>{p}%</td>" for p in r["pct"]) + "</tr>" for r in R["table"])
page = f'''<!DOCTYPE html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Where was this photo taken?</title><meta name=description content="Photo geolocation from pixels alone: {R["headline"]} median error on Im2GPS3k.">
<style>
:root{{color-scheme:dark}}*{{box-sizing:border-box}}
body{{margin:0;background:#0b0b0c;color:#ededed;font:16px/1.5 -apple-system,BlinkMacSystemFont,"Inter",sans-serif}}
main{{max-width:1160px;margin:0 auto;padding:96px 32px 64px}}
h1{{font-size:clamp(40px,7vw,84px);line-height:1;letter-spacing:-.035em;margin:0 0 28px;font-weight:650}}
.lede{{font-size:20px;color:#a1a1aa;max-width:640px;margin:0}}.lede b{{color:#fff;font-weight:600}}
.stat{{display:flex;gap:56px;margin:56px 0 96px;flex-wrap:wrap}}.stat div{{font-size:56px;font-weight:600;letter-spacing:-.03em;line-height:1}}.stat span{{display:block;font-size:14px;color:#71717a;margin-top:10px;letter-spacing:0;font-weight:400}}
h2{{font-size:28px;letter-spacing:-.02em;margin:0 0 8px;font-weight:600}}.sub{{color:#71717a;margin:0 0 32px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(520px,1fr));gap:48px 40px;margin-bottom:112px}}
figure{{margin:0}}.pair{{display:grid;grid-template-columns:1fr {W}px;gap:6px}}
.pair>img{{width:100%;height:{H}px;object-fit:cover;border-radius:10px 2px 2px 10px;background:#18181b}}
.map{{position:relative;width:{W}px;height:{H}px;overflow:hidden;border-radius:2px 10px 10px 2px;background:#27272a}}
.map img{{position:absolute;width:256px;height:256px;filter:grayscale(1) invert(.92) contrast(.9)}}.map svg{{position:absolute;inset:0}}
.osm{{position:absolute;right:6px;bottom:4px;font-size:10px;color:#a1a1aa}}
figcaption{{margin-top:14px;font-size:15px}}figcaption b{{font-size:20px;font-weight:600}}.why{{display:block;color:#a1a1aa;margin-top:2px}}
small{{display:block;color:#52525b;font-size:12px;margin-top:6px}}small a{{color:inherit}}
.key{{display:inline-flex;align-items:center;gap:6px;margin-right:18px}}.key i{{width:10px;height:10px;border-radius:50%;display:inline-block}}
table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;margin-bottom:24px}}
th,td{{text-align:right;padding:14px 12px;border-bottom:1px solid #1f1f23}}th:first-child,td:first-child{{text-align:left}}
th{{color:#71717a;font-weight:500;font-size:14px}}tr.us td{{color:#fff;font-weight:600}}td{{color:#a1a1aa}}
.note{{color:#71717a;font-size:14px;max-width:760px}}
footer{{color:#52525b;font-size:13px;margin-top:96px}}footer a{{color:inherit}}
@media(max-width:620px){{main{{padding:56px 18px}}.grid{{grid-template-columns:1fr}}.pair{{grid-template-columns:1fr}}.map{{width:100%}}.pair>img,.map{{border-radius:10px}}}}
</style>
<main>
<h1>Where was this<br>photo taken?</h1>
<p class=lede>One photo in, coordinates out. No metadata, no captions, no search. The model reads the pixels: plates, signs, script, road paint, plants, light. Then it commits to a point on the map.</p>
<div class=stat><div>{R["headline"]}<span>median error, Im2GPS3k</span></div><div>{R["pct25"]}%<span>within 25 km</span></div><div>{R["n"]:,}<span>test photos scored</span></div></div>
<h2>Photos from 2026</h2><p class=sub><span class=key><i style="background:#ef4444"></i>guess</span><span class=key><i style="background:#22c55e"></i>true location</span>Wikimedia Commons photos uploaded in 2026, not part of any benchmark.</p>
<div class=grid>{"".join(cards)}</div>
<h2>Benchmark</h2><p class=sub>Im2GPS3k, share of photos within each distance of the true location.</p>
<table><tr><th>Method</th><th>Median</th><th>1 km</th><th>25 km</th><th>200 km</th><th>750 km</th><th>2,500 km</th></tr>{rows}</table>
<p class=note>{html.escape(R["note"])}</p>
<footer>Abhay Godavarthy · <a href="https://abhaygodavarthy.com">abhaygodavarthy.com</a></footer>
</main></html>'''
open("site/index.html", "w").write(page); print("ok", len(cards), "cards")
