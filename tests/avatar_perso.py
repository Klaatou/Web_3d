#!/usr/bin/env python3
"""Tests 1.16.69 : avatar personnel (GLB du visiteur, garde dans son navigateur).

 1. lecture : os reconnus sous les noms de Mixamo, VRoid, Blender, Unreal, 3ds Max, Grab3D ; taille 1,75 m, pieds a 0, face vers l'avant quel que soit le sens du fichier ;
    animations du fichier (avancee retiree) ou fabriquees par la page (repos, marche, course, assis, allonge) ; pied non attache au tibia ; fichier illisible, sans squelette ;
 2. page : fenetre, apercu, Tourner, Utiliser ; marche, assis, allonge ; couleur et pseudo changes ; retour a une forme simple et a l'avatar ; un autre visiteur voit la forme simple ;
    rechargement ; Retirer.
Personnage fabrique ici. AVATAR_GLB=FICHIER (facultatif) : le parcours de la partie 2 avec un vrai fichier. Non teste : Windows, Edge, ecran tactile reel.
Lancer : python tests/avatar_perso.py (apres python build.py)"""
import asyncio, base64, functools, http.server, json, math, os, struct, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from portes_createur import Handler
from asseoir import Page, region, assieds, W

NOMS = {"mixamo": ("mixamorig:Hips", "mixamorig:{c}UpLeg", "mixamorig:{c}Leg", "mixamorig:{c}Foot", "mixamorig:{c}Arm", "mixamorig:{c}ForeArm", "mixamorig:{c}Hand", ("Left", "Right")),
        "vroid": ("J_Bip_C_Hips", "J_Bip_{c}_UpperLeg", "J_Bip_{c}_LowerLeg", "J_Bip_{c}_Foot", "J_Bip_{c}_UpperArm", "J_Bip_{c}_LowerArm", "J_Bip_{c}_Hand", "LR"),
        "blender": ("hips", "thigh.{c}", "shin.{c}", "foot.{c}", "upper_arm.{c}", "forearm.{c}", "hand.{c}", "LR"),
        "unreal": ("pelvis", "thigh_{c}", "calf_{c}", "foot_{c}", "upperarm_{c}", "lowerarm_{c}", "hand_{c}", "lr"),
        "max": ("Bip01 Pelvis", "Bip01 {c} Thigh", "Bip01 {c} Calf", "Bip01 {c} Foot", "Bip01 {c} UpperArm", "Bip01 {c} Forearm", "Bip01 {c} Hand", "LR"),
        "grab3d": ("hips", "upperLeg.{c}", "lowerLeg.{c}", "foot.{c}", "upperArm.{c}", "lowerArm.{c}", "hand.{c}", "LR"),
        "kaykit": ("hips", "upperleg.{c}", "lowerleg.{c}", "foot.{c}", "upperarm.{c}", "lowerarm.{c}", "hand.{c}", "lr"),
        "inconnu": ("a", "b{c}", "c{c}", "d{c}", "e{c}", "f{c}", "g{c}", "12")}


def bonhomme(style="mixamo", tour=0.0, taille=1.0, marche=False, pied_libre=False, peau=True):
    """Personnage en T, un pave par os, tourne vers +Z (puis de tour radians)."""
    N = NOMS[style]; os_, i = [], {}                                              # nom, parent, position (monde), pave (min, max)
    def o(k, nom, par, p, a, b):
        i[k] = len(os_); os_.append((nom, i.get(par), p, a, b))
    o("racine", "rig", None, (0, 0, 0), None, None)
    o("bassin", N[0], "racine", (0, 1.0, 0), (-0.15, 0.95, -0.1), (0.15, 1.6, 0.1))
    for s, c in ((1, N[7][0]), (-1, N[7][1])):                                    # la gauche est a +X quand on regarde vers +Z
        x = s * 0.1; m = lambda a, b: ((min(a[0], b[0]), min(a[1], b[1]), min(a[2], b[2])), (max(a[0], b[0]), max(a[1], b[1]), max(a[2], b[2])))
        o("cuisse%d" % s, N[1].format(c=c), "bassin", (x, 0.9, 0), (x - 0.06, 0.5, -0.06), (x + 0.06, 0.9, 0.06))
        o("tibia%d" % s, N[2].format(c=c), "cuisse%d" % s, (x, 0.5, 0), (x - 0.05, 0.1, -0.05), (x + 0.05, 0.5, 0.05))
        o("pied%d" % s, N[3].format(c=c), "racine" if pied_libre else "tibia%d" % s, (x, 0.1, 0), (x - 0.05, 0, -0.05), (x + 0.05, 0.1, 0.2))
        o("bras%d" % s, N[4].format(c=c), "bassin", (s * 0.2, 1.5, 0), *m((s * 0.2, 1.45, -0.04), (s * 0.5, 1.55, 0.04)))
        o("avant%d" % s, N[5].format(c=c), "bras%d" % s, (s * 0.5, 1.5, 0), *m((s * 0.5, 1.46, -0.03), (s * 0.75, 1.54, 0.03)))
        o("main%d" % s, N[6].format(c=c), "avant%d" % s, (s * 0.75, 1.5, 0), *m((s * 0.75, 1.46, -0.03), (s * 0.85, 1.54, 0.03)))
    o("tete", "tete", "bassin", (0, 1.6, 0), (-0.1, 1.6, -0.1), (0.1, 1.9, 0.12))
    P, J, I = [], [], []
    for k, (_, _, _, a, b) in enumerate(os_):
        if not a:
            continue
        d = len(P)
        P += [(x, y, z) for z in (a[2], b[2]) for x, y in ((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]))]; J += [k] * 8
        I += [d + q for q in (0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4, 3, 6, 2, 3, 7, 6, 0, 7, 3, 0, 4, 7, 1, 2, 6, 1, 6, 5)]
    blob, bv, ac = b"", [], []
    def acc(d, ct, t, n, **k):
        nonlocal blob
        bv.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(d)}); blob += d + b"\0" * (-len(d) % 4); ac.append(dict({"bufferView": len(bv) - 1, "componentType": ct, "type": t, "count": n}, **k)); return len(ac) - 1
    f = lambda v: struct.pack("<%df" % len(v), *v)
    ap = acc(f([c for p in P for c in p]), 5126, "VEC3", len(P), min=[min(p[k] for p in P) for k in range(3)], max=[max(p[k] for p in P) for k in range(3)])
    aj = acc(b"".join(struct.pack("<4B", j, 0, 0, 0) for j in J), 5121, "VEC4", len(J)); aw = acc(f([1, 0, 0, 0] * len(J)), 5126, "VEC4", len(J)); ai = acc(struct.pack("<%dH" % len(I), *I), 5123, "SCALAR", len(I))
    ab = acc(f([c for _, _, p, _, _ in os_ for c in (1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -p[0], -p[1], -p[2], 1)]), 5126, "MAT4", len(os_))
    nodes = [{"name": n, "translation": [p[k] - (os_[pa][2][k] if pa is not None else 0) for k in range(3)]} for n, pa, p, _, _ in os_]
    for k, (_, pa, _, _, _) in enumerate(os_):
        if pa is not None:
            nodes[pa].setdefault("children", []).append(k)
    nodes.append(dict({"name": "corps", "mesh": 0}, **({"skin": 0} if peau else {}))); n = len(nodes)
    nodes.append({"children": [0, n - 1], "rotation": [0, math.sin(tour / 2), 0, math.cos(tour / 2)], "scale": [taille] * 3})   # noeud sans nom
    g = {"asset": {"version": "2.0"}, "nodes": nodes, "scenes": [{"nodes": [n]}], "scene": 0, "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.2, 0.5, 0.9, 1], "metallicFactor": 0}}],
         "meshes": [{"primitives": [{"attributes": dict({"POSITION": ap}, **({"JOINTS_0": aj, "WEIGHTS_0": aw} if peau else {})), "indices": ai, "material": 0}]}], "bufferViews": bv, "accessors": ac}
    if peau:
        g["skins"] = [{"joints": list(range(len(os_))), "inverseBindMatrices": ab}]
    if marche:      # le bassin avance de 2 m en une seconde ; le noeud sans nom est vise aussi
        t = acc(f([0, 0.5, 1]), 5126, "SCALAR", 3, min=[0], max=[1]); v = acc(f([0, 1, 0, 0, 1.05, 1, 0, 1, 2]), 5126, "VEC3", 3); w = acc(f([taille] * 9), 5126, "VEC3", 3)
        g["animations"] = [{"name": x, "samplers": [{"input": t, "output": v}, {"input": t, "output": w}], "channels": [{"sampler": 0, "target": {"node": i["bassin"], "path": "translation"}}, {"sampler": 1, "target": {"node": n, "path": "scale"}}]} for x in ("Walk_Left", "Walking")]
    g["buffers"] = [{"byteLength": len(blob)}]; js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    return struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob


# lit un fichier et mesure chaque pose dans le repere de l'avatar (-Z devant, +X a droite)
LIT = """async b64 => { const v = window.__v, u = Uint8Array.from(atob(b64), c => c.charCodeAt(0)), A = await v.avatarLire(u.buffer); if (A.erreur) return A;
  const V = v.scene.position.constructor, cv = document.createElement('canvas'); cv.width = cv.height = 64; const S = v.avatarScene(cv, A), out = { info: A.info, fait: A.fait, jeu: Object.keys(A.jeu).filter(k => A.jeu[k]), assise: A.assise, poses: {} };
  const mes = () => { const b = S.corps, r = {}; b.rotation.y = 0; b.position.y = 0; b.updateMatrixWorld(true); let y0 = 1e9, y1 = -1e9; const p = new V(), I = b.userData.glb; for (const m of I.peaux) for (let i = 0; i < m.geometry.attributes.position.count; i++) { m.getVertexPosition(i, p).applyMatrix4(m.matrixWorld); y0 = Math.min(y0, p.y); y1 = Math.max(y1, p.y); }
    r.y = [y0, y1]; for (const k in A.os) { const o = b.getObjectByName(A.os[k].name); r[k] = o.getWorldPosition(new V()).toArray(); } return r; };
  for (const k of ['idle', 'sit']) { S.pose(k); out.poses[k] = mes(); }
  for (const k of ['walk', 'run']) { S.pose(k); const I = S.corps.userData.glb, a = I.ac[k]; if (!a) continue; for (const q in I.ac) I.ac[q].setEffectiveWeight(q === k ? 1 : 0); out.poses[k] = []; for (let i = 0; i < 8; i++) { a.time = a.getClip().duration * i / 8; I.mx.update(0); out.poses[k].push(mes()); } }
  S.tourne(); S.pose('idle'); out.tour = mes(); S.ferme(); v.avatarLibere(A); return out; }"""
MOI = """(() => { const b = window.__v.monCorps; if (!b || !b.userData.glb) return null; b.updateWorldMatrix(true, true); const A = b.userData.glb.A, V = b.position.constructor, r = {}; for (const k in A.os) r[k] = b.getObjectByName(A.os[k].name).getWorldPosition(new V()).toArray(); return r; })()"""


async def lecture(v):
    print("--- 1. lecture"); lit = lambda d: v.ev(LIT, base64.b64encode(d).decode())
    for st in NOMS:
        r = await lit(bonhomme(st, tour=0.5 * math.pi * (len(st) % 4), taille=3.0 if st == "unreal" else 0.01 if st == "max" else 1)); p = r.get("poses", {})
        if st == "inconnu":
            rapport(not r["info"]["humain"] and r["jeu"] == [] and abs(p["idle"]["y"][1] - 1.75) < 0.01, "os inconnus : accepte, a la bonne taille, sans animation ajoutee", r); continue
        i, s = p["idle"], p["sit"]
        rapport(r["info"]["humain"] and abs(i["y"][0]) < 0.01 and abs(i["y"][1] - 1.75) < 0.01, st + " : os reconnus, 1,75 m, pieds a 0", (r["info"], i["y"]))
        rapport(i["cuisseL"][0] < -0.05 < 0.05 < i["cuisseR"][0] and i["avantL"][1] < i["brasL"][1] - 0.2, st + " : tourne vers l'avant, bras le long du corps", i)
        g = [(q["tibiaL"][2] - q["cuisseL"][2], q["piedL"][2] - q["tibiaL"][2] - (q["tibiaL"][2] - q["cuisseL"][2])) for q in p["walk"]]
        rapport(min(x for x, _ in g) < -0.1 and max(x for x, _ in g) > 0.1 and all(y > -0.03 for _, y in g), st + " : marche ajoutee, les genoux plient vers l'arriere", g)
        rapport(s["tibiaL"][2] < s["cuisseL"][2] - 0.25 and s["piedL"][1] < s["tibiaL"][1] - 0.25 and 0.6 < r["assise"] < s["cuisseL"][1], st + " : assis, cuisses devant, tibias vers le bas", (s, r["assise"]))
    t = r = await lit(bonhomme("mixamo")); rapport(abs(abs(t["tour"]["cuisseL"][2] - t["tour"]["cuisseR"][2]) - 0.18) < 0.05 and abs(t["tour"]["y"][1] - 1.75) < 0.01, "Tourner : un quart de tour", t["tour"])
    r = await lit(bonhomme("blender", pied_libre=True)); s = r["poses"]["sit"]
    rapport(abs(math.dist(s["piedL"], s["tibiaL"]) - 0.4 * 1.75 / 1.9) < 0.01 and s["piedL"][1] < s["tibiaL"][1] - 0.25, "pied non attache au tibia : il suit la jambe", s)
    r = await lit(bonhomme("mixamo", marche=True)); h = [q["hips"][2] for q in r["poses"]["walk"]]
    rapport(r["fait"] == {"idle": False, "walk": True, "run": False, "fly": False} and "run" not in r["jeu"] and max(h) - min(h) < 0.02, "marche du fichier (« Walking », pas « Walk_Left »), avancee retiree", (r["fait"], r["jeu"], h))
    e1, e2, e3 = [(await lit(d)).get("erreur") for d in (b"pas un glb, juste du texte", bonhomme(peau=False), bonhomme()[:-400])]
    rapport((e1, e2, e3) == ("file", "skin", "file"), "refuses : illisible, sans squelette, tronque", (e1, e2, e3))


async def page(v, br, url, fichier):
    print("--- 2. page"); p = v.pg; etat = lambda: v.ev("(() => ({ mien: !!window.__v.monAvatar, corps: !!(window.__v.monCorps && window.__v.monCorps.userData.glb), vis: JSON.parse(localStorage.getItem('glb2html_visitor') || '{}').avMine, etoile: [...document.querySelectorAll('#visAvRow button')].filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.id), vue: window.__v.view }))()")
    rapport(await v.ev("getComputedStyle(document.getElementById('visAvMine')).display") == "none", "sans fichier garde : pas de cinquieme vignette")
    await v.devant("Chaise", 3); await v.ev("window.__v.setView('fps')")
    await v.ev("document.getElementById('visAvFile').click()")
    mauvais = tmp / "mauvais.glb"; mauvais.write_bytes(b"rien"); await p.set_input_files("#avInput", str(mauvais)); await p.wait_for_function("document.getElementById('avRes').textContent.includes('illisible')", timeout=10000)
    rapport(await v.ev("document.getElementById('avUse').disabled"), "mauvais fichier : dit pourquoi, Utiliser reste gris")
    await p.set_input_files("#avInput", str(fichier)); await p.wait_for_function("!document.getElementById('avUse').disabled", timeout=30000); await p.wait_for_timeout(400)
    a = await v.ev("document.getElementById('avCanvas').toDataURL()"); await p.wait_for_timeout(300); b = await v.ev("document.getElementById('avCanvas').toDataURL()")
    rapport(len(a) > 3000 and a != b, "apercu qui marche", (len(a), a == b)); rapport("triangles" in await v.ev("document.getElementById('avRes').textContent"), "poids et triangles annonces")
    c = await v.ev("(() => { const r = document.getElementById('avCanvas').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()"); await p.mouse.move(*c); await p.mouse.down(); await p.mouse.move(c[0] + 100, c[1], steps=4); await p.mouse.up(); await v.ev("document.querySelector('#avWin [data-k=fly]').click()"); await p.wait_for_timeout(200)
    r = await v.ev("(() => { const e = document.getElementById('avWin').getBoundingClientRect(); return [e.left, e.top, innerWidth - e.right, innerHeight - e.bottom]; })()"); rapport(min(r) >= 0, "la fenetre tient dans l'ecran", r)
    await v.ev("document.getElementById('avUse').click()"); await p.wait_for_function("window.__v.monAvatar && window.__v.monCorps", timeout=10000); await p.wait_for_timeout(300); e = await etat()
    rapport(await v.ev("window.__v.monAvatar.tour") == 0, "1.16.70 : glisser sur l'apercu ne tourne que la vue")
    rapport(e["mien"] and e["corps"] and e["vis"] and e["etoile"] == ["visAvMine"] and e["vue"] == "tps", "Utiliser : en place, vu a la troisieme personne, vignette reperee", e)
    q = await Page().ouvrir(br, url, False); await q.pg.wait_for_function("window.__v.getPresence().peers.length > 0", timeout=20000)
    rapport(await q.ev("window.__v.getPresence().peers.map(x => x.av)") == [0] and not await q.ev("!!window.__v.monAvatar"), "un autre visiteur voit la forme simple"); await q.pg.close()
    x = lambda m: (m["tibiaL"][0] - m["cuisseL"][0], m["tibiaL"][1] - m["cuisseL"][1], m["tibiaL"][2] - m["cuisseL"][2]); m0 = x(await v.ev(MOI)); await p.keyboard.down("ArrowDown"); vus = []
    for _ in range(12):
        await p.wait_for_timeout(90); vus.append(math.dist(x(await v.ev(MOI)), m0))
    await p.keyboard.up("ArrowDown"); rapport(max(vus) > 0.03, "en marchant, les jambes bougent", vus)
    async def allure(maj):      # 1.16.72 : marche en marchant, course avec Maj
        POIDS = "(() => { const a = window.__v.monCorps.userData.glb.ac; return [a.walk ? a.walk.getEffectiveWeight() : -1, a.run ? a.run.getEffectiveWeight() : -1]; })()"
        if maj:
            await p.keyboard.down("Shift")
        await p.keyboard.down("ArrowUp"); await p.wait_for_timeout(1300); r = [await v.ev(POIDS)]
        for _ in range(4):
            await p.wait_for_timeout(100); r.append(await v.ev(POIDS))
        await p.keyboard.up("ArrowUp"); await p.keyboard.up("Shift"); await p.wait_for_timeout(300); return r
    for vit in (3.5, 1.6, 8):
        await v.ev("s => window.__v.setCfg({ walkSpeed: s })", vit); await v.ev("window.__v.teleportTo([0, window.__v.getWalk().pos[1] + 0.5, 12], 0)"); await p.wait_for_timeout(500); a = await allure(False); await v.ev("window.__v.teleportTo([0, window.__v.getWalk().pos[1] + 0.5, 12], 0)"); await p.wait_for_timeout(500); b = await allure(True)
        rapport(all(m > 0.9 and c < 0.1 for m, c in a) and all(c > 0.9 or c == -1 for m, c in b), "vitesse de region %.1f m/s : marche en marchant, course avec Maj" % vit, (a, b))
    await v.ev("window.__v.setCfg({ walkSpeed: 3.5 })"); await v.devant("Chaise", 3)
    await p.wait_for_timeout(1500); m1 = x(await v.ev(MOI)); rapport(abs(m1[1] - m0[1]) < 0.03 and abs(math.hypot(m1[0], m1[2]) - math.hypot(m0[0], m0[2])) < 0.04, "a l'arret : pose de repos", (m0, m1))
    PEN = "(() => { const b = window.__v.monCorps, w = b.userData.glb ? b.userData.glb.ac : {}; return { a: b.rotation.x, y: b.position.y, fly: w.fly ? w.fly.getEffectiveWeight() : 0, marche: (w.walk ? w.walk.getEffectiveWeight() : 0) + (w.run ? w.run.getEffectiveWeight() : 0), b: b.userData.limbs.map(l => l.o.rotation.x) }; })()"
    async def vol(nom, glb):      # 1.16.70 : en vol : pose de vol, corps penche en avancant, droit a l'arret ; au sol : comme avant
        await v.ev("window.__v.toggleFly()"); await p.wait_for_timeout(200); await p.keyboard.down("PageUp"); await p.wait_for_timeout(500); await p.keyboard.up("PageUp"); await p.keyboard.down("ArrowDown"); await p.wait_for_timeout(1300); a = await v.ev(PEN)
        if os.environ.get("AVATAR_PNG"):
            await p.screenshot(path=os.environ["AVATAR_PNG"].replace(".png", "_vol%d.png" % glb))
        await p.keyboard.up("ArrowDown"); await p.wait_for_timeout(1600); b = await v.ev(PEN); await v.ev("window.__v.toggleFly()"); await p.wait_for_timeout(2500); c = await v.ev(PEN)
        rapport(a["a"] < -0.5 and (a["fly"] > 0.9 and a["marche"] < 0.1 if glb else True) and abs(b["a"]) < 0.05 and (b["fly"] > 0.9 if glb else True) and abs(c["a"]) < 0.01 and abs(c["y"]) < 0.01 and c["fly"] < 0.02, nom + " : en vol, penche en avancant, droit a l'arret, normal au sol", (a, b, c))
    await vol("avatar personnel", True)
    await v.ev("window.__v.setMyColor(0x12ab34)"); await v.ev("window.__v.setName('Autre')"); await p.wait_for_timeout(300); rapport((await etat())["corps"] and await v.ev(MOI), "couleur et pseudo changes : l'avatar reste")
    c = await v.devant("Chaise", 3); await v.ev("window.__v.setView('fps')"); _, w = await assieds(v, "Chaise", dy=0.35, dz=0.25); await v.ev("window.__v.setView('tps')"); await p.wait_for_timeout(300); m = await v.ev(MOI); A = await v.ev("({ a: window.__v.monAvatar.assise, y: window.__v.monCorps.position.y })")
    rapport(w and w["sit"] and abs(A["a"] + A["y"] - 0.5) < 0.001 and m["tibiaL"][1] - w["p"][1] > 0.3 and math.hypot(m["tibiaL"][0] - m["cuisseL"][0], m["tibiaL"][2] - m["cuisseL"][2]) > 2 * abs(m["tibiaL"][1] - m["cuisseL"][1]), "assis sur la chaise : dessous des cuisses sur l'assise, cuisses a plat", (w, m, A))
    if os.environ.get("AVATAR_PNG"):
        await p.screenshot(path=os.environ["AVATAR_PNG"])
    await v.ev("window.__v.adjusting = true; window.__v.adjustLie = true"); await p.wait_for_timeout(300); m = await v.ev(MOI)
    rapport(abs(m["tibiaL"][1] - m["cuisseL"][1]) < 0.12 and abs(m["brasL"][1] - m["cuisseL"][1]) < 0.2, "allonge : a plat", m); await v.ev("window.__v.adjustLie = false; window.__v.adjusting = false")
    await p.keyboard.press("Space"); await p.wait_for_timeout(500); m = await v.ev(MOI); rapport(abs(m["tibiaL"][1] - m["cuisseL"][1]) > 0.8 * math.dist(m["tibiaL"], m["cuisseL"]), "debout de nouveau", m)
    await v.ev("document.getElementById('visAvT2').click()"); await p.wait_for_timeout(300); e = await etat(); rapport(not e["mien"] and not e["corps"] and e["etoile"] == ["visAvT2"], "une forme simple remplace l'avatar", e); await vol("robot", False)
    await v.ev("document.getElementById('visAvMine').click()"); await p.wait_for_function("window.__v.monAvatar", timeout=10000); await p.wait_for_timeout(200); e = await etat(); rapport(e["corps"] and e["etoile"] == ["visAvMine"], "un clic sur sa vignette le remet, sans choisir le fichier", e)
    await p.reload(); await p.wait_for_function("window.__v && window.__v.monAvatar", timeout=40000); rapport(await v.ev("!document.querySelector('#visAvMine img').hidden && document.querySelector('#visAvMine img').src.length > 1000"), "apres rechargement : avatar et vignette retrouves")
    await v.ev("document.getElementById('visAvFile').click()"); await p.wait_for_function("!document.getElementById('avUse').disabled", timeout=30000); await v.ev("document.getElementById('avTurn').click(); document.getElementById('avUse').click()"); await p.wait_for_timeout(700)
    rapport(await v.ev("window.__v.monAvatar.tour") == 1, "Tourner puis Utiliser : garde")
    await p.reload(); await p.wait_for_function("window.__v && window.__v.monAvatar", timeout=40000); rapport(await v.ev("window.__v.monAvatar.tour") == 1, "le quart de tour est retrouve apres rechargement")
    await v.ev("document.getElementById('visAvFile').click()"); await v.ev("document.getElementById('avRemove').click()"); await p.wait_for_timeout(600); await p.reload(); await p.wait_for_function("window.__v", timeout=40000); await p.wait_for_timeout(1000); e = await etat()
    rapport(not e["mien"] and not e["vis"] and await v.ev("getComputedStyle(document.getElementById('visAvMine')).display") == "none" and e["etoile"] == ["visAvT2"], "Retirer : oublie pour de bon", e)


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site_av"; site.mkdir(); region(site / "reg.glb"); pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("
    html(site / "reg.glb", "--shared-shell", site / "index.html", "-o", site / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "avp")
    t = (site / "index.html").read_text(encoding="utf-8"); (site / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html?region=reg"; fichier = os.environ.get("AVATAR_GLB")
    if not fichier:
        fichier = tmp / "bonhomme.glb"; fichier.write_bytes(bonhomme("grab3d"))
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            v = await Page().ouvrir(br, url, False); await lecture(v); await page(v, br, url, fichier)
            rapport(not v.o.errs, "aucune erreur de page", v.o.errs[:3])
        finally:
            await br.close(); pres.kill(); srv.shutdown()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
