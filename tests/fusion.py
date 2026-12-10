#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fusion des elements opaques (lot 1.14.22) : --merge-static / cle mergeStatic, cartouche « Qualite », question de lenteur au premier lancement.

Region synthetique : ~40 boites partageant un materiau (dont des boites en miroir, des instances d'une meme geometrie), une tour dont le mesh a des ENFANTS
(un panneau transparent et un toit : le prim racine d'un linkset), un mur (collisions), une porte ignoree (--walk-ignore), un mesh lie a une zone.
Verifie : meme image (canvas) qu'une page sans fusion, moins d'appels de dessin, le panneau transparent enfant reste affiche, clics sur les memes noms,
collisions identiques (marche contre le mur et a travers la porte), defaire / refaire a chaud, zone liee ajoutee apres coup, cartouche (cases, bulles,
mesure), question « rendu leger » quand le rendu est lent sans etre logiciel.
Prerequis : python build.py ; pip install playwright. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/fusion.py
"""
import asyncio, json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *

# --- glb : cube 2 x 2 x 2 (positions + normales + indices) partage par toutes les instances ; 4 materiaux
cube = []
for n, (a, b) in (((1, 0, 0), ((0, 1, 0), (0, 0, 1))), ((-1, 0, 0), ((0, 0, 1), (0, 1, 0))), ((0, 1, 0), ((0, 0, 1), (1, 0, 0))),
                  ((0, -1, 0), ((1, 0, 0), (0, 0, 1))), ((0, 0, 1), ((1, 0, 0), (0, 1, 0))), ((0, 0, -1), ((0, 1, 0), (1, 0, 0)))):
    for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        cube.append(tuple(n[i] + s * a[i] + t * b[i] for i in range(3)) + n)
pos = b"".join(struct.pack("<6f", *v) for v in cube)
idx = b"".join(struct.pack("<6H", 4 * f, 4 * f + 1, 4 * f + 2, 4 * f, 4 * f + 2, 4 * f + 3) for f in range(6))
quad = struct.pack("<24f", -40, 0, -40, 0, 1, 0, 40, 0, -40, 0, 1, 0, 40, 0, 40, 0, 1, 0, -40, 0, 40, 0, 1, 0)
qidx = struct.pack("<6H", 0, 2, 1, 0, 3, 2)
blob = pos + idx + quad + qidx
blob += b"\0" * ((4 - len(blob) % 4) % 4)
mat = lambda r, g, b, a=1.0, mode="OPAQUE": {"pbrMetallicRoughness": {"baseColorFactor": [r, g, b, a], "metallicFactor": 0, "roughnessFactor": 0.8}, "alphaMode": mode, "doubleSided": False}
nodes = []
def box(name, p, s=(1, 1, 1), m=0, children=None):
    nodes.append({"name": name, "mesh": m, "translation": list(p), "scale": list(s), **({"children": children} if children else {})})
    return len(nodes) - 1
roots = []
i = 0
for x in (-12, -6, 0, 6, 12):
    for z in (-24, -18, -12, 12, 18):
        roots.append(box(f"box_{i}", (x, 1, z), (-1 if i % 5 == 2 else 1, 1, 1))); i += 1   # i % 5 == 2 : miroir (determinant negatif)
for k in range(8):
    roots.append(box(f"vert_{k}", (-18 + 5 * k, 1, -30), m=1))
vitre = box("vitre", (0, 3, 0), (1.2, 1.2, 0.1), m=2)
toit = box("toit", (0, 2.5, 0), (0.8, 0.5, 0.8), m=0)
roots.append(box("tour", (-24, 1, -6), (1, 1, 1), m=0, children=[vitre, toit]))   # le mesh de la tour a des enfants
roots.append(box("mur", (0, 2, 0), (6, 2, 0.3)))
roots.append(box("porte_1", (10, 2, 0), (1, 2, 0.3)))
roots.append(box("cible", (-12, 1, 6)))
roots.append(len(nodes)); nodes.append({"name": "sol", "mesh": 3})
g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
     "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(pos), "byteStride": 24}, {"buffer": 0, "byteOffset": len(pos), "byteLength": len(idx)},
                     {"buffer": 0, "byteOffset": len(pos) + len(idx), "byteLength": len(quad), "byteStride": 24}, {"buffer": 0, "byteOffset": len(pos) + len(idx) + len(quad), "byteLength": len(qidx)}],
     "accessors": [{"bufferView": 0, "componentType": 5126, "count": 24, "type": "VEC3", "min": [-1, -1, -1], "max": [1, 1, 1]},
                   {"bufferView": 0, "byteOffset": 12, "componentType": 5126, "count": 24, "type": "VEC3"},
                   {"bufferView": 1, "componentType": 5123, "count": 36, "type": "SCALAR"},
                   {"bufferView": 2, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-40, 0, -40], "max": [40, 0, 40]},
                   {"bufferView": 2, "byteOffset": 12, "componentType": 5126, "count": 4, "type": "VEC3"},
                   {"bufferView": 3, "componentType": 5123, "count": 6, "type": "SCALAR"}],
     "materials": [mat(0.8, 0.2, 0.2), mat(0.2, 0.7, 0.3), mat(0.2, 0.3, 0.9, 0.5, "BLEND"), mat(0.6, 0.6, 0.6)],
     "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "indices": 2, "material": m}]} for m in (0, 1, 2)]
               + [{"primitives": [{"attributes": {"POSITION": 3, "NORMAL": 4}, "indices": 5, "material": 3}]}],
     "nodes": nodes, "scenes": [{"nodes": roots}], "scene": 0}
js = json.dumps(g).encode(); js += b" " * ((4 - len(js) % 4) % 4)
GLB = tmp / "fusion.glb"
GLB.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
ZONES = tmp / "fusion.zones.json"
Z1 = {"id": "u", "type": "url", "target": "https://exemple.invalid/u", "frame": True, "mesh": "cible", "showName": True, "x": -12, "y": 2, "z": 6}
Z2 = {"id": "u2", "type": "url", "target": "https://exemple.invalid/u2", "frame": True, "mesh": "box_3", "showName": True, "x": -12, "y": 2, "z": 12}
ZONES.write_text(json.dumps([Z1]), encoding="utf-8")

site = tmp / "site"; site.mkdir()
for nom, extra in (("base", []), ("fus", ["--merge-static"])):
    html(GLB, "-o", site / f"{nom}.html", "--zones", ZONES, "--walk-ignore", "porte", "--no-sea", *extra)
for nom in ("base", "fus"):
    cfg = json.loads((site / f"{nom}.html").read_text(encoding="utf-8").split('id="cfg">', 1)[1].split("</script>", 1)[0])
    rapport(cfg.get("mergeStatic") is (nom == "fus"), f"{nom} : la cle mergeStatic de la configuration vaut {nom == 'fus'}", cfg.get("mergeStatic"))
aide = run(DIST / "glb2html.py", "--help").stdout
rapport("--merge-static" in aide and "--no-merge-static" in aide, "l'aide de glb2html decrit --merge-static / --no-merge-static")

CAM = "(() => { const v = window.__viewer; v.camera.position.set(8, 16, 42); v.controls.target.set(-4, 1, -8); v.controls.update(); v.camera.updateMatrixWorld(true); v.renderer.render(v.scene, v.camera); return 0; })()"
SHOT = "(() => { const v = window.__viewer; v.renderer.render(v.scene, v.camera); return v.renderer.domElement.toDataURL('image/png'); })()"
CALLS = "(() => { const v = window.__viewer; v.renderer.render(v.scene, v.camera); return v.renderer.info.render.calls; })()"
DRAWN = "(() => { const v = window.__viewer, r = v.renderer, names = [], orig = r.renderBufferDirect; r.renderBufferDirect = function (camera, scene, geometry, material, object, group) { let d = ''; try { const p = object.position.clone().setFromMatrixPosition(object.matrixWorld).project(camera); d = ' m=' + ((object.userData && object.userData.marker) || '-') + ' z=' + ((object.parent && object.parent.userData && object.parent.userData.zoneId) || '-') + ' ndc=' + p.x.toFixed(2) + ',' + p.y.toFixed(2) + ',' + p.z.toFixed(2) + ' fc=' + (object.frustumCulled ? 1 : 0) + ' geo=' + ((geometry && geometry.type) || '?') + ' par=' + ((object.parent && (object.parent.name || object.parent.type)) || '-'); } catch (e) { d = ' ?'; } names.push(((object && (object.name || object.type)) || '?') + ' [' + ((material && material.type) || '?') + ']' + (group ? ' g' + group.materialIndex : '') + d); return orig.apply(this, arguments); }; try { r.render(v.scene, v.camera); } finally { r.renderBufferDirect = orig; } return { calls: r.info.render.calls, names: names.sort(), cam: [v.camera.fov, Number(v.camera.aspect.toFixed(4)), window.innerWidth, window.innerHeight, r.domElement.width, r.domElement.height] }; })()"   # diagnostic (1.15.5) : chaque vrai appel de dessin, avec repere de zone, position a l'ecran et camera
SPOOF = """(() => { for (const C of [window.WebGLRenderingContext, window.WebGL2RenderingContext]) { if (!C) continue; const f = C.prototype.getParameter;
  C.prototype.getParameter = function (p) { return (p === 0x1F01 || p === 0x9246) ? 'NVIDIA GeForce GTX 1060' : f.call(this, p); }; } })();"""   # le rendu n'est plus « logiciel » pour la page


def pixels(a, b):
    import base64, io
    from PIL import Image, ImageChops
    ia, ib = (Image.open(io.BytesIO(base64.b64decode(u.split(",")[1]))).convert("RGB") for u in (a, b))
    d = ImageChops.difference(ia, ib).convert("L").point(lambda v: 255 if v > 10 else 0)
    return sum(1 for v in d.getdata() if v), ia.size[0] * ia.size[1]


async def main():
    from playwright.async_api import async_playwright
    proc, port = serveur(site)
    try:
        async with async_playwright() as p:
            kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
            res = {}
            for nom in ("base", "fus"):
                o = Onglet(br); await o.ouvrir(f"http://127.0.0.1:{port}/{nom}.html")
                await o.ev("document.getElementById('lightAskNo') && document.getElementById('lightAskNo').click()")
                await o.ev(CAM)
                r = {"o": o, "img": await o.ev(SHOT), "calls": await o.ev(CALLS), "drawn": await o.ev(DRAWN), "stats": await o.ev("window.__viewer.mergeStats()")}
                # clics : tout le canvas, memes points ; viewer.pickOrbit
                await o.ev("window.__picks = []; window.__viewer.pickOrbit = true; window.__viewer.onPick = i => window.__picks.push(i ? i.mesh : null)")
                r["picks"] = await o.ev("""(() => { const d = window.__viewer.renderer.domElement, b = d.getBoundingClientRect(); window.__picks = []; d.setPointerCapture = () => {}; d.releasePointerCapture = () => {};
                    for (let gx = 1; gx < 12; gx++) for (let gy = 1; gy < 8; gy++) { const x = b.left + gx * b.width / 12, y = b.top + gy * b.height / 8; window.__n = window.__picks.length;
                        d.dispatchEvent(new PointerEvent('pointerdown', { clientX: x, clientY: y, bubbles: true })); d.dispatchEvent(new MouseEvent('click', { clientX: x, clientY: y, bubbles: true }));
                        if (window.__picks.length === window.__n) window.__picks.push('(zone ou rien)'); }
                    return window.__picks; })()""")
                res[nom] = r
            b, f = res["base"], res["fus"]
            # 1.15.89 : un contexte WebGL perdu (vu sous Windows avec l'ancienne option --use-gl=swiftshader : rendu sur la vraie carte graphique) fait sortir render() avant tout dessin :
            # compteur reste d'un rendu precedent, image vide ; le dire en clair plutot que de comparer des images vides
            for nom in ("base", "fus"):
                perdu = await res[nom]["o"].ev("window.__viewer.renderer.getContext().isContextLost()")
                rapport(not perdu, f"{nom} : contexte WebGL actif (sinon les comparaisons d'images et d'appels qui suivent n'ont pas de sens)")
            st = f["stats"] or {}
            rapport(b["stats"] is None, "sans l'option : aucune fusion", b["stats"])
            rapport(st.get("merged", 0) >= 30 and st.get("groups", 0) >= 2, "avec l'option : plus de 30 elements fusionnes en blocs", st)
            rapport(st.get("skipped", {}).get("linked") == 1 and st.get("skipped", {}).get("ignored", 0) >= 1 and st.get("skipped", {}).get("transparent") == 1,
                    "un mesh lie a une zone, la porte ignoree et le panneau transparent restent a part", st.get("skipped"))
            rapport(f["calls"] <= b["calls"] - 15, f"moins d'appels de dessin ({b['calls']} -> {f['calls']})", [b["calls"], f["calls"]])
            n, tot = pixels(b["img"], f["img"])
            rapport(n <= tot * 0.0005, f"meme image que la page sans fusion ({n} pixels sur {tot})", n)
            vis = await f["o"].ev("""(() => { const v = window.__viewer, o = v.scene.getObjectByName('vitre'), t = v.scene.getObjectByName('tour'), q = v.scene.getObjectByName('toit');
                return { vitre: !!o && o.visible && o.layers.mask === 1 && o.geometry.attributes.position.count > 0, toit: !!q && q.layers.mask === 1,
                         tourVide: t.geometry.attributes.position.count === 0, tourVisible: t.visible }; })()""")
            rapport(vis["vitre"] and vis["toit"] and vis["tourVisible"], "les enfants du mesh racine (panneau transparent, toit) ne sont ni caches ni fusionnes a tort", vis)
            noms = lambda l: [x for x in l]
            rapport(noms(b["picks"]) == noms(f["picks"]) and sum(1 for x in b["picks"] if x) >= 10, f"clics : memes noms d'elements ({sum(1 for x in b['picks'] if x)} touches sur {len(b['picks'])})",
                    [(i, x, y) for i, (x, y) in enumerate(zip(b["picks"], f["picks"])) if x != y][:5])
            # collisions : contre le mur (x=0) et a travers la porte ignoree (x=10)
            fin = {}
            for nom in ("base", "fus"):
                o = res[nom]["o"]; fin[nom] = []
                mp = await o.ev("window.__viewer.model.position.toArray()")
                for x in (0, 10):
                    await o.ev("window.__viewer.walkStop()")
                    await o.walk(pos=(x + mp[0], mp[1], 8 + mp[2]), yaw=0)
                    t = await o.tenir(["KeyW"], 60, 0.1)
                    fin[nom].append([round(t[-1]["pos"][0] - mp[0], 2), round(t[-1]["pos"][1] - mp[1], 2), round(t[-1]["pos"][2] - mp[2], 2)])
                await o.ev("window.__viewer.walkStop()")
            rapport(fin["base"] == fin["fus"] and 0.3 < fin["base"][0][2] < 2 and fin["base"][1][2] < -2, "collisions identiques : arret contre le mur, passage a travers la porte ignoree", fin)
            # defaire / refaire a chaud
            o = res["fus"]["o"]
            await o.ev("window.__viewer.setCfg({ mergeStatic: false })")
            await o.ev(CAM)
            await o.ev("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(0))))")   # 1.15.6 : deux images de la page avant de compter : le cercle d'atterrissage (landingTick) n'est affiche qu'a l'image suivant walkStop
            off_ms = await o.ev("window.__viewer.mergeStats()"); drawn_off = await o.ev(DRAWN); off = [off_ms, drawn_off["calls"]]   # un seul rendu : le compteur et la liste des appels (1.15.3)
            img_off = await o.ev(SHOT)
            from collections import Counter
            bn, on = b["drawn"]["names"], drawn_off["names"]
            manque = list((Counter(bn) - Counter(on)).elements())[:15]; en_plus = list((Counter(on) - Counter(bn)).elements())[:15]
            rapport(off[0] is None and off[1] == b["calls"], f"defaire la fusion a chaud : on retrouve {b['calls']} appels", [off, "appels et liste au depart :", b["drawn"]["calls"], len(bn), "apres :", drawn_off["calls"], len(on), "dessines au depart et plus apres :", manque, "dessines apres et pas au depart :", en_plus, "camera (fov, ratio, fenetre, canvas) au depart :", b["drawn"]["cam"], "apres :", drawn_off["cam"]])
            n2, _ = pixels(b["img"], img_off)
            rapport(n2 <= tot * 0.0005, f"apres l'avoir defaite, meme image que la page sans fusion ({n2} pixels)", n2)
            await o.ev("window.__viewer.setCfg({ mergeStatic: true })")
            await o.ev(CAM)
            on = [await o.ev("window.__viewer.mergeStats() && window.__viewer.mergeStats().merged"), await o.ev(CALLS)]
            rapport(on[0] == st["merged"] and on[1] == f["calls"], "refaire la fusion a chaud : meme resultat", [on, st["merged"], f["calls"]])
            # zone liee ajoutee apres coup
            await o.ev(f"window.__viewer.setZones([{json.dumps(Z1)}, {json.dumps(Z2)}], {{ editor: false }})")
            ap = await o.ev("""(() => { const v = window.__viewer, q = v.scene.getObjectByName('box_3'); const s = v.mergeStats();
                return { linked: s.skipped.linked, vide: q.geometry.attributes.position.count === 0, couche: q.layers.mask }; })()""")
            rapport(ap == {"linked": 2, "vide": False, "couche": 1}, "une zone liee ajoutee apres la fusion rend son mesh a part", ap)
            # editeur de zones : pas de fusion
            await o.ev("window.__viewer.setZones([], { editor: true }); window.__viewer.setCfg({ mergeStatic: false }); window.__viewer.setCfg({ mergeStatic: true })")
            rapport(await o.ev("window.__viewer.mergeStats()") is None, "dans l'editeur de zones, la fusion ne s'applique pas")
            rapport(not any(res[n_]["o"].errs for n_ in res), "aucune erreur JavaScript", [res[n_]["o"].errs[:2] for n_ in res])
            for nom in res:
                await res[nom]["o"].ctx.close()

            # --- cartouche « Qualite »
            for nom in ("base", "fus"):
                o = Onglet(br); await o.ouvrir(f"http://127.0.0.1:{port}/{nom}.html")
                await o.ev("document.getElementById('lightAskNo') && document.getElementById('lightAskNo').click()")
                s = await o.ev("""(() => { const q = document.getElementById('qualPanel'); return { ouvert: !q.hidden, rows: [...q.querySelectorAll('.qrow')].map(l => [l.textContent, l.dataset.tip.length > 40, l.querySelector('input').checked]),
                    live: document.getElementById('qualLive').textContent }; })()""")
                rapport(s["ouvert"] and [r[0] for r in s["rows"]] == ["Haute résolution", "Rendu léger", "Fusion des éléments"] and all(r[1] for r in s["rows"]),
                        f"{nom} : a la premiere visite le cartouche est ouvert, trois cases avec leur bulle", s)
                rapport(s["rows"][2][2] is (nom == "fus") and s["rows"][1][2] is False, f"{nom} : la case Fusion reflete la configuration de la page, le rendu leger est decoche", s["rows"])
                await o.pg.wait_for_timeout(1300)
                live = await o.txt("qualLive")
                rapport("appels de dessin" in live and "triangles" in live, f"{nom} : la mesure en direct s'affiche", live)
                rapport(live.count("\n") == 1 and live.split("\n")[0].endswith("triangles"), f"{nom} : les images par seconde (ou l'image fixe) sont sur leur propre ligne", live)
                await o.pg.click("#qualMerge"); await o.pg.wait_for_timeout(500)
                m1 = await o.ev("[document.getElementById('qualMerge').checked, window.__viewer.mergeStats() !== null, window.__viewer.cfg.mergeStatic]")
                # 1.14.25 : la bulle d'une case suit le survol ou le clavier, jamais un clic de souris (le focus de la case cliquee la gardait ouverte)
                BUL = "[...document.querySelectorAll('#qualPanel .qrow')].map(l => { const c = getComputedStyle(l, '::after').content; return c !== 'none' && c !== 'normal'; })"
                await o.pg.mouse.move(2, 2); b0 = await o.ev(BUL)
                await o.pg.hover("#qualRetina"); b1 = await o.ev(BUL)
                await o.pg.mouse.move(2, 2); await o.pg.keyboard.press("Shift+Tab"); b2 = await o.ev(BUL)
                rapport(b0 == [False, False, False] and b1 == [True, False, False] and b2 == [False, True, False], f"{nom} : apres un clic de souris aucune bulle ne reste ouverte ; survol et clavier l'ouvrent", [b0, b1, b2])
                await o.pg.click("#qualLight"); await o.pg.wait_for_timeout(600)
                m2 = await o.ev("[document.getElementById('qualLight').checked, document.getElementById('qualMerge').checked, window.__viewer.mergeStats() !== null, window.__viewer.cfg.pixelScale, document.getElementById('lightOn').checked]")
                rapport(m1 == [nom != "fus", nom != "fus", nom != "fus"] and m2 == [True, True, True, 0.5, True],
                        f"{nom} : la case Fusion bascule en direct ; le rendu leger coche la fusion et se retrouve dans Reglages", [m1, m2])
                # 1.14.24 : decocher le rendu leger (cartouche, puis Reglages) laisse la fusion cochee ; le cocher dans Reglages l'active avec le reste du paquet
                await o.pg.click("#qualLight"); await o.pg.wait_for_timeout(600)
                m3 = await o.ev("[document.getElementById('qualLight').checked, document.getElementById('qualMerge').checked, window.__viewer.mergeStats() !== null, window.__viewer.cfg.pixelScale, document.getElementById('lightOn').checked]")
                await o.ev("document.getElementById('lightOn').click()"); await o.pg.wait_for_timeout(600)
                m4 = await o.ev("[document.getElementById('qualLight').checked, document.getElementById('qualMerge').checked, window.__viewer.mergeStats() !== null, window.__viewer.cfg.pixelScale, document.getElementById('lightOn').checked]")
                await o.ev("document.getElementById('lightOn').click()"); await o.pg.wait_for_timeout(600)
                m5 = await o.ev("[document.getElementById('qualLight').checked, document.getElementById('qualMerge').checked, window.__viewer.mergeStats() !== null, window.__viewer.cfg.pixelScale, document.getElementById('lightOn').checked]")
                rapport(m3 == [False, True, True, 1, False] and m4 == [True, True, True, 0.5, True] and m5 == [False, True, True, 1, False],
                        f"{nom} : decocher le rendu leger (cartouche ou Reglages) laisse la fusion cochee", [m3, m4, m5])
                om = await o.ev("[document.getElementById('optMerge').checked, document.getElementById('optQual').checked, document.getElementById('qual').hidden]")
                await o.ev("document.getElementById('optMerge').click()"); await o.pg.wait_for_timeout(400)
                om2 = await o.ev("[document.getElementById('optMerge').checked, document.getElementById('qualMerge').checked, window.__viewer.mergeStats() !== null]")
                rapport(om == [True, True, False] and om2 == [False, False, False], f"{nom} : la fusion est aussi dans Reglages, synchronisee avec le cartouche", [om, om2])
                await o.pg.click("#qualClose")
                c1 = await o.ev("[document.getElementById('qual').hidden, document.getElementById('optQual').checked]")
                await o.pg.reload(); await o.pg.wait_for_function("document.getElementById('msg') === null && window.__viewer", timeout=40000)
                c2 = await o.ev("[document.getElementById('qual').hidden, document.getElementById('optQual').checked]")
                await o.ev("document.getElementById('optsPanel').hidden = false")
                await o.ev("document.getElementById('optQual').click()")
                c3 = await o.ev("[document.getElementById('optsPanel').hidden, document.getElementById('qual').hidden, document.getElementById('optQual').checked]")
                rapport(c1 == [True, False] and c2 == [True, False] and c3 == [True, False, True], f"{nom} : la croix retire le cartouche (retenu a la visite suivante), la case de Reglages le rend et referme Reglages", [c1, c2, c3])
                await o.pg.click("#qualBtn"); await o.pg.reload(); await o.pg.wait_for_function("document.getElementById('msg') === null && window.__viewer", timeout=40000)
                ferme = await o.ev("document.getElementById('qualPanel').hidden")
                rapport(ferme is True, f"{nom} : replie par le visiteur, le cartouche reste replie a la visite suivante", ferme)
                rapport(not o.errs, f"{nom} : aucune erreur JavaScript", o.errs[:2])
                await o.ctx.close()

            # --- question de lenteur : rendu non logiciel (nom de carte simule) mais rendu complet mesure trop lent
            for lent, attendu in ((90, True), (5, False)):
                o = Onglet(br); await o.ouvrir(f"http://127.0.0.1:{port}/base.html", init=STUB + SPOOF)
                await o.ev(f"window.__viewer.benchRender = () => {lent}")
                await o.pg.wait_for_timeout(2600)
                await o.ev("document.getElementById('fxHint') && document.getElementById('fxHint').click()")   # les propositions attendent derriere l'icone (Reglages > Propositions d'effets)
                q = await o.ev("(() => { const b = document.getElementById('lightAsk'); return b ? b.textContent : null; })()")
                rapport((q is not None and "lente" in q) is attendu, f"rendu mesure a {lent} ms : question « rendu leger » {'posee' if attendu else 'non posee'}", q)
                if attendu:
                    await o.pg.click("#lightAskYes"); await o.pg.wait_for_timeout(500)
                    e = await o.ev("[window.__viewer.cfg.pixelScale, window.__viewer.mergeStats() !== null]")
                    rapport(e == [0.5, True], "« oui » : rendu leger et fusion", e)
                await o.ctx.close()
            await br.close()
    finally:
        proc.terminate()

asyncio.run(main())
sys.exit(1 if bad else 0)
