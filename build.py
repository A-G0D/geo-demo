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
    svg = (f'<svg viewBox="0 0 {W} {H}" aria-hidden=true><line x1={g[0]} y1={g[1]} x2={t[0]} y2={t[1]} stroke="#191919" stroke-dasharray="4 3" stroke-width=2 />'
           f'<circle cx={t[0]} cy={t[1]} r=9 fill="#22c55e" stroke="#fff" stroke-width=2 /><circle cx={g[0]} cy={g[1]} r=9 fill="#ef4444" stroke="#fff" stroke-width=2 /></svg>')
    return f'<div class=map style="aspect-ratio:{W}/{H}">{imgs}{svg}<span class=osm>© OpenStreetMap</span></div>'
def km(x): return f"{x:.1f} km" if x < 100 else f"{x:,.0f} km"
R = json.load(open("data/results.json"))
E = {e["id"]: e for e in json.load(open("data/examples.json"))}
os.makedirs("site/img", exist_ok=True)
for e in E.values(): e["src"] = get(e["thumb"], f"site/img/{e['id']}.jpg", b"\xff\xd8"); e["d"] = h(*e["truth"], *e["guess"])
LABEL = {"c2026_0076_204228957": "Beijing", "c2026_0039_204211392": "Leeds", "c2026_0446_183730241": "Naha", "c2026_0089_204210196": "Sierre",
         "c2026_0185_189999838": "Benin", "c2026_0170_204196315": "Brazil"}
demos = "".join(f'<figure><div class=pair><img src="{E[k]["src"]}" alt="{l}" loading=lazy>{mapdiv(E[k]["truth"], E[k]["guess"], 400, 300)}</div><figcaption><b>{km(E[k]["d"])}</b>{l}</figcaption></figure>' for k, l in LABEL.items())
credits = "; ".join(f'<a href="{E[k]["page"]}">{html.escape(E[k]["artist"])}</a> {html.escape(E[k]["license"])}' for k in LABEL)
page = f"""<!DOCTYPE html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Photo locator</title><meta name=description content="One photo in, a pin out. {R["headline"]} median error on Im2GPS3k.">
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#fcfcfc;color:#191919;font:16px/1.4 Inter,-apple-system,BlinkMacSystemFont,system-ui,sans-serif;-webkit-font-smoothing:antialiased}}
main{{max-width:1200px;margin:0 auto;padding:56px 28px 32px}}a{{color:inherit}}
h1{{font-size:clamp(44px,7.4vw,96px);line-height:1;letter-spacing:-.04em;font-weight:500;margin:0}}h1 span{{color:#a3a3a3}}
.key{{display:flex;gap:20px;font-size:15px;color:#6b6b6b;margin:36px 0 14px}}.key i{{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:7px;vertical-align:-1px}}
.demos{{display:grid;grid-template-columns:1fr 1fr;gap:28px 20px}}figure{{margin:0}}
.pair{{display:grid;grid-template-columns:1fr 1fr;gap:4px}}.pair>img,.map{{width:100%;aspect-ratio:4/3;object-fit:cover;display:block;background:#ececea}}
.map{{position:relative;overflow:hidden}}.map img{{position:absolute;height:auto;filter:grayscale(1) contrast(.8) brightness(1.08)}}.map svg{{position:absolute;inset:0;width:100%;height:100%}}
.osm{{position:absolute;right:5px;bottom:2px;font-size:9px;color:#8a8a8a}}
figcaption{{display:flex;align-items:baseline;gap:12px;margin-top:8px;font-size:20px;color:#8a8a8a}}figcaption b{{font-size:34px;font-weight:500;letter-spacing:-.03em;color:#191919}}
.vs{{margin-top:72px;font-size:clamp(30px,4.4vw,56px);line-height:1.1;letter-spacing:-.035em;font-weight:500}}.vs span{{color:#a3a3a3}}
.setup{{margin-top:72px}}.setup code{{display:block;margin-top:6px;padding:20px 18px;background:#f1f1ef;font:500 clamp(11px,2.1vw,24px)/1 ui-monospace,SFMono-Regular,Menlo,monospace;white-space:nowrap;overflow-x:auto;user-select:all}} /* taste-skill-ignore: literal commands to paste */
footer{{margin-top:56px;font-size:11px;color:#a3a3a3}}
@media(max-width:820px){{.demos{{grid-template-columns:1fr}}}}
</style>
<main>
<h1>Photo locator<br><span>{R["headline"]} median error.</span></h1>
<div class=key><span><i style="background:#ef4444"></i>guess</span><span><i style="background:#22c55e"></i>truth</span></div>
<div class=demos>{demos}</div>
<p class=vs>{R["pct25"]}% land within 25 km.<br><span>GeoRanker: 45.1%.</span></p>
<section class=setup><p class=vs style="margin:0 0 22px">Run it yourself.<br><span>Three lines in Claude Code.</span></p><code>/plugin marketplace add A-G0D/geo-demo</code><code>/plugin install photo-locator@photo-locator</code><code>/photo-locator photo.jpg</code></section>
<footer>Im2GPS3k, {R["n"]:,} photos online (GeoRanker: all 3,000). Demo photos: Wikimedia Commons, 2026; {credits}. Maps © OpenStreetMap.</footer>
</main></html>"""
open("site/index.html", "w").write(page); print("ok", len(LABEL))
