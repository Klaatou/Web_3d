#!/usr/bin/env python3
"""Test 1.15.288 : bouton « Element » : prendre une seule partie d'un objet (vraie page, Chromium sans tete).

Region synthetique : un sol, et deux maisons faites comme les objets lies d'un OAR (la partie principale porte les autres) :
« Maison A » : partie principale a UNE matiere (le chargeur range alors les autres parties sous son mesh) ;
« Maison B » : partie principale a DEUX matieres. Chacune a une porte (une matiere) et un toit (deux matieres).
Memes verifications en un seul GLB, en un seul GLB avec --merge-static, et en tuiles :
 - sans Element : l'objet entier ; avec Element : la porte, le toit ou la partie principale seule, avec la ligne qui le dit ;
 - fantome, effacer, restaurer, deplacer : la partie choisie seule ;
 - tuile dechargee puis rechargee : la partie effacee, la partie fantome et la partie deplacee restent comme on les a mises ;
 - export de la region ou des tuiles : la partie seule est changee ; le fichier exporte, rouvert, donne la meme scene ;
 - presence : un second visiteur, puis un arrivant, voient les memes changements.

Non teste : Windows, Edge, vraie region, region compressee par gltfpack (outil exterieur).
Prerequis : pip install playwright websockets ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/element_partie.py
"""
import os; os.environ["WEB3D_LANG"] = "fr"
import asyncio, base64, json, pathlib, shutil, socket, struct, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="web3d_element_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
echecs = 0


def rapport(ok, nom, detail=""):
    global echecs
    echecs += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else f"  {detail}"), flush=True)


def boite(h, c=(0, 0, 0)):
    v, n, idx = [], [], []
    for ax in range(3):
        for s in (-1, 1):
            b = len(v)
            for a, d in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = [0, 0, 0]; p[ax] = s; p[(ax + 1) % 3] = a * s; p[(ax + 2) % 3] = d
                v.append([c[k] + p[k] * h[k] for k in range(3)]); n.append([s if k == ax else 0 for k in range(3)])
            idx += [b, b + 1, b + 2, b, b + 2, b + 3]
    return v, n, idx


FOYER = {"Buche 1": ((.3, .08, .08), (-.1, -1.22, .6)), "Buche 2": ((.3, .08, .08), (.1, -1.22, .8)), "Atre": ((.8, .1, .4), (0, -1.4, .7)),
         "Pied G": ((.1, .8, .2), (-.9, -.7, .4)), "Pied D": ((.1, .8, .2), (.9, -.7, .4)), "Manteau": ((1, .1, .3), (0, .2, .5))}   # 1.15.289 : pour element_groupe.py


def region(chemin, foyer=False):
    blob = bytearray(); j = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "accessors": [], "bufferViews": [],
                             "materials": [{"name": "platre", "pbrMetallicRoughness": {"baseColorFactor": [.8, .8, .7, 1]}}, {"name": "bois", "pbrMetallicRoughness": {"baseColorFactor": [.5, .3, .1, 1]}}]}

    def acc(data, ct, n, ty, **k):
        while len(blob) % 4:
            blob.append(0)
        j["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data)}); blob.extend(data)
        j["accessors"].append(dict(bufferView=len(j["bufferViews"]) - 1, componentType=ct, count=n, type=ty, **k)); return len(j["accessors"]) - 1

    def mesh(*formes):
        pr = []
        for m, (v, n, i) in enumerate(formes):
            pr.append({"material": m, "indices": acc(struct.pack(f"<{len(i)}H", *i), 5123, len(i), "SCALAR"), "attributes": {
                "POSITION": acc(b"".join(struct.pack("<3f", *p) for p in v), 5126, len(v), "VEC3", min=[min(p[k] for p in v) for k in range(3)], max=[max(p[k] for p in v) for k in range(3)]),
                "NORMAL": acc(b"".join(struct.pack("<3f", *p) for p in n), 5126, len(n), "VEC3")}})
        j["meshes"].append({"primitives": pr}); return len(j["meshes"]) - 1

    def noeud(nom, m, tr, ch=(), racine=False, **ex):
        n = {"name": nom, "mesh": m, "translation": list(tr)}
        if ch:
            n["children"] = list(ch)
        if ex:
            n["extras"] = ex
        j["nodes"].append(n)
        if racine:
            j["scenes"][0]["nodes"].append(len(j["nodes"]) - 1)
        return len(j["nodes"]) - 1

    for a in range(8):
        noeud(f"Terrain {a},0", mesh(boite((64, .5, 64), (0, -.5, 0))), (a * 128, 0, 0), racine=True, terrain=True)
    # partie principale : un mur de 6 x 3 m ; porte a sa droite ; toit au-dessus
    for nom, x, deux in (("Maison A", 0, False), ("Maison B", 20, True)):
        mur = [boite((3, 1.5, .2))] if not deux else [boite((1.5, 1.5, .2), (-1.5, 0, 0)), boite((1.5, 1.5, .2), (1.5, 0, 0))]
        po = noeud("Battant", mesh(boite((1, 1.5, .1))), (4.2, 0, 0))
        to = noeud("Toit " + nom[-1], mesh(boite((2, .2, 1), (-2, 0, 0)), boite((2, .2, 1), (2, 0, 0))), (0, 2, 0))
        fo = [noeud(k, mesh(boite(h)), c) for k, (h, c) in FOYER.items()] if foyer and deux else []
        noeud(nom, mesh(*mur), (x, 1.5, 0), (po, to, *fo), racine=True)
    while len(blob) % 4:
        blob.append(0)
    j["buffers"] = [{"byteLength": len(blob)}]; t = json.dumps(j).encode(); t += b" " * (-len(t) % 4)
    chemin.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(blob)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def lire(b):
    n, = struct.unpack("<I", b[12:16]); return json.loads(b[20:20 + n])


def run(script, *a):
    r = subprocess.run([sys.executable, str(DIST / script), *map(str, a)], capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    if r.returncode:
        sys.exit(f"[ECHEC] {script}\n{r.stdout}{r.stderr}")


def port_libre():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); return s.getsockname()[1]


def attendre_port(p):
    for _ in range(100):
        try:
            socket.create_connection(("127.0.0.1", p), timeout=.2).close(); return
        except OSError:
            time.sleep(.1)
    sys.exit("[ECHEC] un serveur local ne demarre pas")


AIDE = """(() => { const v = window.__v, V = v.camera.position.constructor;
  window.__boite = nom => { // boite monde de la forme VISIBLE d'une partie, sans ses parties rangees dessous (fusion : lue dans les blocs)
    const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9]; let k = 0; const p = new V();
    const de = o => { for (let q = o; q; q = q.parent) { const n = q.userData && q.userData.name; if (n && !(q.userData && q.userData.ownPart)) return [n.replace('__own', ''), q]; } return ['', null]; };
    const vu = o => { for (let q = o; q; q = q.parent) if (!q.visible) return false; return true; };
    const [m, n] = nom.split('@');
    const bon = o => { const [a, q] = de(o); if (a !== m) return false; if (!n) return true; for (let r = q; r; r = r.parent) if (r.userData && r.userData.name === n) return true; return false; };
    const add = (o, g, a, b) => { const pa = g.attributes.position, ix = g.index; for (let i = a; i < b; i++) { p.fromBufferAttribute(pa, ix ? ix.getX(i) : i).applyMatrix4(o.matrixWorld); const w = p.toArray(); for (let c = 0; c < 3; c++) { mn[c] = Math.min(mn[c], w[c]); mx[c] = Math.max(mx[c], w[c]); } k++; } };
    v.scene.updateMatrixWorld(true);
    v.model.traverse(o => { if (!o.isMesh || !vu(o)) return; const g = o.geometry, tot = g.index ? g.index.count : g.attributes.position.count; const t = o.userData.mergedParts;
      if (t) t.forEach((e, i) => { if (bon(e.node)) add(o, g, e.t0 * 3, i + 1 < t.length ? t[i + 1].t0 * 3 : tot); }); else if (tot && bon(o)) add(o, g, 0, tot); });
    return k ? { c: mn.map((a, i) => (a + mx[i]) / 2), t: mn.map((a, i) => mx[i] - a), n: k } : null; };
  window.__ecran = p => { v.camera.updateMatrixWorld(true); const q = new V(...p).project(v.camera), r = v.renderer.domElement.getBoundingClientRect(); return [r.left + (q.x + 1) / 2 * r.width, r.top + (1 - q.y) / 2 * r.height]; };
})()"""
BULLE = "(() => { const t = document.getElementById('nameTag'); return { vis: !t.hidden, txt: t.textContent, acts: [...t.querySelectorAll('button[data-act]')].map(b => b.dataset.act), ghost: (t.querySelector('button[data-act=ghost]') || {}).textContent }; })()"
EXPORT = "async m => { const r = await window.__v[m](); if (!r || !r.data) return r; const u = new Uint8Array(r.data); let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode.apply(null, u.subarray(i, i + 8192)); return { b64: btoa(s), file: r.file || '' }; }"


async def ouvrir(br, url, errs, createur=True):
    ctx = await br.new_context(locale="fr-FR", viewport={"width": 1000, "height": 700}); pg = await ctx.new_page()
    if createur:
        await pg.add_init_script("window.__CREATOR__ = true")
    pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.goto(url)
    await pg.wait_for_function("window.__v && window.__v.model && document.getElementById('msg') === null", timeout=60000)
    await pg.evaluate(AIDE)
    if not await pg.evaluate("window.__v.walking"):
        await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=30000)
    if await pg.evaluate("!!window.__v.tiled"):
        await pg.wait_for_function("window.__v.tilesState().loading === 0 && window.__v.tilesState().loaded > 0", timeout=60000)
    await pg.wait_for_timeout(600)
    return pg


async def bte(pg, nom):
    return await pg.evaluate("n => window.__boite(n)", nom)


async def clic(pg, p, recul=6):
    """se place devant le point (cote +z), le regarde, clique dessus ; rend la bulle"""
    await pg.evaluate("([x, z]) => { const b = window.__sol; window.__v.teleportTo([x, b, z], 0); }", [p[0], p[2] + recul]); await pg.wait_for_timeout(500)
    x, y = await pg.evaluate("p => window.__ecran(p)", p)
    await pg.mouse.move(x, y); await pg.mouse.click(x, y); await pg.wait_for_timeout(500)
    return await pg.evaluate(BULLE)


async def bouton(pg, act):
    try:
        await pg.click(f"#nameTag button[data-act='{act}']", timeout=6000)
    except Exception:
        rapport(False, f"bouton {act} absent", await pg.evaluate(BULLE))
    await pg.wait_for_timeout(500)
    return await pg.evaluate(BULLE)


def pres(a, b, e=.06):
    return bool(a and b) and all(abs(x - y) < e for x, y in zip(a["c"], b["c"])) and all(abs(x - y) < e for x, y in zip(a["t"], b["t"]))


NOMS = [f"{p}@{m}" for m, pp in (("Maison A", ("Maison A", "Battant", "Toit A")), ("Maison B", ("Maison B", "Battant", "Toit B"))) for p in pp]


async def scene(pg):
    return {n: await bte(pg, n) for n in NOMS}


def meme(a, b, sauf=()):
    return [n for n in NOMS if n not in sauf and not ((a[n] is None and b[n] is None) or pres(a[n], b[n]))]


async def pres_maisons(pg):
    await pg.evaluate("window.__v.teleportTo([8, 0, 8], 0)"); await pg.wait_for_timeout(1000)
    await pg.wait_for_function("window.__v.tilesState().loading === 0", timeout=60000); await pg.wait_for_timeout(800)


async def scenario(br, url, titre, errs, tuiles, second=None):
    T = lambda s: f"[{titre}] {s}"
    pg = await ouvrir(br, url, errs)
    if tuiles:
        await pres_maisons(pg)
    s0 = await scene(pg)
    rapport(all(s0.values()), T("les six parties sont la"), s0)
    await pg.evaluate("y => { window.__sol = y; }", s0["Maison A@Maison A"]["c"][1] - 1.5)
    autre = await ouvrir(br, url, errs) if second else None
    if autre and tuiles:
        await pres_maisons(autre)
    murA, porteA = s0["Maison A@Maison A"]["c"], s0["Battant@Maison A"]["c"]
    murB, porteB, toitB = s0["Maison B@Maison B"]["c"], s0["Battant@Maison B"]["c"], s0["Toit B@Maison B"]["c"]
    b = await clic(pg, porteA)
    rapport(b["vis"] and "9,2" in b["txt"] and "Élément :" not in b["txt"], T("sans Element : l'objet entier, pas de ligne en plus"), b)
    b = await bouton(pg, "fine")
    rapport("Élément : Battant" in b["txt"] and "2,0 × 0,2 × 3,0" in b["txt"], T("Element sur la porte (une matiere) : la porte seule, sa taille"), b)
    b = await bouton(pg, "ghost")
    b2 = await clic(pg, murA)
    rapport("partie principale de « Maison A »" in b2["txt"] and "6,0 × 0,4 × 3,0" in b2["txt"] and "fantôme" in b2["ghost"], T("partie principale a une matiere : annoncee, seule, encore solide (la porte est fantome)"), (b, b2))
    b = await clic(pg, porteA)
    rapport("solide" in b["ghost"], T("la porte est fantome"), b)
    # partie principale fantome seule (B, deux matieres) ; la porte de B reste solide
    b = await clic(pg, murB)
    rapport("partie principale de « Maison B »" in b["txt"] and "6,0 × 0,4 × 3,0" in b["txt"], T("partie principale a deux matieres : seule"), b)
    b = await bouton(pg, "ghost"); b2 = await clic(pg, porteB)
    rapport("solide" in b["ghost"] and "fantôme" in b2["ghost"], T("partie principale fantome, sa porte reste solide"), (b, b2))
    # effacer la partie principale de A : le reste reste ; restaurer
    await clic(pg, murA); await bouton(pg, "delete"); s = await scene(pg)
    rapport(s["Maison A@Maison A"] is None and not meme(s0, s, ["Maison A@Maison A"]), T("partie principale effacee : porte et toit restent"), meme(s0, s))
    if autre:
        await autre.wait_for_timeout(1500); s = await scene(autre)
        rapport(s["Maison A@Maison A"] is None and not meme(s0, s, ["Maison A@Maison A"]), T("second visiteur : meme partie effacee"), meme(s0, s))
    await pg.evaluate("window.__v.restoreAllDeleted()"); await pg.wait_for_timeout(500); s = await scene(pg)
    rapport(not meme(s0, s), T("restauree : tout est revenu"), meme(s0, s))
    # effacer le toit de B (plusieurs matieres)
    b = await clic(pg, toitB); rapport("Élément : Toit B" in b["txt"], T("Element sur le toit (deux matieres)"), b); await bouton(pg, "delete")
    # deplacer la porte de B de 2 m vers l'avant, et la partie principale de A de 3 m
    for p, d in ((porteB, 2), (murA, 3)):
        await clic(pg, p); await bouton(pg, "take")
        rapport(await pg.evaluate("window.__v.carrying") is not None, T("partie en main"), p)
        await pg.evaluate("d => window.__v.moveBy(0, 0, d)", d); await pg.wait_for_timeout(300)
        await pg.keyboard.press("KeyU"); await pg.wait_for_timeout(700)
    vis = json.loads(json.dumps(s0)); vis["Toit B@Maison B"] = None; vis["Battant@Maison B"]["c"][2] += 2; vis["Maison A@Maison A"]["c"][2] += 3
    s = await scene(pg)
    rapport(not meme(vis, s), T("porte et partie principale deplacees seules, le reste n'a pas bouge"), {n: (vis[n], s[n]) for n in meme(vis, s)})
    # la porte deplacee arrete l'avatar a sa nouvelle place, plus a l'ancienne
    async def marche(x, z):
        await pg.evaluate("([x, z]) => window.__v.teleportTo([x, window.__sol, z], 0)", [x, z]); await pg.wait_for_timeout(400)
        await pg.keyboard.down("ArrowUp"); await pg.wait_for_timeout(1400); await pg.keyboard.up("ArrowUp"); await pg.wait_for_timeout(200)
        return (await pg.evaluate("window.__v.getWalk()"))["pos"][2]
    await pg.evaluate("document.getElementById('nameTag').hidden = true")
    z = await marche(porteB[0], porteB[2] + 4); rapport(z > porteB[2] + 2, T("la porte deplacee arrete l'avatar"), (z, porteB[2]))
    z = await marche(porteB[0], porteB[2] + 1.2); rapport(z < porteB[2] - .5, T("plus de porte invisible a l'ancienne place"), (z, porteB[2]))
    if autre:
        await autre.wait_for_timeout(1500); s = await scene(autre)
        rapport(not meme(vis, s), T("second visiteur : memes parties deplacees et effacees"), {n: (vis[n], s[n]) for n in meme(vis, s)})
        tard = await ouvrir(br, url, errs)
        if tuiles:
            await pres_maisons(tard)
        await tard.wait_for_timeout(2500); s = await scene(tard)
        rapport(not meme(vis, s), T("arrivant : meme scene"), {n: (vis[n], s[n]) for n in meme(vis, s)}); await tard.close()
    if tuiles:
        await pg.evaluate("window.__v.teleportTo([890, window.__sol, 0], 0)"); await pg.wait_for_timeout(2500)
        loin = await pg.evaluate("window.__v.tilesState().loadingFiles.length + window.__v.tilesState().ready.length")
        await pg.evaluate("window.__v.teleportTo([8, window.__sol, 8], 0)"); await pg.wait_for_timeout(1000)
        await pg.wait_for_function("window.__v.tilesState().loading === 0", timeout=60000); await pg.wait_for_timeout(1000); s = await scene(pg)
        rapport(not meme(vis, s), T("tuiles dechargees puis rechargees : meme scene"), (loin, {n: (vis[n], s[n]) for n in meme(vis, s)}))
    b = await clic(pg, murB); rapport("solide" in b["ghost"], T("la partie principale de B est toujours fantome"), b)
    # sans Element, un choix sur l'objet entier
    b = await bouton(pg, "fine"); rapport("Élément :" not in b["txt"], T("Element coupe : objet entier"), b)
    if tuiles:
        await pg.evaluate("window.__v.teleportTo([8, window.__sol, 8], 0)"); await pg.wait_for_timeout(800)
        r = await pg.evaluate(EXPORT, "pickExportTile")
    else:
        r = await pg.evaluate(EXPORT, "pickExportFull")
    rapport(bool(r and r.get("b64")), T("export"), {k: v for k, v in (r or {}).items() if k != "b64"})
    await pg.close()
    if autre:
        await autre.close()
    return vis, base64.b64decode(r["b64"]) if r and r.get("b64") else None, r


async def rouvrir(br, url, titre, errs, vis):
    pg = await ouvrir(br, url, errs)
    if titre == "tuiles":
        await pres_maisons(pg)
    s = await scene(pg)
    ref = next(n for n in NOMS if vis[n] and s[n]); d = [a - b for a, b in zip(s[ref]["c"], vis[ref]["c"])]   # la page recentre un GLB dont les objets ont bouge
    for n in NOMS:
        if s[n]:
            s[n]["c"] = [a - b for a, b in zip(s[n]["c"], d)]
    rapport(not meme(vis, s), f"[{titre}] fichier exporte rouvert : meme scene", {n: (vis[n], s[n]) for n in meme(vis, s)})
    await pg.evaluate("y => { window.__sol = y; }", vis["Maison B@Maison B"]["c"][1] - 1.5 + d[1])
    await clic(pg, [a + b for a, b in zip(vis["Maison B@Maison B"]["c"], d)]); b = await bouton(pg, "fine")
    rapport("solide" in b["ghost"] and "partie principale" in b["txt"], f"[{titre}] rouvert : la partie principale de B est fantome, et toujours reconnue", b)
    await pg.close()


def page(glb, sortie, *opt):
    run("glb2html.py", glb, "-o", sortie, "--no-sea", *opt, *vend)
    f = [sortie, sortie.parent / "index.html"]
    for x in f:
        if x.exists():
            t = x.read_text(encoding="utf-8")
            if "window.__v = createViewer" not in t:
                x.write_text(t.replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1), encoding="utf-8")


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); glb = tmp / "Atoll.glb"; region(glb)
    pp = port_libre(); ph = port_libre()
    shutil.copy(DIST / "presence_server.py", tmp)   # il range ses fichiers a cote de lui
    pres_srv = subprocess.Popen([sys.executable, str(tmp / "presence_server.py"), "--host", "127.0.0.1", "--port", str(pp)], cwd=tmp, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    web = subprocess.Popen([sys.executable, "-m", "http.server", str(ph), "--bind", "127.0.0.1"], cwd=site, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws = ["--presence", f"ws://127.0.0.1:{pp}"]
    page(glb, site / "un.html", *ws, "--room", "un"); page(glb, site / "fusion.html", "--merge-static")
    run("glb2tiles.py", glb, "--force", "--budget-tri", "60", "--min", "64", "--nopause")
    (site / "t").mkdir()
    run("glb2html.py", "-o", site / "t" / "Atoll.html", "--shared-shell", "--tiles", tmp / "Atoll.tiles.json", "--rotate", "0", "--tile-radius", "100", "--tile-margin", "30", "--no-sea", *ws, "--room", "tuiles", *vend)
    x = site / "t" / "index.html"; t = x.read_text(encoding="utf-8"); x.write_text(t.replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    errs = []
    try:
        attendre_port(pp); attendre_port(ph); u = f"http://127.0.0.1:{ph}"
        async with async_playwright() as p:
            kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
            vis, out, _ = await scenario(br, u + "/un.html", "un GLB", errs, False, True)
            if out:
                (tmp / "refait.glb").write_bytes(out); page(tmp / "refait.glb", site / "refait.html"); await rouvrir(br, u + "/refait.html", "un GLB", errs, vis)
            await scenario(br, u + "/fusion.html", "fusion", errs, False)
            vis, out, r = await scenario(br, u + "/t/index.html?region=Atoll", "tuiles", errs, True, True)
            if out:
                f = site / "t" / r["file"]
                rapport(f.is_file(), "[tuiles] fichier de la tuile exportee", r["file"])
                f.write_bytes(out)
                cf = site / "t" / "Atoll.config.json"; c = json.loads(cf.read_text(encoding="utf-8")); c["presenceUrl"] = ""; cf.write_text(json.dumps(c), encoding="utf-8")
                await rouvrir(br, u + "/t/index.html?region=Atoll", "tuiles", errs, vis)
            await br.close()
    finally:
        pres_srv.kill(); web.kill()
    rapport(not errs, "aucune erreur JavaScript", errs[:5])
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


if __name__ == "__main__":
    asyncio.run(main())
