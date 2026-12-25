#!/usr/bin/env python3
"""Tests 1.16.8 : portes des OAR ecrites dans le GLB (extras.oarDoor, asset.extras.doorSounds).

 1. oar2glb.portes_glb : chaque noeud a son mouvement, son declencheur et son bruit ; une porte de la region d'essai est rangee sous un noeud tourne et agrandi ;
 2. page sans doors.json : memes portes, memes places ouvertes au millimetre qu'avec doors.json ; clic, contact (a chaque fois, 1.16.20), approche, fermeture seule, son du GLB ; doors.json refait a cote d'un GLB plus ancien ;
 3. porte deplacee puis exportee : elle s'ouvre a sa nouvelle place, meme avec l'ancien doors.json a cote ; export d'une region convertie avant (doors.json seul) : portes et sons passent dans le GLB ;
 4. region en tuiles sans doors.json, compressee si gltfpack est la : portes et sons dans les tuiles ; tuile exportee ;
Non teste : une conversion complete (convoar, Windows). Lancer : python tests/portes_glb.py (apres python build.py)"""
import asyncio, base64, functools, http.server, json, math, os, shutil, struct, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import portes_oar as P
from portes_bruit import wav, ESPION
from portes_createur import Page

SON = "aaaaaaaa"


def lire(b):
    n = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + n]), b[20 + n:]


def ecrire(path, j, reste):
    js = json.dumps(j).encode(); js += b" " * (-len(js) % 4); path.write_bytes(struct.pack("<4sII", b"glTF", 2, 20 + len(js) + len(reste)) + struct.pack("<I4s", len(js), b"JSON") + js + reste)


def fabrique(site):
    """json/ : GLB et doors.json (comme avant) ; glb/ : portes dans le GLB, sans doors.json"""
    a, b = site / "json", site / "glb"; a.mkdir(); b.mkdir(); P.region(a / "reg.glb")
    j, bin_ = lire((a / "reg.glb").read_bytes())
    i = next(i for i, n in enumerate(j["nodes"]) if n["name"] == "Battante"); t = j["nodes"][i]["translation"]      # rangee sous un noeud tourne de 90 degres et deux fois plus grand
    r = math.sqrt(0.5); j["nodes"][i].update(translation=[0, 0, 0.5], rotation=[0, -r, 0, r], scale=[0.5, 0.5, 0.5])
    j["nodes"].append({"name": "Bati", "translation": [t[0] - 1.0, t[1], t[2]], "rotation": [0, r, 0, r], "scale": [2, 2, 2], "children": [i]}); racines = j["scenes"][0]["nodes"]; racines[racines.index(i)] = len(j["nodes"]) - 1
    ecrire(a / "reg.glb", j, bin_)
    f = a / "reg.doors.json"; d = json.loads(f.read_text(encoding="utf-8")); sons = {SON: base64.b64encode(wav()).decode()}; d["sounds"] = sons
    for x in d["doors"]:
        if x["moves"][0]["parts"][0]["n"] == "Door":
            x["snd"] = {"open": [SON, 0.8], "close": ["", 0.8]}
    f.write_text(json.dumps(d), encoding="utf-8")
    n = P.oar2glb.portes_glb(j, d["doors"], sons); e = {x["name"]: (x.get("extras") or {}).get("oarDoor") for x in j["nodes"]}
    rapport(n == 3 and all(e[k] and e[k]["m"] for k in ("Door", "Battante", "Rideau")) and not e["Sol"], "portes_glb : trois portes, chacune sur son noeud", e)
    rapport(e["Door"]["t"] == 1 and e["Door"]["close"] == 3 and e["Door"]["snd"]["open"] == [SON, 0.8] and e["Battante"].get("bump") is True and e["Rideau"]["near"][0]["r"] == 4 and j["asset"]["extras"]["doorSounds"] == sons, "declencheur, fermeture, bruit et sons", e)
    ecrire(b / "reg.glb", j, bin_)


MONDE = "(n => { const o = window.__v.scene.getObjectByName(n); o.updateWorldMatrix(true, false); return o.matrixWorld.toArray(); })"


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site_pg"; site.mkdir(); print("--- 1. portes_glb"); fabrique(site)
    pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("

    def coquille(d, src, salon):
        html(*src, "--shared-shell", d / "index.html", "-o", d / "reg.html", "--no-sea", "--walk-ignore", "door", "--presence-url", f"ws://127.0.0.1:{port}", "--room", salon)
        t = (d / "index.html").read_text(encoding="utf-8"); (d / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    for d in ("json", "glb"):
        coquille(site / d, [site / d / "reg.glb"], d)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(P.Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    web = lambda d: f"http://127.0.0.1:{srv.server_address[1]}/{d}/index.html?region=reg"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)

        async def page(d, n=3):
            v = Page(); v.o = await Onglet(br).ouvrir(web(d), init="window.__CREATOR__ = true;" + ESPION, viewer=False, viewport={"width": 1100, "height": 750}); v.pg, v.ev = v.o.pg, v.o.ev
            await v.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000); await v.ev("window.__v.walking || window.__v.toggleWalk()")
            try:
                await v.pg.wait_for_function("n => window.__v.walking && window.__v.doorInfo().filter(d => d.n > 0).length >= n", arg=n, timeout=20000)
            except Exception:
                rapport(False, f"{d} : {n} portes attendues", await v.ev("window.__v.doorInfo()"))
            await v.pg.wait_for_timeout(500); return v

        async def rang(v, nom):
            return next((i for i, d in enumerate(await v.ev("window.__v.doorInfo()")) if d["key"].startswith(nom + "@")), 0)

        async def ouvre(v, nom, z=3.0):
            """clic sur la porte ; rend sa place une fois ouverte"""
            await v.devant(nom, z); await v.attendre(False, await rang(v, nom), 12000); await v.bulle(nom, long=False); ok = await v.attendre(True, await rang(v, nom), 3000); return (await v.ev(MONDE + f"('{nom}')")) if ok else None
        try:
            print("--- 2. page")
            v, w = await page("json"), await page("glb"); await w.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=15000)
            rapport(sorted(d["key"] for d in await v.ev("window.__v.doorInfo()")) == sorted(d["key"] for d in await w.ev("window.__v.doorInfo()")), "sans doors.json : memes portes, memes cles pour le salon")
            for n in ("Door", "Battante"):
                x, y = await ouvre(v, n), await ouvre(w, n); rapport(x and y and max(abs(q - r) for q, r in zip(x, y)) < 1e-3, f"{n} : ouverte au meme endroit", (x, y))
            s = await w.ev("window.__sons"); rapport("son250" in s, "le son vient du GLB", s)
            i = await rang(w, "Door"); rapport(await w.attendre(False, i, 9000), "elle se referme seule")
            await w.devant("Door", 1.5); z = await w.avance("Door"); rapport(z > 0.2, "fermee : elle arrete l'avatar", z)
            i = await rang(w, "Battante"); await w.attendre(False, i, 9000); await w.devant("Battante", 3); await w.pg.keyboard.down("ArrowUp"); ok = await w.attendre(True, i, 4000); await w.pg.keyboard.up("ArrowUp"); rapport(ok, "contact : elle s'ouvre")
            n = []                                     # 1.16.20 : arrete 1 ou 2 cm trop loin, il restait bloque environ une fois sur quatre
            for t in range(8):
                await w.attendre(False, i, 9000); await w.devant("Battante", 3 + t * 0.017); await w.pg.keyboard.down("ArrowUp"); n.append(await w.attendre(True, i, 3000)); await w.pg.keyboard.up("ArrowUp")
            rapport(all(n), "contact : a chaque fois", n)
            await w.attendre(False, i, 9000); await w.devant("Battante", 0.62); await w.attendre(True, i, 1500); f = await w.attendre(False, i, 12000); await w.pg.wait_for_timeout(500)
            await w.pg.keyboard.down("ArrowUp"); ok = await w.attendre(True, i, 3000); await w.pg.keyboard.up("ArrowUp"); rapport(f and ok, "refermee devant lui : elle se rouvre s'il avance", (f, ok))
            i = await rang(w, "Rideau"); await w.devant("Rideau", 12); f = await w.attendre(False, i, 12000); await w.devant("Rideau", 3); rapport(f and await w.attendre(True, i, 3000), "approche : fermee a 12 m, ouverte a 3 m")
            print("--- 2 bis. doors.json refait a cote d'un GLB plus ancien (1.16.20)")
            for vs, neuf in (("1.16.19", False), ("1.16.20", True)):
                k = site / ("refait" + vs[-2:]); k.mkdir(); (k / "reg.glb").write_bytes((site / "glb" / "reg.glb").read_bytes()); d = json.loads((site / "json" / "reg.doors.json").read_text(encoding="utf-8")); d["generator"] = "oar2glb " + vs
                for x in d["doors"]:
                    if x["moves"][0]["parts"][0]["n"] == "Door":
                        x["snd"] = {"open": ["", 0.8], "close": ["", 0.8]}; g = math.radians(-22.5); x["moves"][0]["k"][-1][4:] = [0, math.sin(g), 0, math.cos(g)]
                (k / "reg.doors.json").write_text(json.dumps(d), encoding="utf-8"); coquille(k, [k / "reg.glb"], k.name); x = await page(k.name); y = await ouvre(x, "Door"); await x.pg.wait_for_timeout(900); y = await x.ev(MONDE + "('Door')"); s = await x.ev("window.__sons")
                rapport(y and abs(abs(y[0]) - (math.sqrt(0.5) if neuf else 0)) < 0.02 and ("son250" in s) != neuf and s and not x.o.errs, vs + (" : il corrige le bruit et le mouvement du GLB" if neuf else " : le GLB passe devant, comme avant"), (y and y[0], s, x.o.errs)); await x.pg.close()
            print("--- 3. export")
            async def deplace(v, nom, dx, dz):
                await v.attendre(False, await rang(v, nom), 9000); await v.devant(nom, 3); await v.bulle(nom); await v.bouton("take"); await v.ev(f"window.__v.moveBy({dx}, 0, {dz})"); await v.pg.keyboard.press("KeyU"); await v.pg.wait_for_timeout(500)
            for d in ("glb", "json"):
                q = w if d == "glb" else v; await deplace(q, "Door", 0, 5); place = (await q.etat("Door"))["p"]; raw = await q.export("pickExportFull()"); j, _ = lire(raw); e = next(n for n in j["nodes"] if n["name"] == "Door")["extras"].get("oarDoor", {})
                rapport(e.get("m") and SON in ((j["asset"].get("extras") or {}).get("doorSounds") or {}), f"region {d} : l'export porte la porte et son bruit", e)
                k = site / ("exp_" + d); k.mkdir(); (k / "reg.glb").write_bytes(raw); (k / "reg.doors.json").write_bytes((site / "json" / "reg.doors.json").read_bytes()) if d == "json" else None; coquille(k, [k / "reg.glb"], k.name)
                x = await page(k.name); y = await ouvre(x, "Door"); c = x.base["Door"]; o = (await x.etat("Mur1"))["p"]
                rapport(y and abs(c[2] - o[2] - 5) < 0.1 and abs(y[12] - c[0]) + abs(y[14] - c[2]) < 2.5 and abs(y[0]) < 0.05, f"region {d} : porte deplacee de 5 m, exportee, rouverte : elle s'ouvre a sa nouvelle place" + (", malgre l'ancien doors.json" if d == "json" else ""), (c, o, y))
                rapport(await x.ev("window.__sons.includes('son250')") and not x.o.errs, "avec son bruit, sans erreur", x.o.errs); await x.pg.close()
            rapport(not v.o.errs and not w.o.errs, "aucune erreur de page", (v.o.errs, w.o.errs)); await v.pg.close(); await w.pg.close()
            print("--- 4. tuiles")
            for d, extra in (("tu", []),) + ((("tuc", ["--compress"]),) if shutil.which("gltfpack") else ()):
                k = site / d; k.mkdir(); shutil.copy(site / "glb" / "reg.glb", k / "reg.glb"); run(DIST / "glb2tiles.py", k / "reg.glb", "--force", "--nopause", *extra); coquille(k, ["--tiles", k / "reg.tiles.json"], d)
                (k / "reg.doors.json").unlink(missing_ok=True); x = await page(d); y = await ouvre(x, "Door"); s = await x.ev("window.__sons"); rapport(y and "son250" in s and not x.o.errs, ("tuiles compressees" if extra else "tuiles") + " sans doors.json : elle s'ouvre, avec son bruit", (s, x.o.errs))
                if not extra:
                    raw = await x.export("pickExportTile()"); j, _ = lire(raw) if raw else ({"nodes": []}, 0); rapport(any((n.get("extras") or {}).get("oarDoor") for n in j["nodes"]), "tuile exportee : portes comprises")
                await x.pg.close()
        finally:
            await br.close(); pres.kill()
    srv.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.exit(1 if h37.bad else 0)
