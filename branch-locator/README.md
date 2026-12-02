# Nearest CIBC branch finder (Ontario)

A static site: the user enters a postal code (or an address that contains one) and sees the
closest CIBC branches by straight-line distance. All the work happens in the browser, so
there is no server, database or API key.

## How it works

1. The postal code is read from the postal field, or from the address if the field is empty.
2. `public/data/postal/<FSA>.json` gives coordinates for the full code (such as `M5V 3L9`). If a code
   is missing, the centre of its first three characters (`public/data/fsa.json`) is used instead.
3. The haversine (great-circle) distance to every branch in `public/data/branches.json` is
   computed, and the 5 closest are listed with directions links.
4. "Use my location" skips the postal code and uses the browser's location.

## Data

| File | Source | Licence |
|---|---|---|
| `branches.json` (440 branches) | OpenStreetMap, via Nominatim | ODbL, attribution required |
| `postal/*.json`, `fsa.json` (≈298k Ontario codes) | GeoNames `CA_full` | CC BY 4.0, attribution required |

OpenStreetMap is community-maintained, so some branches may be missing, closed, or have
partial addresses. To refresh:

```bash
python3 tools/fetch_branches.py raw_osm.json
curl -O https://download.geonames.org/export/zip/CA_full.csv.zip && unzip CA_full.csv.zip
python3 tools/build_data.py raw_osm.json CA_full.txt
```

## Run locally

```bash
cd public && python3 -m http.server 8787
```

## Deploy to Cloudflare Pages

Dashboard (Git integration): Workers & Pages → Create → Pages → Connect to Git → pick the repo
and branch → Framework preset: None, build command: empty, build output directory:
`branch-locator/public`. Then on the project, Custom domains → add your domain or subdomain.

Or with Wrangler from this folder:

```bash
npx wrangler pages deploy public --project-name cibc-branch-finder
```
