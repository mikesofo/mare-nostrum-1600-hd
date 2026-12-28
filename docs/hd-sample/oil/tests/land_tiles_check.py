import os,sys,json
from playwright.sync_api import sync_playwright
path='/home/michails/Projects/mare-nostrum-1600-hd/'+(sys.argv[1] if len(sys.argv)>1 else 'index.html'); SP=float(sys.argv[3]) if len(sys.argv)>3 else 1.5
with sync_playwright() as p:
    b=p.firefox.launch(headless=True)
    pg=b.new_page(viewport={"width":1280,"height":720})
    errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:200]))
    pg.add_init_script("try{localStorage.clear();localStorage.setItem('mn1600_gfx','oil');}catch(e){}")
    pg.goto("file://"+path); pg.wait_for_timeout(5000)
    for i in range(8): pg.keyboard.press("Enter"); pg.wait_for_timeout(500)
    pg.wait_for_timeout(2000)
    pg.evaluate("()=>{state.noonHelpOpen=false; state.noonHelpSeen=true; state.paused=false;}")
    print(pg.evaluate("[state.screen, state.modal&&state.modal.type]"))
    Z=float(sys.argv[2]) if len(sys.argv)>2 else 1
    pg.evaluate(f"()=>{{settings.mapZoom={Z}; state.debugWeatherOverride='rain';}}")
    pg.evaluate("""()=>{
      window.__fb=0; window.__frames=0; window.__bad=0;
      const wrap=(n)=>{const f=window[n]; window[n]=function(){window.__fb++; return f.apply(this,arguments);};};
      wrap('drawLandTileFallback'); wrap('drawLandTileVectorFallback');
      const o=window.oilDrawLandTile; window.oilDrawLandTile=function(){const r=o.apply(this,arguments); if(!r) window.__fb++; return r;};
      const L=PORTS.find(p=>p.id==="londra"); window.__L=L;
      (function tick(){ if(window.__fb) window.__bad++; window.__fb=0; window.__frames++; const nw=performance.now(); if(window.__lt){const d=nw-window.__lt; if(d>window.__mx) window.__mx=d;} window.__lt=nw;
        if(window.__mv){ const m=window.__mv; m.t++; state.ship.x=m.x+m.dx*m.t; state.ship.y=m.y+m.dy*m.t; state.camera.x=state.ship.x; state.camera.y=state.ship.y; }
        requestAnimationFrame(tick);})();
    }""")
    print(pg.evaluate("__L&&[__L.id,__L.seaX,__L.seaY]"))
    import math
    res=[]
    for k in range(8):
        a=k*math.pi/4
        pg.evaluate(f"()=>{{__bad=0;__frames=0;__mx=0;window.__mv={{x:__L.seaX,y:__L.seaY,dx:{math.cos(a)*SP},dy:{math.sin(a)*SP},t:0}};}}")
        pg.wait_for_timeout(6000)
        res.append(pg.evaluate("[__bad,__frames,Math.round(__mx)]"))
        pg.screenshot(path=f"/tmp/mn/t4-{k}.png")
    print(res, errs[:3])
    b.close()
