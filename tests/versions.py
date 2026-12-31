#!/usr/bin/env python3
"""Tests 1.16.94 : versions partagees (sauvegardes restaurees dans une region en ligne).

 1. serveur : ouverture (region gardee par le createur, pas les essais passagers), versement controle, annonce, choix ; chacun ne recoit que les modifications de sa version ; portes et conduite pour tous ; rien sur le
    disque ; GLB importes supprimes a la fermeture et au demarrage ; auteur parti : une minute (ici 2 s), retour de l'auteur ; DJ : retour a la region ; region non modifiable ; nombre de versions ;
 2. page (un GLB, puis tuiles) : trois visiteurs : l'auteur restaure, l'un regarde, l'autre reste dans la region ; memes objets touches des deux cotes ; retour exact a la region ; conduite vue par tous ; F5 ; DJ ; fermeture.
Non teste : Windows, Edge, telephone.   Lancer : python tests/versions.py (apres python build.py)"""
import asyncio, base64, functools, http.server, json, math, os, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir as A
from asseoir import Page, Handler
from sauvegarde_perso import POS, LISTE, FEN, ACT, deplace, devant, importe, enregistre

dort = lambda v, n: v.pg.wait_for_timeout(n)
P0 = [1, 2, 3, 0, 0, 0, 1, 1]
GLB = (DIST / "avatars" / "orbe.glb").read_bytes()
LISTEV = "window.__v.versions.map(x => [x.name, x.n, x.ici, x.moi])"


async def serveur():
    import websockets
    print("--- 1. serveur"); d = tmp / "ver_objets"; d.mkdir(); (d / ("v~" + "0" * 16 + ".abcdef012345.x.glb")).write_bytes(b"vieux"); src = (DIST / "presence_server.py").read_text(encoding="utf-8")
    assert src.count("VERS_WAIT = 60 ") == 1
    vite = tmp / "presence_vite.py"; vite.write_text(src.replace("VERS_WAIT = 60 ", "VERS_WAIT = 2 "), encoding="utf-8"); port = port_libre()
    pres = subprocess.Popen([sys.executable, str(vite), "--host", "127.0.0.1", "--port", str(port), "--max-per-ip", "50", "--objects-dir", str(d)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=tmp); await asyncio.sleep(2)
    async def ouvre(n, room="tver", **k):
        ws = await websockets.connect(f"ws://127.0.0.1:{port}", max_size=None); await ws.send(json.dumps(dict({"t": "hello", "room": room, "name": n, "uid": n[0].lower() * 20}, **k))); return ws, json.loads(await ws.recv())
    async def lire(ws, t=0.4):
        r = []
        try:
            while True:
                r.append(json.loads(await asyncio.wait_for(ws.recv(), t)))
        except Exception:
            return r
    async def dit(ws, **m):
        await ws.send(json.dumps(m)); await asyncio.sleep(0.05)
    obj = lambda ref, x: dict(t="obj", ref=ref, p=[x, 2, 3], q=[0, 0, 0, 1]); T = lambda M, *g: [m for m in M if m["t"] in g]
    a, wa = await ouvre("Ada", creator=True); b, wb = await ouvre("Bob"); c, wc = await ouvre("Cid")
    rapport(wa.get("vers") == [] and not list(d.glob("v~*")), "arrivee : aucune version ; restes d'un arret brutal effaces", list(d.iterdir()))
    await dit(a, **obj("garde", 1)); await dit(b, **obj("essai", 5)); await lire(a); await lire(b); await lire(c)
    await dit(b, t="veropen"); m = T(await lire(b), "verstate"); r = await lire(c); rapport(len(m) == 1 and m[0]["ver"] and list(m[0]["objs"]) == ["garde"] and not T(r, "vers"), "ouverte sur ce que le createur garde, pas encore annoncee", (m, r)); v = m[0]["ver"]
    await dit(b, t="impup", ref="import_x_1", name="x", size=len(GLB), i=0, n=1, d=base64.b64encode(GLB).decode())
    await dit(b, t="verset", e=[["o", "banc", P0], ["o", "faux", [1, 2]], ["o", "nan", [1, 2, 3, 0, 0, 0, 1, 900]], ["d", "mur", 1], ["g", "sol", 1], ["l", "lum:1.00,2.00,3.00", {"v": {"o": 0}}], ["l", "table", {"v": {"c": "#ffffff"}}], ["v", "auto", {"v": {"t": "fusee"}}], ["a", "orbe", {"v": {"d": "salsa"}}], ["zz", "x", 1], ["o"], 5, ["o", "import_x_1", P0]])
    await dit(c, t="verset", e=[["o", "pirate", P0]]); await dit(b, t="verready"); r = T(await lire(c), "vers"); rapport(len(r) == 1 and r[0]["new"] == v and r[0]["l"][0]["name"] == "Bob" and r[0]["l"][0]["n"] == 1, "annoncee aux autres", r)
    await dit(b, t="verset", e=[["o", "tard", P0]]); await lire(b); await dit(c, t="verview", ver=v); m = T(await lire(c), "verstate")[0]; rapport(sorted(m["objs"]) == ["banc", "garde", "import_x_1"] and m["objdel"] == ["mur"] and m["objghost"] == ["sol"] and m["objlight"] == {"lum:1.00,2.00,3.00": {"v": {"o": 0}}} and m["objveh"] == {} and m["objdance"] == {"orbe": {"v": {"d": "salsa"}}} and [x["ref"] for x in m["objimp"]] == ["import_x_1"], "contenu controle ligne par ligne", m)
    await dit(c, t="impget", ref="import_x_1"); r = T(await lire(c), "impdata"); rapport(b"".join(base64.b64decode(x["d"]) for x in r) == GLB, "GLB importe servi a qui affiche la version"); await dit(a, t="impget", ref="import_x_1"); rapport(not T(await lire(a), "impdata"), "et pas aux autres")
    await lire(a); await lire(b); await dit(b, **obj("banc", 7)); await dit(a, **obj("banc", 9)); await dit(a, t="objdel", ref="banc", **{"del": True}); ra, rc = T(await lire(a), "obj", "objdel"), T(await lire(c), "obj", "objdel"); rapport(ra == [] and [(x["ref"], x["p"][0]) for x in rc] == [("banc", 7)], "le meme objet touche dans la version et dans la region : chacun chez soi", (ra, rc)); await lire(b)
    await dit(b, t="door", k="porte", open=True); await dit(b, t="objtake", ref="moto", drv=True); await dit(b, drv=True, **obj("moto", 4)); r = [x["t"] for x in T(await lire(a), "door", "obj", "objtake")]; await dit(a, t="objtake", ref="moto", drv=True); r2 = T(await lire(a), "objtakeerr"); await dit(b, t="objdrop", ref="moto"); r3 = T(await lire(a), "objdrop"); rapport(r == ["door", "objtake", "obj"] and r2 and r3, "porte et conduite vues par tous, une seule place de conducteur", (r, r2, r3))
    await dit(b, drv=True, **obj("import_x_1", 4)); rapport(not T(await lire(a), "obj") and T(await lire(c), "obj"), "conduire un import de la version : vu dans la version seulement")
    await dit(c, t="verview", ver=""); m = T(await lire(c), "verstate")[0]; rapport(m["ver"] == "" and m["objdel"] == ["banc"] and sorted(m["objs"]) == ["banc", "essai", "garde", "moto"] and m["objimp"] == [] and m["doors"], "retour a la region : son etat a elle, moto conduite comprise", m)
    await asyncio.sleep(2.3); j = json.loads(next(d.glob("tver*.json")).read_text(encoding="utf-8")); rapport(sorted(j["objs"]) == ["banc", "garde"] and j["imp"] == {} and len(list(d.glob("v~*"))) == 1, "disque : la region seule", (j, list(d.iterdir())))
    # DJ
    await dit(c, t="verview", ver=v); await lire(c); await lire(a); await dit(a, t="dj", key="", cr=True, to=wa["id"]); r = T(await lire(c), "verstate", "dj"); rapport([x["t"] for x in r] == ["verstate", "dj"] and r[0]["ver"] == "" and r[0]["why"] == "dj", "DJ : tous a la region", r)
    await dit(c, t="verview", ver=v); await asyncio.sleep(0.3); await dit(c, t="veropen"); r = [x["why"] for x in T(await lire(c), "vererr")]; rapport(r == ["dj", "dj"], "ni choix ni restauration pendant le DJ", r); await dit(a, t="dj", off=True); await asyncio.sleep(0.3); await lire(c); await dit(c, t="verview", ver=v); rapport(T(await lire(c), "verstate")[0]["ver"] == v, "fin du DJ : la version se rouvre")
    # auteur parti puis revenu, puis parti
    await b.close(); await asyncio.sleep(1); b, wb = await ouvre("Bob"); await asyncio.sleep(1.8); r = T(await lire(c), "verstate"); rapport(not r and wb["vers"][0]["id"] == v, "auteur revenu a temps : sa version reste", r); await dit(b, t="verview", ver=v); await lire(b); r = T(await lire(c), "vers")
    await b.close(); await asyncio.sleep(3); r = await lire(c); m = T(r, "verstate"); rapport(m and m[0]["ver"] == "" and m[0]["why"] == "closed" and T(r, "vers")[-1]["l"] == [] and not list(d.glob("v~*")), "auteur parti : fermee, chacun revient, fichier supprime", (r, list(d.glob("v~*"))))
    # limites
    L = [await ouvre(n) for n in "DEFGHIJKLMN"]
    for ws, _ in L:
        await dit(ws, t="veropen"); await dit(ws, t="verready")
    r = [T(await lire(ws, 0.2), "vererr") for ws, _ in L]; rapport([bool(x) for x in r] == [False] * 10 + [True] and r[10][0]["why"] == "full", "dix versions au plus", r)
    for ws, _ in L:
        await ws.close()
    await a.close(); await c.close(); a, _ = await ouvre("Ada", "ferme", creator=True, noEdit=True); c, _ = await ouvre("Cid", "ferme"); await dit(c, t="veropen"); r = T(await lire(c), "vererr"); rapport(r and r[0]["why"] == "noedit", "region non modifiable : refus", r)
    await a.close(); await c.close(); pres.kill(); pres.wait()


async def main():
    from playwright.async_api import async_playwright
    import websockets
    if "serveur" in os.environ.get("MODES", "serveur"):
        await serveur()
    pres, port = lancer_presence("--max-per-ip", "50", "--objects-dir", str(tmp / "ver_page")); a = "const viewer = createViewer("
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def attend(v, js, arg=None, t=15000):
            try:
                await v.pg.wait_for_function(js, arg=arg, timeout=t); return True
            except Exception:
                return False
        try:
            for mode in [m for m in os.environ.get("MODES", "serveur un tuiles").split() if m != "serveur"]:
                T = lambda x: f"[{mode}] " + x; print("--- 2. page :", mode); s = tmp / ("ver_" + mode); s.mkdir(); A.region(s / "reg.glb"); src = [s / "reg.glb"]; salon = "ver" + mode
                if mode == "tuiles":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0; (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
                html(*src, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--presence-url", f"ws://127.0.0.1:{port}", "--room", salon, "--no-sea"); f = s / "index.html"; f.write_text(f.read_text(encoding="utf-8").replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
                sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
                v = await Page().ouvrir(br, url, False); q0 = {n: await v.ev(POS, n) for n in ("Tabouret", "Chaise", "Banc", "Canape")}
                t1 = await deplace(v, "Tabouret"); await importe(v, "pouf"); i1 = await v.ev(POS, "import_pouf"); await devant(v, "Chaise"); await v.bulle("Chaise", dy=0.3); await v.bouton("delete"); await devant(v, "Banc"); await v.bulle("Banc", dy=0); await v.bouton("lumn"); await dort(v, 500); l0 = await v.ev(LISTE)
                _, z, _, _ = await enregistre(v); await v.pg.close(); await asyncio.sleep(1)      # salon vide : tout est oublie
                v = await Page().ouvrir(br, url, False); w = await Page().ouvrir(br, url, False); u = await Page().ouvrir(br, url, False); await dort(v, 800); c1 = await deplace(w, "Canape"); t2 = await deplace(w, "Tabouret", touche="ArrowRight"); await dort(v, 500)
                await v.ev("document.getElementById('verBtn').click()"); await v.pg.set_input_files("#verFile", {"name": "s.zip", "mimeType": "application/zip", "buffer": z}); await attend(v, "!!document.querySelector('#verMsg [data-act=verown]')"); await v.ev(ACT, "verown"); ok = await attend(v, "document.getElementById('verMsg').textContent.includes('Restauré')"); await dort(v, 800); t = await v.ev(FEN)
                x = [await v.ev(POS, n) for n in ("Tabouret", "Chaise", "import_pouf", "Canape")]; rapport(ok and "Restauré : 4" in t and "● Votre version (1)" in t and math.dist(x[0], t1) < 0.02 and x[1] == "cache" and math.dist(x[2], i1) < 0.02 and math.dist(x[3], q0["Canape"]) < 0.02 and await v.ev(LISTE) == l0, T("restauree : son contenu, sans les essais des autres"), (t, x, c1))
                n = await w.ev("document.body.innerText"); y = [await k.ev(POS, "Tabouret") for k in (w, u)]; rapport("propose sa version" in n and y == [t2, t2] and await w.ev(POS, "import_pouf") is None, T("les autres sont prevenus, rien ne change chez eux"), y)
                if os.environ.get("CAPTURE"):
                    await v.pg.screenshot(path=os.environ["CAPTURE"] + mode + ".png")
                await w.ev("document.getElementById('verBtn').click()"); k = await w.ev(LISTEV); await w.ev("document.querySelector('#verList button[data-ver]:not([data-ver=\"\"])').click()"); ok = await attend(w, "(() => { let o = null; window.__v.scene.traverse(x => { if (x.name.startsWith('import_pouf')) o = x; }); return !!o; })()"); await dort(w, 1500)
                y = [await w.ev(POS, n) for n in ("Tabouret", "Chaise", "import_pouf", "Canape")]; rapport(k and k[0][1:] == [1, False, False] and ok and y[1] == "cache" and all(math.dist(y[i], x[i]) < 0.02 for i in (0, 2, 3)) and await w.ev("!document.getElementById('verOn').hidden") and await w.ev(LISTE) == [], T("choisie : meme chose que chez l'auteur ; ses propres essais restent dans la region"), (k, y)); await w.ev(ACT, "closever")
                # chacun chez soi, sur le meme objet ; conduite vue par tous
                t3 = await deplace(w, "Tabouret"); ok = await attend(v, "([n, q]) => { const o = window.__v.scene.getObjectByName(n); o.updateWorldMatrix(true, false); return Math.abs(o.matrixWorld.elements[12] - q[0]) < 0.03; }", ["Tabouret", t3]); r = await u.ev(POS, "Tabouret"); t4 = await deplace(u, "Tabouret"); await dort(v, 500); rapport(ok and r == t2 and math.dist(t3, t1) > 0.2 and await v.ev(POS, "Tabouret") == t3 and math.dist(t4, t2) > 0.2, T("deplace dans la version : vu dans la version ; dans la region : dans la region"), (t1, t2, t3, r, t4))
                await devant(w, "Borne", 3); await w.bulle("Borne", dy=0); b0 = await w.ev(POS, "Borne"); await w.bouton("drive"); await w.pg.keyboard.down("ArrowUp"); await dort(w, 900); await w.pg.keyboard.up("ArrowUp"); await w.pg.keyboard.press("j"); await dort(w, 1200); b1 = [await k.ev(POS, "Borne") for k in (w, v, u)]; rapport(math.dist(b0, b1[0]) > 0.3 and all(math.dist(b1[0], q) < 0.1 for q in b1), T("conduite depuis la version : vue par tous"), (b0, b1))
                # retour
                await w.ev("document.getElementById('verOn').click()"); await dort(w, 1500); y = [await w.ev(POS, n) for n in ("Tabouret", "Chaise", "import_pouf", "Canape", "Banc")]; g = [await u.ev(POS, n) for n in ("Tabouret", "Chaise", "import_pouf", "Canape", "Banc")]; L = await w.ev(LISTE); rapport(all(m == n or (m and n and math.dist(m, n) < 0.02) for m, n in zip(y, g)) and y[2] is None and y[1] == q0["Chaise"] and await w.ev("document.getElementById('verOn').hidden") and L == [["Canape", ["moved"]], ["Tabouret", ["moved"]]] and await w.ev("window.__v.oarLightInfo().filter(l => l.intensity > 0).length") == 0, T("retour a la region : exactement comme qui n'en est pas sorti ; ses modifications sont encore les siennes"), (y, g, L))
                k = await u.ev("window.__v.modsList().map(m => m.kinds)"); kw_ = await w.ev("window.__v.modsList().map(m => m.kinds)"); rapport(sorted(map(str, k)) == sorted(map(str, kw_)), T("meme liste de modifies"), (k, kw_))
                # F5 de l'auteur
                await v.pg.reload(); await v.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000); await v.ev("window.__v.walking || window.__v.toggleWalk()"); await dort(v, 4500); x = [await v.ev(POS, n) for n in ("Tabouret", "Chaise", "import_pouf")]; k = await v.ev(LISTEV); rapport(k and k[0][1:] == [1, True, True] and x[0] == t3 and x[1] == "cache" and math.dist(x[2], i1) < 0.02, T("F5 de l'auteur : sa version, encore affichee"), (k, x))
                l = await v.ev(LISTE); rapport(l == l0, T("et il peut la reenregistrer"), (l, l0))
                # DJ
                async with websockets.connect(f"ws://127.0.0.1:{port}") as cr:
                    await cr.send(json.dumps({"t": "hello", "room": salon, "name": "Cre", "uid": "c" * 20, "creator": True})); me = json.loads(await cr.recv())["id"]; await cr.send(json.dumps({"t": "dj", "key": "", "cr": True, "to": me})); await dort(v, 1500); x = [await v.ev(POS, n) for n in ("Tabouret", "Chaise", "import_pouf")]; g = [await u.ev(POS, n) for n in ("Tabouret", "Chaise", "import_pouf")]; n = await v.ev("document.body.innerText"); r = await v.ev("(async () => (await window.__v.versVoir(window.__v.versions[0].id)).error)()"); rapport(all(m == n or (m and n and math.dist(m, n) < 0.02) for m, n in zip(x, g)) and "Un DJ est actif" in n and r == "dj", T("DJ : tous dans la region"), (x, g, r))
                await dort(v, 800); r = await v.ev("(async () => await window.__v.versVoir(window.__v.versions[0].id))()"); await dort(v, 1200); rapport(r == {"ok": True} and await v.ev(POS, "Chaise") == "cache", T("fin du DJ : elle se rouvre"), r)
                await w.ev("window.__v.versVoir(window.__v.versions[0].id)"); await dort(w, 1200); await v.ev("document.getElementById('verPanel') || document.getElementById('verBtn').click()"); await v.ev(ACT, "verclose"); await dort(v, 1500); r = [[await k.ev("window.__v.version"), await k.ev(LISTEV), await k.ev(POS, "Chaise")] for k in (v, w, u)]; rapport(all(q == ["", [], q0["Chaise"]] for q in r) and not list((tmp / "ver_page").glob("v~*")), T("fermee par l'auteur : tous a la region, fichiers supprimes"), r)
                faux = [x for k in (v, w, u) for x in k.o.errs if "404" not in x and "WebSocket" not in x]; rapport(not faux, T("aucune erreur de page"), faux[:3])
                for k in (v, w, u):
                    await k.pg.close()
                sv.shutdown()
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
