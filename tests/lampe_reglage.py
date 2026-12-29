#!/usr/bin/env python3
"""Tests 1.16.88 : regler une lampe depuis la page.

 1. serveur : objlight (valeurs et places invalides ignorees ; tout visiteur ; region --no-edit-objects : createur et DJ seulement), etat donne aux arrivants, garde du createur, oubli du reste ;
 2. page (un GLB, puis tuiles) : bulle, panneau, couleur, force, portee, allumee ou eteinte, chez soi et chez l'autre ; plusieurs lampes dans un objet ; lampe au clic ; lampe de nuit ; repere d'une lampe sans objet ;
    reglages d'origine ; arrivant ; NOM.lights.json exporte, puis pose sur le site : la lampe garde son reglage sans serveur.
Non teste : Windows, Edge, telephone.   Lancer : python tests/lampe_reglage.py (apres python build.py)"""
import asyncio, functools, http.server, io, json, os, subprocess, sys, threading, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir as A
import reperes_menu as R1
from asseoir import Page, Handler

dort = lambda v, n: v.pg.wait_for_timeout(n)
L = lambda nom, p, **k: dict({"name": nom, "position": p, "color": [1, 1, 1], "intensity": 0.5, "radius": 6, "falloff": 1}, **k)
LUM = {"version": 1, "generator": "test", "frame": "gltf", "autre": 7, "lights": [L("Banc", [103, 10.25, -100]), L("Ampoule A", [115.5, 10.3, -100.3]), L("Ampoule B", [116.5, 10.3, -100.3], color=[1, 0, 0]),
    L("Tabouret", [112, 10.2, -100], click=False, tap=[{"n": "Tabouret", "p": [112, 10.2, -100]}]), L("Borne", [120, 10.5, -100], night=True, nightColor=[1, 1, 0]), L("Perdue", [103, 13, -104])]}
R = {"banc": "lum:103.00,10.25,-100.00", "a": "lum:115.50,10.30,-100.30", "b": "lum:116.50,10.30,-100.30", "tab": "lum:112.00,10.20,-100.00", "nuit": "lum:120.00,10.50,-100.00", "perdue": "lum:103.00,13.00,-104.00"}
INF = "r => { const d = window.__v.lumInfo(r); return d && { on: d.on, c: d.c, i: d.i, r: d.r, mod: d.mod, coupe: d.coupe }; }"
VRAI = "h => window.__v.oarLightInfo().some(l => l.color === h && l.intensity > 0)"
PAN = "(() => { const w = document.getElementById('regWin'); return w ? w.textContent : ''; })()"
METS = "([i, v]) => { const e = document.getElementById(i); e.value = v; e.dispatchEvent(new Event(i === 'lumHex' ? 'change' : 'input')); }"


async def serveur():
    import websockets
    print("--- 1. serveur"); d = tmp / "lum_objets"
    async def ouvre(port, n, room="tlum", **k):
        ws = await websockets.connect(f"ws://127.0.0.1:{port}"); await ws.send(json.dumps(dict({"t": "hello", "room": room, "name": n, "uid": n[0].lower() * 20}, **k))); return ws, json.loads(await ws.recv())
    async def lire(ws, t=0.5):
        r = []
        try:
            while True:
                r.append(json.loads(await asyncio.wait_for(ws.recv(), t)))
        except Exception:
            return r
    lum = lambda M: [(m["ref"], m["v"]) for m in M if m["t"] == "objlight"]
    dit = lambda ws, ref, v: ws.send(json.dumps({"t": "objlight", "ref": ref, "v": v}))
    pres, port = lancer_presence("--max-per-ip", "50", "--objects-dir", str(d)); a, _ = await ouvre(port, "Alice"); b, _ = await ouvre(port, "Bob"); await a.send(json.dumps({"t": "creator", "creator": True})); await lire(a); await lire(b)
    for ref, v in (("x:1", {"o": 1}), ("lum:1,2,3", {"o": 1}), (R["a"] + "\n", {"o": 1}), (R["a"], {}), (R["a"], {"c": "red"}), (R["a"], {"i": 9}), (R["a"], {"r": 0}), (R["a"], {"o": True}), (R["a"], "x"), (R["a"], {"i": "1"})):
        await dit(a, ref, v)
    r = lum(await lire(b)); rapport(not r, "places et valeurs invalides ignorees", r)
    await dit(b, R["a"], {"c": "#ff0000", "i": 1.23456, "x": 2}); r = lum(await lire(a)); rapport(r == [(R["a"], {"c": "#ff0000", "i": 1.235})], "un visiteur regle une lampe, seuls les reglages connus passent", r)
    await dit(a, R["b"], {"o": 0}); await dit(a, R["banc"], {"r": 12}); await dit(a, R["banc"], None); await lire(b); c, w = await ouvre(port, "Carl"); rapport(w.get("objlight") == {R["a"]: {"v": {"c": "#ff0000", "i": 1.235}}, R["b"]: {"v": {"o": 0}}}, "un arrivant recoit les deux, pas la remise d'origine", w.get("objlight"))
    rapport(R["b"] in w.get("objkeep", []) and R["a"] not in w.get("objkeep", []), "celui du createur est garde, pas celui du visiteur", w.get("objkeep"))
    for ws in (a, b, c):
        await ws.close()
    await asyncio.sleep(0.6); c, w = await ouvre(port, "Carl"); rapport(w.get("objlight") == {R["b"]: {"v": {"o": 0}}}, "salon vide : seul reste celui du createur", w.get("objlight")); await c.close()
    await asyncio.sleep(6.5); pres.terminate(); pres.wait(); pres, port = lancer_presence("--max-per-ip", "50", "--objects-dir", str(d)); c, w = await ouvre(port, "Carl"); rapport(w.get("objlight") == {R["b"]: {"v": {"o": 0}}}, "serveur relance : garde", w.get("objlight"))
    a, _ = await ouvre(port, "Alice", creator=True, noEdit=True); await lire(c); await dit(c, R["a"], {"o": 0}); r = lum(await lire(a)); rapport(not r, "--no-edit-objects : un visiteur ne regle rien", r)
    await dit(a, R["a"], {"o": 0}); r = lum(await lire(c)); rapport(r == [(R["a"], {"o": 0})], "--no-edit-objects : le createur, oui", r)
    await a.send(json.dumps({"t": "dj", "key": "", "cr": True, "to": w["id"]})); await lire(c); await lire(a); await dit(c, R["a"], {"o": 1}); r = lum(await lire(a)); rapport(r == [(R["a"], {"o": 1})], "--no-edit-objects : le DJ, oui", r)
    for ws in (a, c):
        await ws.close()
    pres.kill(); pres.wait()


async def main():
    from playwright.async_api import async_playwright
    await serveur(); pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def attend(v, js, arg=None, t=12000):
            try:
                await v.pg.wait_for_function(js, arg=arg, timeout=t); return True
            except Exception:
                return False
        try:
            for mode in os.environ.get("MODES", "un tuiles").split():
                T = lambda x: f"[{mode}] " + x; print("--- 2. page :", mode); s = tmp / ("lum_" + mode); s.mkdir(); A.region(s / "reg.glb"); src = [s / "reg.glb"]
                if mode == "tuiles":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0; (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
                html(*src, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "lum" + mode, "--no-sea"); (s / "reg.lights.json").write_text(json.dumps(LUM), encoding="utf-8")
                f = s / "index.html"; t = f.read_text(encoding="utf-8"); assert a in t; f.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
                sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
                v = await Page().ouvrir(br, url, True); w = await Page().ouvrir(br, url, False); await v.devant("Banc", 7); await w.devant("Banc", 4); await dort(v, 1200)
                b = await w.bulle("Banc", dy=0); await w.bouton("lum"); t = await w.ev(PAN); i = await w.ev(INF, R["banc"])
                rapport("lum" in b["acts"] and "Régler la lumière" in t and "Banc" in t and "Force : 50 %" in t and "Portée : 6" in t and i == {"on": True, "c": "#ffffff", "i": 0.5, "r": 6, "mod": False, "coupe": False}, T("visiteur : bulle, panneau, reglages lus"), (b, t, i))
                if os.environ.get("CAPTURE"):
                    await w.pg.screenshot(path=os.environ["CAPTURE"] + mode + ".png")
                await w.bouton("lum:c:r"); ok = await attend(v, VRAI, "ff2020") and await attend(w, VRAI, "ff2020"); t = await w.ev(PAN); rapport(ok and "● rouge" in t, T("couleur : vue chez soi et chez l'autre, dite par son nom"), t)
                await w.ev(METS, ["lumI", 200]); await w.ev(METS, ["lumR", 15]); await w.ev(METS, ["lumHex", "00FF80"]); ok = await attend(v, "r => { const d = window.__v.lumInfo(r); return d.i === 2 && d.r === 15 && d.c === '#00ff80'; }", R["banc"]); rapport(ok, T("force, portee, code de couleur"), await v.ev(INF, R["banc"]))
                await w.bouton("lum:on"); ok = await attend(v, "r => !window.__v.lumInfo(r).on", R["banc"]); await dort(v, 500); x = await v.ev(VRAI, "00ff80"); rapport(ok and not x, T("eteinte partout"), x)
                k = await v.ev("window.__v.modsList().map(m => [m.ref, m.kinds, m.name, m.keep])"); rapport(k == [[R["banc"], ["light"], "Lampe : Banc", False]], T("liste des modifies"), k)
                await w.bouton("lum:off"); ok = await attend(v, "r => { const d = window.__v.lumInfo(r); return d.on && !d.mod && d.c === '#ffffff'; }", R["banc"]); rapport(ok and not (await v.ev("window.__v.modsList()")), T("reglages d'origine"), await v.ev(INF, R["banc"]))
                # deux lampes sans objet a elles, dans la boite du canape
                await v.devant("Canape", 4); b = await v.bulle("Canape", dx=0.6, dy=0.1); await v.bouton("lum"); t = await v.ev(PAN); await v.bouton("lum:next"); t2 = await v.ev(PAN); rapport("Lampe 1 / 2" in t and "Ampoule B" in t and "Lampe 2 / 2" in t2 and "Ampoule A" in t2, T("deux lampes dans un objet, la plus proche d'abord"), (t, t2)); await v.bouton("lum:c:l")
                # lampe au clic : meme etat que par un clic
                await v.devant("Tabouret", 3); await v.bulle("Tabouret", dy=0); await v.bouton("lum"); t = await v.ev(PAN); await v.bouton("lum:on"); ok = await attend(w, "r => window.__v.lumInfo(r).on", R["tab"]); x = await v.ev(INF, R["tab"]); rapport("Allumer" in t and ok and not x["mod"], T("lampe au clic : son propre interrupteur"), (t, x)); await v.bouton("lum:c:v")
                # lampe de nuit, de jour
                await v.devant("Borne", 3); await v.bulle("Borne", dy=0); await v.bouton("lum"); t = await v.ev(PAN); x = await v.ev(INF, R["nuit"]); await v.bouton("lum:on"); y = await v.ev(INF, R["nuit"]); rapport("Lampe de nuit" in t and not x["on"] and x["c"] == "#ffffff" and y["on"], T("lampe de nuit : allumee de jour"), (t, x, y))
                # lampe sans objet : par son repere
                await v.devant("Banc", 5); await R1.coche(v, "optAff"); await R1.coche(v, "affM_all", False); await R1.coche(v, "affM_lamp"); await dort(v, 1200); q = await v.ev(R1.VISE + "('Perdue')"); m = await R1.long(v, *q); rapport(m and m[1] == ["near", "lum"], T("clic long sur le repere"), m); await v.ev("document.querySelector('#markMenu [data-act=lum]').click()"); await dort(v, 200); await R1.coche(v, "affM_lamp", False); t = await v.ev(PAN); await v.ev(METS, ["lumR", 20]); await dort(v, 400); rapport("Perdue" in t and (await w.ev(INF, R["perdue"]))["r"] == 20 and await v.ev("!!window.__v.scene.getObjectByName('lumRepere')"), T("lampe sans objet : reglee, montree"), t)
                await v.ev("document.getElementById('regWin').querySelector('.rgT button').click()"); rapport(await v.ev(PAN) == "", T("fenetre fermee"))
                u = await Page().ouvrir(br, url, False); await dort(u, 800); x = [await u.ev(INF, R[q]) for q in ("a", "tab", "nuit", "perdue")]; rapport([q["c"] for q in x] == ["#3060ff", "#20ff40", "#ffffff", "#ffffff"] and x[2]["on"] and x[3]["r"] == 20, T("un arrivant voit tout"), x); await u.pg.close()
                # export
                await dort(v, 2200)
                async with v.pg.expect_download(timeout=30000) as d: await v.ev("document.getElementById('exportLightsBtn').click()")
                f = await d.value; j = json.loads(open(await f.path(), "rb").read()); q = {e["name"]: e for e in j["lights"]}; h = [x.get("hidden") for x in [await w.ev("({ hidden: document.getElementById('exportLightsBtn').hidden })")]]
                rapport(f.suggested_filename == "reg.lights.json" and j["autre"] == 7 and len(q) == 6 and q["Banc"] == LUM["lights"][0] and q["Ampoule A"]["color"] == [0.1882, 0.3765, 1] and q["Perdue"]["radius"] == 20 and "night" not in q["Borne"] and h == [True], T("fichier exporte : seules les lampes reglees changent ; createur seul"), (f.suggested_filename, j, h))
                nm, z = await R1.fichier(v, "exportFullBtn" if mode == "un" else "exportTileBtn"); z = zipfile.ZipFile(io.BytesIO(z)).namelist() if z[:2] == b"PK" else [nm]; rapport("reg.lights.json" in z and len(z) == 2, T("export de la region ou de la tuile : avec le fichier des lumieres"), z)
                j["lights"][0]["off"] = True; (s / "reg2.lights.json").write_text(json.dumps(j), encoding="utf-8"); html(*src, "--shared-shell", s / "i2.html", "-o", s / "reg2.html", "--no-sea")
                f = s / "i2.html"; f.write_text(f.read_text(encoding="utf-8").replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8"); u = await Page().ouvrir(br, url.replace("index.html?region=reg", "i2.html?region=reg2"), False, False); await dort(u, 800)
                x = [await u.ev(INF, R[q]) for q in ("banc", "a", "nuit", "perdue")]; rapport([q["on"] for q in x] == [False, True, True, True] and x[1]["c"] == "#3060ff" and x[3]["r"] == 20 and not any(q["mod"] for q in x), T("fichier pose sur le site : garde sans serveur"), x); await u.pg.close()
                faux = [x for x in v.o.errs + w.o.errs if "404" not in x and "WebSocket" not in x]; rapport(not faux, T("aucune erreur de page"), faux[:3]); await v.pg.close(); await w.pg.close(); sv.shutdown()
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
