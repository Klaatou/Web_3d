#!/usr/bin/env python3
"""Tests 1.17.13 : une sauvegarde posee dans la region (fenetre « Versions », « Poser dans la region »).

 1. serveur seul : import pose, places et reglages, droits, deux auteurs du meme objet, objet garde par le createur, depart, retour a temps, salon vide, « Retirer mes objets poses », disque.
 2. page (MODES=un, tuiles) : deux auteurs posent chacun leur zip, un visiteur voit les deux ; chevauchement signale ; rien ne change dans la region d'un autre ; F5 ; depart de l'un puis de l'autre : region d'origine,
    et l'on ne marche plus sur les objets partis ; un zip sans import garde l'ancien chemin ; serveur ancien : version seulement.
 Non teste : Windows, Edge, un vrai site. Lancer : python tests/poser_lot.py (apres python build.py)"""
import asyncio, base64, functools, http.server, io, json, os, subprocess, sys, threading, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header("Cache-Control", "no-store"); super().end_headers()


ATTENTE = 4
OU = "(() => { const R = {}; window.__v.scene.traverse(o => { if (o.userData.imported && o.name.startsWith('import_') && o.visible) { o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; R[o.userData.importName] = [e[12], e[13], e[14]].map(x => Math.round(x * 100) / 100); } }); return R; })()"
FEN = "(() => { const p = document.getElementById('verPanel'); return p ? p.textContent : ''; })()"
ACT = "a => { const b = document.querySelector('#verPanel [data-act=' + a + ']'); if (b) b.click(); return !!b; }"


async def presence(d, vieux=False):
    src = (DIST / "presence_server.py").read_text(encoding="utf-8"); assert src.count("VERS_WAIT = 60 ") == 1; f = tmp / ("presence_" + d.name + ".py")
    src = src.replace("VERS_WAIT = 60 ", f"VERS_WAIT = {ATTENTE} ")
    if vieux: src = src.replace('"pose": bool(OPTS.objects_dir),', "")
    f.write_text(src, encoding="utf-8"); port = port_libre()
    p = subprocess.Popen([sys.executable, str(f), "--host", "127.0.0.1", "--port", str(port), "--max-per-ip", "50", "--objects-dir", str(d)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=tmp); await asyncio.sleep(1.5); return p, port


async def serveur():
    import websockets
    print("--- 1. serveur"); d = tmp / "pl_objets"; d.mkdir(); glb = tmp / "pl.glb"; sol_glb(glb, 0.5); GLB = glb.read_bytes(); pres, port = await presence(d)
    async def ouvre(n, room="lot", **k):
        ws = await websockets.connect(f"ws://127.0.0.1:{port}", max_size=None); await ws.send(json.dumps(dict({"t": "hello", "room": room, "name": n, "uid": n[0].lower() * 20}, **k))); return ws, json.loads(await ws.recv())
    async def lire(ws, t=0.4):
        r = []
        try:
            while True: r.append(json.loads(await asyncio.wait_for(ws.recv(), t)))
        except Exception: return r
    async def dit(ws, **m): await ws.send(json.dumps(m)); await asyncio.sleep(0.05)
    T = lambda M, *g: [m for m in M if m["t"] in g]; P = lambda x: [x, 2, 3, 0, 0, 0, 1, 1]
    up = lambda ref, **k: dict(t="impup", ref=ref, name=ref[7:], size=len(GLB), i=0, n=1, d=base64.b64encode(GLB).decode(), **k); fichiers = lambda: len(list(d.glob("*.glb")))
    a, _ = await ouvre("Ada", creator=True); b, wb = await ouvre("Bob"); c, _ = await ouvre("Cid"); await lire(a); await lire(b); await lire(c)
    await dit(b, **up("import_table", z=True)); await dit(b, **up("import_seul")); await dit(b, t="pose", own=["import_table", "import_seul", "mur"], e=[["o", "import_table", P(5)], ["g", "import_table", 1], ["v", "import_table", {"v": {}}], ["o", "mur", P(1)], ["o", "import_table", [1]], "x"])
    r, q = await lire(c), T(await lire(b), "posed"); rapport(wb.get("pose") is True and q[-1]["refs"] == ["import_table"] and [m["t"] for m in r][:4] == ["objimp", "objimp", "obj", "objghost"] and r[0].get("z") is True and "z" not in r[1] and r[2]["p"] == [5, 2, 3], "pose : vu des autres ; ni les objets de la region ni les reglages du createur", (q, [m["t"] for m in r]))
    e, we = await ouvre("Eve"); rapport([x.get("z") for x in we["objimp"]] == [True, None] and we["objs"]["import_table"][0] == 5 and "mur" not in we["objs"], "un arrivant le recoit", we["objimp"])
    await dit(e, **up("import_table", z=True)); await dit(e, t="pose", own=["import_table"], e=[]); await dit(e, **up("import_lampe", z=True)); await dit(e, **up("import_garde", z=True)); await dit(e, t="pose", own=["import_lampe", "import_garde"], e=[["o", "import_lampe", P(8)]]); await dit(a, t="objkeep", ref="import_garde", keep=True); await lire(c)
    await b.close(); await asyncio.sleep(ATTENTE + 1); r = T(await lire(c), "impoff"); rapport(not r, "le premier part : l'objet tenu par un second auteur reste", r)
    await e.close(); await asyncio.sleep(1); e, _ = await ouvre("Eve"); await asyncio.sleep(ATTENTE); r = T(await lire(c), "impoff"); rapport(not r, "auteur revenu a temps : rien ne part", r)
    n0 = fichiers(); await e.close(); await asyncio.sleep(ATTENTE + 1); r = T(await lire(c), "impoff"); x, wx = await ouvre("Xav"); rapport(len(r) == 1 and sorted(r[0]["refs"]) == ["import_lampe", "import_table"] and sorted(o["ref"] for o in wx["objimp"]) == ["import_garde", "import_seul"] and not {"import_table", "import_lampe"} & set(wx["objs"]) and "import_table" not in wx["objghost"] and fichiers() == n0 - 2, "parti pour de bon : ses objets partent, sauf celui garde par le createur ; un import fait a la main reste", (r, wx["objimp"], n0, fichiers()))
    await dit(x, **up("import_vite", z=True)); await dit(x, t="pose", own=["import_vite"], e=[["o", "import_vite", P(1)]]); await lire(x); await dit(x, t="poseoff"); r = [T(await lire(k), "impoff") for k in (c, x)]; rapport(all(k and k[0]["refs"] == ["import_vite"] for k in r), "Retirer mes objets poses : tout de suite, chez tous", r)
    await dit(a, **up("import_roi", z=True)); await dit(a, t="pose", own=["import_roi"], e=[]); await dit(a, t="poseoff"); r = T(await lire(c), "impoff"); rapport(r and r[0]["refs"] == ["import_roi"], "le createur retire les siens, gardes d'office", r)
    await dit(c, t="objdel", ref="import_garde", **{"del": True}); await dit(x, **up("import_vite", z=True)); await dit(c, t="objdel", ref="import_vite", **{"del": True}); await lire(c); await dit(x, t="pose", own=["import_vite"], e=[]); r = T(await lire(c), "objdel"); rapport(len(r) == 1 and r[0]["ref"] == "import_vite" and r[0]["del"] is False, "efface par un autre, puis pose de nouveau : il revient", r)
    for k in (a, c, x): await k.close()
    await asyncio.sleep(1); x, wx = await ouvre("Xav"); rapport("import_vite" in [o["ref"] for o in wx["objimp"]] and "import_seul" not in [o["ref"] for o in wx["objimp"]], "F5 d'un auteur seul dans la region : ses objets poses l'attendent", wx["objimp"]); await x.close(); await asyncio.sleep(ATTENTE + 3)
    j = json.loads(next(d.glob("lot*.json")).read_text(encoding="utf-8")); rapport(list(j["imp"]) == ["import_garde"] and fichiers() == 1, "salon vide : sur le disque, l'objet garde seulement", (list(j["imp"]), fichiers()))
    a, _ = await ouvre("Ada", "ferme", creator=True, noImport=True); c, _ = await ouvre("Cid", "ferme"); await lire(c); await dit(c, **up("import_non", z=True)); await dit(c, t="pose", own=["import_non"], e=[]); r = T(await lire(c), "posed"); rapport(r and r[0]["refs"] == [], "region sans import : refuse", r)
    await a.close(); await c.close(); pres.kill(); pres.wait()


def fait_zip(objs, region="Atoll", **k):
    glb = tmp / "caisse.glb"; sol_glb(glb, 0.5); F = io.BytesIO(); j = dict({"format": "web3d-sauvegarde", "version": 1, "region": region, "author": "klaat", "date": "", "objs": {}, "objimp": []}, **k)
    with zipfile.ZipFile(F, "w") as z:
        for i, (n, p) in enumerate(objs.items()):
            j["objimp"].append({"ref": "import_" + n + "_1_abcdef", "name": n, "file": f"imports/{i}.glb"}); j["objs"]["import_" + n + "_1_abcdef"] = [*p, 0, 0, 0, 1, 1]; z.writestr(f"imports/{i}.glb", glb.read_bytes())
        j["objs"].update(k.get("objs", {})); z.writestr("sauvegarde.json", json.dumps(j))
    return F.getvalue()


async def main():
    from playwright.async_api import async_playwright
    if "serveur" in os.environ.get("MODES", "serveur"): await serveur()
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for mode in [m for m in os.environ.get("MODES", "un tuiles vieux").split() if m != "serveur"]:
                X = lambda t: f"[{mode}] " + t; print("--- 2. page :", mode); s = tmp / ("pl_" + mode); s.mkdir(); d = tmp / ("plo_" + mode); d.mkdir(); pres, port = await presence(d, mode == "vieux"); sol_glb(s / "a.glb", 60.0); src = [s / "a.glb"]
                if mode == "tuiles":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "a.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0, r.stderr; (s / "a.glb").unlink(); src = ["--tiles", s / "a.tiles.json"]
                html(*src, "--shared-shell", s / "index.html", "-o", s / "a.html", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "Atoll", "--no-sea"); f = s / "index.html"; a = "const viewer = createViewer("; t0 = f.read_text(encoding="utf-8"); assert t0.count(a) == 1; f.write_text(t0.replace(a, "const viewer = window.__v = createViewer("), encoding="utf-8")
                sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=a"
                async def marche(o, pos):
                    await o.pg.wait_for_function("window.__v && window.__v.model", timeout=40000); await o.ev("p => { const v = window.__v; if (!v.walking) v.walkStart({ pos: p, yaw: 0 }); v.teleportTo(p, 0); }", list(pos)); await o.pg.wait_for_function("window.__v.walking && window.__v.versServeur", timeout=20000); await o.pg.wait_for_timeout(700)
                async def ouvre(pos): o = Onglet(br); await o.ouvrir(base, viewer=False); await marche(o, pos); return o
                async def restaure(v, b, choix=None):
                    if not await v.ev(FEN): await v.ev("document.getElementById('verBtn').click()")
                    await v.pg.set_input_files("#verFile", {"name": "s.zip", "mimeType": "application/zip", "buffer": b}); await v.pg.wait_for_timeout(700); t = await v.ev(FEN)
                    if choix: assert await v.ev(ACT, choix), t; await v.pg.wait_for_timeout(2500); t = await v.ev(FEN)
                    return t
                z1, z2 = fait_zip({"table": (5, 15.5, 5), "chaise": (7, 15.5, 5)}, objdel=["mur"]), fait_zip({"lampe": (5.2, 15.5, 5.2), "vase": (-9, 15.5, -9)})
                v, w, u = await ouvre((0, 15, 0)), await ouvre((2, 15, 0)), await ouvre((4, 15, 0))
                if mode == "vieux":
                    t = await restaure(v, z1); await v.pg.wait_for_timeout(2500); rapport("Restauré" in await v.ev(FEN) and await v.ev("window.__v.version") and await u.ev(OU) == {}, X("serveur ancien : une version, comme avant, sans question"), t)
                else:
                    t = await restaure(v, z1); rapport("Poser dans la région" in t and "En faire ma version" in t and await v.ev(OU) == {}, X("un zip avec des imports : le choix est demande"), t[:300])
                    t = await restaure(v, z1, "verpose"); A = await v.ev(OU); B = await u.ev(OU); rapport("Posés dans la région : 2" in t and "Non posé (1)" in t and "même place" not in t and A == B == {"table": [5, 15.5, 5], "chaise": [7, 15.5, 5]} and not await v.ev("window.__v.version"), X("poses : tous les voient a la meme place ; le reste du fichier est annonce"), (t[-500:], A, B))
                    t = await restaure(w, z2, "verpose"); K = await u.ev(OU); rapport("Posés dans la région : 2" in t and "même place" in t and "table" in t.split("importé :")[-1] and "chaise" not in t.split("importé :")[-1].split("«")[0] and sorted(K) == ["chaise", "lampe", "table", "vase"], X("deux zip visibles ensemble ; le chevauchement est signale, sans l'objet eloigne"), (t[-500:], K))
                    r = await w.ev("window.__v.importsIci(true)"); await w.ev("window.__v.moveBy(0, 0, -12)"); await w.pg.keyboard.press("KeyU"); await u.pg.wait_for_timeout(900); K = await u.ev(OU); rapport(r.get("n") == 2 and abs(K["lampe"][2] + 6.8) < 0.05 and abs(K["vase"][2] + 21) < 0.05 and K["table"] == [5, 15.5, 5], X("Reprendre tout le lot : le mien seulement, decale d'un bloc"), (r, K))
                    n = await ouvre((6, 15, 0)); await n.pg.wait_for_timeout(2500); M = await n.ev(OU); rapport(M == K, X("un arrivant recoit les quatre, a leur place"), M); await n.pg.close()
                    if mode == "un":
                        t = await restaure(u, z1, "verpose"); rapport("Posés dans la région : 2" in t and "même place" not in t and sorted(await v.ev(OU)) == ["chaise", "lampe", "table", "vase"], X("le meme zip pose par un troisieme : pas de double"), t[-400:]); await u.ev(ACT, "lotoff"); await u.pg.wait_for_timeout(600); rapport(sorted(await u.ev(OU)) == ["chaise", "lampe", "table", "vase"] and not await u.ev(ACT, "lotoff"), X("il retire les siens : les objets tenus par l'autre restent"))
                    await v.pg.reload(); await marche(v, (0, 15, 0)); await v.pg.wait_for_timeout(ATTENTE * 1000 + 500); rapport(sorted(await u.ev(OU)) == ["chaise", "lampe", "table", "vase"] == sorted(await v.ev(OU)) and await v.ev("window.__v.lotMoi"), X("F5 d'un auteur : ses objets restent, toujours a lui"), await v.ev(OU))
                    haut = "() => { window.__v.teleportTo([5, 15.9, 5], 0); return new Promise(f => setTimeout(() => f(window.__v.getWalk().pos[1]), 1500)); }"
                    m1 = await u.ev(haut); await v.pg.close(); await w.pg.wait_for_timeout(ATTENTE * 1000 + 1500); K = await u.ev(OU); rapport(sorted(K) == ["lampe", "vase"] == sorted(await w.ev(OU)), X("un auteur part : ses objets partent, ceux de l'autre restent"), K)
                    m2 = await u.ev(haut); sol = await u.ev("() => { window.__v.teleportTo([14, 15.9, 14], 0); return new Promise(f => setTimeout(() => f(window.__v.getWalk().pos[1]), 1500)); }"); rapport(abs(m1 - 15.5) < 0.05 and abs(m2 - sol) < 0.05 and abs(sol - 15.5) > 0.3, X("on ne marche plus sur un objet parti"), (m1, m2, sol))
                    await w.ev("document.getElementById('verPanel') || document.getElementById('verBtn').click()"); await w.pg.wait_for_timeout(300); ok = await w.ev(ACT, "lotoff"); await w.pg.wait_for_timeout(800); rapport(ok and await u.ev(OU) == {} == await w.ev(OU) and "Vous n'avez rien modifié" in await w.ev(FEN) and await u.ev("window.__v.modsList().length") == 0, X("plus aucun zip : la region d'origine"), (await u.ev(OU), await w.ev(FEN)))
                    t = await restaure(w, fait_zip({}, objghost=["mur"])); await w.pg.wait_for_timeout(2000); rapport("En faire ma version" not in t and bool(await w.ev("window.__v.version")), X("un zip sans import : une version, sans question"), t[-200:])
                    t = await restaure(w, z2, "verpose"); rapport(not await w.ev("window.__v.version") and sorted(await u.ev(OU)) == ["lampe", "vase"], X("poser depuis une version : retour a la region d'abord"), t[-300:])
                for k in (v, w, u):
                    rapport(not [x for x in k.errs if "404" not in x and "WebSocket" not in x], X("aucune erreur de page"), k.errs[:3])
                    if not k.pg.is_closed(): await k.pg.close()
                sv.shutdown(); pres.kill(); pres.wait()
        finally:
            await br.close()


asyncio.run(main())
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
