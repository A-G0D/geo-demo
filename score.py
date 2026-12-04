# Reproduce the benchmark table from data/im2gps3k_results.jsonl. No dependencies.
import json, math, os
def km(a, b):
    (la1, lo1), (la2, lo2) = [map(math.radians, p) for p in (a, b)]
    return 12742 * math.asin(min(1, math.sqrt(math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2)))
def row(d):
    d = sorted(d)
    return d[len(d)//2], [100*sum(x <= c for x in d)/len(d) for c in (1, 25, 200, 750, 2500)]
R = [json.loads(l) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data/im2gps3k_results.jsonl"))]
rows = {
    "two looks": row(km(r["true"], r.get("look2", r["look1"])) for r in R),
    "one look": row(km(r["true"], r["look1"]) for r in R),
    "retrieval v2": row(km(r["true"], r["v2"]) for r in R),
}
print(f"n={len(R)}  {'':14}{'median':>9}" + "".join(f"{c:>8}" for c in ("1km", "25km", "200km", "750km", "2500km")))
for k, (med, p) in rows.items(): print(f"{'':8}{k:14}{med:8.1f}k" + "".join(f"{x:7.1f}%" for x in p))
assert len(R) == 1555 and round(rows["two looks"][0], 1) == 13.6, "does not match the published table"
