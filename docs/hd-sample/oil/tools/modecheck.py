#!/usr/bin/env python3
"""Deterministic screenshots of the game for before/after comparison (test tool, not part of the game).

usage: modecheck.py <index.html path> <out dir> <mode: fine|retro|oil> [steps]
Time, animation frames and Math.random are frozen/seeded, so two builds that draw the same give
byte-identical PNGs. Prints an md5 per screenshot.
"""
import hashlib
import os
import sys
from playwright.sync_api import sync_playwright

path, out, mode = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
SEED = """
(() => { let s = 1234567; Math.random = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; })();
try { localStorage.clear(); localStorage.setItem('mn1600_gfx', '%s'); } catch (e) {}
""" % mode
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/chromium", headless=True)
    ctx = b.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
    pg.on("console", lambda m: errs.append("console:" + m.text[:160]) if m.type == "error" else None)
    pg.clock.install(time=1700000000000)
    pg.add_init_script(SEED)
    pg.goto("file://" + os.path.abspath(path))
    def run(ms):
        left = ms
        while left > 0:
            pg.clock.run_for(min(250, left)); left -= 250
    def shot(name):
        f = os.path.join(out, f"{mode}-{name}.png")
        pg.screenshot(path=f)
        print(name, hashlib.md5(open(f, "rb").read()).hexdigest(), pg.evaluate("typeof state !== 'undefined' ? state.screen : '?'"))
    run(4000); shot("title")
    for i in range(8):
        pg.keyboard.press("Enter"); run(600)
    run(3000); shot("map")
    pg.keyboard.down("KeyW"); run(400); pg.keyboard.up("KeyW"); run(3000); shot("sail")
    pg.keyboard.press("Enter"); run(2500); shot("port")
    print("errors:", errs[:6])
    b.close()
