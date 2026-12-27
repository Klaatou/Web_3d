#!/usr/bin/env python3
"""Tests 1.16.43 : un GLB importe suit la case « Compresser les GLB (export et import) » (Chromium sans tete).

Case cochee : fichier plus leger, image opaque en JPEG, image transparente et relief gardes en PNG, memes noeuds, noms, extras et matieres, sommets a 2 mm ; decochee : octets inchanges.
Fichier deja compresse, ou d'une extension inconnue : garde tel quel. Limite de 50 Mo comptee apres compression ; messages de refus. Export interdit : la case reste si l'import est permis.
Avec un vrai serveur de presence : le fichier garde par le serveur est le fichier compresse. Non teste : Windows, Edge.
Lancer : python tests/import_compresse.py (apres python build.py)"""
import asyncio, json, math, os, random, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
X = "EXT_meshopt_compression"


def png(w, h, alpha, brut=False):
    r = random.Random(3); c = 4 if alpha else 3
    if brut: px = r.randbytes((w * c + 1) * h); px = b"".join(b"\0" + px[y * (w * c + 1) + 1:(y + 1) * (w * c + 1)] for y in range(h))
    else: px = b"".join(b"\0" + b"".join(bytes([(x * 2 + r.randrange(40)) % 256, (y * 2 + r.randrange(40)) % 256, r.randrange(60)] + ([255 if x > y else 0] if alpha else [])) for x in range(w)) for y in range(h))
    k = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + k(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6 if alpha else 2, 0, 0, 0)) + k(b"IDAT", zlib.compress(px, 1)) + k(b"IEND", b"")


def glb(n, imgs=(), ext=None):
    """grille bosselee de n x n sommets ; imgs : [(octets, usage)] ; ext : extension de scene a donnees propres"""
    P, N, U, I = [], [], [], []
    for j in range(n):
        for i in range(n):
            x, z = i / (n - 1) * 4 - 2, j / (n - 1) * 4 - 2; P += [x, 1 + 0.3 * math.sin(x * 5) * math.cos(z * 4), z]; N += [0, 1, 0]; U += [i / (n - 1), j / (n - 1)]
    for j in range(n - 1):
        for i in range(n - 1):
            a = j * n + i; I += [a, a + n, a + 1, a + 1, a + n, a + n + 1]
    B, V = b"", []
    for d in [struct.pack(f"<{len(P)}f", *P), struct.pack(f"<{len(N)}f", *N), struct.pack(f"<{len(U)}f", *U), struct.pack(f"<{len(I)}I", *I)] + [i[0] for i in imgs]:
        V.append({"buffer": 0, "byteOffset": len(B), "byteLength": len(d)}); B += d + b"\0" * (-len(d) % 4)
    m = {"name": "peau", "pbrMetallicRoughness": {"baseColorFactor": [0.5, 1, 1, 1]}}
    for k, (_, u) in enumerate(imgs):
        if u == "base": m["pbrMetallicRoughness"]["baseColorTexture"] = {"index": k}
        else: m[u] = {"index": k}
    g = {"asset": {"version": "2.0", "generator": "essai"}, "buffers": [{"byteLength": len(B)}], "bufferViews": V,
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": n * n, "type": "VEC3", "min": [-2, 0.7, -2], "max": [2, 1.3, 2]}, {"bufferView": 1, "componentType": 5126, "count": n * n, "type": "VEC3"},
                       {"bufferView": 2, "componentType": 5126, "count": n * n, "type": "VEC2"}, {"bufferView": 3, "componentType": 5125, "count": len(I), "type": "SCALAR"}],
         "materials": [m], "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "indices": 3, "material": 0}]}],
         "nodes": [{"name": "Drap", "mesh": 0, "extras": {"note": "gardee"}, "translation": [0.5, 0, 0]}], "scenes": [{"nodes": [0]}], "scene": 0}
    if imgs: g["images"] = [{"bufferView": 4 + k, "mimeType": "image/png"} for k in range(len(imgs))]; g["textures"] = [{"source": k} for k in range(len(imgs))]
    if ext: g["extensionsUsed"] = [ext]; g["extensions"] = {ext: {"bufferView": 0}}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    return struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(B)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(B), b"BIN\0") + B


def lire(d):
    n = struct.unpack_from("<I", d, 12)[0]; return json.loads(d[20:20 + n]), d[28 + n:]


IMPORT = """(async f => { const b = await (await fetch(f)).arrayBuffer(), r = await window.__v.importGLBFromFile(new File([b], f)); if (!r.ok) return r; let g = null; window.__v.scene.traverse(o => { if (o.name === r.name) g = o; });
  let d = null, t = 0; g.traverse(o => { if (o.isMesh) { d = o; t++; } }); const a = d.geometry.attributes.position, p = []; for (let i = 0; i < a.count; i += 997) p.push(a.getX(i), a.getY(i), a.getZ(i));
  let n = d; while (n && !(n.userData && n.userData.note)) n = n.parent; return Object.assign(r, { nv: a.count, t, p, note: n && n.userData.note, mat: d.material.name, ref: g.userData.importRef }); })"""


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); obj = tmp / "objets"; errs = []; sol_glb(site / "sol.glb")
    F = {"leger.glb": glb(150, [(png(300, 300, False), "base"), (png(120, 120, True), "emissiveTexture"), (png(120, 120, False), "normalTexture")]), "inconnu.glb": glb(60, ext="ESSAI_inconnue"), "forme.glb": glb(1150)}
    F["images.glb"] = glb(10, [(png(4400, 4200, True, True), "base")]); F["cassé.glb".replace("é", "e")] = b"glTF" + b"\1" * 400
    for k, v in F.items(): (site / k).write_bytes(v)
    M = 50 * 1024 * 1024; print("    fichiers :", {k: f"{len(v) / 1048576:.1f} Mo" for k, v in F.items()})
    assert len(F["forme.glb"]) > M and len(F["images.glb"]) > M
    pres, pp = lancer_presence("--objects-dir", str(obj))
    html(site / "sol.glb", "-o", site / "sol.html", "--modular", "--no-sea", "--no-export", "--presence", f"ws://127.0.0.1:{pp}", "--room", "essai")
    t = (site / "sol.html").read_text(encoding="utf-8"); a = "const viewer = createViewer("; assert a in t; (site / "sol.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    http, port = serveur(site)
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            c = await br.new_context(locale="fr-FR", viewport={"width": 900, "height": 600}); pg = await c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(f"http://127.0.0.1:{port}/sol.html"); await pg.wait_for_function("document.getElementById('msg') === null && window.__v && window.__v.model", timeout=60000)
            await pg.evaluate("window.__v.walking || window.__v.toggleWalk()"); await pg.wait_for_function("window.__v.walking"); await pg.wait_for_timeout(1500)
            CASE = "document.getElementById('optExportComp')"; coche = lambda v: pg.evaluate(f"(v => {{ const k = {CASE}; if (k.checked !== v) k.click(); }})({json.dumps(v)})")
            e = await pg.evaluate(f"({{ c: {CASE}.checked, h: {CASE}.closest('label').hidden, t: {CASE}.closest('label').textContent, b: {CASE}.closest('label').querySelector('.tipq').dataset.t }})")
            rapport(e["c"] and not e["h"] and "Compresser les GLB" in e["t"] and "Import :" in e["b"], "export interdit, import permis : la case est la, cochee, avec son nouveau nom", e)

            async def garde(taille):   # fichier garde par le serveur
                for _ in range(60):
                    l = [f for f in obj.rglob("*.glb") if f.stat().st_size == taille]
                    if l: return l[0].read_bytes()
                    await pg.wait_for_timeout(250)
                return None
            r = await pg.evaluate(IMPORT + "('leger.glb')"); src = F["leger.glb"]
            rapport(r.get("ok") and r["orig"] == len(src) and r["bytes"] < len(src) * 0.6, "case cochee : importe, bien plus leger", {k: r.get(k) for k in ("ok", "error", "bytes", "orig")}); print(f"    {r['orig'] / 1e6:.2f} -> {r['bytes'] / 1e6:.2f} Mo")
            d = await garde(r["bytes"]); rapport(d is not None, "le serveur garde le fichier compresse", [f.stat().st_size for f in obj.rglob("*.glb")])
            if d:
                g, b = lire(d); g0, _ = lire(src); mi = [i["mimeType"] for i in g["images"]]
                rapport(X in g["extensionsRequired"] and mi == ["image/jpeg", "image/png", "image/png"], "forme compressee ; image opaque en JPEG, transparente et relief gardes", mi)
                V = [g["bufferViews"][i["bufferView"]] for i in g["images"]]; T = [b[v.get("byteOffset", 0):][:4] for v in V]
                rapport(T[0][:2] == b"\xff\xd8" and T[1] == T[2] == b"\x89PNG", "les octets des images correspondent", T)
                rapport(all(g[k] == g0[k] for k in ("asset", "nodes", "scenes", "materials", "textures")), "memes noeuds, noms, extras, matieres")
            await coche(False); r2 = await pg.evaluate(IMPORT + "('leger.glb')")
            rapport(r2.get("ok") and r2["bytes"] == len(src) and await garde(len(src)) == src, "case decochee : le fichier part tel quel", r2.get("bytes"))
            rapport(r["nv"] == r2["nv"] and r["note"] == r2["note"] == "gardee" and r["mat"] == "peau" and max(abs(x - y) for x, y in zip(r["p"], r2["p"])) < 0.002, "memes sommets a 2 mm, note et matiere gardees", (r["nv"], r2["nv"], r["note"]))
            r = await pg.evaluate(IMPORT + "('forme.glb')"); rapport(r.get("error") == "toolarge" and r["comp"] is False, "case decochee, plus de 50 Mo : refuse", r)
            await coche(True)
            if d:
                (site / "deja.glb").write_bytes(d); r = await pg.evaluate(IMPORT + "('deja.glb')"); rapport(r.get("ok") and r["bytes"] == r["orig"] == len(d), "deja compresse : garde tel quel", r.get("bytes"))
            r = await pg.evaluate(IMPORT + "('inconnu.glb')"); rapport(r.get("ok") and r["bytes"] == len(F["inconnu.glb"]), "extension inconnue : garde tel quel", r)
            r = await pg.evaluate(IMPORT + "('casse.glb')"); rapport(r.get("error") == "fail", "fichier abime : echec propre", r)
            r = await pg.evaluate(IMPORT + "('forme.glb')"); rapport(r.get("ok") and r["orig"] > M > r["bytes"], "case cochee, plus de 50 Mo avant, moins apres : importe", {k: r.get(k) for k in ("ok", "error", "bytes", "orig")}); print(f"    {r.get('orig', 0) / 1048576:.1f} -> {r.get('bytes', 0) / 1048576:.1f} Mo")

            # la grosse forme est cachee : son dessin sans carte graphique ralentit tout ; les messages sont notes a mesure
            await pg.evaluate("n => { window.__v.scene.traverse(o => { if (o.name === n) o.visible = false; }); const t = document.getElementById('toast'); window.__dits = []; new MutationObserver(() => { if (!t.hidden) window.__dits.push(t.textContent); }).observe(t, { childList: true }); }", r["name"])

            async def bouton(f, fin):   # par le vrai bouton : message affiche
                await pg.evaluate("window.__dits = []; document.getElementById('importGLBFile').value = ''"); await pg.set_input_files("#importGLBFile", str(site / f)); await pg.wait_for_function("window.__dits.some(x => x.startsWith('GLB'))", timeout=fin, polling=250); return await pg.evaluate("window.__dits.find(x => x.startsWith('GLB'))")
            m = await bouton("images.glb", 90000); print("    " + m); rapport("GLB refusé" in m and "limite est de 50 Mo" in m and "surtout d'images maigrit peu" in m, "refus apres compression : poids, limite et explication", m)
            if os.environ.get("CAPTURE"): await pg.screenshot(path=os.environ["CAPTURE"])
            await pg.wait_for_timeout(8000); rapport(await pg.evaluate("!document.getElementById('toast').hidden"), "le message reste le temps de le lire")
            await coche(False); m = await bouton("images.glb", 60000); print("    " + m); rapport("Cochez « Compresser les GLB »" in m, "refus sans compression : la case est conseillee", m)
            await coche(True); m = await bouton("leger.glb", 60000); print("    " + m); rapport("compressé" in m, "import reussi : poids avant et apres", m)
            rapport(not errs, "aucune erreur de page", errs[:3])
        finally:
            await br.close(); http.kill(); pres.kill()


asyncio.run(main())
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})"))
sys.exit(1 if h37.bad else 0)
