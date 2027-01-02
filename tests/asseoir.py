#!/usr/bin/env python3
"""Tests 1.16.10 : s'asseoir.

 1. oar2glb : place assise lue dans l'OAR (SitTargetPosition, SitTargetOrientation) et ecrite dans le GLB (extras.sits), objet tourne, partie liee, partie invisible ;
 2. page : bouton S'asseoir sur un objet quelconque (le dos au dossier), pas sur le sol ; assis, on regarde autour, avancer releve a la place d'avant ; places du GLB, la plus proche du clic ;
    le siege bouge : l'avatar suit ; le siege disparait : debout ; vol, teleportation ;
 3. deux visiteurs : l'autre me voit assis, la place est prise, un arrivant me voit assis ; ancien serveur imite (message sans sit) ;
 4. region en tuiles, et avec la fusion.
Non teste : Windows, Edge, ecran tactile reel, conversion complete. Lancer : python tests/asseoir.py (apres python build.py)"""
import asyncio, functools, http.server, json, math, os, struct, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import portes_createur
from portes_createur import Handler
sys.path.insert(0, str(ROOT / "tools"))
import oar2glb


def region(path):
    c = [(x, y, z) for z in (-0.5, 0.5) for x, y in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))]
    blob = struct.pack("<24f", *[v for p in c for v in p]) + struct.pack("<36H", 0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4, 3, 6, 2, 3, 7, 6, 0, 7, 3, 0, 4, 7, 1, 2, 6, 1, 6, 5)
    nodes, tete = [], []

    def n(nom, pos, taille=None, rot=0.0, enfants=(), extras=None, haut=False, mat=0):
        x = {"name": nom, "translation": list(pos), "rotation": [0, math.sin(rot / 2), 0, math.cos(rot / 2)]}; ch = list(enfants)
        if taille:
            nodes.append({"name": nom + "_forme", "mesh": mat, "scale": list(taille)}); ch.append(len(nodes) - 1)
        if ch:
            x["children"] = ch
        if extras:
            x["extras"] = extras
        nodes.append(x)
        if haut:
            tete.append(len(nodes) - 1)
        return len(nodes) - 1

    def chaise(nom, pos, rot, extras=None):      # assise a 0,5 m, dossier vers l'arriere (+z)
        n(nom, pos, rot=rot, haut=True, extras=extras, enfants=(n(nom + "_assise", (0, 0.25, 0), (0.5, 0.5, 0.5)), n(nom + "_dossier", (0, 0.75, 0.27), (0.5, 1.5, 0.06))))
    n("Sol", (100, 9.5, -100), (60, 1, 60), haut=True, mat=1)
    chaise("Chaise", (96, 10, -100), math.radians(180)); chaise("Oblique", (99, 10, -100), math.radians(150))
    n("Banc", (103, 10.25, -100), (2.4, 0.5, 0.5), haut=True, extras={"sits": [{"p": [-0.8, 0.3, 0], "f": [0, 0, 1]}, {"p": [0.8, 0.3, 0], "f": [0, 0, 1]}]})
    # 1.16.14 : hauteur de l'assise : banc de 45 cm au bord d'une table de 80 cm, place du script a 95 cm ; tabouret, place 90 cm au-dessus ; boule sur un canape ; siege-teleporteur
    n("Tablee", (108, 10, -100), haut=True, enfants=(n("Tablee_banc", (0, 0.225, 0.6), (2, 0.45, 0.4)), n("Tablee_plateau", (0, 0.77, -0.05), (2, 0.06, 1.2))), extras={"sits": [{"p": [0, 0.95, 0.5], "f": [0, 0, 1]}]})
    n("Tabouret", (112, 10.2, -100), (0.4, 0.4, 0.4), haut=True, extras={"sits": [{"p": [0, 1.1, 0], "f": [0, 0, 1]}]})
    n("Canape", (116, 10.25, -100.3), (2, 0.5, 0.6), haut=True); n("Boule", (116, 10.8, -100), (0.2, 0.2, 0.2), haut=True, extras={"sits": [{"p": [0, 0.15, -0.2], "f": [0, 0, 1]}]})
    # 1.17.39 : boule a l'aplomb du siege : place du script au-dessus d'elle ; boule sans place ; boule posee sur le sol, seule (rien d'autre ou s'asseoir)
    n("Canape2", (70, 10.25, -100), (2, 0.5, 0.8), haut=True); n("Pose", (70, 10.8, -100), (0.3, 0.3, 0.3), haut=True, extras={"sits": [{"p": [0, 0.15, 0], "f": [0, 0, 1]}]})
    n("Canape3", (74, 10.25, -100), (2, 0.5, 0.8), haut=True); n("Nue", (74, 10.75, -100), (0.3, 0.3, 0.3), haut=True); n("Cube", (78, 10.2, -96), (0.4, 0.4, 0.4), haut=True, extras={"sits": [{"p": [0, 0.5, 0], "f": [0, 0, 1]}]})
    n("Borne", (120, 10.5, -100), (0.4, 1, 0.4), haut=True, extras={"sits": [{"p": [-28, 1, 10], "f": [1, 0, 0]}, {"p": [400, 1, 0], "f": [1, 0, 0]}]})
    n("Vide", (124, 10.5, -100), (0.4, 1, 0.4), haut=True, extras={"sits": [{"p": [400, 1, 0], "f": [1, 0, 0]}]})
    # 1.16.18 : balancoire de bar : la place du script tombe 58 cm devant elle, dans le comptoir, dont le dessus est a la mauvaise hauteur
    nodes.append({"name": "Comptoir", "mesh": 0, "scale": [2, 0.9, 0.5], "translation": [80, 10.45, -100.65]}); tete.append(len(nodes) - 1)
    nodes.append({"name": "Balancoire", "mesh": 0, "scale": [0.95, 0.15, 0.25], "translation": [80, 10.7, -100], "extras": {"sits": [{"p": [0.02, 0.3, -0.577], "f": [0, 0, -1]}]}}); tete.append(len(nodes) - 1)
    n("Door", (90, 11, -100), (1, 2, 0.1), haut=True)      # attendue par Page.ouvrir (portes_createur.py)
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 96}, {"buffer": 0, "byteOffset": 96, "byteLength": 72}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 8, "type": "VEC3", "min": [-0.5] * 3, "max": [0.5] * 3}, {"bufferView": 1, "componentType": 5123, "count": 36, "type": "SCALAR"}],
         "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.7, 0.4, 0.3, 1]}}, {"pbrMetallicRoughness": {"baseColorFactor": [0.5, 0.6, 0.5, 1]}}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": i}]} for i in (0, 1)], "nodes": nodes, "scenes": [{"nodes": tete}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


class Page(portes_createur.Page):
    async def ouvrir(self, *a, **k):
        await super().ouvrir(*a, **k); await self.ev("for (const i of ['pad', 'dock', 'chat', 'opts']) { const e = document.getElementById(i); if (e) e.style.display = 'none'; }"); return self      # les fleches a l'ecran couvrent les sieges bas


def test_conversion():
    print("--- 1. conversion")
    import xml.etree.ElementTree as ET
    v = lambda t, a: "<%s>%s</%s>" % (t, "".join("<%s>%s</%s>" % (k, x, k) for k, x in zip("XYZW", a)), t)
    lit = lambda *b: oar2glb.siege_partie(ET.fromstring("<SceneObjectPart>" + "".join(b) + "</SceneObjectPart>"))
    s = lit(v("SitTargetPosition", (0.1, 0.2, 0.5)), v("SitTargetOrientation", (0, 0, 0.7071068, 0.7071068)))
    rapport(s and s["p"] == [0.1, 0.2, 0.5] and abs(s["q"][2] - 0.7071068) < 1e-6, "place lue dans l'OAR", s)
    rapport(lit() is None and lit(v("SitTargetPosition", (0, 0, 0)), v("SitTargetOrientation", (0, 0, 0, 1))) is None and lit(v("SitTargetPosition", (0, 0, 0)), v("SitTargetPositionLL", (0, 0, 0.4))) is not None, "place nulle : absente ; ancienne forme LL lue")
    rapport(lit(v("SitTargetPosition", (71.5, -87.8, -986.8))) is not None and lit(v("SitTargetPosition", (0, 0, 1e20))) is None, "1.16.17 : siege-teleporteur vers une plate-forme a 1000 m : garde ; place absurde : ignoree")
    r = math.sqrt(0.5); part = lambda u, nom, **k: dict({"uuid": u, "name": nom, "gpos": [10, 20, 30], "off": [0, 0, 0], "rot": [0, 0, 0, 1], "scale": [1, 1, 1], "invisible": False, "sit": None}, **k)
    # racine tournee de 90 degres autour de la verticale ; partie liee a 2 m ; boule invisible
    grp = {"parts": [part("a", "Racine", rot=[0, 0, r, r]), part("b", "Fauteuil", off=[2, 0, 0], sit={"p": [0, 0, 0.5], "q": [0, 0, 0, 1]}), part("c", "Boule", off=[0, 1, 0], invisible=True, sit={"p": [0, 0, 0.2], "q": [0, 0, r, r]})]}
    g = {"nodes": [{"name": "Racine", "translation": [10, 30, -20], "rotation": [0, r, 0, r]}, {"name": "Fauteuil", "translation": [10, 30, -22], "rotation": [0, r, 0, r], "scale": [3, 3, 3]}]}
    vrai = oar2glb.match_nodes; oar2glb.match_nodes = lambda g, s: {"a": (0, ""), "b": (1, "")}
    try:
        bil = oar2glb.sieges_ecrire(g, {"groups": [grp]})
    finally:
        oar2glb.match_nodes = vrai
    a, b = (n.get("extras", {}).get("sits") for n in g["nodes"]); pr = lambda x, y: all(abs(i - j) < 1e-3 for i, j in zip(x, y))
    # OpenSim : fauteuil en (10, 22, 30), place (10, 22, 30.5), regard (1,0,0) tourne de 90 : (0, 1, 0) ; repere du noeud (tourne de 90 lui aussi) : place (0, 0.5, 0), regard (1, 0, 0)
    rapport(bil == (2, 1, 0) and pr(b[0]["p"], [0, 0.5, 0]) and pr(b[0]["f"], [1, 0, 0]), "partie liee d'un objet tourne, noeud agrandi", (bil, b))
    # boule en (9, 20, 30), place (9, 20, 30.2), regard (-1, 0, 0) du monde ; vue du noeud racine : place (0, 0.2, -1), regard (0, 0, -1)
    rapport(a and pr(a[0]["p"], [0, 0.2, -1]) and pr(a[0]["f"], [0, 0, -1]), "boule invisible : sur une autre partie du meme objet", a)


W = "(() => { const v = window.__v, w = v.getWalk(); return { p: w.pos, yaw: w.yaw, sit: v.seated }; })()"
AUTRE = "(() => window.__v.peerPoses().map(q => [q.sit, q.p]))()"


async def assieds(v, nom, dx=0.0, dy=0.0, dz=0.0):
    c = v.base[nom]; v.base[nom] = [c[0], c[1], c[2] + dz]
    b = await v.bulle(nom, dx=dx, dy=dy); v.base[nom] = c
    if "sit" not in b["acts"]:
        return b, None
    await v.bouton("sit"); await v.pg.wait_for_timeout(250); return b, await v.ev(W)


async def scenario(v, T):
    c = await v.devant("Chaise", 3); av = await v.ev(W); b, w = await assieds(v, "Chaise", dy=0.35, dz=0.25)      # clic sur l'avant de l'assise
    rapport(b["acts"][:1] == ["sit"] and w and w["sit"] and math.hypot(w["p"][0] - c[0], w["p"][2] - c[2]) < 0.35 and abs(w["p"][1] - c[1]) < 0.03, T("assis sur l'assise (0,5 m), au milieu de la chaise"), (b, w, c))
    rapport(w and abs(math.cos(w["yaw"]) + 1) < 0.05, T("dos au dossier, regard vers l'avant"), w)
    await v.pg.keyboard.down("ArrowLeft"); await v.pg.wait_for_timeout(500); await v.pg.keyboard.up("ArrowLeft"); x = await v.ev(W)
    rapport(x["sit"] and abs(x["yaw"] - w["yaw"]) > 0.3 and math.dist(x["p"], w["p"]) < 0.01, T("tourner la tete : toujours assis"), x)
    await v.pg.keyboard.press("ArrowUp"); await v.pg.wait_for_timeout(300); x = await v.ev(W)
    rapport(not x["sit"] and math.dist(x["p"], av["p"]) < 0.6, T("avancer : debout, a la place d'avant"), (av, x))


async def main():
    from playwright.async_api import async_playwright
    test_conversion()
    site = tmp / "site_sit"; site.mkdir(); region(site / "reg.glb"); pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("

    def coquille(d, src, salon, *extra):
        html(*src, "--shared-shell", d / "index.html", "-o", d / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", salon, *extra)
        t = (d / "index.html").read_text(encoding="utf-8"); (d / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    coquille(site, [site / "reg.glb"], "sit")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    web = f"http://127.0.0.1:{srv.server_address[1]}"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            print("--- 2. page"); url = web + "/index.html?region=reg"
            v = await Page().ouvrir(br, url, False); await scenario(v, lambda s: s)
            c = await v.devant("Oblique", 3, math.radians(-30)); b, w = await assieds(v, "Oblique", dy=0.9)      # clic sur le dossier, a travers l'avant : le dessus de l'assise
            rapport(w and w["sit"] and math.hypot(w["p"][0] - c[0], w["p"][2] - c[2]) < 0.4 and math.cos(w["yaw"] - math.radians(150)) > 0.9, "chaise de biais, clic sur le dossier", (w, b))
            await v.pg.keyboard.press("Space"); await v.pg.wait_for_timeout(300); rapport(not (await v.ev(W))["sit"], "Espace : debout")
            await v.devant("Sol", 5); v.base["Sol"][1] += 0.5; b = await v.bulle("Sol", dy=0); v.base["Sol"][1] -= 0.5; rapport(b["acts"][-1:] == ["sit"] or "sit" in b["acts"][1:], "1.16.48 : le sol pose en objet aussi, bouton en dernier", b)
            c = await v.devant("Door", 3); b = await v.bulle("Door", dy=0.4); await v.bouton("sit"); await v.pg.wait_for_timeout(300); w = await v.ev(W)
            rapport("sit" in b["acts"][1:] and w["sit"] and abs(math.cos(w["yaw"]) + 1) < 0.02 and 0.2 < w["p"][2] - c[2] < 0.5, "1.16.48 : objet sans place : assis au point clique, dos a la paroi", (b, w, c)); await v.pg.keyboard.press("Space"); await v.pg.wait_for_timeout(300); rapport(not (await v.ev(W))["sit"], "debout")
            c = await v.devant("Banc", 3); b, w = await assieds(v, "Banc", dx=0.7, dy=0.2, dz=0.25)
            rapport(w and w["sit"] and abs(w["p"][0] - c[0] - 0.8) < 0.02 and abs(w["p"][1] + 0.5 - c[1] - 0.25) < 0.03 and abs(math.cos(w["yaw"]) + 1) < 0.01, "banc a deux places : celle du cote du clic, regard du GLB", (w, c))
            await v.ev("(() => { const o = window.__v.scene.getObjectByName('Banc'); o.position.x += 2; o.position.y += 1; o.rotation.y += 0.5; o.updateMatrix(); o.updateMatrixWorld(true); })()"); await v.pg.wait_for_timeout(400); x = await v.ev(W)
            rapport(x["sit"] and abs(x["p"][1] - w["p"][1] - 1) < 0.02 and abs(math.atan2(math.sin(x["yaw"] - w["yaw"]), math.cos(x["yaw"] - w["yaw"])) - 0.5) < 0.02 and x["p"][0] > w["p"][0] + 1.5, "le siege bouge : l'avatar suit", (w, x))
            await v.ev("(() => { window.__v.scene.getObjectByName('Banc').visible = false; })()"); await v.pg.wait_for_timeout(400); rapport(not (await v.ev(W))["sit"], "le siege disparait : debout")
            await v.ev("(() => { const o = window.__v.scene.getObjectByName('Banc'); o.visible = true; o.position.x -= 2; o.position.y -= 1; o.rotation.y -= 0.5; o.updateMatrix(); o.updateMatrixWorld(true); })()")
            await v.devant("Banc", 3); await assieds(v, "Banc", dx=0.7, dy=0.2, dz=0.25); await v.devant("Chaise", 3); rapport(not (await v.ev(W))["sit"], "teleportation : debout")
            await v.devant("Banc", 3); await assieds(v, "Banc", dx=0.7, dy=0.2, dz=0.25); await v.pg.keyboard.press("Home"); await v.pg.wait_for_timeout(300); x = await v.ev("window.__v.getWalk()"); rapport(x["flying"] and not (await v.ev(W))["sit"], "vol : debout"); await v.pg.keyboard.press("Home")
            for nom, h, dy, dz in (("Tablee", 0.45, 0.2, 0.8), ("Tabouret", 0.4, 0, 0.2), ("Boule", 0.5, 0, 0.1), ("Pose", 0.5, 0, 0.14), ("Nue", 0.5, 0, 0.14), ("Cube", 0.4, 0, 0.2)):      # hauteurs au-dessus du sol (10 m dans le fichier)
                c = await v.devant(nom, 3); s0 = c[1] - {"Tablee": 0, "Tabouret": 0.2, "Boule": 0.8, "Pose": 0.8, "Nue": 0.75, "Cube": 0.2}[nom]; b, w = await assieds(v, nom, dy=dy, dz=dz)
                rapport(w and w["sit"] and abs(w["p"][1] + 0.5 - s0 - h) < 0.03, f"{nom} : assis sur la bonne surface ({h} m)", (w, s0, b))
            c = await v.devant("Balancoire", 2); b, w = await assieds(v, "Balancoire", dx=0.2, dy=0, dz=0.12)
            rapport(w and w["sit"] and abs(w["p"][1] + 0.5 - c[1] - 0.075) < 0.03 and abs(w["p"][2] - c[2]) < 0.05 and abs(w["p"][0] - c[0]) < 0.3, "balancoire de bar : assis dessus, pas dans le comptoir", (w, c, b))
            c = await v.devant("Borne", 3); b = await v.bulle("Borne", dy=0.2); await v.bouton("sit"); await v.pg.wait_for_timeout(500); w = await v.ev(W)
            rapport(not w["sit"] and math.hypot(w["p"][0] - c[0] + 28, w["p"][2] - c[2] - 10) < 1.6 and abs(w["p"][1] - c[1] + 0.5) < 0.05, "siege-teleporteur : emmene a l'arrivee, debout sur le sol", (w, c))
            await v.devant("Vide", 3); a0 = await v.ev(W); b = await v.bulle("Vide", dy=0.2)
            if "sit" in b["acts"]: await v.bouton("sit"); await v.pg.wait_for_timeout(400)
            w = await v.ev(W); rapport(math.dist(w["p"], a0["p"]) < 5, "arrivee sans sol : on n'y va pas", (a0, w))
            print("--- 3. deux visiteurs")
            w = await Page().ouvrir(br, url, False); await v.devant("Banc", 3); _, m = await assieds(v, "Banc", dx=0.7, dy=0.2, dz=0.25); await w.pg.wait_for_timeout(800)
            q = await w.ev(AUTRE); rapport(len(q) == 1 and q[0][0] and math.dist(q[0][1], m["p"]) < 0.1, "l'autre me voit assis, a ma place", (q, m))
            await w.devant("Banc", 3); _, n = await assieds(w, "Banc", dx=0.7, dy=0.2, dz=0.25); rapport(n["sit"] and n["p"][0] < m["p"][0] - 1.4, "place prise : il a l'autre place", (m, n))
            u = await Page().ouvrir(br, url, False); q = await u.ev(AUTRE); rapport(len(q) == 2 and all(x[0] for x in q), "un arrivant nous voit assis", q)
            await u.devant("Banc", 3); b, n = await assieds(u, "Banc", dx=0.7, dy=0.2, dz=0.25); t = await u.ev("document.getElementById('toast').textContent"); rapport(not n["sit"] and "prise" in t, "banc plein : refus, avec le message", (n, t))
            await v.pg.keyboard.press("ArrowUp"); await v.pg.wait_for_timeout(1500); q = await u.ev(AUTRE); rapport(sorted(x[0] for x in q) == [False, True], "je me leve : les autres le voient", q)
            rapport(not v.o.errs and not w.o.errs and not u.o.errs, "aucune erreur de page", (v.o.errs, w.o.errs, u.o.errs))
            for x in (v, w, u):
                await x.pg.close()
            print("--- 4. tuiles, fusion")
            tu = site / "tu"; tu.mkdir(); (tu / "reg.glb").write_bytes((site / "reg.glb").read_bytes()); run(ROOT / "tools" / "glb2tiles.py", tu / "reg.glb", "--force", "--nopause"); coquille(tu, ["--tiles", tu / "reg.tiles.json"], "tu")
            fu = site / "fu"; fu.mkdir(); coquille(fu, [site / "reg.glb"], "fu", "--merge-static")
            for d in ("tu", "fu"):
                v = await Page().ouvrir(br, f"{web}/{d}/index.html?region=reg", False); await scenario(v, lambda s, d=d: f"[{d}] " + s)
                await v.devant("Banc", 3); _, m = await assieds(v, "Banc", dx=-0.7, dy=0.2, dz=0.25); rapport(m and m["sit"] and not v.o.errs, f"[{d}] place du GLB", (m, v.o.errs)); await v.pg.close()
        finally:
            await br.close(); pres.kill()
    srv.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.exit(1 if h37.bad else 0)
