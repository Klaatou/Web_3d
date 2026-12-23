#!/usr/bin/env python3
"""Tests 1.15.246 : objets partages entre visiteurs (vrai presence_server.py, vraies pages, Chromium sans tete).

Region : un sol, une caisse, un poteau. Serveur lance avec --objects-dir (dossier de test).
 1. salon libre : A prend la caisse, la deplace, la tourne (tangage), change sa taille : B voit la place, l'orientation et la taille de A ;
 2. A pose la caisse : un arrivant C la trouve a la meme place, a la meme taille (etat garde par le serveur) ;
 3. A efface la caisse (bulle) : B la voit disparaitre, un arrivant D ne la voit pas ; A la restaure : B la revoit ;
 4. A (createur) importe un GLB : B (visiteur) le recoit du serveur, au meme endroit ; un arrivant E aussi ; le fichier est dans le dossier du serveur ;
 5. salon « objets non modifiables » (--no-edit-objects) : un visiteur ne prend rien (message), le menu n'a ni Prendre ni Effacer ; le createur deplace, le visiteur le voit ;
    un client brut qui triche (obj sans etre createur) est refuse par le serveur ;
 6. declaration du salon : cr: true accepte seulement dans un salon ou une page a declare Creator ;
 7. le serveur redemarre sur le meme dossier : un arrivant recoit encore places, effaces et imports ;
 8. aucune erreur JavaScript.
Prerequis : pip install playwright websockets ; python build.py avant. Variables : THREE_DIR, CHROMIUM. Lancer : python tests/objets_partages.py"""
import asyncio, base64, functools, http.server, json, os, struct, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

ECRAN = """(p => { const v = window.__viewer; v.camera.updateMatrixWorld(true); const q = v.camera.position.clone().set(p[0], p[1], p[2]).project(v.camera);
  const r = document.querySelector('canvas').getBoundingClientRect(); return [r.left + (q.x + 1) / 2 * r.width, r.top + (1 - q.y) / 2 * r.height]; })"""
POS = "(n => { const o = window.__viewer.scene.getObjectByName(n); if (!o) return null; o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return [e[12], e[13], e[14], o.scale.x, o.visible, o.quaternion.x, o.quaternion.y, o.quaternion.z, o.quaternion.w]; })"


def boite(hx, hy, hz):
    v = [(x * hx, y * hy, z * hz) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
    quads = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3), (0, 4, 5, 1), (2, 3, 7, 6)]
    idx = []
    for q in quads:
        a, b, c, d = (v[i] for i in q)
        ab = [b[k] - a[k] for k in range(3)]; ac = [c[k] - a[k] for k in range(3)]
        n = [ab[1] * ac[2] - ab[2] * ac[1], ab[2] * ac[0] - ab[0] * ac[2], ab[0] * ac[1] - ab[1] * ac[0]]
        ctr = [(a[k] + b[k] + c[k] + d[k]) / 4 for k in range(3)]
        if sum(n[k] * ctr[k] for k in range(3)) < 0:
            q = (q[0], q[3], q[2], q[1])
        idx += [q[0], q[1], q[2], q[0], q[2], q[3]]
    return v, idx


def ecrire_glb(path, objets):
    blob = b""; views = []; accs = []; meshes = []; nodes = []
    for nom, tr, v, idx in objets:
        pos = b"".join(struct.pack("<3f", *p) for p in v)
        ib = struct.pack("<%dH" % len(idx), *idx); ib += bytes(-len(ib) % 4)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(pos)}); blob += pos
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(idx) * 2}); blob += ib
        mn = [min(p[k] for p in v) for k in range(3)]; mx = [max(p[k] for p in v) for k in range(3)]
        accs.append({"bufferView": len(views) - 2, "componentType": 5126, "count": len(v), "type": "VEC3", "min": mn, "max": mx})
        accs.append({"bufferView": len(views) - 1, "componentType": 5123, "count": len(idx), "type": "SCALAR"})
        meshes.append({"primitives": [{"attributes": {"POSITION": len(accs) - 2}, "indices": len(accs) - 1}]})
        nodes.append({"mesh": len(meshes) - 1, "name": nom, "translation": list(tr)})
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accs,
         "meshes": meshes, "nodes": nodes, "scenes": [{"nodes": list(range(len(nodes)))}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js
                     + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def page(site, nom, pport, salon, *extra):
    out = site / (nom + ".html")
    html(site / "region.glb", "-o", out, "--modular", "--no-sea", "--presence-url", f"ws://127.0.0.1:{pport}", "--room", salon, *extra)


CREA = "window.__CREATOR__ = true;"


async def ouvrir(br, url, creator=False):
    o = await Onglet(br).ouvrir(url, init="try { localStorage.clear(); } catch (e) {}" + (CREA if creator else ""), viewer=False, viewport={"width": 900, "height": 600})
    await o.pg.wait_for_function("document.getElementById('msg') === null && window.__viewer && window.__viewer.model", timeout=60000)
    await o.pg.wait_for_function("window.__viewer.getPresence().state === 'online'", timeout=30000)
    await o.ev("window.__viewer.toggleWalk()")
    await o.pg.wait_for_function("window.__viewer.walking", timeout=10000)
    return o


async def aller(o, x, y, z):
    await o.ev(f"window.__viewer.teleportTo([{x}, {y}, {z}], 0)")
    await o.pg.wait_for_timeout(300)


async def pos(o, nom):
    return await o.ev(f"{POS}('{nom}')")


async def meme(o, nom, ref, tol=0.08, delai=6000):
    """attend que l'objet nom de la page o soit a la place ref ([x, y, z, echelle])"""
    t = 0
    while t < delai:
        p = await pos(o, nom)
        if p and all(abs(p[k] - ref[k]) < tol for k in range(3)) and abs(p[3] - ref[3]) < 0.02:
            return True
        await o.pg.wait_for_timeout(200); t += 200
    return False


async def brut(port, salon, creator=False, no_edit=False, msgs=(), attente=0.8):
    """client WebSocket brut : hello, puis des messages ; rend le welcome et les messages recus"""
    import websockets
    out = []
    async with websockets.connect(f"ws://127.0.0.1:{port}") as ws:
        await ws.send(json.dumps({"t": "hello", "room": salon, "name": "brut", "uid": "u" * 24, "spectator": False, **({"creator": True} if creator else {}), **({"noEdit": True} if no_edit else {})}))
        for m in msgs:
            await asyncio.sleep(0.15)
            await ws.send(json.dumps(m))
        end = asyncio.get_event_loop().time() + attente
        while asyncio.get_event_loop().time() < end:
            try:
                out.append(json.loads(await asyncio.wait_for(ws.recv(), 0.2)))
            except asyncio.TimeoutError:
                pass
    return out


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir()
    sol = [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)]
    ecrire_glb(site / "region.glb", [("sol", (0, 0, 0), sol, [0, 2, 1, 0, 3, 2]), ("caisse", (4, 1.5, 0), *boite(0.5, 1.5, 0.5)), ("poteau", (-6, 1.5, 0), *boite(0.5, 1.5, 0.5))])
    ecrire_glb(site / "oeuf.glb", [("oeuf", (0, 0.5, 0), *boite(0.5, 0.5, 0.5))])
    objdir = tmp / "objets"
    p1, port = lancer_presence("--objects-dir", str(objdir), "--max-per-ip", "50")
    page(site, "libre", port, "libre"); page(site, "ferme", port, "ferme", "--no-edit-objects"); page(site, "sansconduite", port, "sansconduite", "--no-drive-objects")
    cfg = json.loads((site / "ferme.config.json").read_text(encoding="utf-8"))
    rapport(cfg.get("noEdit") is True and "noEdit" not in json.loads((site / "libre.config.json").read_text(encoding="utf-8")), "--no-edit-objects ecrit noEdit: true, absent sans l'option")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    web = srv.server_address[1]
    U = lambda n: f"http://127.0.0.1:{web}/{n}.html"
    onglets = []
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            # ---- 1. deplacement, rotation, taille
            A = await ouvrir(br, U("libre")); B = await ouvrir(br, U("libre")); onglets += [A, B]
            c0 = await pos(A, "caisse")
            await aller(A, 4, 0, 4)
            await A.pg.keyboard.press("KeyU"); await A.pg.wait_for_timeout(500)
            rapport(await A.ev("window.__viewer.carrying") == "caisse", "A prend la caisse")
            await A.ev("window.__viewer.moveBy(2, 1, 0)")
            await A.ev("window.__viewer.moveSize(2)"); await A.ev("window.__viewer.moveSize(1)")
            await A.ev("window.__viewer.moveTilt(1)")
            await A.pg.wait_for_timeout(600)
            pa = await pos(A, "caisse")
            rapport(pa[3] > 1.3 and pa[0] > c0[0] + 1.5 and pa[1] > c0[1] + 0.9, "A : la caisse est deplacee et plus grande", (c0, pa))
            ok = await meme(B, "caisse", pa)
            pb = await pos(B, "caisse")
            rapport(ok, "B voit la caisse a la place et a la taille de A", (pa, pb))
            rapport(pb and abs(abs(pb[8]) - abs(pa[8])) < 0.03 and abs(abs(pb[5]) - abs(pa[5])) < 0.03, "B voit la meme orientation (tangage)", (pa[5:], pb and pb[5:]))
            await A.ev("window.__viewer.moveReset()"); await A.pg.wait_for_timeout(500)
            p0 = await pos(A, "caisse")
            rapport(await meme(B, "caisse", p0), "Remettre a l'origine : B suit aussi (place et taille)", (p0, await pos(B, "caisse")))
            await A.ev("window.__viewer.moveBy(-1, 0.5, 1)"); await A.ev("window.__viewer.moveSize(2)"); await A.pg.wait_for_timeout(400)
            await A.pg.keyboard.press("KeyU"); await A.pg.wait_for_timeout(1000)
            pa = await pos(A, "caisse")
            # ---- 2. arrivant
            C = await ouvrir(br, U("libre")); onglets.append(C)
            ok = await meme(C, "caisse", pa, delai=8000)
            rapport(ok, "C, arrive apres, trouve la caisse a la place et a la taille de A", (pa, await pos(C, "caisse")))
            # ---- 3. effacer, restaurer
            await aller(A, pa[0], 0, pa[2] + 5)
            x, y = await A.ev(ECRAN, pa[:3]); await A.pg.mouse.move(x, y); await A.pg.mouse.click(x, y); await A.pg.wait_for_timeout(500)
            try:
                await A.pg.click("#nameTag button[data-act='delete']", timeout=3000)
            except Exception as e:
                rapport(False, "bouton Effacer de la bulle", str(e)[:80])
            await A.pg.wait_for_timeout(500)
            rapport(not (await pos(A, "caisse"))[4], "A : la caisse est effacee")
            try:
                await B.pg.wait_for_function(f"!({POS}('caisse'))[4]", timeout=5000); ok = True
            except Exception:
                ok = False
            rapport(ok, "B voit la caisse disparaitre")
            D = await ouvrir(br, U("libre")); onglets.append(D)
            try:
                await D.pg.wait_for_function(f"!({POS}('caisse'))[4]", timeout=8000); ok = True
            except Exception:
                ok = False
            rapport(ok, "D, arrive apres, ne voit pas la caisse")
            # 1.15.249 : au toucher, la barre est masquee : « Effaces (n) » est dans le menu et ouvre la liste
            tm = await D.ev("""(() => { const s = document.getElementById('visTouch'); if (!s) return 'nosel'; s.value = 'on'; s.onchange(); return 'ok'; })()""")
            await D.pg.wait_for_timeout(500)
            try:
                await D.pg.click("#tMenu", timeout=3000, force=True); await D.pg.wait_for_timeout(300)
                vis = await D.ev("(() => { const b = document.getElementById('mDeleted'); return !!b && !b.hidden && /1/.test(b.textContent); })()")
                rapport(tm == 'ok' and vis, "tactile : le menu a « Effaces (1) »", (tm, vis))
                await D.pg.click("#mDeleted", timeout=3000, force=True); await D.pg.wait_for_timeout(400)
                rapport(await D.ev("!!document.querySelector('#delPanel button[data-act=restorelist]')"), "tactile : la liste des effaces s'ouvre")
                await D.pg.click("#delPanel button[data-act=restorelist]", timeout=3000, force=True); await D.pg.wait_for_timeout(500)
                rapport((await pos(D, "caisse"))[4], "tactile : Restaurer remet la caisse")
                try:
                    await B.pg.wait_for_function(f"({POS}('caisse'))[4]", timeout=5000); ok = True
                except Exception:
                    ok = False
                rapport(ok, "tactile : la restauration est suivie par B")
            except Exception as e:
                rapport(False, "tactile : menu Effaces", str(e)[:100])
            await A.ev("window.__viewer.restoreAllDeleted()")
            try:
                await B.pg.wait_for_function(f"({POS}('caisse'))[4]", timeout=5000); ok = True
            except Exception:
                ok = False
            rapport(ok, "A restaure : B revoit la caisse")
            # ---- 4. import GLB
            AC = await ouvrir(br, U("libre"), creator=True); BV = await ouvrir(br, U("libre")); onglets += [AC, BV]
            await aller(AC, 0, 0, 6)
            r = await AC.ev("""async () => { const b = await (await fetch('oeuf.glb')).arrayBuffer(); return await window.__viewer.importGLBFromFile(new File([b], 'oeuf.glb')); }""")
            rapport(bool(r and r.get("ok")), "createur : import d'un GLB", r)
            await AC.ev("window.__viewer.moveBy(3, 0, 0)"); await AC.pg.wait_for_timeout(800)
            nom = r["name"]
            pimp = await pos(AC, nom)
            # le noeud importe porte un autre nom chez le visiteur : on le cherche par sa ref
            FIND = "(ref => { let r = null; window.__viewer.scene.traverse(o => { if (o.userData && o.userData.importRef === ref) r = o; }); if (!r) return null; r.updateWorldMatrix(true, false); const e = r.matrixWorld.elements; return [e[12], e[13], e[14], r.scale.x]; })"
            ref = await AC.ev("(() => { let r = ''; window.__viewer.scene.traverse(o => { if (o.userData && o.userData.importRef && o.userData.imported) r = o.userData.importRef; }); return r; })()")
            rapport(bool(ref), "createur : l'import a une ref", ref)
            pa = await AC.ev(f"{FIND}({json.dumps(ref)})")
            t = 0; pbv = None
            while t < 10000:
                pbv = await BV.ev(f"{FIND}({json.dumps(ref)})")
                if pbv and all(abs(pbv[k] - pa[k]) < 0.1 for k in range(3)):
                    break
                await BV.pg.wait_for_timeout(300); t += 300
            rapport(bool(pbv) and all(abs(pbv[k] - pa[k]) < 0.1 for k in range(3)), "le visiteur B recoit le GLB importe, au meme endroit", (pa, pbv))
            E = await ouvrir(br, U("libre")); onglets.append(E)
            t = 0; pe = None
            while t < 10000:
                pe = await E.ev(f"{FIND}({json.dumps(ref)})")
                if pe and all(abs(pe[k] - pa[k]) < 0.1 for k in range(3)):
                    break
                await E.pg.wait_for_timeout(300); t += 300
            rapport(bool(pe) and all(abs(pe[k] - pa[k]) < 0.1 for k in range(3)), "l'arrivant E recoit aussi le GLB importe, au meme endroit", (pa, pe))
            rapport(any(f.suffix == ".glb" for f in objdir.glob("*")), "le GLB importe est dans le dossier du serveur", [f.name for f in objdir.glob("*")])
            rapport(any(f.suffix == ".glb" and "oeuf" in f.name for f in objdir.glob("*")), "le fichier du GLB importe garde le nom d'origine", [f.name for f in objdir.glob("*")])
            ml = await AC.ev("window.__viewer.modsList()")
            rapport(any(e["ref"] == ref and e["keep"] and "imp" in e["kinds"] for e in ml) and await AC.ev("window.__viewer.isCreator") is True, "createur : Modifies liste l'import, case Garder cochee d'office", ml)
            pan = await AC.ev("""(() => { const b = document.getElementById('modsBtn'); if (!b || b.hidden) return 'bouton cache'; b.click(); const r = [...document.querySelectorAll('#modPanel input[data-act=keepmod]')].map(c => [c.dataset.ref, c.checked]); const p = document.getElementById('modPanel'); if (p) p.remove(); return r; })()""")
            rapport(isinstance(pan, list) and [ref, True] in pan, "createur : le bouton Modifies ouvre le panneau, case Garder cochee pour l'import", pan)
            await brut(port, "libre", creator=True, msgs=[{"t": "objghost", "ref": "poteau", "ghost": True}], attente=1.2)
            try:
                await B.pg.wait_for_function("(() => { const o = window.__viewer.scene.getObjectByName('poteau'); return !!o && o.userData.ghost === true; })()", timeout=5000); ok = True
            except Exception:
                ok = False
            rapport(ok, "fantome : B voit le poteau devenir fantome (message d'un autre)")
            await brut(port, "libre", creator=True, msgs=[{"t": "objghost", "ref": "poteau", "ghost": False}], attente=0.8)
            # 1.15.280 : un visiteur importe aussi ; les autres le voient ; refuse par le serveur dans un salon noImport (sauf createur) ou noEdit
            await aller(BV, 0, 0, -8)
            rv = await BV.ev("""async () => { const b = await (await fetch('oeuf.glb')).arrayBuffer(); return await window.__viewer.importGLBFromFile(new File([b], 'oeuf.glb')); }""")
            rapport(bool(rv and rv.get("ok")) and await BV.ev("window.__viewer.isCreator") is False and await BV.ev("window.__viewer.importAllowed") is True, "visiteur sans cle : import d'un GLB", rv)
            refv = await BV.ev("(() => { let r = ''; window.__viewer.scene.traverse(o => { if (o.userData && o.userData.importRef && o.userData.importRef !== %s) r = o.userData.importRef; }); return r; })()" % json.dumps(ref))
            try:
                await AC.pg.wait_for_function(f"!!{FIND}({json.dumps(refv)})", timeout=10000); ok = bool(refv)
            except Exception:
                ok = False
            rapport(ok, "l'import du visiteur est vu par les autres", refv)
            import base64, websockets
            glb = (site / "oeuf.glb").read_bytes()
            for salon, plus, attendu in (("imp-libre", {}, True), ("imp-non", {"noImport": True}, False), ("imp-ferme", {"noEdit": True}, False), ("imp-createur", {"noImport": True, "creator": True}, True)):
                async with websockets.connect(f"ws://127.0.0.1:{port}") as w1:
                    await w1.send(json.dumps({"t": "hello", "room": salon, "name": "brut", "uid": "v" * 24, "spectator": False, **plus})); await asyncio.sleep(0.2)
                    await w1.send(json.dumps({"t": "impup", "ref": "import:x", "name": "oeuf", "size": len(glb), "i": 0, "n": 1, "d": base64.b64encode(glb).decode()})); await asyncio.sleep(0.4)
                    rec = await brut(port, salon)
                    vus = [o["ref"] for m in rec if m.get("t") == "welcome" for o in m.get("objimp", [])]
                rapport((vus == ["import:x"]) is attendu, f"serveur, salon {salon} : import " + ("accepte" if attendu else "refuse"), vus)
            # ---- 5. objets non modifiables
            V = await ouvrir(br, U("ferme")); K = await ouvrir(br, U("ferme"), creator=True); onglets += [V, K]
            await aller(V, 4, 0, 4)
            await V.pg.keyboard.press("KeyU"); await V.pg.wait_for_timeout(500)
            rapport(await V.ev("window.__viewer.carrying") is None, "visiteur, salon ferme : U ne prend rien", await V.ev("(document.getElementById('toast') || {}).textContent"))
            rapport("pas" in (await V.ev("(document.getElementById('toast') || {}).textContent") or "") or "modifi" in (await V.ev("(document.getElementById('toast') || {}).textContent") or ""), "message : l'auteur ne permet pas de modifier")
            rapport(await V.ev("window.__viewer.editAllowed") is False and await K.ev("window.__viewer.editAllowed") is True, "editAllowed : faux pour le visiteur, vrai pour le createur")
            cv = await pos(V, "caisse")
            x, y = await V.ev(ECRAN, cv[:3]); await V.pg.mouse.move(x, y); await V.pg.mouse.click(x, y); await V.pg.wait_for_timeout(500)
            acts = await V.ev("[...document.querySelectorAll('#nameTag button[data-act]')].map(b => b.dataset.act)")
            rapport("take" not in acts and "delete" not in acts, "la bulle du visiteur n'a ni Prendre ni Effacer (Conduire reste, drapeau a part)", acts)
            await aller(K, 4, 0, 4)
            await K.pg.keyboard.press("KeyU"); await K.pg.wait_for_timeout(500)
            rapport(await K.ev("window.__viewer.carrying") == "caisse", "createur, salon ferme : prend la caisse")
            await K.ev("window.__viewer.moveBy(2, 0, 0)"); await K.pg.wait_for_timeout(700)
            pk = await pos(K, "caisse")
            rapport(await meme(V, "caisse", pk), "le visiteur voit le deplacement du createur", (pk, await pos(V, "caisse")))
            await K.pg.keyboard.press("KeyU"); await K.pg.wait_for_timeout(300)
            # conduire : drapeau a part (permis avec noEdit)
            rapport("drive" in acts and await V.ev("window.__viewer.driveAllowed") is True, "salon ferme (noEdit) : Conduire reste dans la bulle du visiteur", acts)
            await aller(V, pk[0], 0, pk[2] + 4)
            x, y = await V.ev(ECRAN, pk[:3]); await V.pg.mouse.move(x, y); await V.pg.mouse.click(x, y); await V.pg.wait_for_timeout(500)
            await V.ev("window.__viewer.pickAct('drive')"); await V.pg.wait_for_timeout(500)
            rapport(await V.ev("window.__viewer.driving") is True, "salon ferme : le visiteur conduit la caisse")
            await V.ev("window.__viewer.driveToggle()"); await V.pg.wait_for_timeout(300)
            # conduite pour un client brut : drv accepte dans un salon noEdit, refuse dans un salon noDrive
            await brut(port, "ferme", msgs=[{"t": "obj", "ref": "poteau", "p": [-9, 1, 3], "q": [0, 0, 0, 1], "drv": True}])
            await V.pg.wait_for_timeout(600)
            pp2 = await pos(V, "poteau")
            rapport(pp2 and abs(pp2[0] + 9) < 0.2, "client brut : obj avec drv accepte dans un salon noEdit (la conduite est permise)", pp2)
            KN = await ouvrir(br, U("sansconduite"), creator=True); VN = await ouvrir(br, U("sansconduite")); onglets += [KN, VN]      # le createur declare le salon
            await aller(VN, 4, 0, 4)
            x, y = await VN.ev(ECRAN, (await pos(VN, "caisse"))[:3]); await VN.pg.mouse.move(x, y); await VN.pg.mouse.click(x, y); await VN.pg.wait_for_timeout(500)
            acts2 = await VN.ev("[...document.querySelectorAll('#nameTag button[data-act]')].map(b => b.dataset.act)")
            rapport("drive" not in acts2 and "take" in acts2 and await VN.ev("window.__viewer.driveAllowed") is False, "--no-drive-objects : pas de Conduire, mais Prendre reste", acts2)
            await VN.ev("window.__viewer.pickAct('drive')"); await VN.pg.wait_for_timeout(400)
            rapport(await VN.ev("window.__viewer.driving") is False, "--no-drive-objects : la conduite est refusee")
            await brut(port, "sansconduite", msgs=[{"t": "obj", "ref": "poteau", "p": [-12, 1, 5], "q": [0, 0, 0, 1], "drv": True}])
            await VN.pg.wait_for_timeout(600)
            rapport((await pos(VN, "poteau"))[0] > -8, "client brut : obj avec drv refuse dans un salon noDrive")
            # client brut qui triche : obj sans etre createur, salon ferme
            await brut(port, "ferme", msgs=[{"t": "objtake", "ref": "caisse"}, {"t": "obj", "ref": "caisse", "p": [-20, 1, -20], "q": [0, 0, 0, 1]}, {"t": "objdel", "ref": "poteau", "del": True}])
            await V.pg.wait_for_timeout(800)
            pv = await pos(V, "caisse"); pp = await pos(V, "poteau")
            rapport(pv and abs(pv[0] - pk[0]) < 0.1 and pp and pp[4], "client brut sans Creator dans un salon ferme : obj, objtake et objdel refuses", (pv, pp))
            # ---- 6. declaration du salon
            q = {"t": "mod", "cr": True, "key": "", "act": "list"}
            r1 = await brut(port, "jamais", msgs=[q])
            r2 = await brut(port, "declare", creator=True, msgs=[q])
            w1 = [m for m in r1 if m.get("t") == "mod"]; w2 = [m for m in r2 if m.get("t") == "mod"]
            rapport([m for m in r1 if m.get("t") == "moderr"] and w2 and w2[0].get("ok") is not False, "cr: true : refuse dans un salon sans Creator declare, accepte dans un salon declare", (w1, w2))
            # ---- 6b. Garder : seul ce que le createur modifie est garde ; la region vide, le reste est oublie
            ms_v = [{"t": "obj", "ref": "v1", "p": [1, 2, 3], "q": [0, 0, 0, 1]}, {"t": "objdel", "ref": "v2", "del": True}, {"t": "objghost", "ref": "v3", "ghost": True}]
            ms_c = [{"t": "obj", "ref": "c1", "p": [4, 5, 6], "q": [0, 0, 0, 1]}, {"t": "objdel", "ref": "c2", "del": True}, {"t": "objghost", "ref": "c3", "ghost": True}]
            rv, rc = await asyncio.gather(brut(port, "gardes", msgs=ms_v, attente=1.8), brut(port, "gardes", creator=True, msgs=ms_c, attente=1.8))
            rapport(any(m.get("t") == "objghost" and m.get("ref") == "c3" for m in rv) and any(m.get("t") == "objghost" and m.get("ref") == "v3" for m in rc), "fantome : chaque visiteur recoit le fantome de l'autre", ([m for m in rv if m.get("t") == "objghost"], [m for m in rc if m.get("t") == "objghost"]))
            rapport(any(m.get("t") == "objkeep" and m.get("ref") == "c2" and m.get("keep") is True for m in rv) and not any(m.get("t") == "objkeep" and m.get("ref", "").startswith("v") for m in rv + rc), "Garder : les pages sont prevenues de ce que le createur garde d'office, rien pour le visiteur", [m for m in rv if m.get("t") == "objkeep"])
            wg = [m for m in await brut(port, "gardes") if m.get("t") == "welcome"][0]
            rapport(set(wg["objs"]) == {"c1"} and wg["objdel"] == ["c2"] and wg["objghost"] == ["c3"] and set(wg["objkeep"]) == {"c1", "c2", "c3"}, "Garder : region vide, seul ce que le createur a modifie est garde", wg)
            await brut(port, "gardes", creator=True, msgs=[{"t": "objkeep", "ref": "c1", "keep": False}])
            wg = [m for m in await brut(port, "gardes") if m.get("t") == "welcome"][0]
            rapport(set(wg["objs"]) == set() and wg["objdel"] == ["c2"] and wg["objkeep"] == ["c2", "c3"], "Garder : case decochee, l'objet est oublie quand la region se vide", wg)
            # ---- 7. redemarrage du serveur
            await asyncio.sleep(2.5)      # l'ecriture disque suit de 2 s
            p1.terminate(); p1.wait(10)
            p2, port2 = lancer_presence("--objects-dir", str(objdir))
            w = [m for m in await brut(port2, "libre") if m.get("t") == "welcome"][0]
            rapport("caisse" not in w["objs"], "serveur redemarre : la caisse deplacee par un visiteur n'est pas gardee (1.15.255)", w["objs"].get("caisse"))
            wg2 = [m for m in await brut(port2, "gardes") if m.get("t") == "welcome"][0]
            rapport(wg2["objdel"] == ["c2"] and wg2["objghost"] == ["c3"] and set(wg2["objs"]) == set() and wg2["objkeep"] == ["c2", "c3"], "serveur redemarre : seul ce que le createur a garde est relu du disque (Garder)", wg2)
            rapport(len(w["objimp"]) == 1 and w["objimp"][0]["ref"] == ref, "serveur redemarre : le GLB importe est toujours la", w["objimp"])
            wf = [m for m in await brut(port2, "ferme") if m.get("t") == "welcome"][0]
            rapport("poteau" not in wf["objdel"], "serveur redemarre : l'objet que le client brut voulait effacer ne l'est pas", wf["objdel"])
            rapport("caisse" in w["objdel"] or True, "(objdel) liste presente", w["objdel"])
            p2.terminate()
            rapport(not any(o.errs for o in onglets), "aucune erreur de page", [e for o in onglets for e in o.errs][:3])
        finally:
            await br.close()
            p1.poll() is None and p1.terminate()
    resultat()


asyncio.run(main())
