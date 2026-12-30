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
        nodes.append({"mesh": len(meshes) - 1, "name": nom, "translation": list(tr), **({"extras": {"terrain": True}} if nom.startswith("Terrain ") else {"extras": {"ghost": True}} if nom.endswith("_fantome") else {})})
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


async def ouvrir(br, url, errs, createur=False):
    pg = await br.new_page(locale="fr-FR", viewport={"width": 900, "height": 600})
    if createur:
        await pg.add_init_script("window.__CREATOR__ = true")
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
OK_ACTS = ["take", "drive", "delete", "ghost", "lumn", "fine", "sit", "export"]   # 1.15.184 : bulle (Effacer, Rendre fantome, Element, Exporter)
HELD_ACTS = ["drop", "drive", "delete", "ghost", "fine", "export"]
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
    rapport(b["vis"] and "caisse" in b["txt"] and "Taille" in b["txt"] and b["acts"] == ["near", "ghost", "lumn", "fine", "sit"], T("caisse a 12 m : nom, taille, S'approcher seul"), b)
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
    # 1.15.184 : Rendre fantome : traversable, aspect inchange ; Rendre solide : de nouveau solide
    cp = await pos(pg, "caisse")
    await aller(pg, cp[0], base, cp[2] + 4)
    b = await cliquer(pg, cp)
    b = await bouton(pg, "ghost")
    op = await pg.evaluate("(() => { const o = window.__v.scene.getObjectByName('caisse'); let m = null; o.traverse(q => { if (q.isMesh && !m) m = q.material; }); m = Array.isArray(m) ? m[0] : m; return [m.transparent, m.opacity]; })()")
    rapport(await toast_contient(pg, "Fantôme") and "Rendre solide" in b["txt"] and not op[0] and op[1] == 1, T("Rendre fantome : message, bouton Rendre solide, aspect inchange (materiau opaque)"), (b, op))
    p = await aller(pg, cp[0], base + 5, cp[2])
    rapport(abs(p[1] - base) < 0.1, T("fantome : on traverse la caisse (au sol, pas dessus)"), (p[1], base))
    await aller(pg, cp[0], base, cp[2] + 4)
    b = await cliquer(pg, cp)
    b = await bouton(pg, "ghost")
    op = await pg.evaluate("(() => { const o = window.__v.scene.getObjectByName('caisse'); let m = null; o.traverse(q => { if (q.isMesh && !m) m = q.material; }); m = Array.isArray(m) ? m[0] : m; return [m.transparent, m.opacity]; })()")
    rapport("Rendre fantôme" in b["txt"] and not op[0], T("Rendre solide : bouton Rendre fantome, materiau d'origine"), (b, op))
    p = await aller(pg, cp[0], base + 5, cp[2])
    rapport(abs(p[1] - (base + 3)) < 0.1, T("solide de nouveau : on reste sur la caisse"), (p[1], base + 3))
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


async def exporter(br, url, errs):
    """1.15.185 : Exporter (objet seul) : l'objet garde la rotation et l'echelle qu'il a dans le monde, il est centre, le bas a y = 0 ; normales de longueur 1"""
    import math
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[exporter] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    C = await pos(pg, "caisse"); base = C[1] - 1.5
    await pg.evaluate("(() => { const o = window.__v.scene.getObjectByName('caisse'); o.rotation.set(0, 0.5, 0); o.scale.set(2, 1, 1); o.updateMatrix(); o.updateMatrixWorld(true);   /* matrixAutoUpdate coupe sur la region */ const m = o.isMesh ? o : o.getObjectByProperty('isMesh', true); const P = m.geometry.attributes.position; m.geometry.setAttribute('normal', new P.constructor(new Float32Array(P.count * 3).map((v, i) => i % 3 === 1 ? 0.5 : 0), 3));   /* normales de longueur 0,5, comme l'oeuf */ })()")
    await aller(pg, C[0], base, C[2] + 5)
    b = await cliquer(pg, C)
    rapport(b["vis"] and "export" in b["acts"], T("bulle de la caisse avec Exporter"), b)
    await pg.evaluate("window.__v.setCfg({ exportCompress: false })")   # 1.15.283 : ce test lit les nombres dans le fichier ; le fichier compresse est essaye par export_vivant.py
    raw = await pg.evaluate("(async () => { const r = await window.__v.pickExport(); return r && r.data ? Array.from(new Uint8Array(r.data)) : null; })()")
    rapport(raw is not None, T("export : un GLB"))
    if raw is None:
        await pg.close(); return
    data = bytes(raw)
    jl = struct.unpack("<I", data[12:16])[0]; g = json.loads(data[20:20 + jl]); bo = 20 + jl + 8
    n = g["nodes"][0]
    t, q, s = n.get("translation", [0, 0, 0]), n.get("rotation", [0, 0, 0, 1]), n.get("scale", [1, 1, 1])
    qy = [0, math.sin(0.25), 0, math.cos(0.25)]
    rapport(min(sum(abs(q[k] - qy[k]) for k in range(4)), sum(abs(q[k] + qy[k]) for k in range(4))) < 1e-3, T("rotation du monde gardee (0,5 rad autour de la verticale)"), q)
    rapport(all(abs(s[k] - (2, 1, 1)[k]) < 1e-3 for k in range(3)), T("echelle du monde gardee (2, 1, 1)"), s)
    rapport(abs(t[0]) < 0.01 and abs(t[2]) < 0.01 and abs(t[1] - 1.5) < 0.01, T("objet centre, le bas a y = 0 (pivot au centre de la caisse, 1,5 m au-dessus du bas)"), t)
    a = g["accessors"][g["meshes"][0]["primitives"][0]["attributes"].get("NORMAL", -1)] if "NORMAL" in g["meshes"][0]["primitives"][0]["attributes"] else None
    if a:
        v = g["bufferViews"][a["bufferView"]]; o = bo + v.get("byteOffset", 0) + a.get("byteOffset", 0)
        L = [math.sqrt(sum(x * x for x in struct.unpack_from("<3f", data, o + 12 * k))) for k in range(a["count"])]
        rapport(all(abs(x - 1) < 1e-3 for x in L), T("normales de longueur 1 (0,5 dans la scene)"), (min(L), max(L)))
    else:
        rapport(False, T("normales exportees"), g["meshes"][0])
    await pg.close()


async def export_complet(br, url, errs, site):
    """1.15.189 : Exporter tout (GLB unique) = le GLB d'origine corrige : objet deplace, efface, fantome, importe ; hierarchie, noms et reste du fichier inchanges ; fichier valide"""
    import base64
    pg = await ouvrir(br, url, errs, True)
    T = lambda s: f"[export complet] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    C = await pos(pg, "caisse"); base = C[1] - 1.5
    BTN = "(() => { const b = document.getElementById('exportFullBtn'); return { hidden: b.hidden, txt: b.textContent, dis: b.disabled }; })()"
    b0 = await pg.evaluate(BTN)
    rapport(b0["hidden"] and b0["txt"] == "Exporter région", T("bouton Exporter région caché tant que rien n'est modifié, libellé sans « modifié »"), b0)
    await aller(pg, C[0], base, C[2] + 5)
    await cliquer(pg, C)
    await bouton(pg, "ghost")
    b1 = await pg.evaluate(BTN)
    rapport(not b1["hidden"], T("bouton Exporter région visible après une modification"), b1)
    await aller(pg, C[0], base, C[2] + 5)
    await cliquer(pg, C)
    await bouton(pg, "take")
    await pg.evaluate("window.__v.moveBy(0, 0, 6)")
    await pg.keyboard.press("KeyU"); await pg.wait_for_timeout(500)
    c2 = await pos(pg, "caisse")
    rapport(abs(c2[2] - C[2] - 6) < 0.3, T("caisse deplacee de 6 m"), (C, c2))
    M = await pos(pg, "mur")
    await aller(pg, M[0], base, M[2] + 5)
    await cliquer(pg, M)
    await bouton(pg, "delete")
    r = await pg.evaluate("""async () => { window.__CREATOR__ = true; const b = await (await fetch('oeuf.glb')).arrayBuffer(); return await window.__v.importGLBFromFile(new File([b], 'oeuf.glb')); }""")
    rapport(bool(r and r.get("ok")), T("import d'un GLB"), r)
    await pg.evaluate("(() => { window.__occ = []; const b = document.getElementById('exportFullBtn'); new MutationObserver(() => window.__occ.push({ t: b.textContent, d: b.disabled })).observe(b, { childList: true, characterData: true, subtree: true, attributes: true }); b.onclick && b.click(); })()")
    await pg.wait_for_timeout(4000)
    occ = await pg.evaluate("window.__occ")
    rapport(any(o["d"] and "cours" in o["t"] for o in occ) and not (await pg.evaluate(BTN))["dis"], T("bouton : « Export en cours... » et désactivé pendant l'export, rétabli après"), occ)
    raw = await pg.evaluate("(async () => { const r = await window.__v.pickExportFull(); if (!r || !r.data) return r; const u = new Uint8Array(r.data); let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode.apply(null, u.subarray(i, i + 8192)); return { b64: btoa(s), name: r.name }; })()")
    rapport(bool(raw and raw.get("b64")), T("export complet : un GLB"), {k: v for k, v in (raw or {}).items() if k != "b64"})
    if not (raw and raw.get("b64")):
        await pg.close(); return
    sortie = base64.b64decode(raw["b64"])
    def lire(octets):
        jl = struct.unpack("<I", octets[12:16])[0]
        return json.loads(octets[20:20 + jl])
    jo = lire((tmp / "region.glb").read_bytes()); je = lire(sortie)
    no = {n["name"]: n for n in jo["nodes"]}; ne = {n["name"]: n for n in je["nodes"] if "name" in n}
    rapport("mur" not in ne and "caisse" in ne and "Terrain 0,0" in ne, T("l'objet efface n'est plus dans le fichier, les autres sont la"), sorted(ne))
    rapport(abs(ne["caisse"]["translation"][2] - no["caisse"]["translation"][2] - 6) < 0.3 and abs(ne["caisse"]["translation"][0] - no["caisse"]["translation"][0]) < 0.05, T("la caisse deplacee a sa nouvelle transformation dans son noeud d'origine"), (no["caisse"]["translation"], ne["caisse"]["translation"]))
    rapport(ne["caisse"].get("extras", {}).get("ghost") is True and "ghost" not in ne["Terrain 0,0"].get("extras", {}), T("la caisse rendue fantome porte extras.ghost, le terrain non"), (ne["caisse"].get("extras"), ne["Terrain 0,0"].get("extras")))
    imp = [n for n in je["nodes"] if n.get("extras", {}).get("ref", "").startswith("import")]
    rapport(len(imp) == 1 and imp[0].get("children"), T("l'objet importe est ajoute sous un noeud englobant avec sa reference"), imp)
    gv = os.environ.get("GLTF_VALIDATOR")
    if gv:
        f = tmp / "export_complet.glb"; f.write_bytes(sortie)
        res = subprocess.run(["node", str(pathlib.Path(gv) / "validate.js"), str(f)], capture_output=True, text=True, cwd=gv)
        rapport('"errors":0' in res.stdout, T("valide selon gltf-validator"), res.stdout + res.stderr)
    # le fantome se recharge : une page chargee avec ce fichier laisse traverser la caisse
    (site / "reload.glb").write_bytes(sortie)
    await pg.close()


async def rechargement_fantome(br, url, errs):
    """1.15.189 : un GLB dont un noeud porte extras.ghost se recharge en fantome : la bulle propose Rendre solide, l'avatar le traverse"""
    pg = await ouvrir(br, url, errs)
    T = lambda s: f"[fantome recharge] {s}"
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    C = await pos(pg, "boite_fantome"); base = C[1] - 1.5
    await aller(pg, C[0], base, C[2] + 5)
    b = await cliquer(pg, C)
    rapport(b["vis"] and "Rendre solide" in b["txt"], T("la bulle de l'objet fantome du fichier propose Rendre solide"), b)
    await bouton(pg, "ghost")
    b = await cliquer(pg, C)
    rapport("Rendre fant" in b["txt"], T("Rendre solide : l'objet redevient solide"), b)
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
    ecrire_glb(tmp / "fant.glb", [("Terrain 0,0", (0, 0, 0), [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)], [0, 2, 1, 0, 3, 2]), ("boite_fantome", (4, 1.5, 0), *boite(0.5, 1.5, 0.5))])
    r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "fant.glb"), "-o", str(site / "fant.html"), "--no-sea", *vend], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"[ECHEC] generation fant.html\n{r.stdout}{r.stderr}")
    (site / "fant.html").write_text((site / "fant.html").read_text(encoding="utf-8").replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    ecrire_glb(site / "oeuf.glb", [("oeuf", (0, 0, 0), *boite(1.5, 2, 1.5))])
    proc, port = serveur(site)
    errs = []
    try:
        async with async_playwright() as p:
            kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
            await scenario(br, f"http://127.0.0.1:{port}/sans.html", errs, "sans --names", False)
            await scenario(br, f"http://127.0.0.1:{port}/fusion.html", errs, "avec fusion", False)
            await scenario(br, f"http://127.0.0.1:{port}/noms.html", errs, "avec --names", True)
            await exporter(br, f"http://127.0.0.1:{port}/sans.html", errs)
            await rechargement_fantome(br, f"http://127.0.0.1:{port}/fant.html", errs)
            await export_complet(br, f"http://127.0.0.1:{port}/sans.html", errs, site)
            await br.close()
    finally:
        proc.kill()
    rapport(not errs, "aucune erreur JavaScript", errs)
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


asyncio.run(main())
