import json, time, sys, urllib.request, urllib.parse
UA = "branch-locator-data-build/1.0"
out = {}
calls = 0
def search(q, box):
    global calls
    w,s,e,n = box
    params = dict(q=q, format="jsonv2", countrycodes="ca", viewbox=f"{w},{n},{e},{s}", bounded=1,
                  limit=50, addressdetails=1, extratags=1)
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(params)
    for attempt in range(4):
        try:
            time.sleep(1.1)
            calls += 1
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return json.load(r)
        except Exception as ex:
            print("retry", ex, file=sys.stderr); time.sleep(5)
    return []
def walk(q, box, depth=0):
    res = search(q, box)
    for r in res:
        out[(r["osm_type"], r["osm_id"])] = r
    if len(res) >= 45 and depth < 9:
        w,s,e,n = box; mx=(w+e)/2; my=(s+n)/2
        for b in [(w,s,mx,my),(mx,s,e,my),(w,my,mx,n),(mx,my,e,n)]:
            walk(q, b, depth+1)
ON = (-95.2, 41.6, -74.3, 56.9)
for q in ["CIBC", "Canadian Imperial Bank of Commerce"]:
    walk(q, ON)
    print(q, len(out), "calls", calls, file=sys.stderr)
json.dump(list(out.values()), open(sys.argv[1], "w"))
