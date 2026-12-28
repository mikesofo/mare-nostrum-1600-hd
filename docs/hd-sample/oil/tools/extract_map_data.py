#!/usr/bin/env python3
"""Read real map data out of the running game (page memory only; index.html is never written).

For each view it saves map-data/<view>.json with: coast polygons, rivers, ports and coarse grids of
elevation, biome, sea depth and Baltic sea ice, all taken from the game's own tables and functions.
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(BASE, "..", "..", ".."))
OUT = os.path.join(BASE, "map-data")
os.makedirs(OUT, exist_ok=True)

# name: centre x, centre y (world units), game zoom, winter (use an icy day)
VIEWS = {
    "crete-z1": (10545, 14770, 1, False),
    "crete-z2": (10552, 14762, 2, False),
    "ionian-z1": (9080, 13290, 1, False),
    "ionian-z2": (9075, 13262, 2, False),
    "baltic-z1": (10480, 4070, 1, True),
    "baltic-z2": (10495, 4040, 2, True),
    "candia-page": (10552, 14749.5, 1.5, False),
}

JS = r"""
(args) => {
  const [cx, cy, zoom, winter, iceDay] = args;
  const W = 1280 / (3.6 * zoom), H = 720 / (3.6 * zoom), x0 = cx - W / 2, y0 = cy - H / 2;   // 3.6 px per world unit at zoom 1
  const GX = 321, GY = 181;
  const day = winter ? iceDay : 60;
  const elev = [], biome = [], depth = [], ice = [];
  const T = TERRAIN;
  const bil = (arr, fc, fr) => {
    const c0 = Math.max(0, Math.min(T.w - 2, Math.floor(fc))), r0 = Math.max(0, Math.min(T.h - 2, Math.floor(fr)));
    const tx = Math.max(0, Math.min(1, fc - c0)), ty = Math.max(0, Math.min(1, fr - r0));
    const i = r0 * T.w + c0;
    return (arr[i] * (1 - tx) + arr[i + 1] * tx) * (1 - ty) + (arr[i + T.w] * (1 - tx) + arr[i + T.w + 1] * tx) * ty;
  };
  for (let j = 0; j < GY; j++) {
    for (let i = 0; i < GX; i++) {
      const wx = x0 + (i / (GX - 1)) * W, wy = y0 + (j / (GY - 1)) * H;
      const ll = worldToLonLat(wx, wy);
      const fc = (ll[0] - T.west) / T.step, fr = (T.north - ll[1]) / T.step;
      const c = Math.max(0, Math.min(T.w - 1, Math.round(fc))), r = Math.max(0, Math.min(T.h - 1, Math.round(fr)));
      const byte = T.cells[r * T.w + c];
      elev.push(+bil(T.elevSm, fc, fr).toFixed(2));
      biome.push(T.effBiome[r * T.w + c] || (byte >> 4));
      depth.push(T.seaSmoothed && T.seaSmoothed.length === T.w * T.h ? +bil(T.seaSmoothed, fc, fr).toFixed(2) : (byte & 15));
      ice.push(winter ? +getVisualSeaIce(wx, wy, day).toFixed(3) : 0);
    }
  }
  const pad = 10;
  const polys = [];
  for (const p of COAST_POLYGONS) {
    if (p.maxX < x0 - pad || p.minX > x0 + W + pad || p.maxY < y0 - pad || p.minY > y0 + H + pad) continue;
    const pts = p.drawPoints || p.points;
    polys.push(pts.map(q => [+q[0].toFixed(1), +q[1].toFixed(1)]));
  }
  const rivers = [];
  const rvSrc = window.MAP_DATA.rivers || [];
  for (const rv of (Array.isArray(rvSrc) ? rvSrc : Object.values(rvSrc))) {
    let pts = null;
    try { pts = getRiverPolylinePts(rv); } catch (e) { pts = null; }
    if (!pts || !pts.length) continue;
    const xs = pts.map(q => Array.isArray(q) ? q[0] : q.x), ys = pts.map(q => Array.isArray(q) ? q[1] : q.y);
    if (Math.max(...xs) < x0 - pad || Math.min(...xs) > x0 + W + pad || Math.max(...ys) < y0 - pad || Math.min(...ys) > y0 + H + pad) continue;
    rivers.push(xs.map((x, k) => [+x.toFixed(1), +ys[k].toFixed(1)]));
  }
  const ports = PORTS.filter(p => p.x > x0 - 20 && p.x < x0 + W + 20 && p.y > y0 - 20 && p.y < y0 + H + 20).map(p => ({
    id: p.id, x: p.x, y: p.y, townX: p.townX, townY: p.townY, size: p.size, owner: p.owner,
    name: getPortDisplayName(p), frozen: winter ? isPortFrozen(p, day) : false }));
  return { cx, cy, zoom, x0, y0, W, H, GX, GY, day, winter, elev, biome, depth, ice, polys, rivers, ports,
           riverWidth: CONFIG.RIVER_WIDTH_PX, world: [WORLD.WIDTH, WORLD.HEIGHT] };
}
"""

ICE_DAY_JS = r"""
(v) => {
  const [cx, cy, zoom] = v; const W = 1280 / (3.6 * zoom), H = 720 / (3.6 * zoom); const out = [];
  for (let day = 225; day <= 262; day += 1) {
    let s = 0, n = 0;
    for (let j = 0; j < 12; j++) for (let i = 0; i < 20; i++) {
      const wx = cx - W / 2 + (i + 0.5) / 20 * W, wy = cy - H / 2 + (j + 0.5) / 12 * H;
      if (isPointOnLand(wx, wy)) continue;
      s += getVisualSeaIce(wx, wy, day) > 0.5 ? 1 : 0; n++;
    }
    out.push([day, n ? s / n : 0]);
  }
  return out;
}
"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/chromium", headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
    pg.goto("file://" + os.path.join(ROOT, "index.html"))
    pg.wait_for_timeout(2500)
    for _ in range(8):
        pg.keyboard.press("Enter")
        pg.wait_for_timeout(500)
    assert pg.evaluate("state.screen") == "MAP"
    cov = pg.evaluate(ICE_DAY_JS, list(VIEWS["baltic-z1"][:3]))
    rising = [c for c in cov if c[1] > 0]
    ice_day = min(rising, key=lambda c: abs(c[1] - 0.5))[0] if rising else 300
    print("ice coverage by day:", [(d, round(c, 2)) for d, c in cov if c > 0][:30], "-> day", ice_day)
    for name, (cx, cy, zoom, winter) in VIEWS.items():
        if len(sys.argv) > 1 and name not in sys.argv[1:]:
            continue
        data = pg.evaluate(JS, [cx, cy, zoom, winter, ice_day])
        with open(os.path.join(OUT, name + ".json"), "w") as fh:
            json.dump(data, fh)
        print(name, "polys", len(data["polys"]), "pts", sum(len(q) for q in data["polys"]), "rivers", len(data["rivers"]),
              "ports", [q["name"] for q in data["ports"]][:12], "ice>0.5:", round(sum(1 for v in data["ice"] if v > 0.5) / len(data["ice"]), 2),
              "elev max", max(data["elev"]), "biomes", sorted(set(data["biome"])), "depth", min(data["depth"]), max(data["depth"]))
    b.close()
