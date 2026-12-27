#!/usr/bin/env python3
"""Test 1.15.284 : l'export d'une region ou d'une tuile suit la case « Compresser les GLB » (Chromium sans tete).

Region : la salle de concert du paquet (vrai OAR, un seul GLB), entiere puis en tuiles. Depart ordinaire et depart compresse (gltfpack ; sans lui : l'export compresse de
la page), case cochee puis decochee : le fichier est compresse, ou sans aucune extension ; memes noeuds, noms, extras, matieres, images, faces et triangles ; sommets a 2 mm,
UV et normales tenues ; le GLB importe y est ; aucune erreur de page. La case apparait des que la cle du salon est saisie, sans F5.
Affiche les tailles et la duree. Non teste : Windows, Edge, Blender.
Prerequis : python build.py ; pip install playwright. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/export_region.py
"""
import array, asyncio, base64, copy, hashlib, json, math, os, shutil, struct, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

SRC = ROOT / "paquets" / "salle-concert" / "site" / "concert.glb"
X = "EXT_meshopt_compression"
B64 = "(a => { const u = new Uint8Array(a); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); })"
EXPORT = "(async f => { const t0 = performance.now(), r = await window.__v[f](); if (!r || !r.data) return { e: r && r.error || 'rien' }; const ms = performance.now() - t0; return { d: " + B64 + "(r.data), ms, n: r.file || r.name }; })"
GEO = """(async b => { const s = atob(b), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i);
  const g = await window.__l.parseAsync(u.buffer, ''), m = [], P = [], N = [], U = [], I = [], np = [], ni = []; g.scene.updateMatrixWorld(true);
  g.scene.traverse(o => { if (!o.isMesh) return; const a = o.geometry.attributes, w = window.__v.camera.position.clone(); m.push(o.name); np.push(a.position.count); ni.push(o.geometry.index ? o.geometry.index.count : 0);
    for (let i = 0; i < a.position.count; i++) { w.fromBufferAttribute(a.position, i).applyMatrix4(o.matrixWorld); P.push(w.x, w.y, w.z); if (a.normal) N.push(a.normal.getX(i), a.normal.getY(i), a.normal.getZ(i)); if (a.uv) U.push(a.uv.getX(i), a.uv.getY(i)); }
    if (o.geometry.index) for (let i = 0; i < o.geometry.index.count; i++) I.push(o.geometry.index.getX(i)); });
  const f = (T, x) => """ + B64 + """(new T(x).buffer); return { m, np, ni, P: f(Float64Array, P), N: f(Float32Array, N), U: f(Float32Array, U), I: f(Uint32Array, I) }; })"""


def lire(d):
    n = struct.unpack_from("<I", d, 12)[0]
    return json.loads(d[20:20 + n]), d[28 + n:]


def images(d):
    g, b = lire(d); V = g["bufferViews"]
    return [hashlib.md5(b[V[i["bufferView"]].get("byteOffset", 0):][:V[i["bufferView"]]["byteLength"]]).hexdigest() for i in g.get("images", [])]


def squelette(d):
    """tout le JSON sauf la geometrie rangee ; les accesseurs deviennent leur nombre d'elements"""
    g, _ = lire(d); A = g["accessors"]; m = copy.deepcopy(g["meshes"])
    for x in m:
        for p in x["primitives"]:
            p["attributes"] = {k: A[i]["count"] for k, i in sorted(p["attributes"].items())}
            if "indices" in p: p["indices"] = A[p["indices"]]["count"]
    return {"meshes": m, **{k: g.get(k) for k in ("asset", "scenes", "nodes", "materials", "textures", "samplers")}}


def geo(r):
    t = lambda k, y: array.array(y, base64.b64decode(r[k]))
    return r["m"], r["np"], r["ni"], t("P", "d"), t("N", "f"), t("U", "f"), t("I", "I")


def tri(I):
    """chaque triangle dans la plus petite de ses trois ecritures (l'encodeur peut tourner les trois sommets, jamais retourner la face)"""
    return [min((a, b, c), (b, c, a), (c, a, b)) for a, b, c in zip(I[::3], I[1::3], I[2::3])]


def angle(A, B):
    m = 0.0
    for i in range(0, len(A), 3):
        a, b = A[i:i + 3], B[i:i + 3]; l = math.hypot(*a) * math.hypot(*b)
        if l > .5: m = max(m, math.degrees(math.acos(max(-1, min(1, sum(x * y for x, y in zip(a, b)) / l)))))
    return m


def gltfpack(src, dst):
    c = shutil.which("gltfpack") or (os.environ.get("GLTFPACK"))
    if not c: return False
    return subprocess.run([c, "-i", str(src), "-o", str(dst), "-cc", "-kn", "-ke", "-km", "-vpf", "-vtf"], capture_output=True).returncode == 0


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); errs = []

    def instrumenter(f):
        t = f.read_text(encoding="utf-8")
        for a, b in (("const viewer = createViewer(", "const viewer = window.__v = createViewer("), ("const loader = new GLTFLoader();", "const loader = window.__l = new GLTFLoader();")):
            assert a in t; t = t.replace(a, b, 1)
        f.write_text(t, encoding="utf-8")

    def region(nom, glb):
        shutil.copy2(glb, site / (nom + ".glb")); html(site / (nom + ".glb"), "-o", site / (nom + ".html"), "--modular", "--no-sea", "--no-merge-static", "--no-export"); instrumenter(site / (nom + ".html"))

    def tuiles(nom, comp):
        d = tmp / ("t_" + nom); d.mkdir(); shutil.copy2(SRC, d / (nom + ".glb")); run(DIST / "glb2tiles.py", d / (nom + ".glb"), "--force", "--nopause")
        if comp:
            for f in (d / (nom + ".tiles")).glob("*.glb"):
                if gltfpack(f, d / "x.glb"): os.replace(d / "x.glb", f)
        run(DIST / "glb2html.py", "-o", site / (nom + ".html"), "--modular", "--no-sea", "--no-export", "--tiles", d / (nom + ".tiles.json"), *vend); instrumenter(site / (nom + ".html"))
    region("ord", SRC); tuiles("tord", False)
    http, port = serveur(site)
    async with async_playwright() as p:
        kw = dict(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        if os.environ.get("CHROMIUM"): kw["executable_path"] = os.environ["CHROMIUM"]
        br = await p.chromium.launch(**kw)

        async def page(nom, cle=True):
            c = await br.new_context(locale="fr-FR", viewport={"width": 500, "height": 350})
            pg = await c.new_page(); pg.on("pageerror", lambda e: errs.append(nom + " : " + str(e)))
            if cle: await pg.add_init_script("window.__CREATOR__ = true")
            await pg.goto(f"http://127.0.0.1:{port}/{nom}.html"); await pg.wait_for_function("document.getElementById('msg') === null && window.__v && window.__v.model", timeout=120000)
            return pg
        try:
            print("--- case de Reglages")
            pg = await page("ord", False); cache = "document.getElementById('optExportComp').closest('label').hidden"
            await pg.evaluate("window.__v.setCfg({ noImport: true })"); await pg.wait_for_timeout(1500)   # 1.16.43 : la case vaut aussi pour les imports
            a = await pg.evaluate(cache); await pg.evaluate("localStorage.setItem('glb2html_visits_' + String(window.__v.cfg.room || ''), 'cle')"); await pg.wait_for_timeout(1500)
            rapport(a is True and await pg.evaluate(cache) is False, "export et import interdits : case cachee au visiteur, montree des que la cle est saisie", a); await pg.context.close()

            async def essai(titre, nom, base, tuile):
                """base : octets d'un export ordinaire du meme etat, ou None (alors rendu)"""
                pg = await page(nom); await pg.evaluate("window.__v.walking || window.__v.toggleWalk()"); await pg.wait_for_function("window.__v.walking", timeout=60000)
                if tuile:
                    await pg.wait_for_function("window.__v.tileStatus() && window.__v.tileStatus().current.file", timeout=60000); await pg.wait_for_timeout(1500)
                f = "pickExportTile" if tuile else "pickExportFull"; out = {}
                imp = await pg.evaluate("(async b => { const s = atob(b), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); const r = await window.__v.importGLBFromFile(new File([u], 'boite.glb')); return r; })('%s')" % base64.b64encode(BOITE).decode())
                rapport(imp.get("ok") is True, titre + " : import", imp)
                for comp in (True, False):
                    await pg.evaluate("(c => { const k = document.getElementById('optExportComp'); if (k.checked !== c) k.click(); })(%s)" % json.dumps(comp))
                    r = await pg.evaluate(EXPORT + f"('{f}')")
                    if "d" not in r:
                        rapport(False, titre + " : export", r); return base
                    d = base64.b64decode(r["d"]); out[comp] = d; g, _ = lire(d)
                    ext = set(g.get("extensionsUsed", [])) | set(g.get("extensionsRequired", []))
                    print(f"    {titre}, case {'cochee' if comp else 'decochee'} : {len(d) / 1e6:.2f} Mo, {r['ms'] / 1000:.1f} s")
                    brut = [v for v in g["bufferViews"] if X not in v.get("extensions", {})]
                    if comp: rapport(X in g.get("extensionsRequired", []) and len(g["buffers"]) == 2 and len(brut) == len(g.get("images", [])), titre + " : tout compresse, images a part", (ext, len(brut)))
                    else: rapport(not ext & {X, "KHR_mesh_quantization"} and len(g["buffers"]) == 1 and len(brut) == len(g["bufferViews"]) and all(g["accessors"][p["attributes"][k]]["componentType"] == 5126 for m in g["meshes"] for p in m["primitives"] for k in ("POSITION", "NORMAL", "TEXCOORD_0") if k in p["attributes"]), titre + " : fichier ordinaire, sans extension", ext)
                    noms = [n.get("name") for n in g["nodes"]]
                    rapport(any("boite" in (n or "") for n in noms), titre + " : objet importe present")
                rapport(squelette(out[True]) == squelette(out[False]) and images(out[True]) == images(out[False]), titre + " : memes noeuds, noms, extras, matieres, images, nombre de faces")
                A, B = [geo(await pg.evaluate(GEO + "('%s')" % base64.b64encode(out[c]).decode())) for c in (False, True)]
                dp = max(abs(x - y) for x, y in zip(A[3], B[3])); du = max(abs(x - y) / max(1, abs(x)) for x, y in zip(A[5], B[5])); an = angle(A[4], B[4])
                TA, TB = tri(A[6]), tri(B[6])
                rapport(A[:3] == B[:3] and TA == TB, titre + " : memes morceaux, memes triangles", sum(x != y for x, y in zip(TA, TB)))
                rapport(dp < 0.002 and du < 0.0005 and an < 1.5, titre + f" : sommets a {dp * 1000:.2f} mm, UV a {du:.5f}, normales a {an:.2f} degres")
                await pg.context.close()
                return out
            o = await essai("region ordinaire", "ord", None, False)
            c = tmp / "c.glb"; gp = gltfpack(SRC, c)
            if not gp: c.write_bytes(o[True])
            print("    depart compresse : " + ("gltfpack" if gp else "export de la page (gltfpack absent)"))
            region("comp", c); await essai("region compressee", "comp", None, False)
            await essai("tuile ordinaire", "tord", None, True)
            if gp: tuiles("tcomp", True); await essai("tuile compressee", "tcomp", None, True)
            rapport(not errs, "aucune erreur de page", errs[:3])
        finally:
            await br.close(); http.kill()


def boite():
    from h37 import sol_glb
    f = tmp / "b.glb"; sol_glb(f, 0.5); return f.read_bytes()


BOITE = boite()
asyncio.run(main())
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})"))
sys.exit(1 if h37.bad else 0)
