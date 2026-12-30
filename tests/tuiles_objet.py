#!/usr/bin/env python3
"""Test 1.15.113 : prendre, poser et conduire un objet dans une region en tuiles (vraie page, Chromium sans tete).

Region synthetique (sol plat de 8 x 8 patches de 64 m, comme rejoindre_tuiles.py) decoupee par glb2tiles.py avec references (v32) ; objets :
une caisse (1 x 3 x 1 m), une auto (2 x 1 x 4 m) et « grand » : deux ailes de 2 m a 400 m l'une de l'autre, reparti par glb2tiles (--whole-extent 50).
Verifie :
 - menu du clic en tuiles : Prendre et Conduire proposes ; Prendre : caisse en main, sortie de sa tuile ;
 - plus de mur fantome a l'ancienne place de la caisse ; la caisse posee est un obstacle a sa nouvelle place ;
 - tuile de la caisse dechargee puis rechargee : une seule caisse, a sa nouvelle place ;
 - objet reparti : Prendre l'aile proche, poser 10 m plus loin ; la tuile de l'autre aile se charge ensuite : l'aile arrive deplacee de 10 m, une seule copie ;
 - Conduire en tuiles depuis le menu, avancer, Descendre ;
 - tuiles sans references (--no-refs) : bulle « sans references », pas de bouton, U ne prend rien ;
 - aucune erreur JavaScript.

Non teste : presence (autre visiteur), vue d'ensemble, lumieres d'un objet deplace, Windows, Edge.
Prerequis : pip install playwright ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/tuiles_objet.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, json, math, os, pathlib, re, socket, struct, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_tuiles_objet_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)))


FMT = {5123: "H", 5125: "I", 5126: "f"}


class B:
    def __init__(self):
        self.bin = bytearray()
        self.j = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "accessors": [], "bufferViews": []}

    def vue(self, data, target=None):
        while len(self.bin) % 4:
            self.bin.append(0)
        v = {"buffer": 0, "byteOffset": len(self.bin), "byteLength": len(data)}
        if target:
            v["target"] = target
        self.bin += data
        self.j["bufferViews"].append(v)
        return len(self.j["bufferViews"]) - 1

    def acc(self, v, comp, count, typ, mn=None, mx=None):
        a = {"bufferView": v, "componentType": comp, "count": count, "type": typ}
        if mn is not None:
            a["min"], a["max"] = mn, mx
        self.j["accessors"].append(a)
        return len(self.j["accessors"]) - 1

    def mesh(self, verts, idx, mat=None, uv=False):
        d = b"".join(struct.pack("<3f", *v) for v in verts)
        pos = self.acc(self.vue(d, 34962), 5126, len(verts), "VEC3", [min(v[k] for v in verts) for k in range(3)], [max(v[k] for v in verts) for k in range(3)])
        nor = self.acc(self.vue(struct.pack("<3f", 0, 1, 0) * len(verts), 34962), 5126, len(verts), "VEC3")
        ix = self.acc(self.vue(struct.pack("<%dH" % len(idx), *idx), 34963), 5123, len(idx), "SCALAR")
        at = {"POSITION": pos, "NORMAL": nor}
        if uv:
            at["TEXCOORD_0"] = self.acc(self.vue(b"".join(struct.pack("<2f", (i % 2), (i // 2) % 2) for i in range(len(verts))), 34962), 5126, len(verts), "VEC2")
        pr = {"attributes": at, "indices": ix}
        if mat is not None:
            pr["material"] = mat
        self.j["meshes"].append({"primitives": [pr]})
        return len(self.j["meshes"]) - 1

    def noeud(self, nom, mesh, extras=None):
        n = {"name": nom, "mesh": mesh}
        if extras:
            n["extras"] = extras
        self.j["nodes"].append(n)
        self.j["scenes"][0]["nodes"].append(len(self.j["nodes"]) - 1)

    def ecrire(self, chemin):
        j = dict(self.j)
        j["buffers"] = [{"byteLength": len(self.bin) + (-len(self.bin) % 4)}]
        jb = json.dumps(j).encode()
        jb += b" " * (-len(jb) % 4)
        bn = bytes(self.bin) + bytes(-len(self.bin) % 4)
        with open(chemin, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(jb) + 8 + len(bn)))
            f.write(struct.pack("<II", len(jb), 0x4E4F534A) + jb + struct.pack("<II", len(bn), 0x004E4942) + bn)


    def parent(self, nom, enfants, tr):
        self.j["nodes"].append({"name": nom, "translation": list(tr), "children": enfants})
        self.j["scenes"][0]["nodes"].append(len(self.j["nodes"]) - 1)

    def enfant(self, nom, mesh, tr):
        self.j["nodes"].append({"name": nom, "mesh": mesh, "translation": list(tr)})
        return len(self.j["nodes"]) - 1


X0, Z0, P, NP, NQ = 100.0, -300.0, 64.0, 8, 8
CAISSE, AUTO, GRAND = (134.0, 13.5, -100.0), (130.0, 12.5, -86.0), (126.0, 12.0, -112.0)


def boite(hx, hy, hz, c=(0, 0, 0)):
    v = [(c[0] + sx * hx, c[1] + sy * hy, c[2] + sz * hz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    idx = []
    for a, b2, c2, d in f:
        idx += [a, b2, c2, a, c2, d]
    return v, idx


def fabriquer_glb(chemin):
    b = B()
    for i in range(NP):
        for j in range(NP):
            v, idx = [], []
            for q in range(NQ + 1):
                for p in range(NQ + 1):
                    v.append((X0 + P * i + P * p / NQ, 12.0, Z0 + P * j + P * q / NQ))
            for q in range(NQ):
                for p in range(NQ):
                    a = q * (NQ + 1) + p
                    idx += [a, a + 1, a + NQ + 1, a + 1, a + NQ + 2, a + NQ + 1]
            b.noeud(f"Terrain {i},{j}", b.mesh(v, idx), {"terrain": True})
    b.noeud("caisse", b.mesh(*boite(0.5, 1.5, 0.5, CAISSE)))
    b.noeud("auto", b.mesh(*boite(1.0, 0.5, 2.0, AUTO)))
    ea = b.enfant("aile_a", b.mesh(*boite(1, 1, 1)), (0, 1, 0))
    eb = b.enfant("aile_b", b.mesh(*boite(1, 1, 1)), (400, 1, 0))
    b.parent("grand", [ea, eb], GRAND)
    b.ecrire(chemin)


def run(script, *a, cwd=None):
    r = subprocess.run([sys.executable, str(script), *map(str, a)], capture_output=True, text=True, cwd=cwd or tmp)
    if r.returncode:
        sys.exit(f"[ECHEC] {script.name} {' '.join(map(str, a))}\n{r.stdout}{r.stderr}")
    return r


def serveur(dossier):
    with socket.socket() as so:
        so.bind(("127.0.0.1", 0))
        port = so.getsockname()[1]
    proc = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], cwd=dossier, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
            return proc, port
        except OSError:
            time.sleep(0.1)
    proc.kill()
    sys.exit("[ECHEC] http.server ne demarre pas")


def oeuf_glb(chemin):
    """1.15.184 : petit bloc de 3 x 4 x 3 m a importer (un noeud, un mesh)"""
    v = [(sx * 1.5, sy * 2, sz * 1.5) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    idx = [i for a, b, c, d in f for i in (a, b, c, a, c, d)]
    pos = b"".join(struct.pack("<3f", *p) for p in v); ib = struct.pack("<%dH" % len(idx), *idx); ib += bytes(-len(ib) % 4)
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(pos) + len(ib)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(pos)}, {"buffer": 0, "byteOffset": len(pos), "byteLength": len(idx) * 2}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 8, "type": "VEC3", "min": [-1.5, -2, -1.5], "max": [1.5, 2, 1.5]}, {"bufferView": 1, "componentType": 5123, "count": len(idx), "type": "SCALAR"}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}], "nodes": [{"mesh": 0, "name": "oeuf"}], "scenes": [{"nodes": [0]}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4); blob = pos + ib
    chemin.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


EXPORT_JS = """async () => { try { const r = await window.__viewer.pickExportTile(); if (!r) return null; if (r.error) return { error: r.error }; const u = new Uint8Array(r.data); let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode.apply(null, u.subarray(i, i + 8192)); return { n: u.length, file: r.file, b64: btoa(s) }; } catch (e) { return { thrown: String(e) }; } }"""


OEUF_BOX_JS = None   # defini apres OEUF_JS
OEUF_JS = """(() => { let n = null; window.__viewer.scene.traverse(o => { if (o.name.startsWith('import_oeuf_1')) n = o; }); if (!n) return null; n.updateWorldMatrix(true, true);
  const V = n.position.constructor, Q = n.quaternion.constructor; const q = n.getWorldQuaternion(new Q()); const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9]; let vis = 0;
  n.traverse(o => { if (!o.isMesh) return; let seen = true; for (let q = o; q; q = q.parent) if (!q.visible) seen = false; if (seen) vis++; o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox; for (let k = 0; k < 8; k++) { const v = new V(k & 1 ? b.max.x : b.min.x, k & 2 ? b.max.y : b.min.y, k & 4 ? b.max.z : b.min.z).applyMatrix4(o.matrixWorld); for (let i = 0; i < 3; i++) { const c = i === 0 ? v.x : i === 1 ? v.y : v.z; if (c < mn[i]) mn[i] = c; if (c > mx[i]) mx[i] = c; } } });
  return { q: q.toArray(), c: [0, 1, 2].map(i => (mn[i] + mx[i]) / 2), vis: vis, lq: n.quaternion.toArray() }; })()"""

OEUF_BOX_JS = OEUF_JS.replace("return { q: q.toArray()", "return { mn: mn, mx: mx, s: n.scale.x, q: q.toArray()")


def rot_entre(q0, q1):
    """angle (degres) et axe de la rotation qui amene q0 sur q1 (quaternions x, y, z, w)"""
    def mul(a, b):
        return (a[3]*b[0] + a[0]*b[3] + a[1]*b[2] - a[2]*b[1], a[3]*b[1] - a[0]*b[2] + a[1]*b[3] + a[2]*b[0], a[3]*b[2] + a[0]*b[1] - a[1]*b[0] + a[2]*b[3], a[3]*b[3] - a[0]*b[0] - a[1]*b[1] - a[2]*b[2])
    r = mul(q1, (-q0[0], -q0[1], -q0[2], q0[3]))
    if r[3] < 0:
        r = tuple(-c for c in r)
    n = math.sqrt(r[0]**2 + r[1]**2 + r[2]**2)
    return math.degrees(2 * math.atan2(n, r[3])), ((r[0]/n, r[1]/n, r[2]/n) if n > 1e-9 else (0, 0, 0))


def transl(n):
    return n.get("translation") or (n["matrix"][12:15] if "matrix" in n else [0, 0, 0])


def glb_lire(octets):
    jl, = struct.unpack("<I", octets[12:16])
    j = json.loads(octets[20:20 + jl])
    off = 20 + jl
    bl, = struct.unpack("<I", octets[off:off + 4])
    return j, octets[off + 8:off + 8 + bl]


def verifier_export_tuile(site, r):
    """1.15.188 : l'export d'une tuile est le GLB d'origine corrige : hierarchie, noms, extras.ref et images d'origine intacts, objet importe ajoute, fichier valide"""
    import base64
    sortie = base64.b64decode(r["b64"]); orig = (site / r["file"]).read_bytes()
    jo, bo = glb_lire(orig); je, be = glb_lire(sortie)
    refs_o = {n["extras"]["ref"] for n in jo["nodes"] if "ref" in n.get("extras", {})}
    refs_e = {n["extras"]["ref"] for n in je["nodes"] if "ref" in n.get("extras", {})}
    rapport(refs_o <= refs_e, "export tuile : tous les extras.ref d'origine sont conserves (aucun objet n'a ete efface ici)", sorted(refs_o - refs_e)[:5])
    rapport(any(x.startswith("import") for x in refs_e - refs_o), "export tuile : l'objet importe est ajoute avec sa reference", sorted(refs_e - refs_o)[:5])
    rapport([n.get("name") for n in je["nodes"][:len(jo["nodes"])]] == [n.get("name") for n in jo["nodes"]] and [n.get("children") for n in je["nodes"][:len(jo["nodes"])]] == [n.get("children") for n in jo["nodes"]], "export tuile : noms et hierarchie d'origine inchanges (pas d'aplatissement)")
    def image(j, b, i):
        v = j["bufferViews"][j["images"][i]["bufferView"]]; return b[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
    n_img = len(jo.get("images", []))
    rapport(all(image(jo, bo, i) == image(je, be, i) for i in range(n_img)), "export tuile : images d'origine identiques octet pour octet (pas de reencodage)", n_img)
    ok = je["buffers"][0]["byteLength"] == len(be) and all(v.get("byteOffset", 0) + v["byteLength"] <= je["buffers"][v["buffer"]]["byteLength"] and all(x["byteOffset"] + x["byteLength"] <= len(be) for x in v.get("extensions", {}).values()) for v in je["bufferViews"]) and all(a["bufferView"] < len(je["bufferViews"]) for a in je["accessors"]) and all(0 <= c < len(je["nodes"]) for n in je["nodes"] for c in n.get("children", [])) and all(n["mesh"] < len(je["meshes"]) for n in je["nodes"] if "mesh" in n)
    rapport(ok, "export tuile : indices et tailles coherents")
    gv = os.environ.get("GLTF_VALIDATOR")
    if gv:
        f = tmp / "export_tuile.glb"; f.write_bytes(sortie)
        res = subprocess.run(["node", str(pathlib.Path(gv) / "validate.js"), str(f)], capture_output=True, text=True, cwd=gv)
        rapport('"errors":0' in res.stdout, "export tuile : valide selon gltf-validator", res.stdout + res.stderr)
    else:
        print("[INFO]  GLTF_VALIDATOR non defini : validation externe sautee")


def region(nom, refs):
    src = tmp / nom
    src.mkdir()
    fabriquer_glb(src / "Tuilee.glb")
    run(DIST / "glb2tiles.py", src / "Tuilee.glb", "--forcer", "--budget-tri", "700", "--min", "64", "--whole-extent", "50", "--nopause", *([] if refs else ["--sans-references"]))
    site = src / "site"
    site.mkdir()
    oeuf_glb(site / "oeuf.glb")   # 1.15.184 : GLB a importer
    (site / "Tuilee.zones.json").write_text(json.dumps([{"id": "default", "type": "spawn", "x": 130, "y": 12, "z": -100, "yaw": -math.pi / 2}]), encoding="utf-8")
    run(DIST / "glb2html.py", "-o", site / "Tuilee.html", "--shared-shell", "--tiles", src / "Tuilee.tiles.json", "--rotate", "0", "--tile-radius", "100", "--tile-margin", "30",
        "--zones", site / "Tuilee.zones.json", *vend)
    return site


ECRAN = """(p => { const v = window.__viewer; v.camera.updateMatrixWorld(true); const q = v.camera.position.clone().set(p[0], p[1], p[2]).project(v.camera);
  const r = document.querySelector('canvas').getBoundingClientRect(); return [r.left + (q.x + 1) / 2 * r.width, r.top + (1 - q.y) / 2 * r.height]; })"""
BULLE = """(() => { const t = document.getElementById('nameTag'); return { vis: !t.hidden, txt: t.textContent, acts: [...t.querySelectorAll('button[data-act]')].map(b => b.dataset.act) }; })()"""
POS = """(n => { const a = []; window.__viewer.scene.traverse(o => { if (o.name === n || (n.startsWith('import_') && o.name.startsWith(n + '_'))) { o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; let m = false; for (let p = o; p; p = p.parent) if (p.name === 'moved') m = true; a.push([e[12], e[13], e[14], m]); } }); return a; })"""


async def pos(pg, nom):
    return await pg.evaluate(f"{POS}('{nom}')")


async def aller(pg, x, z, yaw=-math.pi / 2):
    await pg.evaluate(f"window.__viewer.teleportTo([{x}, 12, {z}], {yaw})")
    await pg.wait_for_function(f"(() => {{ const w = window.__viewer.getWalk().pos; return Math.hypot(w[0] - {x}, w[2] - {z}) < 1 && Math.abs(w[1] - 12) < 0.3; }})()", timeout=60000)
    await pg.wait_for_function("window.__viewer.tilesState().loading === 0", timeout=60000)
    await pg.wait_for_timeout(400)


async def cliquer(pg, p):
    x, y = await pg.evaluate(ECRAN, list(p))
    await pg.mouse.move(x, y); await pg.mouse.click(x, y)
    await pg.wait_for_timeout(450)
    return await pg.evaluate(BULLE)


async def bouton(pg, act):
    try:
        await pg.click(f"#nameTag button[data-act='{act}']", timeout=3000)
    except Exception:
        rapport(False, f"bouton {act} absent")
    await pg.wait_for_timeout(500)


async def marcher(pg, ms, touche="ArrowUp"):
    await pg.keyboard.down(touche); await pg.wait_for_timeout(ms); await pg.keyboard.up(touche); await pg.wait_for_timeout(300)
    return (await pg.evaluate("window.__viewer.getWalk()"))["pos"]


async def ouvrir(br, site, errs):
    proc, port = serveur(site)
    ctx = await br.new_context(locale="fr-FR", viewport={"width": 900, "height": 600})
    pg = await ctx.new_page()
    pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.goto(f"http://127.0.0.1:{port}/index.html?region=Tuilee#spawn=default")
    await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
    await pg.wait_for_function("window.__viewer.walking", timeout=30000)
    await pg.wait_for_function("window.__viewer.tilesState().loading === 0", timeout=60000)
    return pg, proc


async def avec_refs(br, site, errs):
    import base64
    pg, proc = await ouvrir(br, site, errs)
    try:
        # 1. caisse : prise depuis le menu, deplacee de 6 m vers +z, posee
        await aller(pg, 130, -100)
        b = await cliquer(pg, CAISSE)
        rapport(b["acts"][:2] == ["take", "drive"], "tuiles : menu de la caisse, Prendre et Conduire", b)
        await bouton(pg, "take")
        rapport(await pg.evaluate("window.__viewer.carrying") == "caisse", "tuiles : caisse en main")
        rapport([p[3] for p in await pos(pg, "caisse")] == [True], "la caisse est sortie de sa tuile (objets deplaces)", await pos(pg, "caisse"))
        await pg.evaluate("window.__viewer.moveBy(0, 0, 6)")   # 1.15.181 : deplacement libre (l'objet ne suit plus l'avatar)
        await pg.keyboard.press("KeyU"); await pg.wait_for_timeout(500)
        c = await pos(pg, "caisse")
        rapport(await pg.evaluate("window.__viewer.carrying") is None and len(c) == 1 and abs(c[0][2] - 6) < 0.3, "caisse posee 6 m plus loin (noeud deplace de 6 m)", c)
        await pg.wait_for_timeout(1200)   # 1.15.202 : la ligne d'etat de la tuile passe par tr() (plus de francais en dur)
        st = await pg.evaluate("(document.getElementById('tileStatus') || {}).textContent || ''")
        rapport(re.match(r"^Tuile \S+ - modifiée, non enregistrée \(\d+ effacés, \d+ déplacés\)$", st) is not None, "tuiles : la ligne d'etat de la tuile modifiee vient des textes de langue (accents compris)", st)
        rapport(await pg.evaluate("tr('page.tileStatus.item', 'T', 1, 2)") == "T (1 effacés, 2 déplacés)" and "Mode créateur actif" in await pg.evaluate("document.getElementById('creatorTip').textContent"), "tuiles : clés page.tileStatus.item et info-bulle du point rouge présentes")
        # 2. plus de mur fantome ; la caisse posee arrete l'avatar
        await aller(pg, 131.5, -100)
        p = await marcher(pg, 1500)
        rapport(p[0] > 136, "plus de mur fantome a l'ancienne place de la caisse", p)
        await aller(pg, 131.5, -94)
        p = await marcher(pg, 1500)
        rapport(p[0] < 133.8, "la caisse posee arrete l'avatar", p)
        # 2b. 1.15.184 : Rendre fantome en tuiles : traversable ; Rendre solide : arrete de nouveau l'avatar ; Effacer garde la grille des tuiles
        await aller(pg, 131.5, -94)
        b = await cliquer(pg, (CAISSE[0], CAISSE[1], CAISSE[2] + 6))
        await bouton(pg, "ghost")
        await aller(pg, 131.5, -94)
        p = await marcher(pg, 1500)
        rapport(p[0] > 136, "tuiles : caisse fantome, l'avatar la traverse", p)
        await pg.evaluate('window.__CREATOR__ = true')
        await aller(pg, 131.5, -94)
        r = await pg.evaluate(EXPORT_JS)   # 1.15.189 : l'etat fantome est ecrit dans le GLB (extras.ghost)
        if r and r.get("b64"):
            je, _ = glb_lire(base64.b64decode(r["b64"]))
            fan = [n for n in je["nodes"] if n.get("extras", {}).get("ghost") is True]
            rapport(len(fan) == 1 and fan[0].get("name") == "caisse", "tuiles : l'export de la tuile porte extras.ghost sur la caisse fantome, et seulement elle", [(n.get("name"), n.get("extras")) for n in fan])
        else:
            rapport(False, "tuiles : export de la tuile avec une caisse fantome", r)
        await aller(pg, 131.5, -94)
        b = await cliquer(pg, (CAISSE[0], CAISSE[1], CAISSE[2] + 6))
        rapport("Rendre solide" in b["txt"], "tuiles : bulle de la caisse fantome, Rendre solide", b)
        await bouton(pg, "ghost")
        await aller(pg, 131.5, -94)
        p = await marcher(pg, 1500)
        rapport(p[0] < 133.8, "tuiles : caisse solide de nouveau, elle arrete l'avatar", p)
        await aller(pg, 131.5, -94)
        r = await pg.evaluate(EXPORT_JS)
        if r and r.get("b64"):
            je, _ = glb_lire(base64.b64decode(r["b64"]))
            rapport(not [n for n in je["nodes"] if n.get("extras", {}).get("ghost")], "tuiles : caisse solide de nouveau : plus d'extras.ghost dans l'export", None)
        # 2c. 1.15.184 : GLB importe en tuiles : pose, il est solide ; il reste quand sa tuile se decharge (avant : enfant de la tuile, perdu avec elle)
        await aller(pg, 300, -100)   # endroit libre : rien d'autre ne peut arreter l'avatar
        await pg.wait_for_function("window.__viewer.tilesState().gridQueue === 0 && window.__viewer.tilesState().loading === 0", timeout=60000); await pg.wait_for_timeout(1500)   # grilles des tuiles deja faites, comme en visite normale
        r = await pg.evaluate("""async () => { window.__CREATOR__ = true; const b = await (await fetch('oeuf.glb')).arrayBuffer(); return await window.__viewer.importGLBFromFile(new File([b], 'oeuf.glb')); }""")
        rapport(bool(r and r.get("ok")), "tuiles : import d'un GLB", r)
        await pg.wait_for_timeout(400)
        c_imp = await pg.evaluate("window.__viewer.carrying")
        await pg.evaluate("window.__viewer.moveBy(0, 0, 25)"); await pg.wait_for_timeout(300)   # 1.15.186 : deplace avant la pose (pave) : la collision doit suivre
        await pg.keyboard.press("KeyU"); await pg.wait_for_timeout(500)
        rapport(c_imp is not None and await pg.evaluate("window.__viewer.carrying") is None, "tuiles : GLB importe pris puis pose", c_imp)
        bx = await pg.evaluate("""(() => { const b = { x0: 1e9, z0: 1e9, z1: -1e9, y1: -1e9 }; window.__viewer.scene.traverse(o => { let q = o; while (q && !(q.userData && q.userData.imported)) q = q.parent; if (!q || !o.isMesh) return; o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld); b.x0 = Math.min(b.x0, bb.min.x); b.z0 = Math.min(b.z0, bb.min.z); b.z1 = Math.max(b.z1, bb.max.z); b.y1 = Math.max(b.y1, bb.max.y); }); return b; })()""")
        zc = (bx["z0"] + bx["z1"]) / 2
        await aller(pg, bx["x0"] - 3, zc)
        p = await marcher(pg, 2500)
        rapport(p[0] < bx["x0"] + 0.1, "tuiles : le GLB importe, deplace puis pose, arrete l'avatar a sa nouvelle place", (p, bx))
        await aller(pg, bx["x0"] - 3, zc - 25)
        p = await marcher(pg, 2500)
        rapport(p[0] > bx["x0"] + 3, "tuiles : plus de collision a la place de l'import (avant : grille figee au moment de l'import)", (p, bx))
        # fantome puis solide sur l'objet importe
        await aller(pg, bx["x0"] - 3, zc)
        b = await cliquer(pg, (bx["x0"] + 1.5, bx["y1"] - 2, zc))
        b = await bouton(pg, "ghost")
        await aller(pg, bx["x0"] - 3, zc)
        p = await marcher(pg, 2500)
        rapport(p[0] > bx["x0"] + 2, "tuiles : GLB importe rendu fantome, l'avatar le traverse", (p, b))
        await aller(pg, bx["x0"] - 3, zc)
        b = await cliquer(pg, (bx["x0"] + 1.5, bx["y1"] - 2, zc))
        b = await bouton(pg, "ghost")
        await aller(pg, bx["x0"] - 3, zc)
        p = await marcher(pg, 2500)
        rapport(p[0] < bx["x0"] + 0.1, "tuiles : GLB importe rendu solide de nouveau, il arrete l'avatar", (p, b))
        await aller(pg, 900, 400); await aller(pg, 300, -100)   # sa tuile se decharge puis se recharge
        n = await pg.evaluate("(() => { let n = 0; window.__viewer.scene.traverse(o => { if (o.isMesh) { let q = o; while (q && !(q.userData && q.userData.imported)) q = q.parent; if (q) n++; } }); return n; })()")
        rapport(n == 1, "tuiles : le GLB importe reste apres le dechargement et le rechargement de sa tuile (avant : perdu avec elle)", n)
        # 2d. 1.15.187 / 1.15.188 : Exporter tuile = le GLB d'origine de la tuile, corrige (avant : clone circulaire, « Export tuile impossible », puis reconstruction a plat)
        await aller(pg, bx["x0"] - 3, zc)
        r = await pg.evaluate(EXPORT_JS)
        ok = bool(r and not r.get("error") and not r.get("thrown") and r.get("n", 0) > 100)
        rapport(ok, "tuiles : Exporter tuile avec un GLB importe dans la tuile", {k: v for k, v in (r or {}).items() if k != "b64"})
        if ok:
            verifier_export_tuile(site, r)
        # 3. tuile de la caisse dechargee puis rechargee
        await aller(pg, 560, 150)
        st = await pg.evaluate("window.__viewer.tilesState()")
        rapport(st["loaded"] < st["total"] and len(await pos(pg, "caisse")) == 1, "loin : tuiles de depart dechargees, la caisse deplacee reste", (st["loaded"], st["total"], await pos(pg, "caisse")))
        await aller(pg, 130, -100)
        c = await pos(pg, "caisse")
        rapport(len(c) == 1 and c[0][3] and abs(c[0][2] - 6) < 0.3, "retour : une seule caisse, a sa nouvelle place (copie de la tuile rechargee retiree)", c)
        # 4. objet reparti : l'aile proche se prend, l'autre aile arrive deplacee
        a0 = await pos(pg, "aile_a"); b0 = await pos(pg, "aile_b")
        rapport(len(a0) == 1 and not b0, "« grand » reparti : aile proche chargee, aile lointaine absente", (a0, b0))
        await aller(pg, 122, -111, 0)
        await pg.evaluate("window.__viewer.teleportTo([126, 12, -108], 0)"); await pg.wait_for_timeout(600)   # face a l'aile (-z)
        b = await cliquer(pg, [GRAND[0], GRAND[1] + 1, GRAND[2]])
        rapport(b["acts"][:2] == ["take", "drive"], "menu de l'aile proche : Prendre", b)
        await bouton(pg, "take")
        rapport(await pg.evaluate("window.__viewer.carrying") == "grand", "objet reparti pris (« grand »)")
        await pg.evaluate("window.__viewer.moveBy(0, 0, 10)"); await pg.wait_for_timeout(300)   # 1.15.181 : deplacement libre
        await pg.keyboard.press("KeyU"); await pg.wait_for_timeout(500)
        a1 = await pos(pg, "aile_a")
        dz = a1[0][2] - a0[0][2] if a1 and a0 else None
        rapport(dz is not None and abs(dz - 10) < 0.3, "objet reparti pose 10 m plus loin", (a0, a1))
        await aller(pg, GRAND[0] + 400, GRAND[2] + 20)
        b1 = await pos(pg, "aile_b")
        rapport(len(b1) == 1 and b1[0][3] and abs(b1[0][0] - (GRAND[0] + 400)) < 0.3 and abs(b1[0][2] - (GRAND[2] + 10)) < 0.3,
                "aile lointaine chargee ensuite : deplacee de 10 m avec l'objet, une seule copie", b1)
        # 5. conduire en tuiles
        await aller(pg, 130, -80, 0)
        b = await cliquer(pg, AUTO)
        rapport(b["acts"][:3] == ["sit", "take", "drive"], "menu de l'auto : S'asseoir, Prendre, Conduire", b)
        await bouton(pg, "drive")
        ok = True
        try:
            await pg.wait_for_function("window.__viewer.driving === true", timeout=5000)
        except Exception:
            ok = False
        rapport(ok, "Conduire en tuiles")
        a = await pos(pg, "auto")
        await marcher(pg, 1500)
        a2 = await pos(pg, "auto")
        rapport(a and a2 and math.hypot(a2[0][0] - a[0][0], a2[0][2] - a[0][2]) > 1, "l'auto avance", (a, a2))
        await pg.keyboard.press("KeyJ"); await pg.wait_for_timeout(500)
        rapport(await pg.evaluate("window.__viewer.driving === false && window.__viewer.carrying === null"), "J : descendre")
        # 6. 1.15.188 : export tuile avec des objets deplaces (caisse posee 6 m plus loin, auto conduite) : leur transformation est remise dans le noeud d'origine ; puis un objet efface disparait
        await aller(pg, 130, -100)
        r = await pg.evaluate(EXPORT_JS)
        ok = bool(r and r.get("b64"))
        rapport(ok, "export tuile : objets deplaces", {k: v for k, v in (r or {}).items() if k != "b64"})
        if ok:
            jo, _ = glb_lire((site / r["file"]).read_bytes()); je, _ = glb_lire(base64.b64decode(r["b64"]))
            no = {n.get("name"): n for n in jo["nodes"]}; ne = {n.get("name"): n for n in je["nodes"]}
            c0, c1 = transl(no["caisse"]), transl(ne["caisse"])
            rapport(abs(c1[2] - c0[2] - 6) < 0.3 and abs(c1[0] - c0[0]) < 0.05, "export tuile : la caisse deplacee de 6 m a sa nouvelle transformation dans son noeud d'origine", (c0, c1))
            a = await pos(pg, "auto")
            rapport(bool(a) and math.hypot(transl(ne["auto"])[0] - a[0][0], transl(ne["auto"])[2] - a[0][2]) < 0.3, "export tuile : l'auto conduite a sa nouvelle place dans son noeud d'origine", (transl(ne["auto"]), a))
            rapport(len(je["nodes"]) == len(jo["nodes"]), "export tuile : meme nombre de noeuds (rien d'efface, rien d'importe dans cette tuile)", (len(jo["nodes"]), len(je["nodes"])))
        await aller(pg, 131.5, -94)
        await cliquer(pg, (CAISSE[0], CAISSE[1], CAISSE[2] + 6))
        await bouton(pg, "delete")
        r = await pg.evaluate(EXPORT_JS)
        ok = bool(r and r.get("b64"))
        rapport(ok, "export tuile : apres Effacer", {k: v for k, v in (r or {}).items() if k != "b64"})
        if ok:
            jo, _ = glb_lire((site / r["file"]).read_bytes()); je, _ = glb_lire(base64.b64decode(r["b64"]))
            rapport("caisse" not in [n.get("name") for n in je["nodes"]] and len(je["nodes"]) == len(jo["nodes"]) - 1, "export tuile : la caisse effacee n'est plus dans le fichier, le reste est la", (len(jo["nodes"]), len(je["nodes"])))
            gv = os.environ.get("GLTF_VALIDATOR")
            if gv:
                f = tmp / "export_tuile_efface.glb"; f.write_bytes(base64.b64decode(r["b64"]))
                res = subprocess.run(["node", str(pathlib.Path(gv) / "validate.js"), str(f)], capture_output=True, text=True, cwd=gv)
                rapport('"errors":0' in res.stdout, "export tuile apres Effacer : valide selon gltf-validator (indices des noeuds refaits)", res.stdout + res.stderr)
        # 7. 1.15.189 : l'objet importe (oeuf) en tuiles : export de l'objet seul, pave de rotation, camera libre, Effacer / Restaurer
        o = await pos(pg, "import_oeuf_1")
        ok = bool(o)
        rapport(ok, "tuiles : l'oeuf importe est encore la", o)
        if ok:
            ox, oy, oz = o[0][0], o[0][1], o[0][2]
            await aller(pg, ox - 6, oz)
            await cliquer(pg, (ox, oy + 1.5, oz))
            raw = await pg.evaluate("(async () => { const r = await window.__viewer.pickExport(); return r && r.data ? Array.from(new Uint8Array(r.data)) : null; })()")
            if raw:
                jx, bx_ = glb_lire(bytes(raw))
                a = jx["accessors"][jx["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]
                taille = sorted(round(hi - lo, 2) for lo, hi in zip(a["min"], a["max"]))
                nd = [n for n in jx["nodes"] if "mesh" in n][0]
                rapport(taille == [3.0, 3.0, 4.0] and abs(a["min"][1] + transl(nd)[1]) < 0.05, "tuiles : export de l'objet seul (oeuf importe) : 3 x 4 x 3 m, bas a y = 0", (a["min"], a["max"], transl(nd)))
            else:
                rapport(False, "tuiles : export de l'objet seul : aucune donnee")
            await bouton(pg, "take")
            rapport(await pg.evaluate("window.__viewer.carrying") is not None, "tuiles : oeuf pris")
            e0 = await pg.evaluate(OEUF_JS)
            rapport(bool(await pg.evaluate("window.__viewer.moving")), "tuiles : pave : oeuf en deplacement libre", e0)
            for nom, appel, axe in (("lacet (tourner)", "moveTurn(1)", "vertical"), ("tangage (basculer)", "moveTilt(1)", "horizontal"), ("roulis", "moveRoll(1)", "horizontal")):
                a0 = await pg.evaluate(OEUF_JS)
                await pg.evaluate("window.__viewer." + appel)
                a1 = await pg.evaluate(OEUF_JS)
                ang, ax = rot_entre(a0["q"], a1["q"])
                dc = max(abs(a1["c"][i] - a0["c"][i]) for i in range(3))
                bon = abs(ang - 15) < 0.6 and ((abs(ax[1]) > 0.99) if axe == "vertical" else (abs(ax[1]) < 0.05)) and dc < 0.05
                rapport(bon, "tuiles : pave " + nom + " : 15 degres, axe " + axe + ", centre inchange", (round(ang, 2), [round(c, 3) for c in ax], round(dc, 3)))
            a0 = await pg.evaluate(OEUF_JS)
            await pg.evaluate("window.__viewer.movePrecise = true; window.__viewer.moveTurn(1); window.__viewer.movePrecise = false")
            a1 = await pg.evaluate(OEUF_JS)
            ang, ax = rot_entre(a0["q"], a1["q"])
            rapport(abs(ang - 1) < 0.1, "tuiles : pave en mode precis : 1 degre", ang)
            # 1.15.206 : taille : x 1,1 (x 1,01 en precis), pied et centre horizontal inchanges, et retour a la taille d'origine
            b0 = await pg.evaluate(OEUF_BOX_JS)
            await pg.evaluate("window.__viewer.moveSize(1)")
            b1 = await pg.evaluate(OEUF_BOX_JS)
            h0 = b0["mx"][1] - b0["mn"][1]; h1 = b1["mx"][1] - b1["mn"][1]
            rapport(abs(b1["s"] / b0["s"] - 1.1) < 1e-6 and abs(h1 / h0 - 1.1) < 1e-3 and abs(b1["mn"][1] - b0["mn"][1]) < 0.01 and abs((b1["mn"][0] + b1["mx"][0]) - (b0["mn"][0] + b0["mx"][0])) < 0.02 and abs((b1["mn"][2] + b1["mx"][2]) - (b0["mn"][2] + b0["mx"][2])) < 0.02, "tuiles : pave Agrandir : taille x 1,1, pied et centre horizontal inchanges", (round(b1["s"] / b0["s"], 4), round(h1 / h0, 4), round(b1["mn"][1] - b0["mn"][1], 3)))
            await pg.evaluate("window.__viewer.moveSize(-1)")
            b2 = await pg.evaluate(OEUF_BOX_JS)
            rapport(abs(b2["s"] / b0["s"] - 1) < 1e-6 and abs(b2["mn"][1] - b0["mn"][1]) < 0.01, "tuiles : pave Reduire : retour a la taille d'origine", (round(b2["s"] / b0["s"], 6), round(b2["mn"][1] - b0["mn"][1], 3)))
            await pg.evaluate("window.__viewer.movePrecise = true; window.__viewer.moveSize(1); window.__viewer.movePrecise = false")
            b3 = await pg.evaluate(OEUF_BOX_JS)
            rapport(abs(b3["s"] / b0["s"] - 1.01) < 1e-6, "tuiles : pave en mode precis : taille x 1,01", round(b3["s"] / b0["s"], 6))
            nb = 0
            while nb < 200 and await pg.evaluate("window.__viewer.moveSize(1)"):
                nb += 1
            b4 = await pg.evaluate(OEUF_BOX_JS)
            rapport(0 < nb < 200 and b4["s"] <= 100.0001, "tuiles : la taille s'arrete a un maximum de 100", (nb, round(b4["s"], 3)))
            for _ in range(nb):
                await pg.evaluate("window.__viewer.moveSize(-1)")
            b5 = await pg.evaluate(OEUF_BOX_JS)
            rapport(abs(b5["s"] / b3["s"] - 1) < 1e-6 and abs(b5["mn"][1] - b3["mn"][1]) < 0.01, "tuiles : retour a la taille d'avant le maximum (rien ne derive) ; l'oeuf reste agrandi de 1 %", (round(b5["s"] / b3["s"], 6), round(b5["mn"][1] - b3["mn"][1], 3)))
            # camera libre : Alt + glisser tourne autour du centre de l'objet, a distance constante
            await pg.keyboard.press("KeyV"); await pg.keyboard.press("KeyV"); await pg.wait_for_timeout(300)
            rapport(await pg.evaluate("window.__viewer.view") == "free", "tuiles : vue libre")
            c0 = await pg.evaluate(OEUF_JS); cam0 = await pg.evaluate("window.__viewer.camPos")
            box = await pg.evaluate("(() => { const r = document.querySelector('canvas').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()")
            await pg.keyboard.down("Alt"); await pg.mouse.move(box[0], box[1]); await pg.mouse.down()
            for k in range(1, 9):
                await pg.mouse.move(box[0] + 20 * k, box[1] + 5 * k)
            await pg.mouse.up(); await pg.keyboard.up("Alt"); await pg.wait_for_timeout(300)
            c1 = await pg.evaluate(OEUF_JS); cam1 = await pg.evaluate("window.__viewer.camPos")
            d0 = math.dist(cam0, c0["c"]); d1 = math.dist(cam1, c1["c"])
            rapport(math.dist(cam0, cam1) > 0.3 and abs(d1 - d0) < 0.2 and max(abs(c1["c"][i] - c0["c"][i]) for i in range(3)) < 0.02, "tuiles : Alt + glisser : la camera tourne autour de l'oeuf, meme distance, oeuf immobile", (cam0, cam1, round(d0, 2), round(d1, 2)))
            await pg.keyboard.press("KeyU"); await pg.wait_for_timeout(500)
            rapport(await pg.evaluate("window.__viewer.carrying") is None, "tuiles : oeuf pose")
            await pg.keyboard.press("KeyV"); await pg.wait_for_timeout(300)   # de la vue libre a la vue subjective : les fleches deplacent de nouveau l'avatar
            # l'export de la tuile porte la rotation finale dans le noeud englobant
            e = await pg.evaluate(OEUF_JS)
            await aller(pg, ox - 6, oz)
            r = await pg.evaluate(EXPORT_JS)
            if r and r.get("b64"):
                je, _ = glb_lire(base64.b64decode(r["b64"]))
                w = [n for n in je["nodes"] if n.get("extras", {}).get("ref", "").startswith("import")]
                qq = w[0].get("rotation") if w else None
                rapport(bool(qq) and rot_entre(qq, e["lq"])[0] < 0.1, "tuiles : export de la tuile : l'oeuf tourne par le pave a sa rotation finale", (qq, e["lq"]))
                sc = (w[0].get("scale") or [1, 1, 1]) if w else None
                live = (await pg.evaluate(OEUF_BOX_JS))["s"]
                rapport(bool(sc) and abs(sc[0] - live) < 1e-5 and abs(live / b0["s"] - 1.01) < 1e-5, "tuiles : export de la tuile : la taille donnee par le pave (x 1,01) est ecrite dans le noeud", (sc, live, b0["s"]))
            else:
                rapport(False, "tuiles : export de la tuile apres rotation", r)
            # Effacer / Restaurer
            await aller(pg, ox - 6, oz)
            await cliquer(pg, (e["c"][0], e["c"][1], e["c"][2]))
            await bouton(pg, "delete")
            await pg.wait_for_timeout(300)
            e1 = await pg.evaluate(OEUF_JS)
            rapport(e1["vis"] == 0, "tuiles : oeuf efface : plus aucun maillage visible", e1["vis"])
            await aller(pg, ox - 6, oz)
            p = await marcher(pg, 2500)
            rapport(p[0] > ox + 1, "tuiles : oeuf efface : plus de collision", (p, ox))
            r = await pg.evaluate(EXPORT_JS)
            if r and r.get("b64"):
                je, _ = glb_lire(base64.b64decode(r["b64"]))
                rapport(not [n for n in je["nodes"] if n.get("extras", {}).get("ref", "").startswith("import")], "tuiles : export de la tuile : l'oeuf efface n'y est pas")
            await aller(pg, ox - 6, oz)
            b = await cliquer(pg, (e["c"][0], e["c"][1], e["c"][2]))   # un objet efface se clique encore a sa place : le menu propose Restaurer
            rapport("restore" in b["acts"], "tuiles : oeuf efface : le menu propose Restaurer", b)
            await bouton(pg, "restore"); await pg.wait_for_timeout(300)
            e2 = await pg.evaluate(OEUF_JS)
            rapport(e2["vis"] > 0, "tuiles : oeuf restaure : maillages visibles de nouveau", e2["vis"])
            await aller(pg, ox - 6, oz)
            p = await marcher(pg, 2500)
            rapport(p[0] < ox, "tuiles : oeuf restaure : il arrete de nouveau l'avatar", (p, ox))
    finally:
        await pg.close(); proc.terminate()


async def sans_refs(br, site, errs):
    pg, proc = await ouvrir(br, site, errs)
    try:
        await aller(pg, 130, -100)
        b = await cliquer(pg, CAISSE)
        rapport(b["vis"] and not b["acts"] and "références" in b["txt"], "tuiles sans references : bulle sans bouton, message", b)
        await pg.keyboard.press("KeyU"); await pg.wait_for_timeout(400)
        rapport(await pg.evaluate("window.__viewer.carrying") is None, "tuiles sans references : U ne prend rien")
    finally:
        await pg.close(); proc.terminate()


async def main():
    from playwright.async_api import async_playwright
    s1 = region("avec", True)
    s2 = region("sans", False)
    errs = []
    async with async_playwright() as p:
        kw = dict(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        if os.environ.get("CHROMIUM"):
            kw["executable_path"] = os.environ["CHROMIUM"]
        br = await p.chromium.launch(**kw)
        try:
            await avec_refs(br, s1, errs)
            await sans_refs(br, s2, errs)
        finally:
            await br.close()
    rapport(not errs, "aucune erreur de page", errs)


asyncio.run(main())
print("\nRÉSULTAT : " + ("tout est passé" if not bad else f"{bad} échec(s)"))
sys.exit(1 if bad else 0)
