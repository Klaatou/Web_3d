#!/usr/bin/env python3
"""Touche U (1.15.16) : prendre un objet de la region, le porter devant soi, le poser (Chromium sans tete).

Region de test : un sol de 60 x 60 m, une caisse de 1 x 3 x 1 m (pivot au milieu, pas au pied), un mur de 120 m.
Verifie, en page exportee (GLB unique) :
 - U hors promenade : rien ;
 - U vers un objet a plus de 6 m : rien a prendre (message), rien n'est pris ;
 - U vers un objet de plus de 100 m (le mur) : refuse (message) ;
 - U vers la caisse a 3,5 m : prise (message), nom retrouve ;
 - l'objet ne bouge pas a la prise (lot 1.15.18), puis suit l'avatar en gardant sa place par rapport a lui (distance et direction), pose sur le sol (le pied de la caisse reste au niveau du sol) ;
 - U la pose ; la grille de collision suit : la caisse est solide a sa nouvelle place (on monte dessus) et plus a l'ancienne ;
 - quitter la promenade avec un objet en main le pose ;
 - la molette tourne l'objet porte (15 degres par cran, cumul pour un petit defilement), autour de son centre (pivot decale : le centre reste devant l'avatar), sans zoom ;
   l'orientation reste apres la pose ; la molette ne tourne rien quand rien n'est porte (lot 1.15.17) ;
 - meme chose avec --merge-static (la fusion est defaite pendant le port, refaite apres la pose, l'objet reste solide) ;
 - (1.15.28) vol en U : Page Haut fait monter l'objet porte (nez en haut), Page Bas le fait descendre (nez en bas), jusqu'au sol il se pose, nez droit ;
 - aucune erreur JavaScript.

Non teste ici : mode tuiles (tests/tuiles_objet.py), Windows, Edge.
Prerequis : pip install playwright pillow ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/prendre_objet.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, json, math, os, pathlib, socket, struct, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_prendre_"))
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
        nodes.append({"mesh": len(meshes) - 1, "name": nom, "translation": list(tr)})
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
    ecrire_glb(path, [("sol", (0, 0, 0), sol, [0, 2, 1, 0, 3, 2]),
                      ("caisse", (4, 1.5, 0), *boite(0.5, 1.5, 0.5)),
                      ("mur", (0, 1.5, -20), *boite(60, 1.5, 0.25)),
                      ("poteau", (-6, 1.5, 0), *decale(boite(1, 1.5, 0.5), 1))])   # le pivot est a 1 m du centre : la rotation doit tourner autour du centre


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


POS = "(n => { const o = window.__v.scene.getObjectByName(n); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return [e[12], e[13], e[14]]; })"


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


async def scenario(br, url, errs, titre, fusion):
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{titre}] {s}"
    # hors promenade : rien
    await pg.keyboard.press("KeyU"); await pg.wait_for_timeout(200)
    rapport(await pg.evaluate("window.__v.carrying") is None and not await toast(pg), T("U hors promenade : rien ne se passe"), await toast(pg))
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    c0 = await pos(pg, "caisse"); base = c0[1] - 1.5
    rapport(await pg.evaluate("window.__v.mergeStats() !== null") == fusion, T("fusion des elements " + ("active" if fusion else "inactive") + " au depart"))
    # trop loin
    await aller(pg, c0[0], base, c0[2] + 10)
    await pg.keyboard.press("KeyU")
    rapport(await toast_contient(pg, "Rien à prendre") and await pg.evaluate("window.__v.carrying") is None, T("caisse a 10 m : « Rien a prendre », rien en main"), await toast(pg))
    # trop grand
    m0 = await pos(pg, "mur")
    await aller(pg, m0[0], base, m0[2] + 4)
    await pg.keyboard.press("KeyU")
    rapport(await toast_contient(pg, "trop grand") and await pg.evaluate("window.__v.carrying") is None, T("mur de 120 m : « trop grand », rien en main"), await toast(pg))
    rapport(await pg.evaluate("window.__v.mergeStats() !== null") == fusion, T("apres le refus la fusion est dans son etat d'origine"))
    # prendre
    pt = await aller(pg, c0[0], base, c0[2] + 4)
    await pg.keyboard.press("KeyU")
    rapport(await toast_contient(pg, "Objet pris") and await pg.evaluate("window.__v.carrying") == "caisse", T("caisse a 3,5 m : prise, nom retrouve"), (await toast(pg), await pg.evaluate("window.__v.carrying")))
    rapport(await pg.evaluate("window.__v.mergeStats()") is None, T("pendant le port la fusion est defaite"))
    await pg.wait_for_timeout(300)
    cj = await pos(pg, "caisse")
    rapport(max(abs(cj[k] - c0[k]) for k in range(3)) < 0.05, T("a la prise la caisse ne bouge pas (pas de saut)"), (cj, c0))
    p = await aller(pg, c0[0], base + 5, c0[2])
    rapport(abs(p[1] - base) < 0.1, T("pendant le port, l'ancienne place n'est plus solide (pas de mur fantome)"), p[1] - base)
    # porter : suit l'avatar en gardant sa place relative, pied au niveau du sol
    p = await aller(pg, c0[0] + 10, base, c0[2] + 4)
    try:
        await pg.wait_for_function(f"{POS}('caisse')[0] > {c0[0] + 9}", timeout=6000)
    except Exception:
        pass
    c1 = await pos(pg, "caisse")
    rapport(abs((c1[0] - p[0]) - (c0[0] - pt[0])) < 0.2 and abs((c1[2] - p[2]) - (c0[2] - pt[2])) < 0.2, T("la caisse suit l'avatar en gardant sa place relative (4 m devant)"), (c1, p, c0, pt))
    rapport(abs((c1[1] - 1.5) - base) < 0.05, T("le pied de la caisse reste au niveau du sol"), (c1[1] - 1.5, base))
    # poser
    await pg.keyboard.press("KeyU")
    rapport(await toast_contient(pg, "posé") and await pg.evaluate("window.__v.carrying") is None, T("U la pose (message, plus rien en main)"), await toast(pg))
    c2 = await pos(pg, "caisse")
    rapport(abs(c2[0] - c1[0]) < 0.01 and abs(c2[2] - c1[2]) < 0.01, T("posee la ou elle etait portee"), (c1, c2))
    rapport(await pg.evaluate("window.__v.mergeStats() !== null") == fusion, T("apres la pose la fusion est dans son etat d'origine"))
    # collision : solide a la nouvelle place, plus a l'ancienne
    p = await aller(pg, c2[0], base + 5, c2[2])
    rapport(abs(p[1] - (base + 3)) < 0.1, T("la caisse est solide a sa nouvelle place (on monte dessus)"), p[1] - base)
    p = await aller(pg, c0[0], base + 5, c0[2])
    rapport(abs(p[1] - base) < 0.1, T("la caisse n'est plus solide a l'ancienne place"), p[1] - base)
    # reprendre puis quitter la promenade : l'objet est pose
    await aller(pg, c2[0], base, c2[2] + 4)
    await pg.keyboard.press("KeyU")
    rapport(await pg.evaluate("window.__v.carrying") == "caisse", T("reprise de la caisse a sa nouvelle place"))
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("!window.__v.walking", timeout=10000)
    rapport(await pg.evaluate("window.__v.carrying") is None, T("quitter la promenade pose l'objet"))
    rapport(await pg.evaluate("window.__v.mergeStats() !== null") == fusion, T("apres la sortie de promenade la fusion est dans son etat d'origine"))
    await pg.close()


CEN = "(n => { const o = window.__v.scene.getObjectByName(n); o.updateWorldMatrix(true, false); o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld); return [(b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2, (b.min.z + b.max.z) / 2]; })"
YAW = "(n => { const o = window.__v.scene.getObjectByName(n); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return Math.atan2(e[8], e[0]) * 180 / Math.PI; })"


async def attendre(pg, expr, delai=6000):
    try:
        await pg.wait_for_function(expr, timeout=delai); return True
    except Exception:
        return False


async def rotation(br, url, errs, titre):
    """molette : tourne l'objet porte autour de son centre (lot 1.15.17)"""
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{titre}] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    c = await pg.evaluate(f"{CEN}('poteau')"); base = c[1] - 1.5
    p = await aller(pg, c[0], base, c[2] + 4)
    await pg.mouse.move(450, 300)
    await pg.keyboard.press("KeyU")
    ok = await attendre(pg, f"window.__v.carrying === 'poteau' && Math.abs({CEN}('poteau')[2] - {c[2]}) < 0.1")
    rapport(ok, T("poteau pris, son centre n'a pas bouge"), await pg.evaluate(f"{CEN}('poteau')"))
    for _ in range(3):
        await pg.mouse.wheel(0, -100)
    ok = await attendre(pg, f"Math.abs({YAW}('poteau') + 45) < 0.5")
    rapport(ok, T("3 crans de molette vers l'avant : l'objet a tourne de 45 degres vers la droite"), await pg.evaluate(f"{YAW}('poteau')"))
    cen = await pg.evaluate(f"{CEN}('poteau')")
    rapport(abs(cen[0] - c[0]) < 0.1 and abs(cen[2] - c[2]) < 0.1, T("pendant la rotation le centre reste en place (pivot decale)"), (cen, c))
    for _ in range(3):
        await pg.mouse.wheel(0, 100)
    ok = await attendre(pg, f"Math.abs({YAW}('poteau')) < 0.5")
    rapport(ok, T("3 crans dans l'autre sens : retour a l'orientation de depart"), await pg.evaluate(f"{YAW}('poteau')"))
    for _ in range(3):
        await pg.mouse.wheel(0, 30)
    await pg.wait_for_timeout(300)
    rapport(abs(await pg.evaluate(f"{YAW}('poteau')")) < 0.5, T("un petit defilement (90 px) ne tourne pas encore l'objet"))
    await pg.mouse.wheel(0, 30)
    ok = await attendre(pg, f"Math.abs({YAW}('poteau') - 15) < 0.5")
    rapport(ok, T("le defilement cumule (120 px) fait un pas de 15 degres dans le sens de la molette"), await pg.evaluate(f"{YAW}('poteau')"))
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === null"), T("U pose l'objet"))
    await pg.mouse.wheel(0, 100); await pg.wait_for_timeout(300)
    rapport(abs(await pg.evaluate(f"{YAW}('poteau')") - 15) < 0.5, T("l'orientation reste apres la pose, et la molette ne tourne plus rien"), await pg.evaluate(f"{YAW}('poteau')"))
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === 'poteau'"), T("reprise du poteau"))
    await pg.mouse.wheel(0, -100)
    ok = await attendre(pg, f"Math.abs({YAW}('poteau')) < 0.5")
    rapport(ok, T("la rotation repart de l'orientation actuelle (15 - 15 = 0)"), await pg.evaluate(f"{YAW}('poteau')"))
    await pg.close()



async def vol(br, url, errs, titre):
    """1.15.28 : vol en U : monter (nez en haut), descendre (nez en bas), se poser (nez droit)"""
    pitch_js = "(n => { const o = window.__v.scene.getObjectByName(n); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return Math.atan2(e[6], e[5]) * 180 / Math.PI; })"
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{titre}] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    c0 = await pos(pg, "caisse"); base = c0[1] - 1.5
    await aller(pg, c0[0], base, c0[2] + 4)
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === 'caisse'"), T("U : caisse prise pour le vol"))
    await pg.keyboard.press("Home")
    rapport(await attendre(pg, "window.__v.getWalk().flying === true"), T("Home : l'avatar vole"), await pg.evaluate("window.__v.getWalk().flying"))
    # 1.15.118 : tangage et position lus touche ENCORE enfoncee : des qu'elle est relachee, le nez revient a plat (src/core.js, pitchT = 0,
    # constante de temps 1/8 s) ; une image lente en rendu logiciel entre le relachement et la mesure donnait -10 degres (CI #213).
    # Descente de 0,6 s et non 1 s : 1 s de descente apres 1 s de montee pouvait poser la caisse avant la mesure (meme raison qu'en 1.15.40 pour conduire_objet).
    await pg.keyboard.down("PageUp"); await pg.wait_for_timeout(1000)
    c1 = await pos(pg, "caisse")
    p1 = await pg.evaluate(f"{pitch_js}('caisse')")
    await pg.keyboard.up("PageUp")
    rapport(c1[1] - c0[1] > 1.0, T("Page Haut en vol U : la caisse monte"), (c0[1], c1[1]))
    rapport(p1 > 15, T("en montee le nez est en haut (tangage > 15 degres)"), p1)
    await pg.keyboard.down("PageDown"); await pg.wait_for_timeout(600)
    c2 = await pos(pg, "caisse")
    p2 = await pg.evaluate(f"{pitch_js}('caisse')")
    await pg.keyboard.up("PageDown")
    rapport(c2[1] < c1[1] - 0.5, T("Page Bas en vol U : la caisse descend"), (c1[1], c2[1]))
    rapport(p2 < -15, T("en descente le nez est en bas (tangage < -15 degres)"), p2)
    await pg.keyboard.down("PageDown")
    ok = await attendre(pg, "window.__v.getWalk().flying === false", 6000)
    await pg.keyboard.up("PageDown")
    rapport(ok, T("Page Bas jusqu'au sol : l'avatar atterrit"), await pg.evaluate("window.__v.getWalk().flying"))
    c3 = await pos(pg, "caisse")
    rapport(abs((c3[1] - 1.5) - base) < 0.2, T("apres l'atterrissage la caisse est posee au sol"), (c3[1] - 1.5, base))
    okp = await attendre(pg, f"Math.abs({pitch_js}('caisse')) < 3", 2000)
    p3 = await pg.evaluate(f"{pitch_js}('caisse')")
    rapport(okp, T("apres l'atterrissage le nez est droit (tangage ~ 0, retour en douceur)"), p3)
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === null"), T("U pose la caisse apres le vol"))
    await pg.close()


async def troisieme(br, url, errs, titre):
    """1.15.114 : a la troisieme personne, l'objet porte garde sa place devant la camera quand l'avatar recule ou se decale (il se tourne vers sa
    direction de marche) ; il tourne autour de l'avatar avec la camera (fleches gauche / droite)"""
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{titre}] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    await pg.evaluate("window.__v.setView('tps')")
    c0 = await pos(pg, "caisse"); base = c0[1] - 1.5
    await aller(pg, c0[0], base, c0[2] + 4)
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === 'caisse'"), T("troisieme personne : caisse prise"))

    async def rel():
        c = await pos(pg, "caisse"); w = await pg.evaluate("window.__v.getWalk()")
        return c[0] - w["pos"][0], c[2] - w["pos"][2], w

    r0x, r0z, _ = await rel()
    for touche, ms, nom in (("ArrowDown", 800, "recul (fleche bas)"), ("KeyA", 700, "pas de cote (A)")):
        await pg.keyboard.down(touche); await pg.wait_for_timeout(ms); await pg.keyboard.up(touche); await pg.wait_for_timeout(400)
        rx, rz, w = await rel()
        rapport(abs(rx - r0x) < 0.3 and abs(rz - r0z) < 0.3, T(f"{nom} : la caisse reste devant la camera, a la meme place par rapport a l'avatar"), ((round(rx, 2), round(rz, 2)), (round(r0x, 2), round(r0z, 2)), round(w["yaw"], 2)))
    await pg.keyboard.down("ArrowLeft"); await pg.wait_for_timeout(500); await pg.keyboard.up("ArrowLeft"); await pg.wait_for_timeout(400)
    rx, rz, w = await rel()
    d0, d1 = math.hypot(r0x, r0z), math.hypot(rx, rz)
    fx, fz = -math.sin(w["camYaw"]), -math.cos(w["camYaw"])
    rapport(abs(d1 - d0) < 0.3 and (rx * fx + rz * fz) / max(d1, 1e-6) > 0.97, T("fleche gauche : la caisse tourne avec la camera, toujours devant elle"), ((round(rx, 2), round(rz, 2)), round(w["camYaw"], 2)))
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === null"), T("U pose la caisse"))
    await pg.close()


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir()
    region_glb(tmp / "region.glb")
    for nom, extra in (("sans.html", []), ("fusion.html", ["--merge-static"])):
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
            await scenario(br, f"http://127.0.0.1:{port}/sans.html", errs, "sans fusion", False)
            await scenario(br, f"http://127.0.0.1:{port}/fusion.html", errs, "avec fusion", True)
            await rotation(br, f"http://127.0.0.1:{port}/sans.html", errs, "rotation sans fusion")
            await rotation(br, f"http://127.0.0.1:{port}/fusion.html", errs, "rotation avec fusion")
            await vol(br, f"http://127.0.0.1:{port}/sans.html", errs, "vol sans fusion")
            await vol(br, f"http://127.0.0.1:{port}/fusion.html", errs, "vol avec fusion")
            await troisieme(br, f"http://127.0.0.1:{port}/sans.html", errs, "troisieme personne sans fusion")
            await troisieme(br, f"http://127.0.0.1:{port}/fusion.html", errs, "troisieme personne avec fusion")
            await br.close()
    finally:
        proc.kill()
    rapport(not errs, "aucune erreur JavaScript", errs)
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


asyncio.run(main())
