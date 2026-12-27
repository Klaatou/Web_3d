#!/usr/bin/env python3
"""Tests 1.16.47 : menu des reperes, sons effaces, cartouches, vagues.

 Reperes : « Tous », distance maximale, retenus apres F5 ; clic long sur un repere : S'approcher (point, objet, vue globale) ; le clic court passe toujours a travers.
 Sons : Effacer pour le createur seul ; tu pour tous et pour un arrivant, jour et nuit ensemble ; liste « Effaces » ; NOM.zones.json exporte : zones privees et autres cles gardees, une radio aussi ; region et tuile :
 zip ; fichier pose sur le site : le son reste absent sans serveur, et oars2site.py ne le remet pas. Reglages : le cartouche Affichage les ferme, le curseur des vagues anime la mer.
Non teste : Windows, Edge, doigt. Lancer : python tests/reperes_menu.py (apres python build.py)"""
import asyncio, functools, http.server, io, json, math, os, subprocess, sys, threading, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import effets as E
import sons_clic as S
from asseoir import Page, Handler

dort = lambda v, n: v.pg.wait_for_timeout(n)
SONS = S.SONS
REP = "[...document.querySelectorAll('#marks .mark')].filter(e => !e.hidden).map(e => e.lastChild.textContent)"
MENU = "(() => { const m = document.getElementById('markMenu'); return m.hidden ? null : [m.querySelector('b').textContent, [...m.querySelectorAll('button')].map(b => b.dataset.act)]; })()"
VISE = "(t => { const e = [...document.querySelectorAll('#marks .mark')].find(e => !e.hidden && e.lastChild.textContent.startsWith(t)); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left + 8, r.top + r.height / 2]; })"
coche = lambda v, i, on=True: v.ev(f"(() => {{ const c = document.getElementById('{i}'); if (c.checked !== {'true' if on else 'false'}) c.click(); }})()")
DZ = "(id => { const z = window.__v.getZones().find(q => q.id === id), w = window.__v.getWalk().pos; return z ? Math.hypot(z.x - w[0], z.z - w[2]) : -1; })"


async def long(v, x, y):
    m = v.pg.mouse; await m.move(x, y); await m.down(); await dort(v, 750); await m.up(); await dort(v, 250); return await v.ev(MENU)


async def fichier(v, sel):
    async with v.pg.expect_download(timeout=30000) as d: await v.ev(f"document.getElementById('{sel}').click()")
    f = await d.value; return f.suggested_filename, open(await f.path(), "rb").read()


async def main():
    from playwright.async_api import async_playwright
    g = E.test_oar(); pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("
    hook = lambda t: t.replace(a, "const viewer = window.__v = createViewer(", 1).replace("viewer.onAmbient = L => AMB.set(L);", "viewer.onAmbient = L => { window.__amb = L; AMB.set(L); };", 1).replace("const AMB_MAX = 3", "const AMB_MAX = 9", 1)
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for mode in ("un", "tuiles"):
                T = lambda x: f"[{mode}] " + x; print("--- page :", mode); s = tmp / ("rm_" + mode); s.mkdir(); S.prepare(g, s); src = [s / "reg.glb"]
                zf = s / "reg.zones.json"; L = json.loads(zf.read_text(encoding="utf-8")); L += [{"id": "secret", "label": "Secret", "x": 90, "y": 10, "z": -90, "link": "https://example.org/", "private": True, "cle_inconnue": 7}, {"id": "radio", "label": "Ma radio", "x": 100, "y": 10, "z": -90, "radio": ["http://127.0.0.1:9/x"], "radius": 5, "cone": True}]; zf.write_text(json.dumps(L), encoding="utf-8")
                if mode == "tuiles":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0, r.stdout[-900:]
                    (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
                html(*src, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--profile", "public", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "rm" + mode)
                f = s / "index.html"; f.write_text(hook(f.read_text(encoding="utf-8")), encoding="utf-8")
                sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
                v = await Page().ouvrir(br, url, True); w = await Page().ouvrir(br, url, False); await v.pg.wait_for_function("window.__v.fxInfo().length === 3"); await v.devant("Bougie", 6); await w.devant("Canape", 3); await dort(v, 800)

                # Reglages
                await v.ev("document.getElementById('opts').style.display = ''"); x = []
                for on in (False, True):
                    await v.ev("document.getElementById('optsPanel').hidden = false"); await coche(v, "optAff", on); x.append(await v.ev("[document.getElementById('optsPanel').hidden, document.getElementById('aff').hidden]"))
                rapport(x == [[False, True], [True, False]], T("cocher le cartouche Affichage ferme Reglages"), x)
                VG = "(() => { const l = [...document.querySelectorAll('#oz_sea label')], r = l.map(q => q.querySelector('input[type=range]')).filter(Boolean)[0], c = l.map(q => q.querySelector('input[type=checkbox]')).filter(Boolean); return [r.disabled, c[1].checked, window.__v.cfg.anim, window.__v.cfg.wave, r.parentNode.textContent]; })()"
                x0 = await v.ev(VG); await v.ev("(() => { const r = document.querySelector('#oz_sea input[type=range]'); r.value = 3; r.dispatchEvent(new Event('input')); r.value = 4; r.dispatchEvent(new Event('input')); })()"); x = await v.ev(VG)
                rapport(not x0[0] and not x0[1] and "Hauteur des vagues" in x0[4] and x[1:4] == [True, True, 4], T("curseur des vagues : jamais grise, anime la mer"), (x0, x)); await v.ev("(() => { const r = document.querySelector('#oz_sea input[type=range]'); r.value = 0; r.dispatchEvent(new Event('input')); })()"); await coche_mer(v)

                # Tous, distance
                await coche(v, "affM_all"); await dort(v, 900); n = await v.ev("[document.getElementById('affM_all').checked, [...document.querySelectorAll('[id^=affM_]')].filter(c => !c.parentNode.hidden).every(c => c.checked)]"); l0 = await v.ev(REP); rapport(n == [True, True] and len(l0) > 3, T("Tous : tout est coche"), (n, l0))
                await coche(v, "affM_sound", False); await dort(v, 100); x = await v.ev("[document.getElementById('affM_all').checked, document.getElementById('affM_all').indeterminate]"); rapport(x == [False, True], T("un genre decoche : Tous a demi"), x); await coche(v, "affM_all"); await v.devant("Bougie", 5.5); await dort(v, 900); l0 = await v.ev(REP)
                await v.ev("(() => { const r = document.getElementById('affDist'); r.value = 0; r.dispatchEvent(new Event('input')); })()"); await dort(v, 900); l1 = await v.ev(REP); m = lambda l: [int(t.split(" \u00b7 ")[1].split()[0]) for t in l]
                rapport(l1 and len(l1) < len(l0) and max(m(l1)) <= 5 < max(m(l0)), T("distance 5 m"), (l0, l1))
                await v.pg.reload(); await v.pg.wait_for_function("window.__v && document.getElementById('msg') === null && window.__v.model"); await v.ev("window.__v.walking || window.__v.toggleWalk()"); await dort(v, 1500); await v.ev("for (const i of ['pad', 'dock', 'chat']) { const e = document.getElementById(i); if (e) e.style.display = 'none'; }"); await v.devant("Bougie", 5.5); await dort(v, 1200)
                x = await v.ev("[document.getElementById('affM_all').checked, document.getElementById('affDist').value]"); l2 = await v.ev(REP); rapport(x == [True, "0"] and l2 and max(m(l2)) <= 5, T("apres F5 : retenus"), (x, l2)); await v.ev("(() => { const r = document.getElementById('affDist'); r.value = r.max; r.dispatchEvent(new Event('input')); })()"); await v.ev("document.getElementById('opts').style.display = 'none'"); await dort(v, 900)

                # menu et approche
                await coche(v, "affM_all", False); await coche(v, "affM_sound"); await dort(v, 900); q = await v.ev(VISE + "('fixe')"); x = await long(v, *q); y = await v.ev(SONS)
                rapport(x and x[1] == ["near", "delete"] and "fixe" in y, T("clic long sur le repere d'un son : S'approcher, Effacer ; il n'est pas coupe"), (x, y))
                if os.environ.get("CAPTURE"): await v.ev("document.getElementById('opts').style.display = ''; if (document.getElementById('affPanel').hidden) document.getElementById('affBtn').click()"); await v.pg.screenshot(path=os.environ["CAPTURE"] + mode + ".png"); await v.ev("document.getElementById('opts').style.display = 'none'")
                d0 = await v.ev(DZ + "('fixe')"); await v.ev("document.querySelector('#markMenu [data-act=near]').click()"); await dort(v, 600); d1 = await v.ev(DZ + "('fixe')"); rapport(d1 < 4.6 and d1 < d0 or d0 < 4.6 and d1 < 4.6, T("S'approcher d'un son"), (d0, d1))
                await coche(v, "affM_sound", False); await coche(v, "affM_zone"); await v.ev("(() => { const z = window.__v.getZones().find(q => q.id === 'lien'); window.__v.teleportTo([z.x, z.y, z.z + 9], 0); })()"); await dort(v, 1200); q = await v.ev(VISE + "('Mon lien')"); x = await long(v, *q)
                rapport(x and x[1] == ["near"], T("clic long sur le repere d'un lien : S'approcher seul ; le lien ne s'ouvre pas"), x); await v.ev("document.querySelector('#markMenu [data-act=near]').click()"); await dort(v, 600); d1 = await v.ev(DZ + "('lien')"); rapport(0 < d1 < 4.6, T("S'approcher du lien"), d1)
                x = await v.ev("(() => { const e = [...document.querySelectorAll('#marks .mark')].find(e => !e.hidden && !e.classList.contains('clic')); if (!e) return 'aucun'; const r = e.getBoundingClientRect(), t = document.elementFromPoint(r.left + 8, r.top + 8); return t && t.closest('.mark') ? 'bouche' : 'libre'; })()"); rapport(x != "bouche", T("un repere sans clic ne bouche pas la vue"), x)
                x = await v.ev("window.__v.marksList(['door', 'vehicle', 'seat', 'lamp'], 30).length"); x = await v.ev("(() => { const o = window.__v.scene.getObjectByName('Door'), m = window.__v.marksList(['door', 'vehicle', 'seat', 'lamp', 'portal'], 30)[0]; return m ? [m.k, window.__v.markNear(m)] : null; })()"); await dort(v, 500); rapport(x is None or x[1], T("S'approcher d'un objet"), x)

                # vue globale, puis place lointaine
                await v.ev("window.__v.toggleWalk()"); await dort(v, 700); x = await v.ev("(() => { const z = window.__v.marksList(['sound'], 30).find(m => m.n === 'oiseau-jour'); return [window.__v.walking, window.__v.markNear(z)]; })()"); await dort(v, 1800); d1 = await v.ev(DZ + "('oiseau-jour')"); rapport(not x[0] and x[1] and await v.ev("window.__v.walking") and 0 < d1 < 4.6, T("vue globale : l'avatar y va"), (x, d1))

                # effacer
                await coche(v, "affM_zone", False); await coche(v, "affM_sound"); await dort(v, 900); q = await v.ev(VISE + "('oiseau-jour')"); x = await long(v, *q); await v.ev("document.querySelector('#markMenu [data-act=delete]').click()"); await dort(v, 900)
                x = [await v.ev(SONS), await w.ev(SONS), await v.ev("window.__v.deletedList().map(d => d.name)"), await w.ev("window.__v.deletedList().length"), [t for t in await v.ev(REP) if "oiseau" in t]]; rapport("oiseau-jour" not in x[0] + x[1] and "fixe" in x[0] and x[2] == ["Son : oiseau-jour"] and x[3] == 0 and not x[4], T("Effacer : tu pour tous, dans la liste du createur"), x)
                await w.ev("window.__v.setCfg({ night: true })"); await dort(w, 700); x = await w.ev(SONS); await w.ev("window.__v.setCfg({ night: false })"); rapport("oiseau-nuit" not in x and "fixe" in x, T("le son de nuit de la meme place aussi"), x)
                x = await w.ev("[window.__v.sonEfface('@son:fixe', true), window.__v.sonsModif()]"); rapport(x[0] is False, T("un visiteur ne peut pas effacer"), x)
                r = await v.ev("window.__v.marksList(['sound'], 30).find(m => m.n === 'Ma radio')"); x = await v.ev(f"window.__v.sonEfface('{r['ref']}', true)"); await dort(v, 300); y = await v.ev("window.__v.getZones().some(z => z.id === 'radio')"); rapport(x and not y, T("une radio aussi"), (r, x, y))
                u = await Page().ouvrir(br, url, False); await dort(u, 1200); x = await u.ev("window.__v.getZones().map(z => z.id).sort()"); rapport("oiseau-jour" not in x and "radio" not in x and "fixe" in x, T("un arrivant ne les a pas"), x); await u.pg.close()

                # export
                await v.ev("document.getElementById('bar').style.display = ''"); await v.pg.wait_for_function("!document.getElementById('exportZonesBtn').hidden"); nm, d = await fichier(v, "exportZonesBtn"); J = {z["id"]: z for z in json.loads(d)}
                rapport(nm == "reg.zones.json" and len(J) == len(L) and sorted(k for k, z in J.items() if z.get("removed")) == ["oiseau-jour", "oiseau-nuit", "radio"] and J["secret"] == L[-2] and all({k: x for k, x in J[z["id"]].items() if k != "removed"} == z for z in L), T("reg.zones.json : trois sons marques, zone privee et autres cles intactes"), (nm, J))
                nm, d = await fichier(v, "exportFullBtn" if mode == "un" else "exportTileBtn"); Z = zipfile.ZipFile(io.BytesIO(d)); x = Z.namelist(); rapport(nm.endswith("-modifie.zip") and len(x) == 2 and x[0].endswith("-modifie.glb") and x[1] == "reg.zones.json" and Z.read(x[0])[:4] == b"glTF" and Z.testzip() is None, T("export de la region ou de la tuile : zip du GLB et des zones"), (nm, x)); neuf = Z.read(x[1])
                k = await v.ev("window.__v.restoreAllDeleted()"); await dort(v, 700); x = [k, await v.ev("window.__v.sonsModif()"), await w.ev("window.__v.getZones().map(z => z.id)")]; rapport(x[0] == 2 and x[1] == 0 and {"oiseau-jour", "radio"} <= set(x[2]), T("Tout restaurer : ils reviennent chez tous, plus rien a exporter"), x)
                rapport(not v.o.errs and not w.o.errs, T("aucune erreur de page"), (v.o.errs, w.o.errs)); await v.pg.close(); await w.pg.close()

                # fichier pose sur le site
                zf.write_bytes(neuf); v = await Page().ouvrir(br, url + "&x=1", True); await dort(v, 900); x = await v.ev("window.__v.getZones().map(z => z.id)"); rapport("oiseau-jour" not in x and "radio" not in x and "fixe" in x and await v.ev("window.__v.sonsModif()") == 0, T("fichier copie : sons absents, rien a exporter"), x); await v.pg.close()
            sys.path.insert(0, str(DIST)); import oars2site
            d = tmp / "conv"; d.mkdir(); (d / "R.zones.json").write_bytes(neuf); fj = tmp / "R.sounds.json"; fj.write_text(json.dumps({"zones": [z for z in L if z["id"] in ("oiseau-jour", "fixe")] + [{"id": "nouveau"}]}), encoding="utf-8"); r = oars2site.sons_site(fj, tmp / "rien", d, "R"); J = {z["id"]: z for z in json.loads((d / "R.zones.json").read_text(encoding="utf-8"))}
            rapport(r[:2] == (1, 2) and J["oiseau-jour"].get("removed") is True and "nouveau" in J, "reconversion : le son efface ne revient pas, un nouveau s'ajoute", r)
            import importlib.util; sp = importlib.util.spec_from_file_location("gt", str(DIST.parent / "src" / "gen_tpl.py")); gt = importlib.util.module_from_spec(sp); sp.loader.exec_module(gt); c = gt.clean_zones(json.loads(neuf), "private"); o = {z["id"]: gt.zone_out(z) for z in c}; rapport(o["radio"].get("removed") is True and o["oiseau-jour"].get("removed") is True and "removed" not in o["fixe"], "glb2html.py garde la cle", o)
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.stdout.flush(); os._exit(1 if h37.bad else 0)


async def coche_mer(v):   # la mer animee alourdit le dessin logiciel : arretee pour la suite
    await v.ev("(() => { const c = [...document.querySelectorAll('#oz_sea input[type=checkbox]')][1]; if (c.checked) c.click(); })()")


if __name__ == "__main__":
    asyncio.run(main())
