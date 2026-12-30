#!/usr/bin/env python3
"""Tests 1.16.89 : faire eclairer un objet ; un DJ actif bloque les modifications des visiteurs.

 1. serveur : objlight avec une reference d'objet (place exigee, refusee pour une lampe de l'OAR), retrait d'une lampe du fichier garde ; DJ actif : place, effacer, fantome, lampe et import refuses au visiteur, sauf cinq
    secondes pour rendre l'objet tenu ; portes et conduite permises ; createur et DJ libres ; fin du DJ : tout revient ;
 2. page (un GLB, puis tuiles) : un visiteur fait eclairer un objet, regle la hauteur ; l'autre et un arrivant le voient ; la lampe suit l'objet et s'eteint avec lui ; DJ : objet tenu remis a sa place d'avant chez tous,
    boutons retires, fenetre fermee ; fin du DJ ; objet exporte puis importe, region ou tuile exportee puis rouverte : la lampe y est, a la meme place.
Non teste : Windows, Edge, telephone.   Lancer : python tests/objet_eclaire.py (apres python build.py)"""
import asyncio, base64, functools, http.server, io, json, math, os, subprocess, sys, threading, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir as A
import reperes_menu as R1
from asseoir import Page, Handler
from lampe_reglage import METS, PAN

dort = lambda v, n: v.pg.wait_for_timeout(n)
VUES = "window.__v.oarLightInfo().filter(l => l.intensity > 0).map(l => [l.pos.map(x => Math.round(x * 100) / 100), l.color])"
OBJ = "n => { const o = window.__v.scene.getObjectByName(n); if (!o) return null; o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return [e[12], e[13], e[14]].map(x => Math.round(x * 100) / 100); }"
MODS = "window.__v.modsList().map(m => [m.name, m.kinds])"
pres_ = lambda a, b, t=0.06: a and b and math.dist(a, b) < t


async def serveur():
    import websockets
    print("--- 1. serveur"); d = tmp / "ecl_objets"
    async def ouvre(port, n, **k):
        ws = await websockets.connect(f"ws://127.0.0.1:{port}"); await ws.send(json.dumps(dict({"t": "hello", "room": "tecl", "name": n, "uid": n[0].lower() * 20}, **k))); return ws, json.loads(await ws.recv())
    async def lire(ws, t=0.4):
        r = []
        try:
            while True:
                r.append(json.loads(await asyncio.wait_for(ws.recv(), t)))
        except Exception:
            return r
    dit = lambda ws, **m: ws.send(json.dumps(m)); P = [1, 2, 3]; V = {"p": P, "c": "#ffd9a0", "i": 1, "r": 8}
    pres, port = lancer_presence("--max-per-ip", "50", "--objects-dir", str(d)); a, wa = await ouvre(port, "Alice", creator=True); b, wb = await ouvre(port, "Bob"); c, wc = await ouvre(port, "Carl"); await lire(a); await lire(b)
    for ref, v in (("banc", {"c": "#ffffff"}), ("lum:1.00,2.00,3.00", V), ("banc", {"p": [1, 2]}), ("banc", {"p": [1, 2, "x"]}), ("", V), ("x" * 301, V)):
        await dit(b, t="objlight", ref=ref, v=v)
    r = [m for m in await lire(a) if m["t"] == "objlight"]; rapport(not r, "place exigee pour un objet, refusee pour une lampe de l'OAR", r)
    await dit(b, t="objlight", ref="banc", v=V); r = [m for m in await lire(a) if m["t"] == "objlight"]; rapport(len(r) == 1 and r[0]["v"] == {"c": "#ffd9a0", "i": 1, "r": 8, "p": P}, "un visiteur fait eclairer un objet", r)
    await dit(a, t="objlight", ref="fichier", v=None, file=True); await dit(b, t="objlight", ref="banc", v=None); await lire(c); z, w = await ouvre(port, "Zoe"); rapport(w["objlight"] == {"fichier": {"v": None}}, "retrait : note si la lampe vient du fichier, oublie sinon", w["objlight"]); await z.close()
    # DJ : Carl
    await dit(b, t="objtake", ref="tenu"); await dit(b, t="obj", ref="tenu", p=P, q=[0, 0, 0, 1]); await asyncio.sleep(0.1); await dit(a, t="dj", key="", cr=True, to=wc["id"]); await lire(a); await lire(c)
    tout = [dict(t="obj", ref="r1", p=P, q=[0, 0, 0, 1]), dict(t="objtake", ref="r1"), dict(t="objdel", ref="r1", **{"del": True}), dict(t="objghost", ref="r1", ghost=True, solid=False), dict(t="objlight", ref="r1", v=V), dict(t="objlight", ref="lum:1.00,2.00,3.00", v={"o": 0}), dict(t="impup", ref="import_x", i=0, n=1, size=4, name="x", d=base64.b64encode(b"glTF").decode())]
    async def essaie(ws, autre):
        for m in tout:
            await ws.send(json.dumps(m)); await asyncio.sleep(0.06)
        await dit(ws, t="objdrop", ref="r1")
        return [m["t"] for m in await lire(autre) if m["t"].startswith("obj") or m["t"].startswith("imp")]
    r = await essaie(b, a); rapport(r == [], "DJ actif : le visiteur ne modifie et n'importe rien", r)
    await dit(b, t="obj", ref="tenu", p=[9, 2, 3], q=[0, 0, 0, 1]); await asyncio.sleep(0.06); await dit(b, t="objdrop", ref="tenu"); await dit(b, t="door", k="porte", open=True); await asyncio.sleep(0.06); await dit(b, t="obj", ref="tenu", p=[5, 2, 3], q=[0, 0, 0, 1]); await asyncio.sleep(0.06); await dit(b, t="obj", ref="moto", p=P, q=[0, 0, 0, 1], drv=True)
    r = [(m["t"], m.get("ref", m.get("k")), m.get("p")) for m in await lire(a) if m["t"] in ("obj", "objdrop", "door")]; rapport(r == [("obj", "tenu", [9, 2, 3]), ("objdrop", "tenu", None), ("door", "porte", None), ("obj", "moto", P)], "l'objet tenu est rendu, puis plus rien ; porte et conduite permises", r)
    r = await essaie(c, a); rapport(len(r) >= 6, "le DJ garde ses droits", r); r = await essaie(a, c); rapport(len(r) >= 6, "le createur aussi", r); await lire(b)
    await dit(c, t="dj", off=True); await lire(a); await asyncio.sleep(0.1); await lire(c); r = await essaie(b, a); rapport(len(r) >= 6, "fin du DJ : le visiteur modifie de nouveau", r)
    for ws in (a, b, c):
        await ws.close()
    pres.kill(); pres.wait()


async def main():
    from playwright.async_api import async_playwright
    import websockets
    await serveur(); pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def attend(v, js, arg=None, t=12000):
            try:
                await v.pg.wait_for_function(js, arg=arg, timeout=t); return True
            except Exception:
                return False
        def site(s, base, src, salon):
            html(*src, "--shared-shell", s / f"{base}.idx.html", "-o", s / f"{base}.html", "--presence-url", f"ws://127.0.0.1:{port}", "--room", salon, "--no-sea")
            f = s / f"{base}.idx.html"; t = f.read_text(encoding="utf-8"); assert a in t; f.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
        try:
            for mode in os.environ.get("MODES", "un tuiles").split():
                T = lambda x: f"[{mode}] " + x; print("--- 2. page :", mode); s = tmp / ("ecl_" + mode); s.mkdir(); A.region(s / "reg.glb"); src = [s / "reg.glb"]
                if mode == "tuiles":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0; (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
                salon = "ecl" + mode; site(s, "reg", src, salon); sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{sv.server_address[1]}/"; url = base + "reg.idx.html?region=reg"
                v = await Page().ouvrir(br, url, True); w = await Page().ouvrir(br, url, False); await v.devant("Banc", 8); await w.devant("Banc", 4); await dort(v, 1200)
                b = await w.bulle("Banc", dy=0); await w.bouton("lumn"); t = await w.ev(PAN); c = await w.ev(OBJ, "Banc"); ok = await attend(v, VUES + ".length === 1"); x, y = await v.ev(VUES), await w.ev(VUES)
                rapport("lumn" in b["acts"] and "lum" not in b["acts"] and "Ne plus faire éclairer" in t and "Hauteur : 0,25 m" in t and ok and pres_(x[0][0], c) and x == y and x[0][1] == "ffd9a0", T("visiteur : Faire eclairer ; lampe au centre, vue par l'autre"), (b, t, c, x, y))
                if os.environ.get("CAPTURE"):
                    await w.pg.screenshot(path=os.environ["CAPTURE"] + mode + ".png")
                await w.ev(METS, ["lumH", 0.6]); await w.bouton("lum:c:r"); await dort(v, 900); x = await v.ev(VUES); rapport(len(x) == 1 and pres_(x[0][0], [c[0], c[1] + 0.35, c[2]]) and x[0][1] == "ff2020", T("hauteur et couleur"), (c, x))
                k = await v.ev(MODS); rapport(k == [["Banc", ["lamp"]]], T("liste des modifies"), k)
                if mode == "tuiles":
                    k = await v.ev("window.__v.modifiedTileFiles().length"); rapport(k >= 1, T("sa tuile compte parmi les tuiles modifiees"), k)
                u = await Page().ouvrir(br, url, False); await u.devant("Banc", 6); await dort(u, 900); x = await u.ev(VUES); rapport(len(x) == 1 and pres_(x[0][0], [c[0], c[1] + 0.35, c[2]]), T("un arrivant la voit"), x); await u.pg.close()
                # la lampe suit l'objet, puis s'eteint avec lui
                await v.devant("Banc", 4); await w.devant("Banc", 8); await dort(v, 500); await v.bulle("Banc", dy=0); await v.bouton("take"); await v.pg.keyboard.down("ArrowLeft"); await dort(v, 700); await v.pg.keyboard.up("ArrowLeft"); await dort(v, 900); q = await v.ev(OBJ, "Banc"); x, y = await v.ev(VUES), await w.ev(VUES)
                rapport(math.dist(q, c) > 0.2 and pres_(x[0][0], [q[0], q[1] + 0.35, q[2]]) and pres_(y[0][0], x[0][0], 0.1), T("la lampe suit l'objet deplace, chez les deux"), (c, q, x, y))
                await v.pg.keyboard.press("u"); await dort(v, 600)
                # DJ : l'objet tenu par le visiteur retourne ou il etait avant d'etre pris
                await w.devant("Tabouret", 3); await dort(w, 500); q0 = await w.ev(OBJ, "Tabouret"); await w.bulle("Tabouret", dy=0); await w.bouton("take"); await w.pg.keyboard.down("ArrowLeft"); await dort(w, 600); await w.pg.keyboard.up("ArrowLeft"); await dort(w, 700); q1 = await w.ev(OBJ, "Tabouret"); q2 = await v.ev(OBJ, "Tabouret")
                await w.ev("r => document.dispatchEvent(new CustomEvent('glb2html-reglum', { detail: [r] }))", (await w.ev("window.__v.modsList().filter(m => m.kinds.includes('lamp'))[0].ref"))); f0 = await w.ev(PAN)
                async with websockets.connect(f"ws://127.0.0.1:{port}") as z:
                    await z.send(json.dumps({"t": "hello", "room": salon, "name": "Dj", "uid": "d" * 20})); me = json.loads(await z.recv())["id"]; await v.ev("() => 0")
                    async with websockets.connect(f"ws://127.0.0.1:{port}") as cr:
                        await cr.send(json.dumps({"t": "hello", "room": salon, "name": "Cre", "uid": "c" * 20, "creator": True})); await cr.recv(); await cr.send(json.dumps({"t": "dj", "key": "", "cr": True, "to": me})); await dort(w, 1500)
                    q3, q4 = await w.ev(OBJ, "Tabouret"), await v.ev(OBJ, "Tabouret"); f1 = await w.ev(PAN); tx = await w.ev("document.body.innerText")
                    rapport(math.dist(q0, q1) > 0.2 and math.dist(q0, q2) > 0.2 and pres_(q0, q3, 0.02) and pres_(q0, q4, 0.02), T("DJ : l'objet tenu est remis a sa place d'avant, chez les deux"), (q0, q1, q2, q3, q4))
                    b = await w.bulle("Tabouret", dy=0); i = [await x.ev("[window.__v.editAllowed, window.__v.importAllowed, window.__v.lumAllowed, document.getElementById('importGLBBtn').hidden]") for x in (w, v)]
                    rapport(f0 and not f1 and "Un DJ est actif" in tx and not {"take", "delete", "lum", "lumn", "ghost", "solid"} & set(b["acts"]) and i == [[False, False, False, True], [True, True, True, False]], T("DJ : visiteur bloque, prevenu ; createur libre"), (f0, f1, b, i))
                await dort(w, 900); i = await w.ev("[window.__v.editAllowed, window.__v.importAllowed, document.getElementById('importGLBBtn').hidden]"); b = await w.bulle("Tabouret", dy=0); rapport(i == [True, True, False] and {"take", "lumn"} <= set(b["acts"]), T("DJ parti : tout revient"), (i, b))
                # objet exporte, puis importe
                await v.ev("window.__v.modsList().length"); q = await v.ev(OBJ, "Banc"); v.base["Banc"] = q; await v.ev("q => window.__v.teleportTo([q[0], q[1], q[2] + 4], 0)", q); await dort(v, 700); await v.bulle("Banc", dy=0); g = await v.ev("(async () => { const r = await window.__v.pickExport(); const b = new Uint8Array(r.data); let s = ''; for (const x of b) s += String.fromCharCode(x); return btoa(s); })()")
                j = base64.b64decode(g); n = int.from_bytes(j[12:16], "little"); e = json.loads(j[20:20 + n])["scenes"][0].get("extras", {}).get("lumiere"); rapport(e and pres_(e["p"], [0, 0.6, 0], 0.02), T("objet exporte avec sa lampe"), e)
                await v.ev("async g => { const s = atob(g), b = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) b[i] = s.charCodeAt(i); await window.__v.importGLBFromFile(new File([b], 'copie.glb')); }", g); await dort(v, 1500); await v.pg.keyboard.press("u"); await dort(v, 900); x, y = await v.ev(VUES), await w.ev(VUES); rapport(len(x) == 2 and len(y) == 2, T("importe : il eclaire, chez les deux"), (x, y))
                # region ou tuile exportee, rouverte sans serveur
                nm, z = await R1.fichier(v, "exportFullBtn" if mode == "un" else "exportTileBtn"); g = zipfile.ZipFile(io.BytesIO(z)).read(zipfile.ZipFile(io.BytesIO(z)).namelist()[0]) if z[:2] == b"PK" else z; (s / "neuve.glb").write_bytes(g); site(s, "neuve", [s / "neuve.glb"], "neuf" + mode)
                x0 = await v.ev(VUES); b0 = await v.ev(OBJ, "Banc"); u = await Page().ouvrir(br, base + "neuve.idx.html?region=neuve", False); await u.ev("() => 0"); await dort(u, 1500); b1 = await u.ev(OBJ, "Banc"); x1 = await u.ev(VUES); de = lambda X, B: sorted([round(q[i] - B[i], 1) + 0.0 for i in range(3)] for q, _ in X)
                rapport(len(x1) == 2 and de(x0, b0) == de(x1, b1) and await u.ev(MODS) == [], T("region exportee puis rouverte : les deux lampes, a leur place, rien a garder"), (nm, de(x0, b0), de(x1, b1)))
                await u.pg.close()
                # effacer l'objet eteint sa lampe ; ne plus faire eclairer
                q = await v.ev(OBJ, "Banc"); await v.ev("q => window.__v.teleportTo([q[0], q[1], q[2] + 4], 0)", q); v.base["Banc"] = q; await dort(v, 600); n0 = len(await w.ev(VUES)); await v.bulle("Banc", dy=0); await v.bouton("delete"); await dort(w, 1200); n1 = len(await w.ev(VUES)); await v.ev("window.__v.restoreDeleted(window.__v.deletedList()[0].ref)"); await dort(w, 1200); n2 = len(await w.ev(VUES)); rapport([n0, n1, n2] == [2, 1, 2], T("objet efface : eteint ; restaure : rallume"), (n0, n1, n2))
                await v.bulle("Banc", dy=0); await v.bouton("lum"); await v.bouton("lum:off"); await dort(w, 900); n3 = len(await w.ev(VUES)); rapport(n3 == 1 and await v.ev(PAN) == "", T("Ne plus faire eclairer"), n3)
                faux = [x for x in v.o.errs + w.o.errs if "404" not in x and "WebSocket" not in x]; rapport(not faux, T("aucune erreur de page"), faux[:3]); await v.pg.close(); await w.pg.close(); sv.shutdown()
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
