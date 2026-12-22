#!/usr/bin/env python3
"""Tests 1.15.260 : references des objets d'une region en une seule GLB (refTable / objRefT).

Avant : Restaurer, Rendre fantome / solide et l'arrivee avec des objets effaces recalculaient la reference de CHAQUE objet de la region, et chaque calcul
parcourait toute la region (nom + rang parmi les objets du meme nom) : n x n parcours, page figee dans une grande region (HOME SAILS).
Region de test : un terrain et 300 boites du meme nom « Primitive » (three.js les renomme Primitive, Primitive_1, ... : la reference reste calculee par un parcours de toute la region), plus une caisse au nom unique.
Verifie (Chromium sans tete, promenade) :
 - Effacer la 38e boite (Primitive_37) : elle seule disparait ;
 - Restaurer juste apres, dans la meme bulle (le cas qui figeait la page) : elle reapparait, les autres restent visibles, et la region n'est parcourue que quelques fois (avant : plus de 300 fois) ;
 - Rendre fantome puis Rendre solide la 38e boite : elle seule change d'etat, peu de parcours ;
 - la caisse au nom unique s'efface et se restaure comme avant ; aucune erreur JavaScript.
Non teste ici : mode tuiles (inchange), vraie grande region, arrivee avec des objets effaces recus du serveur.
Prerequis : pip install playwright ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/objref_table.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, json, os, pathlib, socket, struct, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_objref_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
echecs = 0
N, K = 300, 37


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {detail}"))
    echecs += not ok


def boite(h):
    v = [(x * h, y * h, z * h) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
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


def ecrire_glb(path):
    """terrain + N boites « Primitive » (un seul mesh partage) + une caisse"""
    v, idx = boite(0.5)
    sol = [(-60, 0, -60), (60, 0, -60), (60, 0, 60), (-60, 0, 60)]
    blob = b""; views = []; accs = []
    for pts, ix in ((sol, [0, 2, 1, 0, 3, 2]), (v, idx)):
        pos = b"".join(struct.pack("<3f", *p) for p in pts)
        ib = struct.pack("<%dH" % len(ix), *ix); ib += bytes(-len(ib) % 4)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(pos)}); blob += pos
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(ix) * 2}); blob += ib
        accs.append({"bufferView": len(views) - 2, "componentType": 5126, "count": len(pts), "type": "VEC3",
                     "min": [min(p[k] for p in pts) for k in range(3)], "max": [max(p[k] for p in pts) for k in range(3)]})
        accs.append({"bufferView": len(views) - 1, "componentType": 5123, "count": len(ix), "type": "SCALAR"})
    meshes = [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}, {"primitives": [{"attributes": {"POSITION": 2}, "indices": 3}]}]
    nodes = [{"mesh": 0, "name": "Terrain 0,0", "extras": {"terrain": True}}]
    for i in range(N):
        nodes.append({"mesh": 1, "name": "Primitive", "translation": [-45 + (i % 20) * 4.5, 0.5, -30 + (i // 20) * 4.5]})
    nodes.append({"mesh": 1, "name": "caisse", "translation": [0, 0.5, 45]})
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accs,
         "meshes": meshes, "nodes": nodes, "scenes": [{"nodes": list(range(len(nodes)))}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js
                     + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def serveur(dossier):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    proc = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], cwd=dossier, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.2).close(); return proc, port
        except OSError:
            time.sleep(0.1)
    sys.exit("[ECHEC] serveur http")


ECRAN = """(p => { const v = window.__v; v.camera.updateMatrixWorld(true); const q = v.camera.position.clone().set(p[0], p[1], p[2]).project(v.camera);
  const r = v.renderer ? v.renderer.domElement.getBoundingClientRect() : document.querySelector('canvas').getBoundingClientRect();
  return [r.left + (q.x + 1) / 2 * r.width, r.top + (1 - q.y) / 2 * r.height]; })"""
BULLE = """(() => { const t = document.getElementById('nameTag'); return { vis: !t.hidden, txt: t.textContent, acts: [...t.querySelectorAll('button[data-act]')].map(b => b.dataset.act) }; })()"""
# n-ieme noeud « Primitive » dans l'ordre de parcours du modele (le rang de sa reference) : position monde
PRIM = """(k => { const a = []; window.__v.model.traverse(o => { if (/^Primitive(_\d+)?$/.test(o.name)) a.push(o); }); const o = a[k]; o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return [e[12], e[13], e[14]]; })"""
ETAT = """(() => { const a = []; window.__v.model.traverse(o => { if (/^Primitive(_\d+)?$/.test(o.name)) a.push(o); }); return { cach: a.map((o, i) => o.visible ? -1 : i).filter(i => i >= 0),
  fant: a.map((o, i) => o.userData && o.userData.ghost ? i : -1).filter(i => i >= 0), n: a.length }; })()"""
# compte les parcours complets du modele (chaque reference calculee a l'ancienne en fait un)
COMPTE = """(() => { const m = window.__v.model; if (!m.__t0) { m.__t0 = m.traverse; m.traverse = function (cb) { window.__nt = (window.__nt || 0) + 1; return m.__t0.call(this, cb); }; } window.__nt = 0; })()"""


async def cliquer(pg, p):
    x, y = await pg.evaluate(ECRAN, p)
    await pg.mouse.move(x, y); await pg.mouse.click(x, y)
    await pg.wait_for_timeout(450)
    return await pg.evaluate(BULLE)


async def bouton(pg, act):
    # clic par la page (le pave de fleches peut recouvrir la bulle dans la petite fenetre du test)
    if not await pg.evaluate(f"(() => {{ const b = document.querySelector(\"#nameTag button[data-act='{act}']\"); if (!b) return false; b.click(); return true; }})()"):
        rapport(False, f"bouton {act} absent")
    await pg.wait_for_timeout(400)
    return await pg.evaluate(BULLE)


async def aller(pg, x, y, z):
    await pg.evaluate(f"window.__v.teleportTo([{x}, {y}, {z}], 0)")
    await pg.wait_for_timeout(300)


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir()
    ecrire_glb(tmp / "region.glb")
    out = site / "r.html"
    r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "region.glb"), "-o", str(out), "--no-sea", *vend], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"[ECHEC] generation\n{r.stdout}{r.stderr}")
    out.write_text(out.read_text(encoding="utf-8").replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    proc, port = serveur(site)
    errs = []
    try:
        async with async_playwright() as p:
            kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
            pg = await br.new_page(locale="fr-FR", viewport={"width": 900, "height": 600})
            pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(f"http://127.0.0.1:{port}/r.html")
            await pg.wait_for_function("window.__v && window.__v.model", timeout=60000)
            await pg.evaluate("window.__v.toggleWalk()")
            await pg.wait_for_function("window.__v.walking", timeout=10000)
            P = await pg.evaluate(PRIM, K)
            await aller(pg, P[0], P[1] - 0.5, P[2] + 6)
            b = await cliquer(pg, P)
            rapport("delete" in b["acts"], "clic sur la 38e boite : bulle avec Effacer", b)
            await bouton(pg, "delete")
            e = await pg.evaluate(ETAT)
            rapport(e["cach"] == [K] and e["n"] == N, "Effacer : seule la 38e boite (Primitive_37) disparait", e)
            await pg.evaluate(COMPTE)
            b = await pg.evaluate(BULLE)
            rapport(b["vis"] and "restore" in b["acts"], "apres Effacer : la bulle propose Restaurer", b)
            t = time.time(); await bouton(pg, "restore"); dt = time.time() - t
            nt = await pg.evaluate("window.__nt")
            e = await pg.evaluate(ETAT)
            rapport(e["cach"] == [], "Restaurer : la boite reapparait, toutes visibles", e)
            rapport(nt < 20, "Restaurer : la region n'est parcourue que quelques fois (avant : plus de %d)" % N, nt)
            print("        (Restaurer : %d parcours, %.1f s)" % (nt, dt))
            await pg.evaluate(COMPTE)
            b = await cliquer(pg, P)
            await bouton(pg, "ghost")
            e = await pg.evaluate(ETAT); nt = await pg.evaluate("window.__nt")
            rapport(e["fant"] == [K] and nt < 20, "Rendre fantome : seule la 38e boite, peu de parcours", (e, nt))
            await pg.evaluate(COMPTE)
            b = await cliquer(pg, P)
            await bouton(pg, "ghost")
            e = await pg.evaluate(ETAT); nt = await pg.evaluate("window.__nt")
            rapport(e["fant"] == [] and nt < 20, "Rendre solide : plus aucune boite fantome, peu de parcours", (e, nt))
            C = await pg.evaluate("(() => { const o = window.__v.scene.getObjectByName('caisse'); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return [e[12], e[13], e[14]]; })()")
            await aller(pg, C[0], C[1] - 0.5, C[2] + 6)
            await cliquer(pg, C); await bouton(pg, "delete")
            v1 = await pg.evaluate("window.__v.scene.getObjectByName('caisse').visible")
            await bouton(pg, "restore")
            v2 = await pg.evaluate("window.__v.scene.getObjectByName('caisse').visible")
            rapport(v1 is False and v2 is True, "caisse au nom unique : Effacer puis Restaurer comme avant", (v1, v2))
            await br.close()
    finally:
        proc.kill()
    rapport(not errs, "aucune erreur JavaScript", errs)
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


asyncio.run(main())
