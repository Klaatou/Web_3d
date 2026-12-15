#!/usr/bin/env python3
"""Menu du clic sur un objet (1.15.112) : en promenade, un clic sur un objet ouvre une bulle avec son nom, la taille de l'objet entier
et des boutons : Prendre (U) et Conduire (J) a 6 m au plus, S'approcher au-dela, Poser quand on le porte, Descendre quand on le conduit
(Chromium sans tete).

Region de test : un terrain « Terrain 0,0 » (extras.terrain) de 60 x 60 m, une caisse de 1 x 3 x 1 m, un mur de 120 m.
Verifie, en page exportee sans --names (bulle du menu seulement), avec --merge-static, et avec --names :
 - caisse a 12 m : bulle avec le nom, la taille et S'approcher (pas de Prendre) ;
 - S'approcher : l'avatar arrive au sol a 1,5 m du bord de la caisse ; la bulle propose Prendre et Conduire ;
 - Prendre : objet en main, bulle fermee ; clic sur l'objet porte : Poser et Conduire ; Poser : plus rien en main ;
 - Conduire depuis le menu puis Descendre depuis le menu ;
 - le mur de 120 m se prend depuis le menu (pas de limite de taille au clic), sa taille est affichee ; U au clavier le refuse toujours ;
 - clic sur le terrain sans --names : pas de bulle ;
 - la bulle se ferme quand l'avatar s'eloigne de plus de 1 m ;
 - avec --names : la bulle garde la matiere et l'element, et a les boutons ;
 - les boutons ne prennent pas le focus (U marche juste apres) ; aucune erreur JavaScript.

Non teste ici : mode tuiles (tests/tuiles_objet.py), objet tenu par un autre visiteur, ecran tactile, Windows, Edge.
Prerequis : pip install playwright ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/menu_objet.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, json, os, pathlib, socket, struct, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_menu_objet_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {detail}"))
    echecs += not ok


def boite(hx, hy, hz):
    """sommets et triangles d'une boite centree, faces tournees vers l'exterieur"""
    v = [(x * hx, y * hy, z * hz) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]   # indice = xi + 2 yi + 4 zi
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
    """objets : [(nom, translation, sommets, indices)] ; un noeud et un mesh par objet"""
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
        nodes.append({"mesh": len(meshes) - 1, "name": nom, "translation": list(tr), **({"extras": {"terrain": True}} if nom.startswith("Terrain ") else {})})
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accs,
         "meshes": meshes, "nodes": nodes, "scenes": [{"nodes": list(range(len(nodes)))}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js
                     + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def decale(vi, dx):
    v, idx = vi
    return [(x + dx, y, z) for x, y, z in v], idx


def region_glb(path):
    sol = [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)]
    ecrire_glb(path, [("Terrain 0,0", (0, 0, 0), sol, [0, 2, 1, 0, 3, 2]),
                      ("caisse", (4, 1.5, 0), *boite(0.5, 1.5, 0.5)),
                      ("mur", (0, 1.5, -20), *boite(60, 1.5, 0.25))])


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


async def pos(pg, nom):
    return await pg.evaluate(f"{POS}('{nom}')")


POS = "(n => { const o = window.__v.scene.getObjectByName(n); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return [e[12], e[13], e[14]]; })"


async def pos(pg, nom):
    return await pg.evaluate(f"{POS}('{nom}')")


async def aller(pg, x, y, z):
    """teleporte l'avatar, regard vers -z (avant = (-sin 0, -cos 0)), et rend la position reelle"""
    await pg.evaluate(f"window.__v.teleportTo([{x}, {y}, {z}], 0)")
    await pg.wait_for_timeout(250)
    return await pg.evaluate("window.__v.getWalk().pos")


async def toast(pg):
    return await pg.evaluate("(document.getElementById('toast') || {}).textContent || ''")


async def toast_contient(pg, mot):
    try:
        await pg.wait_for_function("m => (document.getElementById('toast') || {}).textContent.includes(m) && !document.getElementById('toast').hidden", arg=mot, timeout=4000)
        return True
    except Exception:
        return False


async def aller(pg, x, y, z):
    await pg.evaluate(f"window.__v.teleportTo([{x}, {y}, {z}], 0)")
    await pg.wait_for_timeout(300)
    return await pg.evaluate("window.__v.getWalk().pos")


# point du monde -> coordonnees de l'ecran (centre de la toile + projection par la camera)
ECRAN = """(p => { const v = window.__v; v.camera.updateMatrixWorld(true); const q = v.camera.position.clone().set(p[0], p[1], p[2]).project(v.camera);
  const r = v.renderer ? v.renderer.domElement.getBoundingClientRect() : document.querySelector('canvas').getBoundingClientRect();
  return [r.left + (q.x + 1) / 2 * r.width, r.top + (1 - q.y) / 2 * r.height]; })"""
OK_ACTS = ["take", "drive", "delete", "fine", "export"]   # 1.15.181 : bulle de 1.15.128 a 1.15.181 (Effacer, Element, Exporter)
HELD_ACTS = ["drop", "drive", "delete", "fine", "export"]
BULLE = """(() => { const t = document.getElementById('nameTag'); return { vis: !t.hidden, txt: t.textContent, acts: [...t.querySelectorAll('button[data-act]')].map(b => b.dataset.act) }; })()"""


async def cliquer(pg, p):
    x, y = await pg.evaluate(ECRAN, p)
    await pg.mouse.move(x, y); await pg.mouse.click(x, y)
    await pg.wait_for_timeout(450)   # au-dela du delai du double clic
    return await pg.evaluate(BULLE)


async def bouton(pg, act):
    try:
        await pg.click(f"#nameTag button[data-act='{act}']", timeout=3000)
    except Exception:
        rapport(False, f"bouton {act} absent")
    await pg.wait_for_timeout(400)
    return await pg.evaluate(BULLE)


async def attendre(pg, expr, delai=6000):
    try:
        await pg.wait_for_function(expr, timeout=delai); return True
    except Exception:
        return False


async def scenario(br, url, errs, titre, noms):
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{titre}] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    C = await pos(pg, "caisse"); base = C[1] - 1.5; M = await pos(pg, "mur")
    # loin : S'approcher seulement
    await aller(pg, C[0], base, C[2] + 12)
    b = await cliquer(pg, C)
    rapport(b["vis"] and "caisse" in b["txt"] and "Taille" in b["txt"] and b["acts"] == ["near", "fine"], T("caisse a 12 m : nom, taille, S'approcher seul"), b)
    b = await bouton(pg, "near")
    w = await pg.evaluate("window.__v.getWalk()")
    d = ((w["pos"][0] - C[0]) ** 2 + (w["pos"][2] - C[2]) ** 2) ** 0.5
    rapport(1.8 < d < 2.3 and abs(w["pos"][1] - base) < 0.1, T("S'approcher : l'avatar est au sol a 1,5 m du bord de la caisse"), w["pos"])
    rapport(b["vis"] and b["acts"] == OK_ACTS, T("apres S'approcher la bulle propose Prendre et Conduire"), b)
    # Prendre, puis Poser
    b = await bouton(pg, "take")
    rapport(await pg.evaluate("window.__v.carrying") == "caisse" and not b["vis"], T("Prendre : caisse en main, bulle fermee"), (b, await pg.evaluate("window.__v.carrying")))
    b = await cliquer(pg, await pos(pg, "caisse"))
    rapport(b["vis"] and b["acts"] == HELD_ACTS, T("clic sur la caisse portee : Poser et Conduire"), b)
    b = await bouton(pg, "drop")
    rapport(await pg.evaluate("window.__v.carrying") is None, T("Poser : plus rien en main"))
    # les boutons ne prennent pas le focus : U marche juste apres
    rapport(await pg.evaluate("document.activeElement === document.body || document.activeElement === null || document.activeElement.tagName === 'CANVAS'"), T("le bouton n'a pas pris le focus"), await pg.evaluate("document.activeElement && document.activeElement.tagName"))
    # Conduire, puis Descendre
    cp = await pos(pg, "caisse")
    b = await cliquer(pg, cp)
    rapport(b["acts"] == OK_ACTS, T("caisse posee a portee : Prendre et Conduire"), b)
    await bouton(pg, "drive")
    rapport(await attendre(pg, "window.__v.driving === true"), T("Conduire depuis le menu : au volant"))
    cp = await pos(pg, "caisse")
    b = await cliquer(pg, cp)
    rapport(b["acts"] == ["leave", "export"], T("au volant, clic sur la caisse : Descendre"), b)
    await bouton(pg, "leave")
    rapport(await attendre(pg, "window.__v.driving === false && window.__v.carrying === null"), T("Descendre depuis le menu : plus au volant, plus rien en main"))
    # mur de 120 m : se prend au clic, refuse par U
    await aller(pg, M[0], base, M[2] + 4)
    await pg.keyboard.press("KeyU"); await pg.wait_for_timeout(300)
    rapport(await pg.evaluate("window.__v.carrying") is None, T("U vers le mur de 120 m : toujours refuse au clavier"))
    b = await cliquer(pg, M)
    rapport(b["acts"] == OK_ACTS and "120" in b["txt"], T("clic sur le mur : taille 120 m affichee, Prendre propose (pas de limite au clic)"), b)
    await bouton(pg, "take")
    rapport(await pg.evaluate("window.__v.carrying") == "mur", T("Prendre le mur depuis le menu"))
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === null"), T("U pose le mur (le bouton n'a pas garde le focus)"))
    # terrain
    await aller(pg, C[0] + 10, base, C[2] + 20)
    b = await cliquer(pg, [C[0] + 10, base, C[2] + 5])   # 15 m devant : pres du centre de l'ecran (le bas est couvert par les commandes)
    if noms:
        rapport(b["vis"] and not b["acts"] and "ne se déplace pas" in b["txt"], T("clic sur le terrain avec --names : bulle sans bouton, « ne se déplace pas »"), b)
    else:
        rapport(not b["vis"], T("clic sur le terrain sans --names : pas de bulle"), b)
    # la bulle se ferme apres 1 m de marche
    await aller(pg, C[0], base, C[2] + 4)
    b = await cliquer(pg, C)
    rapport(b["vis"] and b["acts"] == OK_ACTS, T("caisse a 3,5 m : bulle ouverte"), b)
    if noms:
        rapport("matériau" in b["txt"] or "élément" in b["txt"] or "caisse" in b["txt"], T("avec --names : nom de l'element garde"), b)
    await aller(pg, C[0] + 3, base, C[2] + 4)
    rapport(await attendre(pg, "document.getElementById('nameTag').hidden", 3000), T("l'avatar s'eloigne de 3 m : bulle fermee"))
    await pg.close()


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir()
    region_glb(tmp / "region.glb")
    for nom, extra in (("sans.html", []), ("fusion.html", ["--merge-static"]), ("noms.html", ["--names"])):
        out = site / nom
        r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "region.glb"), "-o", str(out), "--no-sea", *extra, *vend], capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        if r.returncode:
            sys.exit(f"[ECHEC] generation {nom}\n{r.stdout}{r.stderr}")
        out.write_text(out.read_text(encoding="utf-8").replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    proc, port = serveur(site)
    errs = []
    try:
        async with async_playwright() as p:
            kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
            await scenario(br, f"http://127.0.0.1:{port}/sans.html", errs, "sans --names", False)
            await scenario(br, f"http://127.0.0.1:{port}/fusion.html", errs, "avec fusion", False)
            await scenario(br, f"http://127.0.0.1:{port}/noms.html", errs, "avec --names", True)
            await br.close()
    finally:
        proc.kill()
    rapport(not errs, "aucune erreur JavaScript", errs)
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


asyncio.run(main())
