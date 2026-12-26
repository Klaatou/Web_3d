#!/usr/bin/env python3
"""Touche J (1.15.19) : monter sur un objet de la region et le conduire (Chromium sans tete).

Region de test : un sol de 60 x 60 m, une caisse de 1 x 3 x 1 m, un mur de 120 m a 20 m devant, un poteau.
Verifie, en page exportee (GLB unique), avec et sans fusion (--merge-static) :
 - J hors promenade : rien ; J vers rien (a plus de 6 m) : « Rien a prendre » ;
 - J vers la caisse : on monte (message), vue a la troisieme personne, avatar assis (1.16.30 : tests/vehicules.py), la caisse ne bouge pas a la montee ;
 - fleche haut maintenue : la caisse avance dans le sens du regard, au sol, sans depasser la vitesse prevue ; relachee : elle s'arrete ;
 - fleche gauche + haut : le cap tourne ; la camera suit derriere ; Maj : plus vite ;
 - fleche bas : marche arriere plus lente ;
 - le mur : la caisse ne le traverse pas ;
 - la molette ne tourne pas l'objet au volant ; saut et vol sont sans effet ;
 - 1.15.41 : avec --no-fly, ni l'avatar ni la caisse ne volent (Page Haut, Debut), l'aide et le message n'en parlent pas ; le createur (cle du salon memorisee) vole quand meme ;
 - J descend : l'avatar est a cote (a moins de 3 m), vue d'origine, la caisse est solide a sa nouvelle place ;
 - J avec un objet deja porte (U) : on monte dessus ; U au volant descend ; quitter la promenade au volant descend ;
 - aucune erreur JavaScript.

 - (1.15.22) camion de 8 x 2 m : vise de cote, l'avant est sa longueur ; camera a 3,5 m de l'arriere ; Y : cap + 90 deg par appui (1.15.26), sans tourner le camion ;
   V : vue avant au nez du camion, la souris regarde sans braquer, Fin recentre ; dans une rue bordee de bornes a 1,7 m de ses flancs il part tout de suite ; descente a gauche a 1,8 m du centre.
 - (1.15.23) camion dont les pieces partagent un seul tableau de sommets (comme convoar) : boites justes, avatar au centre reel, camera a 7 m,
   vue avant au nez reel et reglable a la molette, descente a 1,8 m.
 - (1.15.28) vol en J : Page Haut maintenu fait decoller et monter (nez en haut), Page Bas fait descendre et se poser, nez droit ;
Non teste ici : mode tuiles (tests/tuiles_objet.py), Windows, Edge, pente reelle.
Prerequis : pip install playwright pillow ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/conduire_objet.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, json, os, pathlib, socket, struct, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_conduire_"))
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
        listes = idx if idx and isinstance(idx[0], list) else [idx]   # 1.15.23 : plusieurs listes = plusieurs primitives sur un seul tableau de sommets (comme convoar)
        pos = b"".join(struct.pack("<3f", *p) for p in v)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(pos)}); blob += pos
        mn = [min(p[k] for p in v) for k in range(3)]; mx = [max(p[k] for p in v) for k in range(3)]
        accs.append({"bufferView": len(views) - 1, "componentType": 5126, "count": len(v), "type": "VEC3", "min": mn, "max": mx})
        pa = len(accs) - 1; prims = []
        for il in listes:
            ib = struct.pack("<%dH" % len(il), *il); ib += bytes(-len(ib) % 4)
            views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(il) * 2}); blob += ib
            accs.append({"bufferView": len(views) - 1, "componentType": 5123, "count": len(il), "type": "SCALAR"})
            prims.append({"attributes": {"POSITION": pa}, "indices": len(accs) - 1})
        meshes.append({"primitives": prims})
        nodes.append({"mesh": len(meshes) - 1, "name": nom, "translation": list(tr)})
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accs,
         "meshes": meshes, "nodes": nodes, "scenes": [{"nodes": list(range(len(nodes)))}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js
                     + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def decale(vi, dx):
    v, idx = vi
    return [(x + dx, y, z) for x, y, z in v], idx


def camion_partage():
    """1.15.23 : comme convoar : cabine et plateau indexent un seul tableau de sommets, qui contient aussi des sommets inutilises d'un seul cote
    (jusqu'a 48 m) ; les min / max de l'accessor couvrent tout le tableau"""
    va, ia = boite(1, 1, 1); va = [(x - 3, y, z) for x, y, z in va]
    vb, ib = boite(2.5, 1, 1); vb = [(x + 0.5, y, z) for x, y, z in vb]
    loin = [(x, y, z) for x in (10, 48) for y in (0, 30) for z in (-20, 20)]
    return va + vb + loin, [ia, [i + 8 for i in ib]]


def region_glb(path):
    sol = [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)]
    ecrire_glb(path, [("sol", (0, 0, 0), sol, [0, 2, 1, 0, 3, 2]),
                      ("caisse", (4, 1.5, 0), *boite(0.5, 1.5, 0.5)),
                      ("mur", (0, 1.5, -20), *boite(60, 1.5, 0.25)),
                      ("poteau", (-6, 1.5, 0), *decale(boite(1, 1.5, 0.5), 1)),   # le pivot est a 1 m du centre : la rotation doit tourner autour du centre
                      ("camion", (20, 0.75, 15), *boite(4, 0.75, 1)),   # 1.15.22 : camion de 8 x 2 m dans une rue, deux bornes a 1,7 m de ses flancs, 2 m devant lui
                      ("rue_n", (20, 1.5, 11.8), *boite(10, 1.5, 0.1)),
                      ("rue_s", (20, 1.5, 18.2), *boite(10, 1.5, 0.1)),
                      ("borne_n", (14, 1, 12.3), *boite(0.25, 1, 0.25)),
                      ("borne_s", (14, 1, 17.7), *boite(0.25, 1, 0.25)),
                      ("camion2", (-15, 0.75, 15), *boite(4, 0.75, 1)),   # meme camion en terrain degage
                      ("camion3", (-18, 1, -8), *camion_partage())])   # 1.15.23 : pieces sur un seul tableau de sommets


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


async def attendre(pg, expr, ms=6000):
    try:
        await pg.wait_for_function(expr, timeout=ms)
        return True
    except Exception:
        return False


async def tenir(pg, touches, ms):
    for t in touches:
        await pg.keyboard.down(t)
    await pg.wait_for_timeout(ms)
    for t in reversed(touches):
        await pg.keyboard.up(t)


async def vitesse(pg, nom, ms=400):
    a = await pos(pg, nom); await pg.wait_for_timeout(ms); b = await pos(pg, nom)
    return ((b[0] - a[0]) ** 2 + (b[2] - a[2]) ** 2) ** 0.5 / (ms / 1000)


async def scenario(br, url, errs, titre, fusion):
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{titre}] {s}"
    await pg.keyboard.press("KeyJ"); await pg.wait_for_timeout(200)
    rapport(not await pg.evaluate("window.__v.driving") and await pg.evaluate("window.__v.carrying") is None, T("J hors promenade : rien ne se passe"))
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    c0 = await pos(pg, "caisse"); base = c0[1] - 1.5
    # rien a portee
    await aller(pg, c0[0], base, c0[2] + 10)
    await pg.keyboard.press("KeyJ")
    rapport(await toast_contient(pg, "Rien à prendre") and not await pg.evaluate("window.__v.driving"), T("caisse a 10 m : « Rien a prendre », on ne monte pas"), await toast(pg))
    # monter
    pt = await aller(pg, c0[0], base, c0[2] + 4)
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === true") and await pg.evaluate("window.__v.carrying") == "caisse", T("J vers la caisse : on monte dessus"), await toast(pg))
    rapport(await toast_contient(pg, "Au volant"), T("message « Au volant »"), await toast(pg))
    await pg.wait_for_timeout(300)
    w = await pg.evaluate("window.__v.getWalk()")
    rapport(w["view"] == "tps", T("vue a la troisieme personne"), w["view"])
    cj = await pos(pg, "caisse")
    rapport(max(abs(cj[k] - c0[k]) for k in range(3)) < 0.05, T("a la montee la caisse ne bouge pas"), (cj, c0))
    rapport(abs(w["pos"][0] - c0[0]) < 0.1 and abs(w["pos"][2] - c0[2]) < 0.1, T("l'avatar est au centre de la caisse"), (w["pos"], c0))
    # avancer
    await pg.keyboard.down("ArrowUp"); await pg.wait_for_timeout(1800)
    v1 = await vitesse(pg, "caisse")
    c1 = await pos(pg, "caisse")
    rapport(c1[2] < c0[2] - 4 and abs(c1[0] - c0[0]) < 0.2, T("fleche haut : la caisse avance dans le sens du regard (-z)"), (c1, c0))
    rapport(7.5 < v1 < 9.9, T("vitesse de croisiere proche de 9 m/s"), v1)
    rapport(abs((c1[1] - 1.5) - base) < 0.05, T("la caisse reste au sol"), (c1[1] - 1.5, base))
    w = await pg.evaluate("window.__v.getWalk()")
    rapport(abs(w["pos"][0] - c1[0]) < 0.3 and abs(w["pos"][2] - c1[2]) < 0.3, T("l'avatar suit la caisse (camera derriere)"), (w["pos"], c1))
    await pg.keyboard.up("ArrowUp")
    await pg.wait_for_timeout(2500)
    rapport(await vitesse(pg, "caisse", 300) < 0.05, T("fleche relachee : la caisse s'arrete"))
    # tourner
    y0 = (await pg.evaluate("window.__v.getWalk()"))["yaw"]
    await tenir(pg, ["ArrowUp", "ArrowLeft"], 1000)
    y1 = (await pg.evaluate("window.__v.getWalk()"))["yaw"]
    rapport(y1 - y0 > 0.4, T("fleche gauche + haut : le cap tourne a gauche"), (y0, y1))
    await pg.wait_for_timeout(2500)
    w = await pg.evaluate("window.__v.getWalk()")
    dc = abs(((w["camYaw"] - w["yaw"] + 3.14159265) % 6.2831853) - 3.14159265)
    rapport(dc < 0.15, T("la camera revient derriere l'objet"), (w["camYaw"], w["yaw"]))
    # molette, saut, vol
    q0 = await pg.evaluate("(n => { const o = window.__v.scene.getObjectByName(n); return o.rotation.y; })('caisse')")
    await pg.mouse.wheel(0, 300); await pg.keyboard.press("Space"); await pg.keyboard.press("Home"); await pg.wait_for_timeout(300)
    q1 = await pg.evaluate("(n => { const o = window.__v.scene.getObjectByName(n); return o.rotation.y; })('caisse')")
    w = await pg.evaluate("window.__v.getWalk()")
    rapport(abs(q1 - q0) < 1e-3 and not w["flying"] and abs(w["pos"][1] - base) < 0.1, T("au volant : la molette ne tourne pas l'objet, ni saut ni vol"), (q0, q1, w["flying"], w["pos"][1], base))
    # marche arriere
    await pg.keyboard.down("ArrowDown"); await pg.wait_for_timeout(1500)
    vr = await vitesse(pg, "caisse")
    await pg.keyboard.up("ArrowDown")
    rapport(1.5 < vr < 3.3, T("marche arriere : environ 3 m/s au plus"), vr)
    # mur : de pres, plein gaz, Maj
    await pg.evaluate(f"window.__v.teleportTo([0, {base}, -10], 0)")
    await pg.wait_for_timeout(300)
    await tenir(pg, ["ShiftLeft", "ArrowUp"], 3500)
    cw = await pos(pg, "caisse")
    mur_z = (await pos(pg, "mur"))[2]
    rapport(cw[2] > mur_z + 0.25 + 0.5 - 0.15, T("le mur arrete la caisse (elle ne le traverse pas)"), (cw, mur_z))
    rapport(cw[2] < mur_z + 2.5, T("... et elle est bien arrivee contre le mur"), (cw, mur_z))
    # descendre
    await pg.wait_for_timeout(500)
    cd = await pos(pg, "caisse")
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === false && window.__v.carrying === null"), T("J descend (plus de conduite, plus rien en main)"))
    w = await pg.evaluate("window.__v.getWalk()")
    d = ((w["pos"][0] - cd[0]) ** 2 + (w["pos"][2] - cd[2]) ** 2) ** 0.5
    rapport(0.8 < d < 3.0 and w["view"] == "fps", T("l'avatar est a cote de la caisse, vue d'origine"), (d, w["view"]))
    rapport(await toast_contient(pg, "Descendu"), T("message « Descendu »"), await toast(pg))
    # la caisse est solide la ou elle est : on s'en approche, on ne la traverse pas
    await pg.evaluate(f"window.__v.teleportTo([{cd[0]}, {base}, {cd[2] + 3}], 0)")
    await pg.wait_for_timeout(300)
    await tenir(pg, ["ArrowUp"], 1500)
    w = await pg.evaluate("window.__v.getWalk()")
    rapport(w["pos"][2] > cd[2] + 0.4, T("la caisse est solide a sa nouvelle place"), (w["pos"], cd))
    # 1.15.20 : l'avant est un axe de l'objet, pas le regard : on le vise en biais (0,5 rad)
    await pg.evaluate(f"window.__v.teleportTo([{cd[0] + 4 * 0.479426}, {base}, {cd[2] + 4 * 0.877583}], 0.5)")
    await pg.wait_for_timeout(300)
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === true"), T("J en visant la caisse en biais : on monte"))
    await pg.wait_for_timeout(300)
    w = await pg.evaluate("window.__v.getWalk()")
    rapport(abs(w["yaw"]) < 0.01 and abs(w["camYaw"]) < 0.01, T("l'avant est l'axe de la caisse le plus proche du regard (0 rad), camera derriere"), (w["yaw"], w["camYaw"]))
    rapport(3.9 < w["tpsDist"] < 4.1 and abs(w["camPitch"] + 0.35) < 0.01, T("camera a 3,5 m de l'arriere de la caisse (4 m du centre), 20 degres au-dessus"), (w["tpsDist"], w["camPitch"]))
    x0 = (await pos(pg, "caisse"))[0]
    await tenir(pg, ["ArrowUp"], 800)
    rapport(abs((await pos(pg, "caisse"))[0] - x0) < 0.2, T("la caisse avance droit sur son axe, pas en biais"), (await pos(pg, "caisse"))[0] - x0)
    # la souris continue d'orbiter la camera au volant, et son decalage est garde quand l'objet tourne
    await pg.evaluate(f"window.__v.teleportTo([0, {base}, 8], 0)")
    await pg.wait_for_timeout(300)
    box = await pg.evaluate("(() => { const r = document.querySelector('canvas').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()")
    await pg.mouse.move(box[0], box[1]); await pg.mouse.down(); await pg.mouse.move(box[0] + 120, box[1], steps=6); await pg.mouse.up()
    await pg.wait_for_timeout(300)
    w = await pg.evaluate("window.__v.getWalk()")
    off0 = w["camYaw"] - w["yaw"]
    rapport(abs(off0) > 0.15, T("la souris tourne la camera au volant"), off0)
    await tenir(pg, ["ArrowUp", "ArrowLeft"], 1000)
    w = await pg.evaluate("window.__v.getWalk()")
    rapport(abs((w["camYaw"] - w["yaw"]) - off0) < 0.05, T("le decalage de la camera est garde quand l'objet tourne"), (w["camYaw"] - w["yaw"], off0))
    await pg.evaluate(f"window.__v.teleportTo([0, {base}, 8], 0)")
    await pg.wait_for_timeout(1500)
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === false"), T("J descend"))
    cd = await pos(pg, "caisse")
    # 1.15.21 : visee tolerante : le centre de l'ecran passe a cote de la caisse (0,2 rad), le cone autour la trouve ; franchement a cote : rien
    cz2 = await pos(pg, "caisse")
    await pg.evaluate(f"window.__v.teleportTo([{cz2[0]}, {base}, {cz2[2] + 4}], 0.2)")
    await pg.wait_for_timeout(300)
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === true"), T("visee un peu a cote de la caisse : J la prend quand meme"), await toast(pg))
    await pg.keyboard.press("KeyJ")
    await attendre(pg, "window.__v.driving === false")
    cz2 = await pos(pg, "caisse")
    await pg.evaluate(f"window.__v.teleportTo([{cz2[0]}, {base}, {cz2[2] + 4}], 0.6)")
    await pg.wait_for_timeout(300)
    await pg.keyboard.press("KeyJ")
    rapport(await toast_contient(pg, "Rien à prendre") and not await pg.evaluate("window.__v.driving"), T("visee franchement a cote : « Rien a prendre »"), await toast(pg))
    cd = await pos(pg, "caisse")
    # J sur un objet deja porte, U descend, quitter la promenade descend
    await pg.evaluate(f"window.__v.teleportTo([{cd[0]}, {base}, {cd[2] + 4}], 0)")
    await pg.wait_for_timeout(300)
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.carrying === 'caisse'"), T("U : caisse prise"))
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === true"), T("J avec un objet porte : on monte dessus"))
    await pg.keyboard.press("KeyU")
    rapport(await attendre(pg, "window.__v.driving === false && window.__v.carrying === null"), T("U au volant descend"))
    cz = await pos(pg, "caisse")
    await aller(pg, cz[0], base, cz[2] + 4)   # l'avatar est descendu a cote : on se remet face a la caisse
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === true"), T("J : on remonte"))
    await pg.evaluate("window.__v.toggleWalk()")
    rapport(await attendre(pg, "window.__v.walking === false && window.__v.driving === false && window.__v.carrying === null"), T("quitter la promenade au volant descend"))
    await pg.close()


async def camion(br, url, errs, titre):
    """1.15.22 : objet long (camion 8 x 2 m) : avant = axe long, gabarit reel, rue etroite, descente a cote, Y, vue avant"""
    import math
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{titre}] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    k0 = await pos(pg, "camion"); base = k0[1] - 0.75
    # 1) en terrain degage, on vise le camion de cote : l'avant est sa longueur, pas sa largeur
    k2 = await pos(pg, "camion2")
    await aller(pg, k2[0], base, k2[2] + 4)
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === true"), T("camion vise de cote : J monte"), await toast(pg))
    rapport(await toast_contient(pg, "Y pour tourner") and "V pour" in await toast(pg), T("le message de montee cite Y et V"), await toast(pg))
    await pg.wait_for_timeout(300)
    w = await pg.evaluate("window.__v.getWalk()")
    rapport(abs(abs(w["yaw"]) - math.pi / 2) < 0.01, T("l'avant est l'axe long du camion (cap a 90 degres du regard), pas sa largeur"), w["yaw"])
    rapport(abs(w["tpsDist"] - 7.5) < 0.1, T("camera a 3,5 m derriere l'arriere du camion (7,5 m du centre)"), w["tpsDist"])
    x0 = await pos(pg, "camion2")
    await tenir(pg, ["ArrowUp"], 1000)
    x1 = await pos(pg, "camion2")
    rapport(abs(x1[0] - x0[0]) > 1.5 and abs(x1[2] - x0[2]) < 0.2, T("le camion roule dans sa longueur"), (x0, x1))
    await pg.wait_for_timeout(1500)
    # Y (1.15.26) : 90 deg par appui, progressif, le camion ne tourne pas ; 2 appuis = 180 deg
    ry = await pg.evaluate("window.__v.scene.getObjectByName('camion2').rotation.y")
    y0 = (await pg.evaluate("window.__v.getWalk()"))["yaw"]
    await pg.keyboard.press("KeyY")
    rapport(await toast_contient(pg, "Cap tourn"), T("Y : message « Cap tourne de 90 degres »"), await toast(pg))
    await pg.wait_for_timeout(80)
    w = await pg.evaluate("window.__v.getWalk()")
    d0 = abs((w["yaw"] - y0 + math.pi) % (2 * math.pi) - math.pi)
    rapport(d0 < 1.4, T("Y : le cap ne tourne pas d'un coup (moins de 80 degres a 80 ms)"), d0)
    ok90 = False
    for _ in range(20):
        await pg.wait_for_timeout(100)
        w = await pg.evaluate("window.__v.getWalk()")
        dd = abs((w["yaw"] - y0 + math.pi) % (2 * math.pi) - math.pi)
        if abs(dd - math.pi / 2) < 0.05:
            ok90 = True
            break
    rapport(ok90, T("Y : 1 appui = cap tourne de 90 degres"), (y0, w["yaw"]))
    ry1 = await pg.evaluate("window.__v.scene.getObjectByName('camion2').rotation.y")
    rapport(abs(ry1 - ry) < 1e-4, T("Y : le camion ne tourne pas"), (ry, ry1))
    await pg.keyboard.press("KeyY")
    ok180 = False
    for _ in range(20):
        await pg.wait_for_timeout(100)
        w = await pg.evaluate("window.__v.getWalk()")
        dd = abs((w["yaw"] - y0 + math.pi) % (2 * math.pi) - math.pi)
        if abs(dd - math.pi) < 0.05:
            ok180 = True
            break
    rapport(ok180, T("Y : 2 appuis = cap retourne de 180 degres"), (y0, w["yaw"]))
    a = await pos(pg, "camion2")
    await tenir(pg, ["ArrowUp"], 1000)
    b = await pos(pg, "camion2")
    rapport((b[0] - a[0]) * (x1[0] - x0[0]) < 0 and abs(b[0] - a[0]) > 1.5, T("apres 2 Y, fleche haut fait rouler dans l'autre sens"), (a, b))
    await pg.wait_for_timeout(1500)
    # vue avant (V), regard a la souris sans braquer, Fin recentre, V revient derriere
    await pg.keyboard.press("KeyV")
    rapport(await attendre(pg, "window.__v.getWalk().view === 'fps'"), T("V au volant : vue avant"))
    await pg.wait_for_timeout(200)
    w = await pg.evaluate("window.__v.getWalk()")
    cam = await pg.evaluate("window.__v.camera.position.toArray()")
    fx, fz = -math.sin(w["yaw"]), -math.cos(w["yaw"])
    proj = (cam[0] - w["pos"][0]) * fx + (cam[2] - w["pos"][2]) * fz
    rapport(abs(proj - 4.1) < 0.15 and cam[1] - base > 1.0, T("vue avant : camera au nez du camion (4,1 m devant le centre), au-dessus du sol"), (proj, cam[1] - base))
    box = await pg.evaluate("(() => { const r = document.querySelector('canvas').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()")
    await pg.mouse.move(box[0], box[1]); await pg.mouse.down(); await pg.mouse.move(box[0] + 120, box[1], steps=6); await pg.mouse.up()
    await pg.wait_for_timeout(200)
    w2 = await pg.evaluate("window.__v.getWalk()")
    look = await pg.evaluate("window.__v.camera.rotation.y") - w2["yaw"]
    look = (look + math.pi) % (2 * math.pi) - math.pi
    rapport(abs(w2["yaw"] - w["yaw"]) < 1e-6 and abs(look) > 0.15, T("vue avant : la souris fait regarder sans braquer"), (w["yaw"], w2["yaw"], look))
    await pg.keyboard.press("End"); await pg.wait_for_timeout(200)
    look = await pg.evaluate("window.__v.camera.rotation.y") - w2["yaw"]
    look = (look + math.pi) % (2 * math.pi) - math.pi
    rapport(abs(look) < 0.01, T("Fin : le regard revient droit devant"), look)
    await pg.keyboard.press("KeyV")
    rapport(await attendre(pg, "window.__v.getWalk().view === 'tps'"), T("V : retour a la vue de derriere"))
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === false"), T("J descend"))
    # 2) rue : deux bornes a 1,7 m des flancs du camion, 2 m devant lui ; il doit partir tout de suite (avant : rayons a +-2,8 m, dans les bornes)
    await pg.evaluate(f"window.__v.teleportTo([{k0[0] + 7}, {base}, {k0[2]}], {math.pi / 2})")
    await pg.wait_for_timeout(300)
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === true"), T("rue etroite : J monte dans le camion"), await toast(pg))
    a = await pos(pg, "camion")
    await tenir(pg, ["ArrowUp"], 1500)
    b = await pos(pg, "camion")
    rapport(a[0] - b[0] > 4 and abs(b[2] - a[2]) < 0.1, T("rue etroite : le camion avance tout de suite (les bornes voisines ne le bloquent plus)"), (a, b))
    await pg.wait_for_timeout(1500)
    w = await pg.evaluate("window.__v.getWalk()")
    cz = await pos(pg, "camion")
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === false"), T("rue etroite : J descend"))
    p = (await pg.evaluate("window.__v.getWalk()"))["pos"]
    lx, lz = -math.cos(w["yaw"]), math.sin(w["yaw"])   # gauche du cap
    side = (p[0] - cz[0]) * lx + (p[2] - cz[2]) * lz
    d = math.hypot(p[0] - cz[0], p[2] - cz[2])
    rapport(1.6 < side < 2.0 and d < 2.1, T("descente a gauche du camion, a 1,8 m du centre (demi-largeur + 0,8 m), dans la rue"), (side, d))
    await pg.close()


async def partage(br, url, errs, titre):
    """1.15.23 : pieces qui partagent un seul tableau de sommets (convoar) : boites, centre, gabarit, camera, vue avant a la molette, descente"""
    import math
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{titre}] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    k = await pos(pg, "camion3"); base = k[1] - 1
    cx = k[0] - 0.5   # centre reel : cabine de -4 a -2, plateau de -2 a 3 (par rapport au noeud) ; le tableau contient aussi des sommets inutilises jusqu'a +48 m
    taille = await pg.evaluate("(() => { const o = window.__v.scene.getObjectByName('camion3'); let m = 0; o.traverse(c => { if (c.isMesh) { const b = c.geometry.boundingBox; if (b) m = Math.max(m, b.max.x - b.min.x); } }); return m; })()")
    if await pg.evaluate("window.__v.mergeStats() === null"):   # fusion faite : les pieces d'origine sont vides, la boite se verifie sans fusion
        rapport(0 < taille < 6, T("boite de chaque piece calculee sur ses seuls sommets, pas sur tout le tableau partage"), taille)
    else:   # 1.15.24 : le bloc fusionne qui contient le camion ne recopie que les sommets utilises (8 par boite), pas tout le tableau partage (24)
        r = await pg.evaluate("(() => { let res = null; window.__v.scene.traverse(o => { const ps = o.userData && o.userData.mergedParts; if (!ps || res) return; if (ps.some(p => p.node.parent && p.node.parent.name === 'camion3')) res = [o.geometry.attributes.position.count, ps.length]; }); return res; })()")
        rapport(r is not None and r[0] <= 8 * r[1], T("fusion : le bloc du camion ne contient que les sommets utilises (8 par piece)"), r)
    await aller(pg, cx, base, k[2] + 4)
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === true"), T("J monte dans le camion a sommets partages"), await toast(pg))
    await pg.wait_for_timeout(300)
    w = await pg.evaluate("window.__v.getWalk()")
    rapport(abs(w["pos"][0] - cx) < 0.2 and abs(w["pos"][2] - k[2]) < 0.2, T("l'avatar est au centre reel du camion"), (w["pos"], cx, k[2]))
    rapport(abs(abs(w["yaw"]) - math.pi / 2) < 0.01, T("l'avant est la longueur du camion"), w["yaw"])
    rapport(abs(w["tpsDist"] - 7.0) < 0.1, T("camera a 3,5 m de l'arriere (7 m du centre), pas au maximum de 30 m"), w["tpsDist"])
    await pg.keyboard.press("KeyV")
    await attendre(pg, "window.__v.getWalk().view === 'fps'")
    box = await pg.evaluate("(() => { const r = document.querySelector('canvas').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()")
    await pg.mouse.move(box[0], box[1])

    async def nez():
        w = await pg.evaluate("window.__v.getWalk()")
        c = await pg.evaluate("window.__v.camera.position.toArray()")
        return (c[0] - w["pos"][0]) * -math.sin(w["yaw"]) + (c[2] - w["pos"][2]) * -math.cos(w["yaw"])
    p0 = await nez()
    rapport(abs(p0 - 3.6) < 0.15, T("vue avant au nez reel du camion (3,6 m devant le centre)"), p0)
    await pg.mouse.wheel(0, 100); await pg.wait_for_timeout(200)
    p1 = await nez()
    rapport(p1 < p0 - 0.5, T("vue avant : la molette vers soi recule la camera"), (p0, p1))
    await pg.mouse.wheel(0, -100); await pg.wait_for_timeout(200)
    p2 = await nez()
    rapport(abs(p2 - p0) < 0.05, T("vue avant : la molette vers l'avant l'avance"), (p0, p2))
    await pg.keyboard.press("KeyV")
    await attendre(pg, "window.__v.getWalk().view === 'tps'")
    w = await pg.evaluate("window.__v.getWalk()")
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === false"), T("J descend"))
    c = await pg.evaluate("window.__v.getWalk().pos")
    d = math.hypot(c[0] - w["pos"][0], c[2] - w["pos"][2])
    rapport(1.5 < d < 2.1, T("descente a 1,8 m du centre (demi-largeur + 0,8 m), pas a des dizaines de metres"), d)
    await pg.close()



async def vol(br, url, errs, titre):
    """1.15.28 : vol en J : Page Haut maintenu fait decoller et monter (nez en haut), Page Bas fait descendre et se poser"""
    pitch_js = "(n => { const o = window.__v.scene.getObjectByName(n); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return Math.atan2(e[6], e[5]) * 180 / Math.PI; })"
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{titre}] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    c0 = await pos(pg, "caisse"); base = c0[1] - 1.5
    await aller(pg, c0[0], base, c0[2] + 4)
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === true"), T("J : on monte pour le vol"))
    # 1.15.118 : tangage et position lus touche ENCORE enfoncee (meme correctif que prendre_objet : relachee, le nez revient a plat avant la mesure)
    await pg.keyboard.down("PageUp"); await pg.wait_for_timeout(1200)
    c1 = await pos(pg, "caisse")
    p1 = await pg.evaluate(f"{pitch_js}('caisse')")
    await pg.keyboard.up("PageUp")
    rapport(c1[1] - c0[1] > 1.0, T("Page Haut maintenu au volant : la caisse decolle et monte"), (c0[1], c1[1]))
    rapport(p1 > 15, T("en montee le nez est en haut (tangage > 15 degres)"), p1)
    # 1.15.40 : 0,6 s (et non 1 s) : la montee (1,2 s dont 0,4 s avant le decollage) donne ~3 m ; 1 s de descente (~3,3 m) posait la caisse, le nez revenait a plat avant la mesure
    await pg.keyboard.down("PageDown"); await pg.wait_for_timeout(600)
    c2 = await pos(pg, "caisse")
    p2 = await pg.evaluate(f"{pitch_js}('caisse')")
    await pg.keyboard.up("PageDown")
    rapport(c2[1] < c1[1] - 0.5, T("Page Bas au volant : la caisse descend"), (c1[1], c2[1]))
    rapport(p2 < -15, T("en descente le nez est en bas (tangage < -15 degres)"), p2)
    await pg.keyboard.down("PageDown")
    ok = await attendre(pg, f"Math.abs({POS}('caisse')[1] - {(base + 1.5)}) < 0.3", 6000)
    await pg.keyboard.up("PageDown")
    rapport(ok, T("Page Bas jusqu'au sol : la caisse se pose"), await pos(pg, "caisse"))
    okp = await attendre(pg, f"Math.abs({pitch_js}('caisse')) < 3", 2000)
    p3 = await pg.evaluate(f"{pitch_js}('caisse')")
    rapport(okp, T("apres l'atterrissage le nez est droit (tangage ~ 0, retour en douceur)"), p3)
    rapport(await pg.evaluate("window.__v.driving") is True, T("apres l'atterrissage on est toujours au volant"))
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === false"), T("J descend apres le vol"))
    await pg.close()


async def vol_interdit(br, url, errs, titre):
    """1.15.41 : --no-fly ("fly": false) : ni l'avatar, ni l'objet conduit ne volent ; le createur (cle du salon memorisee) vole quand meme"""
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[{titre}] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    rapport(await pg.evaluate("window.__v.canFly") is False, T("--no-fly, visiteur : canFly faux"))
    await tenir(pg, ["PageUp"], 1200)
    rapport(await pg.evaluate("window.__v.flying") is False, T("a pied : Page Haut maintenu ne fait pas decoller"))
    await pg.keyboard.press("Home"); await pg.wait_for_timeout(300)
    rapport(await pg.evaluate("window.__v.flying") is False, T("a pied : Debut ne fait pas voler"))
    c0 = await pos(pg, "caisse"); base = c0[1] - 1.5
    await aller(pg, c0[0], base, c0[2] + 4)
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === true"), T("J : on monte au volant"))
    rapport(await toast_contient(pg, "Au volant") and "voler" not in await toast(pg), T("message de montee sans Page Haut / Page Bas pour voler"), await toast(pg))
    await tenir(pg, ["PageUp"], 1200)
    c1 = await pos(pg, "caisse")
    rapport(c1[1] - c0[1] < 0.3, T("au volant : Page Haut maintenu ne fait pas decoller la caisse"), (c0[1], c1[1]))
    await pg.keyboard.press("Home"); await tenir(pg, ["PageUp"], 800)
    c2 = await pos(pg, "caisse")
    rapport(c2[1] - c0[1] < 0.3, T("au volant : Debut puis Page Haut ne font pas voler"), (c0[1], c2[1]))
    aide = await pg.evaluate("document.getElementById('walkHint').textContent")
    rapport("Page Haut ou Espace" not in aide and "voler" not in aide.split("Objets")[-1][:300], T("aide : ni groupe Vol ni vol des objets"), aide[:600])
    await pg.evaluate("localStorage.setItem('glb2html_visits_essai', 'ABCD-EFGH-JKMN')")
    rapport(await pg.evaluate("window.__v.canFly") is True, T("createur (cle du salon memorisee) : canFly vrai"))
    await tenir(pg, ["PageUp"], 1200)
    c3 = await pos(pg, "caisse")
    rapport(c3[1] - c2[1] > 1.0, T("createur au volant : Page Haut maintenu fait decoller la caisse"), (c2[1], c3[1]))
    await pg.keyboard.down("PageDown")
    await attendre(pg, f"Math.abs({POS}('caisse')[1] - {(base + 1.5)}) < 0.3", 6000)
    await pg.keyboard.up("PageDown")
    await pg.keyboard.press("KeyJ")
    rapport(await attendre(pg, "window.__v.driving === false"), T("J : on descend"))
    await pg.evaluate("localStorage.removeItem('glb2html_visits_essai')")
    await pg.close()


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir()
    region_glb(tmp / "region.glb")
    for nom, extra in (("sans.html", []), ("fusion.html", ["--merge-static"]), ("sansvol.html", ["--no-fly", "--room", "essai"])):
        out = site / nom
        r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "region.glb"), "-o", str(out), "--no-sea", *extra, *vend], capture_output=True, text=True, encoding="utf-8", errors="replace")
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
            await camion(br, f"http://127.0.0.1:{port}/sans.html", errs, "camion sans fusion")
            await camion(br, f"http://127.0.0.1:{port}/fusion.html", errs, "camion avec fusion")
            await partage(br, f"http://127.0.0.1:{port}/sans.html", errs, "sommets partages sans fusion")
            await partage(br, f"http://127.0.0.1:{port}/fusion.html", errs, "sommets partages avec fusion")
            await vol(br, f"http://127.0.0.1:{port}/sans.html", errs, "vol sans fusion")
            await vol(br, f"http://127.0.0.1:{port}/fusion.html", errs, "vol avec fusion")
            await vol_interdit(br, f"http://127.0.0.1:{port}/sansvol.html", errs, "vol interdit (--no-fly)")
            await br.close()
    finally:
        proc.kill()
    rapport(not errs, "aucune erreur JavaScript", errs)
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


asyncio.run(main())
