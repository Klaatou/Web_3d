#!/usr/bin/env python3
"""Option --no-export / --allow-export (1.15.200) : le bouton Exporter d'un objet (bulle du clic) est cache aux visiteurs, le createur le garde.

Verifie :
 - glb2html : sans option, pas de cle noExport ; --no-export ecrit noExport: true ; --allow-export la retire ; la derniere option l'emporte ;
 - glb2html --update (mode modulaire) : sans option la config existante est gardee telle quelle ; --no-export ajoute la cle ; --allow-export la retire ;
 - la page (Chromium sans tete) : page sans option, bulle avec Exporter ; page --no-export, bulle sans Exporter pour un visiteur, avec Exporter
   quand la cle du salon est retenue (createur) ; aucune erreur JavaScript.
Non teste ici : oars2site (tests/oars2site.py), mode tuiles, Windows, Edge.
Prerequis : pip install playwright ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/sans_export.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, json, os, pathlib, re, socket, struct, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_sans_export_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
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


def glb2html(*args):
    return subprocess.run([sys.executable, str(DIST / "glb2html.py"), *args, *vend], capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, env=ENV)


def a_la_cle(texte):
    return re.search(r'"noExport"\s*:\s*true', texte) is not None


def cfg_json(p):
    return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))


ECRAN = """(p => { const v = window.__v; v.camera.updateMatrixWorld(true); const q = v.camera.position.clone().set(p[0], p[1], p[2]).project(v.camera);
  const r = v.renderer ? v.renderer.domElement.getBoundingClientRect() : document.querySelector('canvas').getBoundingClientRect();
  return [r.left + (q.x + 1) / 2 * r.width, r.top + (1 - q.y) / 2 * r.height]; })"""
POS = "(n => { const o = window.__v.scene.getObjectByName(n); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return [e[12], e[13], e[14]]; })"
BULLE = """(() => { const t = document.getElementById('nameTag'); return { vis: !t.hidden, acts: [...t.querySelectorAll('button[data-act]')].map(b => b.dataset.act) }; })()"""


async def bulle(br, url, errs, room=None):
    """ouvre la page, marche jusqu'a 3 m de la caisse, clique dessus et rend les actions de la bulle ; room : cle du salon retenue (createur)"""
    pg = await br.new_page(locale="fr-FR", viewport={"width": 900, "height": 600})
    if room is not None:
        await pg.add_init_script(f"try {{ localStorage.setItem('glb2html_visits_{room}', 'x'); }} catch (e) {{}}")
    pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.goto(url)
    await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
    await pg.wait_for_function("window.__v && window.__v.model", timeout=60000)
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    C = await pg.evaluate(f"{POS}('caisse')"); base = C[1] - 1.5
    await pg.evaluate(f"window.__v.teleportTo([{C[0]}, {base}, {C[2] + 3}], 0)")
    await pg.wait_for_timeout(300)
    x, y = await pg.evaluate(ECRAN, C)
    await pg.mouse.move(x, y); await pg.mouse.click(x, y)
    await pg.wait_for_timeout(450)
    b = await pg.evaluate(BULLE)
    await pg.close()
    return b


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir()
    ecrire_glb(tmp / "region.glb", [("Terrain 0,0", (0, 0, 0), [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)], [0, 2, 1, 0, 3, 2]), ("caisse", (4, 1.5, 0), *boite(0.5, 1.5, 0.5))])
    # ---- pages autonomes : la cle noExport dans la configuration integree
    for nom, extra in (("libre", []), ("ferme", ["--no-export"]), ("reouvert", ["--no-export", "--allow-export"]), ("referme", ["--allow-export", "--no-export"])):
        r = glb2html(str(tmp / "region.glb"), "-o", str(site / (nom + ".html")), "--no-sea", *extra)
        if r.returncode:
            sys.exit(f"[ECHEC] generation {nom}\n{r.stdout}{r.stderr}")
        t = (site / (nom + ".html")).read_text(encoding="utf-8")
        attendu = nom in ("ferme", "referme")
        rapport(a_la_cle(t) == attendu, f"glb2html {' '.join(extra) or '(sans option)'} : noExport {'ecrit' if attendu else 'absent'} dans la page", a_la_cle(t))
        (site / (nom + ".html")).write_text(t.replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    # ---- mode modulaire : --update garde, ajoute ou retire la cle
    mod = tmp / "mod"; mod.mkdir()
    r = glb2html(str(tmp / "region.glb"), "--modular", "-o", str(mod / "mod.html"), "--no-sea")
    rapport(r.returncode == 0 and (mod / "mod.config.json").is_file(), "glb2html --modular : region modulaire fabriquee", r.stdout + r.stderr)
    cfg = mod / "mod.config.json"

    def maj(*opt):
        r = glb2html("--update", "-o", str(mod / "mod.html"), *opt)
        return cfg_json(cfg).get("noExport", "absent"), r

    v, r = maj(); rapport(v == "absent", "modulaire : --update sans option, pas de cle noExport", (v, r.stdout[-200:] + r.stderr[-200:]))
    v, r = maj("--no-export"); rapport(v is True, "modulaire : --update --no-export ecrit noExport: true", v)
    v, r = maj(); rapport(v is True, "modulaire : --update sans option garde noExport: true", v)
    v, r = maj("--allow-export"); rapport(v == "absent", "modulaire : --update --allow-export retire la cle", v)
    v, r = maj(); rapport(v == "absent", "modulaire : --update sans option ne remet pas la cle", v)
    r = glb2html(str(tmp / "region.glb"), "--modular", "-o", str(mod / "neuf.html"), "--no-sea", "--no-export")
    rapport(r.returncode == 0 and cfg_json(mod / "neuf.config.json").get("noExport") is True, "modulaire neuve : --no-export ecrit noExport: true", r.stdout + r.stderr)
    # ---- la page : bulle d'un visiteur et du createur
    room = re.search(r'"room"\s*:\s*"([^"]*)"', (site / "ferme.html").read_text(encoding="utf-8"))
    room = room.group(1) if room else "region"
    proc, port = serveur(site)
    errs = []
    try:
        async with async_playwright() as p:
            kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
            base = f"http://127.0.0.1:{port}/"
            b = await bulle(br, base + "libre.html", errs)
            rapport(b["vis"] and "export" in b["acts"], "page sans option : la bulle d'un visiteur propose Exporter", b)
            b = await bulle(br, base + "ferme.html", errs)
            rapport(b["vis"] and "take" in b["acts"] and "export" not in b["acts"], "page --no-export : la bulle d'un visiteur ne propose pas Exporter (le reste est la)", b)
            b = await bulle(br, base + "ferme.html", errs, room=room)
            rapport(b["vis"] and "export" in b["acts"], f"page --no-export : le createur (cle du salon {room!r} retenue) garde Exporter", b)
            b = await bulle(br, base + "reouvert.html", errs)
            rapport(b["vis"] and "export" in b["acts"], "page --no-export --allow-export : la bulle d'un visiteur propose Exporter", b)
            await br.close()
    finally:
        proc.kill()
    rapport(not errs, "aucune erreur JavaScript", errs[:3])
    print("\nRESULTAT : " + ("tout est passe" if not echecs else f"ECHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


asyncio.run(main())
