#!/usr/bin/env python3
"""Objet efface (1.15.195) : un clic doit pouvoir atteindre ce qui reste derriere un objet efface (Chromium sans tete).

Region de test : un terrain, et deux caisses de 1 x 3 x 1 m alignees devant l'avatar (a 4 m et a 7 m, meme axe) ; chacune existe en deux
formes : un noeud-mesh seul (« plat ») et un groupe dont le mesh est un enfant (« groupe », comme une maison faite de plusieurs prims).
Verifie, pour chaque forme :
 - clic sur la caisse de devant : sa bulle ; Effacer : la bulle propose Restaurer et PAS Exporter (restauree, l'objet retrouve son menu complet) ;
 - nouveau clic au meme endroit : on atteint la caisse de derriere (sa bulle, avec Prendre ou S'approcher), pas la caisse effacee ;
 - tout efface : le clic ne tombe plus sur un objet efface ; le bouton « Effaces (n) » liste les objets, Restaurer par ligne, Tout restaurer ;
 - apres restauration : l'objet est de nouveau pointe avec son menu complet ;
 - aucune erreur JavaScript.

Prerequis : pip install playwright ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/efface_derriere.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, json, os, pathlib, socket, struct, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_efface_derriere_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {detail}"))
    echecs += not ok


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
    """objets : [(nom, translation, sommets, indices, groupe)] ; groupe : le noeud nomme est un groupe vide dont l'enfant « nom_mesh » porte le mesh"""
    blob = b""; views = []; accs = []; meshes = []; nodes = []; racines = []
    for nom, tr, v, idx, groupe in objets:
        pos = b"".join(struct.pack("<3f", *p) for p in v)
        ib = struct.pack("<%dH" % len(idx), *idx); ib += bytes(-len(ib) % 4)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(pos)}); blob += pos
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(idx) * 2}); blob += ib
        mn = [min(p[k] for p in v) for k in range(3)]; mx = [max(p[k] for p in v) for k in range(3)]
        accs.append({"bufferView": len(views) - 2, "componentType": 5126, "count": len(v), "type": "VEC3", "min": mn, "max": mx})
        accs.append({"bufferView": len(views) - 1, "componentType": 5123, "count": len(idx), "type": "SCALAR"})
        meshes.append({"primitives": [{"attributes": {"POSITION": len(accs) - 2}, "indices": len(accs) - 1}]})
        extras = {"extras": {"terrain": True}} if nom.startswith("Terrain ") else {}
        if groupe:
            nodes.append({"mesh": len(meshes) - 1, "name": nom + "_mesh"})
            nodes.append({"name": nom, "translation": list(tr), "children": [len(nodes) - 1 + 0]})
            nodes[-1]["children"] = [len(nodes) - 2]
            racines.append(len(nodes) - 1)
        else:
            nodes.append({"mesh": len(meshes) - 1, "name": nom, "translation": list(tr), **extras})
            racines.append(len(nodes) - 1)
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accs,
         "meshes": meshes, "nodes": nodes, "scenes": [{"nodes": racines}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js
                     + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def region_glb(path):
    sol = [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)]
    objets = [("Terrain 0,0", (0, 0, 0), sol, [0, 2, 1, 0, 3, 2], False)]
    for nom, x, groupe in (("plat", -10, False), ("groupe", 10, True)):   # deux files de caisses, a 20 m l'une de l'autre
        objets.append((nom + "_devant", (x, 1.5, -4), *boite(0.5, 1.5, 0.5), groupe))
        objets.append((nom + "_derriere", (x, 1.5, -7), *boite(0.5, 1.5, 0.5), groupe))
    ecrire_glb(path, objets)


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


async def ouvrir(br, url, errs):
    pg = await br.new_page(locale="fr-FR", viewport={"width": 900, "height": 600})
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console.error " + m.text) if m.type == "error" and "Failed to load resource" not in m.text and "Permissions policy" not in m.text and "404" not in m.text else None)
    await pg.goto(url)
    await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
    await pg.wait_for_function("window.__v && window.__v.model", timeout=60000)
    return pg


POS = "(n => { const o = window.__v.scene.getObjectByName(n); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return [e[12], e[13], e[14]]; })"
ECRAN = """(p => { const v = window.__v; v.camera.updateMatrixWorld(true); const q = v.camera.position.clone().set(p[0], p[1], p[2]).project(v.camera);
  const r = document.querySelector('canvas').getBoundingClientRect();
  return [r.left + (q.x + 1) / 2 * r.width, r.top + (1 - q.y) / 2 * r.height]; })"""
BULLE = """(() => { const t = document.getElementById('nameTag'); return { vis: !t.hidden, txt: t.textContent, acts: [...t.querySelectorAll('button[data-act]')].map(b => b.dataset.act) }; })()"""


async def pos(pg, nom):
    return await pg.evaluate(f"{POS}('{nom}')")


async def aller(pg, x, y, z):
    await pg.evaluate(f"window.__v.teleportTo([{x}, {y}, {z}], 0)")
    await pg.wait_for_timeout(300)


async def cliquer(pg, p):
    x, y = await pg.evaluate(ECRAN, p)
    await pg.mouse.move(x, y); await pg.mouse.click(x, y)
    await pg.wait_for_timeout(450)
    return await pg.evaluate(BULLE)


async def bouton(pg, act):
    try:
        await pg.click(f"#nameTag button[data-act='{act}']", timeout=3000)
    except Exception:
        rapport(False, f"bouton {act} absent")
    await pg.wait_for_timeout(400)
    return await pg.evaluate(BULLE)


async def forme(br, url, errs, nom, x):
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{nom}] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    await aller(pg, x, 0, 3)                       # a 7 m de la caisse de devant, regard vers -z
    devant, derriere = await pos(pg, nom + "_devant"), await pos(pg, nom + "_derriere")
    visee = [devant[0], devant[1], devant[2] + 0.5]   # face avant de la caisse de devant, au milieu
    b = await cliquer(pg, visee)
    rapport(b["vis"] and (nom + "_devant") in b["txt"], T("clic : bulle de la caisse de devant"), b)
    b = await bouton(pg, "delete")
    rapport(b["vis"] and "restore" in b["acts"], T("Effacer : la bulle propose Restaurer"), b)
    rapport("export" not in b["acts"], T("objet efface : pas de bouton Exporter"), b["acts"])
    b = await cliquer(pg, visee)
    rapport(b["vis"] and (nom + "_derriere") in b["txt"] and "restore" not in b["acts"], T("clic au meme endroit : on atteint la caisse de derriere"), b)
    b = await bouton(pg, "delete") if b["vis"] and "delete" in b["acts"] else b
    rapport(b["vis"] and "restore" in b["acts"], T("la caisse de derriere s'efface aussi"), b)
    await pg.evaluate("document.getElementById('nameTag').hidden = true")   # un clic sur l'objet deja designe refermerait la bulle
    b = await cliquer(pg, visee)
    rapport(not b["vis"] or ("take" not in b["acts"] and "delete" not in b["acts"]), T("tout est efface : le clic ne tombe plus sur un objet efface (sol derriere, pas de menu d'objet)"), b)
    # recap des effaces
    await pg.wait_for_timeout(200)
    bt = await pg.evaluate("(() => { const e = document.getElementById('delBtn'); return { vis: !e.hidden, txt: e.textContent }; })()")
    rapport(bt["vis"] and "2" in bt["txt"], T("le bouton « Effaces (2) » est visible"), bt)
    await pg.click("#menuBtn"); await pg.click("#delBtn")
    lignes = await pg.evaluate("[...document.querySelectorAll('#delPanel .dn')].map(e => e.textContent)")
    rapport(len(lignes) == 3 and nom + "_devant" in " ".join(lignes[1:]) and nom + "_derriere" in " ".join(lignes[1:]), T("la liste montre les deux objets effaces"), lignes)
    y0 = (await pg.evaluate("window.__v.getWalk().pos"))[1]
    await pg.evaluate("window.__v.teleportTo([" + str(x) + ", 0, 12], 0)")   # 1.15.196 : loin des objets, puis S'approcher depuis la liste
    await pg.wait_for_timeout(300)
    await pg.click(f"#delPanel button[data-act='gotolist'][data-ref*='{nom}_derriere']")
    await pg.wait_for_timeout(400)
    w = await pg.evaluate("window.__v.getWalk().pos")
    dd = ((w[0] - derriere[0]) ** 2 + (w[2] - derriere[2]) ** 2) ** 0.5
    rapport(1.8 < dd < 2.6 and abs(w[1] - y0) < 0.2, T("S'approcher depuis la liste : l'avatar est au sol devant l'objet efface"), (w, dd))
    rapport(await pg.evaluate("!!document.getElementById('delPanel')"), T("la liste reste ouverte apres S'approcher"))
    await pg.evaluate("window.__v.teleportTo([" + str(x) + ", 0, 3], 0)")   # retour au point de depart pour viser la caisse de devant
    await pg.wait_for_timeout(300)
    await pg.click("#delPanel button[data-act='restorelist']")
    await pg.wait_for_timeout(300)
    bt = await pg.evaluate("document.getElementById('delBtn').textContent")
    n = len(await pg.evaluate("window.__v.deletedList()"))
    rapport(n == 1 and "1" in bt, T("Restaurer d'une ligne : un seul objet reste efface"), (n, bt))
    await pg.click("#delPanel button[data-act='restoreall']")
    await pg.wait_for_timeout(300)
    rapport(await pg.evaluate("document.getElementById('delBtn').hidden") and await pg.evaluate("!document.getElementById('delPanel')"), T("Tout restaurer : plus d'effaces, bouton et liste disparus"))
    b = await cliquer(pg, visee)
    rapport(b["vis"] and (nom + "_devant") in b["txt"] and "delete" in b["acts"] and "export" in b["acts"], T("apres restauration : la caisse de devant est pointee avec son menu complet"), b)
    await pg.close()


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir()
    region_glb(tmp / "region.glb")
    out = site / "region.html"
    r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "region.glb"), "-o", str(out), "--no-sea", *vend], capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    if r.returncode:
        sys.exit(f"[ECHEC] generation\n{r.stdout}{r.stderr}")
    out.write_text(out.read_text(encoding="utf-8").replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    proc, port = serveur(site)
    errs = []
    try:
        async with async_playwright() as p:
            kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
            for nom, x in (("plat", -10), ("groupe", 10)):
                await forme(br, f"http://127.0.0.1:{port}/region.html", errs, nom, x)
            await br.close()
    finally:
        proc.kill()
    rapport(not errs, "aucune erreur JavaScript", errs)
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


asyncio.run(main())
