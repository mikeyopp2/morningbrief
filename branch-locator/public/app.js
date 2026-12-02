"use strict";

const SHOW = 5;
const POSTAL_RE = /\b([ABCEGHJ-NPRSTVXY]\d[ABCEGHJ-NPRSTV-Z])\s?(\d[ABCEGHJ-NPRSTV-Z]\d)\b/i;
const ONTARIO_FIRST = "KLMNP";

const $ = (id) => document.getElementById(id);
const form = $("form"), postalIn = $("postal"), addressIn = $("address");
const msg = $("msg"), results = $("results"), list = $("list");

let branchesP, fsaP;
const loadJSON = (url) => fetch(url).then((r) => {
  if (!r.ok) throw new Error(r.status);
  return r.json();
});
const branches = () => (branchesP ??= loadJSON("data/branches.json"));
const fsaCentroids = () => (fsaP ??= loadJSON("data/fsa.json"));

// Great-circle ("as the crow flies") distance in km.
function haversine(lat1, lon1, lat2, lon2) {
  const rad = Math.PI / 180;
  const dLat = (lat2 - lat1) * rad, dLon = (lon2 - lon1) * rad;
  const h = Math.sin(dLat / 2) ** 2 +
    Math.cos(lat1 * rad) * Math.cos(lat2 * rad) * Math.sin(dLon / 2) ** 2;
  return 12742 * Math.asin(Math.sqrt(h));
}

function parsePostal(text) {
  const m = POSTAL_RE.exec(text || "");
  return m ? (m[1] + m[2]).toUpperCase() : null;
}

// Full postal code if we have it, otherwise the centre of its forward sortation area.
async function locate(code) {
  const fsa = code.slice(0, 3), ldu = code.slice(3);
  try {
    const codes = await loadJSON(`data/postal/${fsa}.json`);
    if (codes[ldu]) return { lat: codes[ldu][0], lon: codes[ldu][1], precise: true };
  } catch { /* no file for this FSA: fall through */ }
  const c = (await fsaCentroids())[fsa];
  return c ? { lat: c[0], lon: c[1], precise: false } : null;
}

function say(text, isError = false) {
  msg.textContent = text;
  msg.classList.toggle("error", isError);
  if (isError) results.hidden = true;
}

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
}

function fmtKm(d) {
  return d < 10 ? `${d.toFixed(1)} km` : `${Math.round(d)} km`;
}

async function showNearest(origin, fromLabel) {
  const all = await branches();
  const ranked = all
    .map((b) => ({ ...b, d: haversine(origin.lat, origin.lon, b.lat, b.lon) }))
    .sort((a, b) => a.d - b.d)
    .slice(0, SHOW);

  list.replaceChildren(...ranked.map((b, i) => {
    const li = el("li");
    const name = el("span", "name", `CIBC ${b.area || b.city || "Branch"}`);
    if (i === 0) name.append(el("span", "badge", "Closest"));
    li.append(name, el("span", "dist", fmtKm(b.d)));
    li.append(el("span", "addr", [b.street, b.city, b.postal].filter(Boolean).join(", ")));
    if (b.hours) li.append(el("span", "addr", `Hours: ${b.hours}`));

    const meta = el("span", "meta");
    const dir = el("a", null, "Directions");
    dir.href = `https://www.google.com/maps/dir/?api=1&origin=${origin.lat},${origin.lon}&destination=${b.lat},${b.lon}`;
    dir.target = "_blank"; dir.rel = "noopener";
    const map = el("a", null, "Map");
    map.href = b.osm; map.target = "_blank"; map.rel = "noopener";
    meta.append(dir, map);
    li.append(meta);
    return li;
  }));
  results.hidden = false;
  say(`Showing the ${SHOW} closest branches to ${fromLabel}, measured in a straight line.`);
  results.scrollIntoView({ behavior: "smooth", block: "start" });
}

function busy(on) {
  for (const b of form.querySelectorAll("button")) b.disabled = on;
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const code = parsePostal(postalIn.value) || parsePostal(addressIn.value);
  if (!code) {
    say("Enter a valid Canadian postal code, like M5V 3L9.", true);
    postalIn.focus();
    return;
  }
  postalIn.value = `${code.slice(0, 3)} ${code.slice(3)}`;
  if (!ONTARIO_FIRST.includes(code[0])) {
    say("That postal code is outside Ontario. This finder covers Ontario branches only for now.", true);
    return;
  }
  busy(true);
  say("Searching…");
  try {
    const origin = await locate(code);
    if (!origin) {
      say(`We couldn't find ${postalIn.value}. Check the code and try again.`, true);
      return;
    }
    await showNearest(origin, origin.precise ? postalIn.value : `the ${code.slice(0, 3)} area`);
  } catch {
    say("Something went wrong loading branch data. Please try again.", true);
  } finally {
    busy(false);
  }
});

$("geo").addEventListener("click", () => {
  if (!navigator.geolocation) {
    say("Your browser can't share its location. Enter a postal code instead.", true);
    return;
  }
  busy(true);
  say("Getting your location…");
  navigator.geolocation.getCurrentPosition(
    async (pos) => {
      try {
        await showNearest({ lat: pos.coords.latitude, lon: pos.coords.longitude }, "your location");
      } catch {
        say("Something went wrong loading branch data. Please try again.", true);
      } finally {
        busy(false);
      }
    },
    () => {
      busy(false);
      say("Location access was blocked. Enter a postal code instead.", true);
    },
    { timeout: 10000 }
  );
});

// Pull a postal code typed into the address box into the postal field.
addressIn.addEventListener("change", () => {
  const code = parsePostal(addressIn.value);
  if (code && !postalIn.value) postalIn.value = `${code.slice(0, 3)} ${code.slice(3)}`;
});
