"""Build the static data files the site loads.

Usage:
  python3 tools/fetch_branches.py raw_osm.json          # CIBC locations from OpenStreetMap (Nominatim)
  curl -O https://download.geonames.org/export/zip/CA_full.csv.zip && unzip CA_full.csv.zip
  python3 tools/build_data.py raw_osm.json CA_full.txt  # writes public/data/
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "public", "data")

def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))

def build_branches(raw_path):
    raw = json.load(open(raw_path))
    keep = [r for r in raw
            if r["category"] == "amenity" and r["type"] == "bank"
            and r["address"].get("state") == "Ontario" and "CIBC" in (r.get("name") or "")]
    # Prefer building outlines (ways) over points when both map the same branch.
    keep.sort(key=lambda r: r["osm_type"] != "way")
    branches = []
    for r in keep:
        a = r["address"]
        pt = (round(float(r["lat"]), 5), round(float(r["lon"]), 5))
        if any(km(pt, (b["lat"], b["lon"])) < 0.05 for b in branches):
            continue
        street = " ".join(x for x in (a.get("house_number"), a.get("road")) if x)
        city = a.get("city") or a.get("town") or a.get("village") or a.get("municipality") or a.get("hamlet") or ""
        tags = r.get("extratags") or {}
        branches.append({
            "lat": pt[0], "lon": pt[1],
            "street": street,
            "area": a.get("suburb") or a.get("neighbourhood") or "",
            "city": city,
            "postal": (a.get("postcode") or "").upper(),
            "hours": tags.get("opening_hours", ""),
            "osm": f"https://www.openstreetmap.org/{r['osm_type']}/{r['osm_id']}",
        })
    branches.sort(key=lambda b: (b["city"], b["street"]))
    json.dump(branches, open(os.path.join(OUT, "branches.json"), "w"), separators=(",", ":"))
    print(len(branches), "branches")

def build_postal(path):
    by_fsa = {}
    for line in open(path, encoding="utf-8"):
        f = line.rstrip("\n").split("\t")
        if len(f) < 11 or f[4] != "ON" or not f[9]:
            continue
        code = f[1].replace(" ", "").upper()
        if len(code) != 6:
            continue
        by_fsa.setdefault(code[:3], {})[code[3:]] = [round(float(f[9]), 4), round(float(f[10]), 4)]
    pdir = os.path.join(OUT, "postal")
    os.makedirs(pdir, exist_ok=True)
    centroids = {}
    for fsa, codes in by_fsa.items():
        json.dump(codes, open(os.path.join(pdir, fsa + ".json"), "w"), separators=(",", ":"))
        pts = list(codes.values())
        centroids[fsa] = [round(sum(p[0] for p in pts) / len(pts), 4), round(sum(p[1] for p in pts) / len(pts), 4)]
    json.dump(centroids, open(os.path.join(OUT, "fsa.json"), "w"), separators=(",", ":"))
    print(len(by_fsa), "FSAs,", sum(len(c) for c in by_fsa.values()), "postal codes")

if __name__ == "__main__":
    build_branches(sys.argv[1])
    build_postal(sys.argv[2])
