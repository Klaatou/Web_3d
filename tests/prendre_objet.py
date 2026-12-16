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
1.15.181 : U = deplacement libre (pave) : l'objet bouge seul, sans collision ni sol, l'avatar reste sur place ; Ctrl / Precis : 1 cm et 1 degre ;
Retourner, Pivoter, camera libre, Poser ; un GLB importe s'ouvre dans le pave et peut s'enfoncer sous le sol.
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
    # 1.15.181 : deplacement libre : le pave s'ouvre, la fleche haut avance la caisse dans le regard (-z), l'avatar ne bouge pas
    rapport(await attendre(pg, PAVE_VISIBLE), T("le pave de deplacement s'ouvre a la prise"))
    w0 = await pg.evaluate("window.__v.getWalk().pos")
    await pg.keyboard.down("ArrowUp"); await pg.wait_for_timeout(1500); await pg.keyboard.up("ArrowUp"); await pg.wait_for_timeout(200)
    c1 = await pos(pg, "caisse"); w1 = await pg.evaluate("window.__v.getWalk().pos")
    rapport(c1[2] < c0[2] - 1.1 and abs(c1[0] - c0[0]) < 0.05, T("fleche haut : la caisse avance seule dans le sens du regard (plus de 1,1 m)"), (c0, c1))
    rapport(max(abs(w1[k] - w0[k]) for k in range(3)) < 0.01, T("pendant le deplacement l'avatar reste sur place"), (w0, w1))
    await pg.keyboard.down("PageDown"); await pg.wait_for_timeout(800); await pg.keyboard.up("PageDown"); await pg.wait_for_timeout(200)
    c1 = await pos(pg, "caisse")
    rapport(c1[1] - 1.5 < base - 0.4, T("Page Bas : la caisse s'enfonce sous le sol (placement libre, pas de sol)"), (c1[1] - 1.5, base))
    # poser
    await pg.keyboard.press("KeyU")
    rapport(await toast_contient(pg, "posé") and await pg.evaluate("window.__v.carrying") is None, T("U la pose (message, plus rien en main)"), await toast(pg))
    rapport(await attendre(pg, "document.getElementById('movePad').hidden"), T("apres la pose le pave se ferme"))
    c2 = await pos(pg, "caisse")
    rapport(max(abs(c2[k] - c1[k]) for k in range(3)) < 0.01, T("posee la ou elle etait deplacee"), (c1, c2))
    rapport(await pg.evaluate("window.__v.mergeStats() !== null") == fusion, T("apres la pose la fusion est dans son etat d'origine"))
    # collision : solide a la nouvelle place (enfoncee : le dessus est plus bas), plus a l'ancienne
    p = await aller(pg, c2[0], base + 5, c2[2])
    rapport(abs(p[1] - (c2[1] + 1.5)) < 0.1, T("la caisse est solide a sa nouvelle place (on monte dessus)"), (p[1], c2[1] + 1.5))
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
ROLL = "(() => { const o = window.__v.scene.getObjectByName('poteau'); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return Math.asin(Math.max(-1, Math.min(1, e[4]))) * 180 / Math.PI; })()"   # 1.15.183 : roulis : axe y de l'objet vers +x (droite) positif
TILT = "(() => { const o = window.__v.scene.getObjectByName('poteau'); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return Math.asin(Math.max(-1, Math.min(1, e[6]))) * 180 / Math.PI; })()"   # 1.15.182 : bascule : axe y de l'objet vers +z (arriere) positif
YAW = "(n => { const o = window.__v.scene.getObjectByName(n); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return Math.atan2(e[8], e[0]) * 180 / Math.PI; })"


PAVE_VISIBLE = "!document.getElementById('movePad').hidden"
BTN = "(a => { const b = document.querySelector('#movePad button[data-act=\"' + a + '\"]'); const r = b.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })"


async def clic_pave(pg, act):
    x, y = await pg.evaluate(f"{BTN}('{act}')")
    await pg.mouse.click(x, y); await pg.wait_for_timeout(150)


async def attendre(pg, expr, delai=6000):
    try:
        await pg.wait_for_function(expr, timeout=delai); return True
    except Exception:
        return False


async def rotation(br, url, errs, titre):
    """1.15.182 : la molette reste a la camera ; tourner = boutons du pave, autour du centre (pivot decale) ; l'orientation reste apres la pose"""
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{titre}] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    c = await pg.evaluate(f"{CEN}('poteau')"); base = c[1] - 1.5
    p = await aller(pg, c[0], base, c[2] + 4)
    await pg.mouse.move(450, 300)
    await pg.keyboard.press("KeyU")
    ok = await attendre(pg, f"window.__v.carrying === 'poteau' && Math.abs({CEN}('poteau')[2] - {c[2]}) < 0.1")
    rapport(ok and await attendre(pg, PAVE_VISIBLE), T("poteau pris, son centre n'a pas bouge, pave ouvert"), await pg.evaluate(f"{CEN}('poteau')"))
    for _ in range(3):
        await pg.mouse.wheel(0, -100)
    await pg.wait_for_timeout(300)
    rapport(abs(await pg.evaluate(f"{YAW}('poteau')")) < 0.5, T("la molette ne tourne plus l'objet (elle reste a la camera)"), await pg.evaluate(f"{YAW}('poteau')"))
    for _ in range(3):
        await clic_pave(pg, "turnr")
    ok = await attendre(pg, f"Math.abs({YAW}('poteau') + 45) < 0.5")
    rapport(ok, T("3 clics sur tourner a droite : 45 degres vers la droite"), await pg.evaluate(f"{YAW}('poteau')"))
    cen = await pg.evaluate(f"{CEN}('poteau')")
    rapport(abs(cen[0] - c[0]) < 0.1 and abs(cen[2] - c[2]) < 0.1, T("pendant la rotation le centre reste en place (pivot decale)"), (cen, c))
    for _ in range(2):
        await clic_pave(pg, "turnl")
    ok = await attendre(pg, f"Math.abs({YAW}('poteau') + 15) < 0.5")
    rapport(ok, T("2 clics sur tourner a gauche : -15 degres"), await pg.evaluate(f"{YAW}('poteau')"))
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === null"), T("U pose l'objet"))
    rapport(abs(await pg.evaluate(f"{YAW}('poteau')") + 15) < 0.5, T("l'orientation reste apres la pose"), await pg.evaluate(f"{YAW}('poteau')"))
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === 'poteau'") and await attendre(pg, PAVE_VISIBLE), T("reprise du poteau, pave ouvert"))
    await clic_pave(pg, "turnl")
    ok = await attendre(pg, f"Math.abs({YAW}('poteau')) < 0.5")
    rapport(ok, T("la rotation repart de l'orientation actuelle (-15 + 15 = 0)"), await pg.evaluate(f"{YAW}('poteau')"))
    await pg.close()



async def precis(br, url, errs, titre):
    """1.15.181 : Precis (bouton du pave) et Ctrl : 1 cm par appui, 1 degre par cran ; boutons du pave : tourner, monter, retourner, pivoter, camera libre, poser"""
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{titre}] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    c = await pg.evaluate(f"{CEN}('poteau')"); base = c[1] - 1.5
    await aller(pg, c[0], base, c[2] + 4)
    await pg.mouse.move(450, 300)
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === 'poteau'") and await attendre(pg, PAVE_VISIBLE), T("poteau pris, pave ouvert"))
    await clic_pave(pg, "precis")
    rapport(await pg.evaluate("window.__v.movePrecise") is True, T("bouton Precis : allume"))
    for _ in range(3):
        await pg.keyboard.press("ArrowUp")
    await pg.wait_for_timeout(200)
    c1 = await pg.evaluate(f"{CEN}('poteau')")
    rapport(abs((c[2] - c1[2]) - 0.03) < 0.002 and abs(c1[0] - c[0]) < 0.002, T("Precis : 3 appuis sur la fleche haut = 3 cm vers l'avant"), (c, c1))
    for _ in range(2):
        await pg.keyboard.press("PageDown")
    await pg.wait_for_timeout(200)
    c2 = await pg.evaluate(f"{CEN}('poteau')")
    rapport(abs((c1[1] - c2[1]) - 0.02) < 0.002, T("Precis : 2 appuis sur Page Bas = 2 cm plus bas"), (c1, c2))
    for _ in range(3):
        await clic_pave(pg, "turnr")
    ok = await attendre(pg, f"Math.abs({YAW}('poteau') + 3) < 0.3")
    rapport(ok, T("Precis : 3 clics sur tourner a droite = 3 degres"), await pg.evaluate(f"{YAW}('poteau')"))
    await clic_pave(pg, "turnl")
    ok = await attendre(pg, f"Math.abs({YAW}('poteau') + 2) < 0.3")
    rapport(ok, T("Precis : bouton tourner a gauche = 1 degre"), await pg.evaluate(f"{YAW}('poteau')"))
    # 1.15.182 : basculer (axe droite de la camera) : 1 degre en precis, 15 hors precis ; vers l'avant le haut s'eloigne de la camera (-z)
    for _ in range(2):
        await clic_pave(pg, "tiltf")
    t = await pg.evaluate(TILT)
    rapport(abs(t + 2) < 0.3, T("Precis : 2 clics sur basculer vers l'avant = 2 degres, le haut part vers l'avant"), t)
    await clic_pave(pg, "tiltb")
    rapport(abs(await pg.evaluate(TILT) + 1) < 0.3, T("Precis : basculer vers l'arriere = 1 degre"), await pg.evaluate(TILT))
    await clic_pave(pg, "tiltb")
    rapport(abs(await pg.evaluate(TILT)) < 0.3, T("Precis : retour droit"), await pg.evaluate(TILT))
    # 1.15.183 : roulis (axe avant de la camera) : a droite le haut part vers +x ; 1 degre en precis, 15 hors precis
    for _ in range(2):
        await clic_pave(pg, "rollr")
    r = await pg.evaluate(ROLL)
    rapport(abs(r - 2) < 0.3 and abs(await pg.evaluate(TILT)) < 0.3, T("Precis : 2 clics sur roulis droite = 2 degres, le haut part a droite, pas de tangage"), (r, await pg.evaluate(TILT)))
    for _ in range(2):
        await clic_pave(pg, "rolll")
    rapport(abs(await pg.evaluate(ROLL)) < 0.3, T("Precis : roulis gauche, retour droit"), await pg.evaluate(ROLL))
    await clic_pave(pg, "precis")
    rapport(await pg.evaluate("window.__v.movePrecise") is False, T("bouton Precis : eteint"))
    await clic_pave(pg, "turnr")
    ok = await attendre(pg, f"Math.abs({YAW}('poteau') + 17) < 0.3")
    rapport(ok, T("bouton tourner a droite = 15 degres"), await pg.evaluate(f"{YAW}('poteau')"))
    await clic_pave(pg, "tiltb")
    rapport(abs(await pg.evaluate(TILT) - 15) < 0.5, T("basculer vers l'arriere = 15 degres"), await pg.evaluate(TILT))
    await clic_pave(pg, "tiltf")
    rapport(abs(await pg.evaluate(TILT)) < 0.5, T("basculer vers l'avant : retour droit"), await pg.evaluate(TILT))
    c_r = await pg.evaluate(f"{CEN}('poteau')")
    await clic_pave(pg, "rolll")
    c_r2 = await pg.evaluate(f"{CEN}('poteau')")
    rapport(abs(await pg.evaluate(ROLL) + 15) < 0.5 and max(abs(c_r2[k] - c_r[k]) for k in range(3)) < 0.01, T("roulis gauche = 15 degres, centre en place"), (await pg.evaluate(ROLL), c_r, c_r2))
    await clic_pave(pg, "rollr")
    rapport(abs(await pg.evaluate(ROLL)) < 0.5, T("roulis droite : retour droit"), await pg.evaluate(ROLL))
    # Ctrl seul (Precis eteint) : 1 cm par appui, 1 degre par cran
    c3 = await pg.evaluate(f"{CEN}('poteau')")
    for _ in range(2):
        await pg.keyboard.press("Control+ArrowLeft")
    await pg.wait_for_timeout(200)
    c4 = await pg.evaluate(f"{CEN}('poteau')")
    rapport(abs((c3[0] - c4[0]) - 0.02) < 0.002 and abs(c4[2] - c3[2]) < 0.002, T("Ctrl + fleche gauche, 2 appuis = 2 cm a gauche"), (c3, c4))
    await pg.mouse.move(450, 300)
    await pg.keyboard.down("Control"); await pg.mouse.wheel(0, 100); await pg.keyboard.up("Control"); await pg.wait_for_timeout(300)
    rapport(abs(await pg.evaluate(f"{YAW}('poteau')") + 17) < 0.3, T("Ctrl + molette : ne tourne pas l'objet"), await pg.evaluate(f"{YAW}('poteau')"))
    # monter (bouton, 10 cm), retourner (tete en bas, centre en place), pivoter (+90 degres)
    c5 = await pg.evaluate(f"{CEN}('poteau')")
    await clic_pave(pg, "up"); await pg.wait_for_timeout(100)
    c6 = await pg.evaluate(f"{CEN}('poteau')")
    rapport(abs((c6[1] - c5[1]) - 0.1) < 0.005, T("bouton Monter : 10 cm"), (c5, c6))
    await clic_pave(pg, "flip")
    up = await pg.evaluate("(() => { const o = window.__v.scene.getObjectByName('poteau'); o.updateWorldMatrix(true, false); return o.matrixWorld.elements[5]; })()")
    c7 = await pg.evaluate(f"{CEN}('poteau')")
    rapport(up < -0.99 and max(abs(c7[k] - c6[k]) for k in range(3)) < 0.01, T("bouton Retourner : tete en bas, centre en place"), (up, c6, c7))
    await clic_pave(pg, "flip")
    y0 = await pg.evaluate(f"{YAW}('poteau')")
    await clic_pave(pg, "pivot")
    y1 = await pg.evaluate(f"{YAW}('poteau')")
    d = (y1 - y0 + 180) % 360 - 180
    rapport(abs(d - 90) < 0.5, T("bouton Pivoter : +90 degres"), (y0, y1))
    # camera libre : les touches bougent la camera, plus l'objet ; un second clic revient a la vue d'avant
    await clic_pave(pg, "cam")
    rapport(await pg.evaluate("window.__v.getWalk().view") == "free", T("bouton Camera libre : vue libre"))
    c8 = await pg.evaluate(f"{CEN}('poteau')")
    await pg.keyboard.down("ArrowUp"); await pg.wait_for_timeout(400); await pg.keyboard.up("ArrowUp"); await pg.wait_for_timeout(200)
    c9 = await pg.evaluate(f"{CEN}('poteau')")
    rapport(max(abs(c9[k] - c8[k]) for k in range(3)) < 0.001, T("camera libre : la fleche ne bouge plus l'objet"), (c8, c9))
    # 1.15.182 : Alt + glisser en camera libre : la camera tourne autour du centre de l'objet (distance gardee)
    k0 = await pg.evaluate("window.__v.camPos")
    await pg.evaluate("""() => { const c = window.__v.renderer.domElement;
        c.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, altKey: true })); window.dispatchEvent(new MouseEvent('mousemove', { movementX: 300, movementY: 0, altKey: true }));
        window.dispatchEvent(new MouseEvent('mouseup')); }""")
    await pg.wait_for_timeout(200)
    k1 = await pg.evaluate("window.__v.camPos")
    d0 = math.dist(k0, c9); d1 = math.dist(k1, c9)
    rapport(math.dist(k0, k1) > 0.5 and abs(d1 - d0) < 0.05, T("camera libre, Alt + glisser : la camera tourne autour de l'objet a la meme distance"), (k0, k1, round(d0, 3), round(d1, 3)))
    await clic_pave(pg, "cam")
    rapport(await pg.evaluate("window.__v.getWalk().view") == "fps", T("second clic : retour a la vue subjective"))
    # Poser (bouton) : rien en main, pave ferme, objet a sa place
    await clic_pave(pg, "drop")
    rapport(await attendre(pg, "window.__v.carrying === null") and await attendre(pg, "document.getElementById('movePad').hidden"), T("bouton Poser : pose, pave ferme"))
    c10 = await pg.evaluate(f"{CEN}('poteau')")
    rapport(max(abs(c10[k] - c9[k]) for k in range(3)) < 0.01, T("pose la ou il etait"), (c9, c10))
    await pg.close()


async def troisieme(br, url, errs, titre):
    """1.15.181 : a la troisieme personne, la fleche haut avance l'objet dans le regard de la camera ; l'avatar ne bouge pas"""
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{titre}] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    await pg.evaluate("window.__v.setView('tps')")
    c0 = await pos(pg, "caisse"); base = c0[1] - 1.5
    await aller(pg, c0[0], base, c0[2] + 4)
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === 'caisse'"), T("troisieme personne : caisse prise"))
    w0 = await pg.evaluate("window.__v.getWalk()")
    await pg.keyboard.down("ArrowUp"); await pg.wait_for_timeout(800); await pg.keyboard.up("ArrowUp"); await pg.wait_for_timeout(200)
    c1 = await pos(pg, "caisse"); w1 = await pg.evaluate("window.__v.getWalk()")
    fx, fz = -math.sin(w0["camYaw"]), -math.cos(w0["camYaw"])
    dx, dz = c1[0] - c0[0], c1[2] - c0[2]; d = math.hypot(dx, dz)
    rapport(d > 0.5 and (dx * fx + dz * fz) / d > 0.97, T("fleche haut : la caisse avance dans le regard de la camera"), ((round(dx, 2), round(dz, 2)), round(w0["camYaw"], 2)))
    rapport(max(abs(w1["pos"][k] - w0["pos"][k]) for k in range(3)) < 0.01, T("l'avatar reste sur place"), (w0["pos"], w1["pos"]))
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === null"), T("U pose la caisse"))
    await pg.close()


async def importe(br, url, errs, titre):
    """1.15.181 : un GLB importe (createur) s'ouvre dans le pave ; il peut s'enfoncer sous le sol"""
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{titre}] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    c0 = await pos(pg, "caisse"); base = c0[1] - 1.5
    await aller(pg, c0[0] - 8, base, c0[2] + 8)
    r = await pg.evaluate("""async () => { window.__CREATOR__ = true; const b = await (await fetch('oeuf.glb')).arrayBuffer(); return await window.__v.importGLBFromFile(new File([b], 'oeuf.glb')); }""")
    rapport(bool(r and r.get("ok")), T("import d'un GLB (createur)"), r)
    rapport(await attendre(pg, "window.__v.moving === true") and await attendre(pg, PAVE_VISIBLE), T("apres l'import, le pave de deplacement est ouvert sur l'objet importe"))
    await pg.keyboard.down("PageDown"); await pg.wait_for_timeout(1500); await pg.keyboard.up("PageDown"); await pg.wait_for_timeout(200)
    bas = await pg.evaluate("""(() => { let m = Infinity; window.__v.scene.traverse(o => { let q = o; while (q && !(q.userData && q.userData.imported)) q = q.parent; if (!q || !o.isMesh) return; o.updateWorldMatrix(true, false); o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld); if (b.min.y < m) m = b.min.y; }); return m; })()""")
    rapport(bas < base - 0.8, T("Page Bas : l'objet importe s'enfonce sous le sol (rien ne le bloque)"), (bas, base))
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === null") and await attendre(pg, "document.getElementById('movePad').hidden"), T("U pose l'objet importe, pave ferme"))
    # 1.15.184 : l'objet importe pose est solide (on reste dessus)
    bx = await pg.evaluate("""(() => { const b = { x0: 1e9, x1: -1e9, y1: -1e9, z0: 1e9, z1: -1e9 }; window.__v.scene.traverse(o => { let q = o; while (q && !(q.userData && q.userData.imported)) q = q.parent; if (!q || !o.isMesh) return; o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld); b.x0 = Math.min(b.x0, bb.min.x); b.x1 = Math.max(b.x1, bb.max.x); b.y1 = Math.max(b.y1, bb.max.y); b.z0 = Math.min(b.z0, bb.min.z); b.z1 = Math.max(b.z1, bb.max.z); }); return b; })()""")
    p = await aller(pg, (bx["x0"] + bx["x1"]) / 2, bx["y1"] + 3, (bx["z0"] + bx["z1"]) / 2)
    rapport(abs(p[1] - bx["y1"]) < 0.15, T("l'objet importe pose est solide (on reste dessus)"), (p[1], bx["y1"]))
    await pg.close()


async def fenetre_deplacable(br, url, errs, titre):
    """1.15.208 : la fenetre Placer se deplace par son titre, reste dans l'ecran, double-clic = retour a la place d'origine, position gardee"""
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{titre}] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    c = await pg.evaluate(f"{CEN}('poteau')"); base = c[1] - 1.5
    await aller(pg, c[0], base, c[2] + 4)
    await pg.mouse.move(450, 300)
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === 'poteau'") and await attendre(pg, PAVE_VISIBLE), T("poteau pris, fenetre ouverte"))
    R = "(() => { const r = document.getElementById('movePad').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; })()"
    r0 = await pg.evaluate(R)
    yaw0 = await pg.evaluate(f"{YAW}('poteau')")
    tx, ty = r0[0] + 30, r0[1] + 16   # le titre est la premiere ligne de la fenetre
    await pg.mouse.move(tx, ty); await pg.mouse.down(); await pg.mouse.move(tx - 250, ty + 40, steps=8); await pg.mouse.up(); await pg.wait_for_timeout(200)
    r1 = await pg.evaluate(R)
    rapport(abs((r1[0] - r0[0]) + 250) <= 2 and abs((r1[1] - r0[1]) - 40) <= 2, T("glisser le titre deplace la fenetre"), (r0, r1))
    rapport(abs(await pg.evaluate(f"{YAW}('poteau')") - yaw0) < 0.5 and await pg.evaluate("window.__v.carrying") == 'poteau', T("glisser le titre ne touche pas a l'objet"))
    await pg.mouse.move(r1[0] + 30, r1[1] + 16); await pg.mouse.down(); await pg.mouse.move(-500, -500, steps=6); await pg.mouse.up(); await pg.wait_for_timeout(200)
    r2 = await pg.evaluate(R)
    rapport(r2[0] == 0 and r2[1] == 0, T("la fenetre ne sort pas de l'ecran (haut gauche)"), r2)
    await pg.mouse.move(r2[0] + 30, r2[1] + 16); await pg.mouse.down(); await pg.mouse.move(2000, 2000, steps=6); await pg.mouse.up(); await pg.wait_for_timeout(200)
    r3 = await pg.evaluate(R)
    rapport(abs(r3[0] + r3[2] - 900) <= 1 and abs(r3[1] + r3[3] - 600) <= 1, T("la fenetre ne sort pas de l'ecran (bas droite)"), r3)
    await clic_pave(pg, "turnr")
    rapport(await attendre(pg, f"Math.abs({YAW}('poteau') - {yaw0}) > 10"), T("les boutons marchent apres le deplacement"))
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === null") and await attendre(pg, "document.getElementById('movePad').hidden"), T("U pose l'objet, fenetre fermee"))
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === 'poteau'") and await attendre(pg, PAVE_VISIBLE), T("reprise du poteau, fenetre rouverte"))
    r4 = await pg.evaluate(R)
    rapport(abs(r4[0] - r3[0]) <= 2 and abs(r4[1] - r3[1]) <= 2, T("la fenetre rouverte reste ou on l'a laissee"), (r3, r4))
    await pg.reload(); await pg.wait_for_function("window.__v && window.__v.model", timeout=60000)
    rapport(await pg.evaluate("localStorage.getItem('glb2html_movePos')") is not None, T("la position est gardee par le navigateur"))
    await pg.evaluate("window.__v.toggleWalk()"); await pg.wait_for_function("window.__v.walking", timeout=10000)
    await aller(pg, c[0], base, c[2] + 4); await pg.mouse.move(450, 300); await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === 'poteau'") and await attendre(pg, PAVE_VISIBLE), T("apres rechargement, poteau repris"))
    r5 = await pg.evaluate(R)
    rapport(abs(r5[0] - r3[0]) <= 2 and abs(r5[1] - r3[1]) <= 2, T("apres rechargement la fenetre est a la place gardee"), (r3, r5))
    await pg.mouse.dblclick(r5[0] + 30, r5[1] + 16); await pg.wait_for_timeout(200)
    r6 = await pg.evaluate(R)
    rapport(abs(r6[0] - r0[0]) <= 2 and abs(r6[1] - r0[1]) <= 2 and await pg.evaluate("localStorage.getItem('glb2html_movePos')") is None, T("double-clic sur le titre : retour a la place d'origine, position oubliee"), (r0, r6))
    await pg.keyboard.press("KeyU")
    await pg.close()


async def createur_cle_salon(br, url, errs, titre):
    """1.15.209 : un createur reconnu seulement par la cle du salon (sans Creator dans la config) prend aussi un objet de plus de 100 m"""
    pg = await br.new_page(locale="fr-FR", viewport={"width": 900, "height": 600})
    pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.add_init_script("try { localStorage.setItem('glb2html_visits_region', 'cle'); } catch (e) {}")
    await pg.goto(url)
    await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
    await pg.wait_for_function("window.__v && window.__v.model", timeout=60000)
    T = lambda s: f"[{titre}] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    c0 = await pos(pg, "caisse"); base = c0[1] - 1.5
    m0 = await pos(pg, "mur")
    await aller(pg, m0[0], base, m0[2] + 4)
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === 'mur'"), T("mur de 120 m : pris par le createur reconnu par la cle du salon"), (await toast(pg), await pg.evaluate("window.__v.carrying")))
    await pg.keyboard.press("KeyU")
    await pg.close()


async def remise_origine(br, url, errs, titre):
    """1.15.211 : « Remettre a l'origine » : l'objet en main retrouve position, orientation et taille d'avant sa premiere prise, meme apres une pose et une reprise"""
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{titre}] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    c = await pg.evaluate(f"{CEN}('poteau')"); base = c[1] - 1.5
    await aller(pg, c[0], base, c[2] + 4)
    await pg.mouse.move(450, 300)
    SC = "window.__v.scene.getObjectByName('poteau').scale.x"
    e0 = (await pos(pg, "poteau"), await pg.evaluate(f"{YAW}('poteau')"), await pg.evaluate(SC), await pg.evaluate(f"{ROLL}"), await pg.evaluate(f"{TILT}"))
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === 'poteau'") and await attendre(pg, PAVE_VISIBLE), T("poteau pris, fenetre ouverte"))
    rapport(await pg.evaluate("!!document.querySelector('#movePad button[data-act=\"reset\"]')"), T("le bouton « Remettre a l'origine » est dans la fenetre"))
    async def deplacer():
        for act in ("turnr", "turnr", "bigger", "bigger", "tiltf", "rolll"):
            await clic_pave(pg, act)
        await pg.keyboard.down("ArrowRight"); await pg.wait_for_timeout(600); await pg.keyboard.up("ArrowRight")
        await pg.keyboard.down("PageUp"); await pg.wait_for_timeout(600); await pg.keyboard.up("PageUp"); await pg.wait_for_timeout(200)
    await deplacer()
    e1 = (await pos(pg, "poteau"), await pg.evaluate(f"{YAW}('poteau')"), await pg.evaluate(SC))
    rapport(abs(e1[1] - e0[1]) > 20 and e1[2] > e0[2] * 1.15 and max(abs(a - b) for a, b in zip(e1[0], e0[0])) > 0.3, T("l'objet a ete deplace, tourne et agrandi"), (e0, e1))
    await clic_pave(pg, "reset")
    await pg.wait_for_timeout(300)
    e2 = (await pos(pg, "poteau"), await pg.evaluate(f"{YAW}('poteau')"), await pg.evaluate(SC), await pg.evaluate(f"{ROLL}"), await pg.evaluate(f"{TILT}"))
    rapport(max(abs(a - b) for a, b in zip(e2[0], e0[0])) < 0.02 and abs(e2[1] - e0[1]) < 0.5 and abs(e2[2] - e0[2]) < 1e-6 and abs(e2[3] - e0[3]) < 0.5 and abs(e2[4] - e0[4]) < 0.5, T("Remettre a l'origine : position, orientation, bascule, roulis et taille d'avant la prise"), (e0, e2))
    rapport(await pg.evaluate("window.__v.carrying") == 'poteau' and await pg.evaluate("!document.getElementById('movePad').hidden"), T("l'objet reste en main, fenetre ouverte"))
    rapport(await toast_contient(pg, "remis à l'origine"), T("message de confirmation"), await toast(pg))
    await clic_pave(pg, "turnr")
    rapport(await attendre(pg, f"Math.abs({YAW}('poteau') - {e0[1]} + 15) < 1 || Math.abs({YAW}('poteau') - {e0[1]} - 15) < 1"), T("apres la remise, les boutons continuent de marcher (rotation de 15 degres)"), await pg.evaluate(f"{YAW}('poteau')"))
    await clic_pave(pg, "reset")
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === null"), T("poteau pose"))
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === 'poteau'") and await attendre(pg, PAVE_VISIBLE), T("poteau repris"))
    await deplacer()
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === null"), T("poteau repose a une autre place"))
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === 'poteau'") and await attendre(pg, PAVE_VISIBLE), T("poteau repris une troisieme fois"))
    await clic_pave(pg, "reset"); await pg.wait_for_timeout(300)
    e3 = (await pos(pg, "poteau"), await pg.evaluate(f"{YAW}('poteau')"), await pg.evaluate(SC))
    rapport(max(abs(a - b) for a, b in zip(e3[0], e0[0])) < 0.02 and abs(e3[1] - e0[1]) < 0.5 and abs(e3[2] - e0[2]) < 1e-6, T("apres plusieurs poses et reprises, la remise va a l'ORIGINE (pas a l'etat de la derniere prise)"), (e0, e3))
    await pg.keyboard.press("KeyU")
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
    ecrire_glb(site / "oeuf.glb", [("oeuf", (0, 0, 0), *boite(1.5, 2, 1.5))])   # 1.15.181 : GLB a importer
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
            await precis(br, f"http://127.0.0.1:{port}/sans.html", errs, "precis sans fusion")
            await precis(br, f"http://127.0.0.1:{port}/fusion.html", errs, "precis avec fusion")
            await importe(br, f"http://127.0.0.1:{port}/sans.html", errs, "import")
            await fenetre_deplacable(br, f"http://127.0.0.1:{port}/sans.html", errs, "fenetre Placer")
            await createur_cle_salon(br, f"http://127.0.0.1:{port}/sans.html", errs, "createur par cle")
            await remise_origine(br, f"http://127.0.0.1:{port}/sans.html", errs, "remise a l'origine sans fusion")
            await remise_origine(br, f"http://127.0.0.1:{port}/fusion.html", errs, "remise a l'origine avec fusion")
            await troisieme(br, f"http://127.0.0.1:{port}/sans.html", errs, "troisieme personne sans fusion")
            await troisieme(br, f"http://127.0.0.1:{port}/fusion.html", errs, "troisieme personne avec fusion")
            await br.close()
    finally:
        proc.kill()
    rapport(not errs, "aucune erreur JavaScript", errs)
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


asyncio.run(main())
