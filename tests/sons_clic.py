#!/usr/bin/env python3
"""Tests 1.16.44 : sons d'ambiance et feux.

 Son pose sur un feu dont le script ne le coupe pas : il se tait et revient avec le feu ; sur une autre partie du meme objet aussi ; a cote : non. Clic sur le rond d'un son, ou sur son repere : coupe et remis
 pour tous et pour les arrivants, jour et nuit ensemble ; rallumer le feu rend un son coupe. Reperes « Sons » et « Zones cliquables » (decoches au depart). « Tous les feux » : tout visiteur, feux au clic et feux
 sans script, avec leur lampe et leur son ; pas les autres effets. Un seul GLB, puis tuiles.
Non teste : Windows, Edge, son reellement entendu. Lancer : python tests/sons_clic.py (apres python build.py)"""
import asyncio, functools, http.server, json, os, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import effets as E
from asseoir import Page, Handler

dort = lambda v, n: v.pg.wait_for_timeout(n)
SONS = "(window.__amb || []).map(e => e.z.id).sort()"
REP = "[...document.querySelectorAll('#marks .mark')].filter(e => !e.hidden).map(e => [e.firstChild.textContent, e.lastChild.textContent, e.classList.contains('clic')])"
TOAST = "document.getElementById('toast').textContent"
FEUX = "Object.assign({ L: Object.fromEntries(window.__v.lampInfo().map(l => [l.name, l.on]).concat(window.__v.fxLamps())) }, Object.fromEntries(window.__v.fxInfo().map(f => [f.key.split(':')[1], f.on])), window.__v.feuxInfo())"


def prepare(g, s):
    E.prepare(g, s)
    f = s / "reg.effects.json"; j = json.loads(f.read_text(encoding="utf-8")); b = next(e for e in j["effects"] if e["n"] == "Bougie"); del b["sound"]
    b["tap"].append({"n": "Pied", "p": [95, 10.5, -101.5]}); f.write_text(json.dumps(j), encoding="utf-8")
    (s / "sons" / "feu").mkdir(parents=True); (s / "sons" / "feu" / "feu.wav").write_bytes(E.wav()); (s / "sons" / "feu" / "playlist.json").write_text('{"tracks": ["feu.wav"]}', encoding="utf-8")
    z = lambda i, p, **k: dict({"id": i, "label": i, "x": p[0], "y": p[1], "z": p[2], "oar": p, "music": "sons/feu", "radius": 60, "ambient": True}, **k)
    (s / "reg.zones.json").write_text(json.dumps([z("feu", [95, 10.5, -103]), z("pied", [95, 10.5, -101.5]), z("oiseau-jour", [105, 10.05, -96], when="day"), z("oiseau-nuit", [105, 10.05, -96], when="night"), z("fixe", [97, 10.5, -103]),
        {"id": "lien", "label": "Mon lien", "type": "url", "x": 108, "y": 10, "z": -96, "target": "https://example.org/", "trigger": "click"}]), encoding="utf-8")


async def main():
    from playwright.async_api import async_playwright
    g = E.test_oar(); pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("
    hook = lambda t: t.replace(a, "const viewer = window.__v = createViewer(", 1).replace("viewer.onAmbient = L => AMB.set(L);", "viewer.onAmbient = L => { window.__amb = L; AMB.set(L); };", 1).replace("const AMB_MAX = 3", "const AMB_MAX = 9", 1)
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for mode in ("un", "tuiles"):
                T = lambda x: f"[{mode}] " + x; print("--- page :", mode); s = tmp / ("sc_" + mode); s.mkdir(); prepare(g, s); src = [s / "reg.glb"]
                if mode == "tuiles":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0, r.stdout[-900:]
                    (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
                html(*src, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "sc" + mode)
                f = s / "index.html"; f.write_text(hook(f.read_text(encoding="utf-8")), encoding="utf-8"); assert "AMB_MAX = 9" in f.read_text(encoding="utf-8")
                sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
                ouvre = lambda: Page().ouvrir(br, url, False); v = await ouvre(); w = await ouvre()
                for k in (v, w): await k.pg.wait_for_function("window.__v.fxInfo().length === 3"); await k.devant("Bougie" if k is v else "Canape", 2 if k is v else 3)      # pas au meme endroit : un avatar devant l'objet prend le clic
                await dort(v, 900); x = await v.ev(SONS); rapport(x == ["feu", "fixe", "oiseau-jour", "pied"], T("au depart : tous les sons"), x)
                await E.clic(v, "Bougie"); await dort(v, 900); x, y = await v.ev(SONS), await w.ev(SONS); rapport(x == y == ["fixe", "oiseau-jour"], T("feu eteint : le son pose dessus et celui d'une autre partie se taisent, chez l'autre aussi ; pas les autres"), (x, y))
                x = [await v.ev("window.__v.markClick('feu')"), await v.ev(TOAST)]; rapport(x[0] and "feu est éteint" in x[1], T("clic sur ce son : la page dit pourquoi"), x)
                await E.clic(v, "Bougie"); await dort(v, 900); x = await v.ev(SONS); rapport(x == ["feu", "fixe", "oiseau-jour", "pied"], T("feu rallume : les sons reviennent"), x)

                # rond d'un son : cache tant que la case « Sons » d'Affichage est decochee (1.16.101)
                RONDS = "window.__v.scene ? (() => { let n = 0; window.__v.scene.traverse(o => { if (o.userData.marker === 'ring' && o.visible) n++; }); return n; })() : -1"
                x = await v.ev(RONDS); await v.ev("document.getElementById('affM_sound').click()"); await dort(v, 200); y = await v.ev(RONDS); await v.ev("document.getElementById('affM_sound').click()"); z = await v.ev(RONDS); await v.ev("window.__v.setSoundRings(true)"); rapport(x == z == 1 and y == 6, T("sans la case « Sons » : seul le repere du lien ; avec : les cinq sons aussi"), (x, y))
                await v.ev("(() => { const z = window.__v.getZones().find(q => q.id === 'oiseau-jour'); window.__v.teleportTo([z.x, z.y, z.z + 6], 0); })()"); await dort(v, 900)      # la page est recentree : place de la zone, pas de l'OAR
                ou = "(id => { const v = window.__v, z = v.getZones().find(q => q.id === id), c = v.camera; c.updateMatrixWorld(true); const p = c.position.clone().set(z.x, z.y + 0.06, z.z).project(c), r = v.renderer ? v.renderer.domElement.getBoundingClientRect() : document.querySelector('canvas').getBoundingClientRect(); return [r.left + (p.x + 1) / 2 * r.width, r.top + (1 - p.y) / 2 * r.height, p.z]; })"
                q = await v.ev(ou + "('oiseau-jour')")
                if not 0 < q[1] < 700:
                    await v.pg.mouse.move(400, 200); await v.pg.mouse.down(); await v.pg.mouse.move(400, 330, steps=6); await v.pg.mouse.up(); await dort(v, 400); q = await v.ev(ou + "('oiseau-jour')")
                await v.pg.mouse.move(q[0], q[1]); await dort(v, 300); await v.pg.mouse.move(q[0] + 1, q[1]); await dort(v, 200); t = await v.ev("(document.getElementById('zoneTip') || {}).textContent")
                await v.pg.mouse.click(q[0], q[1]); await dort(v, 900); x, y = await v.ev(SONS), await w.ev(SONS)
                rapport("couper le son" in (t or "") and "oiseau-jour" not in x and "oiseau-jour" not in y and "feu" in x, T("clic sur le rond : ce son est coupe, pour l'autre aussi"), (q, t, x, y))
                u = await ouvre(); await u.devant("Bougie", 2); await dort(u, 1200); x = await u.ev(SONS); rapport("oiseau-jour" not in x and "feu" in x, T("un arrivant : coupe aussi"), x); rapport(not u.o.errs, T("aucune erreur chez l'arrivant"), u.o.errs); await u.pg.close()
                await v.ev("window.__v.setCfg({ night: true })"); await dort(v, 700); x = await v.ev(SONS); await v.ev("window.__v.setCfg({ night: false })"); rapport("oiseau-nuit" not in x and "feu" in x, T("la nuit : la zone de nuit du meme objet est coupee aussi"), x)

                # reperes
                x = await v.ev("['sound', 'zone'].map(k => { const c = document.getElementById('affM_' + k); return [c.checked, c.parentNode.hidden]; })"); rapport(x == [[False, False]] * 2, T("Affichage : deux cases de plus, decochees"), x)
                if await v.ev("document.getElementById('affPanel').hidden"): await v.ev("document.getElementById('affBtn').click()")
                await v.ev("document.getElementById('affM_sound').click(); document.getElementById('affM_zone').click()"); await dort(v, 1200); q = await v.ev("window.__v.marksList(['zone'], 30).map(e => e.n).sort()"); rapport(q == ["Borne", "Bougie", "Lampe", "Mon lien"], T("zones cliquables : aussi les feux au clic et le halo"), q); m = await v.ev("window.__v.marksList(['sound', 'zone'], 30).filter(e => e.k === 'sound' || !e.id && e.n !== 'Borne').map(e => [e.k, e.n, !!e.off, e.id || ''])"); r = await v.ev(REP)
                rapport(sorted(m) == [["sound", "feu", False, "feu"], ["sound", "fixe", False, "fixe"], ["sound", "oiseau-jour", True, "oiseau-jour"], ["sound", "pied", False, "pied"], ["zone", "Mon lien", False, ""]], T("reperes : quatre sons (jour et nuit : un seul), un lien"), m)
                o = [e for e in r if "oiseau" in e[1]]; rapport(len(o) == 1 and o[0][0] == "♪" and "coupé" in o[0][1] and o[0][2], T("repere du son coupe : il le dit, et se clique"), r)
                if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"])
                b = await v.ev("(() => { const e = [...document.querySelectorAll('#marks .mark')].find(e => !e.hidden && e.dataset.son === 'oiseau-jour').getBoundingClientRect(); return [e.left + 8, e.top + 8]; })()"); await v.pg.mouse.click(*b); await dort(v, 900); x, y = await v.ev(SONS), await w.ev(SONS)
                rapport("oiseau-jour" in x and "oiseau-jour" in y, T("clic sur le repere : le son revient, pour l'autre aussi"), (x, y))
                await v.ev("document.getElementById('affM_sound').click(); document.getElementById('affM_zone').click()")

                # son coupe a la main, puis feu eteint et rallume
                await v.ev("window.__v.markClick('feu')"); await v.devant("Bougie", 2); await dort(v, 700); x = await v.ev(SONS); await E.clic(v, "Bougie"); await E.clic(v, "Bougie"); await dort(v, 900); y, z = await v.ev(SONS), await w.ev(SONS); rapport("feu" not in x and "feu" in y and "feu" in z, T("son coupe a la main : rallumer le feu le rend"), (x, y, z))

                # tous les feux
                await dort(v, 900); x = await v.ev(FEUX); t = await v.ev("document.getElementById('affFires').textContent"); rapport(x["n"] == 3 and x["on"] == 2 and t == "Éteindre tous les feux (3)", T("simple visiteur : le bouton, trois feux (deux au clic, un sans script), pas le halo"), (x, t))
                await v.ev("document.getElementById('affFires').click()"); await dort(v, 1500); x, y = await v.ev(FEUX), await w.ev(FEUX); q, z = await v.ev(SONS), await w.ev(SONS)
                rapport(x["on"] == y["on"] == 0 and not x["Bougie"] and not x["L"]["Bougie"] and not y["L"]["Bougie"] and q == z == ["oiseau-jour"], T("tous eteints, chez l'autre aussi, avec leur lampe et leur son ; l'oiseau chante"), (x, y, q, z))
                u = await ouvre(); await u.pg.wait_for_function("window.__v.fxInfo().length === 3"); await dort(u, 900); x = await u.ev(FEUX); rapport(x["on"] == 0, T("un arrivant : eteints aussi"), x); await u.pg.close()
                t = await v.ev("document.getElementById('affFires').textContent"); await v.ev("document.getElementById('affFires').click()"); await dort(v, 1500); x, y = await v.ev(FEUX), await w.ev(FEUX); q = await w.ev(SONS)
                rapport(t == "Rallumer tous les feux (3)" and x["on"] == y["on"] == 3 and y["L"]["Bougie"] and y["L"]["Lampe"] and not y["Borne"] and [e for e in q if not e.startswith("fx:Lampe")] == ["feu", "fixe", "oiseau-jour", "pied"], T("tous rallumes, chez l'autre aussi, sons compris"), (t, x, y, q))
                for k in (v, w): rapport(not k.o.errs, T("aucune erreur de page"), k.o.errs); await k.pg.close()
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.stdout.flush(); os._exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
