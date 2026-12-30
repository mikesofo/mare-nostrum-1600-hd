#!/usr/bin/env python3
"""Smoke test (test tool, not part of the game): visits every port and its screens, sea battle, duel, assault,
sneak, 400 game days, in both languages and both captain genders, and lists every JS error with its stack.

usage: smoke.py <index.html> <mode: fine|retro|oil> [quick]
"""
import json
import os
import sys
from playwright.sync_api import sync_playwright

path, mode = sys.argv[1], sys.argv[2]
quick = len(sys.argv) > 3
SEED = """
(() => { let s = 987654; Math.random = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; })();
try { localStorage.clear(); localStorage.setItem('mn1600_gfx', '%s'); } catch (e) {}
""" % mode

JS = r"""
async ([quick, lo, hi, langs]) => {
  const errs = [];
  const tick = (n) => { for (let i = 0; i < n; i++) { try { if (typeof render === 'function') render(); } catch (e) { errs.push(['render:' + state.screen, String(e && e.stack || e).slice(0, 400)]); return; } } };
  const call = (label, fn) => { try { fn(); } catch (e) { errs.push([label + ' @' + state.screen, String(e && e.stack || e).slice(0, 400)]); } tick(2); };
  const ports = PORTS.slice(lo, hi).filter(p => !quick || PORTS.indexOf(p) % 9 === 0);
  for (const lang of langs) {
    call('setLanguage ' + lang, () => setLanguage(lang));
    for (const g of ['m', 'f']) {
      if (state.captain) state.captain.gender = g;
      for (const p of ports) {
        state.currentPort = p; state.nearPort = p;
        if (state.ship) { state.ship.x = p.x; state.ship.y = p.y; }
        call('port ' + p.id, () => openPortScreen(p));
        if (state.screen !== 'PORT') continue;
        const hide = typeof isHideoutPort === 'function' && isHideoutPort(p);
        const subs = hide ? ['openFenceScreen', 'openTavernScreen'] :
          ['openMarketScreen', 'openTavernScreen', 'openShipyardScreen', 'openInstrumentsScreen', 'openGovernorScreen', 'openLoanScreen'];
        for (const s of subs) {
          call(s + ' ' + p.id, () => window[s] ? window[s]() : eval(s + '()'));
          call('back ' + p.id, () => openPortScreen(p));
        }
        const nb = getPortButtonRects(hide, p).length;
        for (let i = 0; i < nb - 1; i++) { call('btn' + i + ' ' + p.id, () => activatePortButton(i)); call('back', () => openPortScreen(p)); }
        call('plunder ' + p.id, () => openPlunderModal(p, 'TAVERN')); call('back', () => openPortScreen(p));
      }
    }
    if (lo === 0) for (const s of ['openHelpScreen', 'openOptionsScreen', 'openAboutScreen', 'openChartScreen', 'openHallOfFameScreen']) call(s, () => eval(s + '()'));
  }
  return errs;
}
"""

JS2 = r"""
async () => {
  const errs = [];
  const tick = (n) => { for (let i = 0; i < n; i++) { try { render(); } catch (e) { errs.push(['render:' + state.screen, String(e && e.stack || e).slice(0, 400)]); return; } } };
  const call = (label, fn) => { try { fn(); } catch (e) { errs.push([label + ' @' + state.screen, String(e && e.stack || e).slice(0, 400)]); } tick(2); };
  const p = PORTS.find(q => q.id === 'candia') || PORTS[0];
  state.screen = 'MAP';
  call('days', () => { for (let i = 0; i < 400; i++) advanceOneGameDay({}); });
  state.screen = 'MAP';
  const ai = (state.aiShips || [])[0];
  call('seaBattle', () => startSeaBattle(ai, null, { skipShipSelect: true }));
  return errs;
}
"""

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/bin/chromium", headless=True)
    pg = b.new_context(viewport={"width": 1280, "height": 720}).new_page()
    page_errs = []
    pg.on("pageerror", lambda e: page_errs.append(str(e.stack or e)[:400]))
    pg.on("console", lambda m: page_errs.append("console:" + m.text[:300]) if m.type == "error" else None)
    pg.add_init_script(SEED)
    pg.goto("file://" + os.path.abspath(path))
    pg.wait_for_timeout(2500)
    for i in range(8):
        pg.keyboard.press("Enter"); pg.wait_for_timeout(400)
    pg.wait_for_timeout(1500)
    print("start screen:", pg.evaluate("state.screen"))
    if os.environ.get("FAKE_LANG"):
        pg.evaluate("(id) => { STRINGS[id] = Object.setPrototypeOf({ BTN_LEAVE: 'PARTI' }, STRINGS.en); }", os.environ["FAKE_LANG"])
    n = pg.evaluate("PORTS.length")
    print("ports", n, flush=True)
    errs = []
    for lang in (os.environ.get("LANGS", "el,en").split(",")):
        for lo in range(0, n, 10):
            errs += pg.evaluate(JS, [quick, lo, lo + 10, [lang]])
            pg.evaluate("state.duel=null; state.screen='MAP'")
        print("done", lang, len(errs), pg.evaluate("performance.memory ? Math.round(performance.memory.usedJSHeapSize/1e6) : 0"), "MB", flush=True)
    pg.evaluate("openPortScreen(PORTS[0]); leavePortToMap && leavePortToMap()")
    errs += pg.evaluate(JS2)
    # live play: battle frames, then duel, sneak, assault
    for label, code in [("battle-live", None),
                        ("duel", "state.battle=null; startDuel(null)"),
                        ("assault", "state.screen='MAP'; startAssaultBombardment(PORTS.find(q=>q.id==='rodi')||PORTS[3])"),
                        ("sneak", "state.screen='MAP'; startSneakLanding(PORTS.find(q=>q.id==='genova')||PORTS[5])")]:
        if code:
            try:
                pg.evaluate(code)
            except Exception as e:
                errs.append([label, str(e)[:400]])
        for k in ["ArrowUp", "ArrowLeft", "Space", "ArrowRight", "KeyA", "KeyD", "Enter"] * 3:
            pg.keyboard.down(k); pg.wait_for_timeout(120); pg.keyboard.up(k)
        print(label, "->", pg.evaluate("state.screen"))
    b.close()

seen = set()
for e in errs + [["page", x] for x in page_errs]:
    key = e[1][:160]
    if key in seen:
        continue
    seen.add(key)
    print("ERR", e[0], "|", e[1].replace("\n", " / ")[:400])
print("total", len(errs) + len(page_errs), "unique", len(seen))
