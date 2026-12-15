#!/usr/bin/env python3
"""Cache du navigateur : une TUILE remplacee sous le meme nom (avec une ANCIENNE date de fichier, ce que fait une copie sous Windows),
puis simple rechargement de la page : la region doit montrer le nouveau contenu, sans vider le cache, et sans retelecharger
une tuile qui n'a pas change.

Region synthetique : maisons (cubes) decoupees en tuiles par tools/glb2tiles.py ; page generee par glb2html.py --shared-shell --tiles ;
servie par un http.server qui compte les requetes (GET et HEAD) ; ouverte dans Chromium sans tete SANS page.route (une page interceptee
n'utilise plus le cache HTTP, le test ne verrait rien). La meme fenetre de navigateur (meme cache) sert aux rechargements.

Verifie : 1. la tuile A remplacee par le contenu de la tuile B (fichier plus VIEUX) : le rechargement montre B ;
2. rien n'a change : le rechargement ne retelecharge pas la tuile (aucun GET de plus) ;
3. la tuile A d'origine remise avec la date du jour (fichier plus RECENT) : le rechargement montre A ;
4. aucune erreur JavaScript.

Prerequis : pip install playwright ; python build.py avant. Variables facultatives : THREE_DIR (paquet npm three), CHROMIUM.
Lancer : python tests/tuiles_cache.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, functools, http.server, json, math, os, pathlib, shutil, struct, subprocess, sys, tempfile, threading, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_tuiles_cache_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)))


def run(script, *a, ok=True):
    r = subprocess.run([sys.executable, str(script), *map(str, a), *(vend if script.name == "glb2html.py" else [])], capture_output=True, text=True, cwd=tmp)
    if ok and r.returncode:
        sys.exit(f"[ECHEC] {script.name} {' '.join(map(str, a))}\n{r.stdout}{r.stderr}")
    return r


def fabriquer_glb(chemin, n=36):
    """n maisons (cubes de 6 x 4 x 6 m) espacees de 40 m sur une grille 6 x 6."""
    bn, j = bytearray(), {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "accessors": [], "bufferViews": []}

    def vue(data, cible):
        while len(bn) % 4:
            bn.append(0)
        j["bufferViews"].append({"buffer": 0, "byteOffset": len(bn), "byteLength": len(data), "target": cible})
        bn.extend(data)
        return len(j["bufferViews"]) - 1

    def acc(v, comp, count, typ, mn=None, mx=None):
        a = {"bufferView": v, "componentType": comp, "count": count, "type": typ}
        if mn is not None:
            a["min"], a["max"] = mn, mx
        j["accessors"].append(a)
        return len(j["accessors"]) - 1
    for k in range(n):
        cx, cz = 100 + (k % 6) * 40, -300 + (k // 6) * 40
        v = [(cx + dx * 3, dy * 4, cz + dz * 3) for dy in (0, 1) for dz in (-1, 1) for dx in (-1, 1)]
        idx = [0, 1, 3, 0, 3, 2, 4, 6, 7, 4, 7, 5, 0, 4, 5, 0, 5, 1, 2, 3, 7, 2, 7, 6, 0, 2, 6, 0, 6, 4, 1, 5, 7, 1, 7, 3]
        pos = acc(vue(b"".join(struct.pack("<3f", *p) for p in v), 34962), 5126, 8, "VEC3", [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)])
        nor = acc(vue(struct.pack("<3f", 0, 1, 0) * 8, 34962), 5126, 8, "VEC3")
        ix = acc(vue(struct.pack("<%dH" % len(idx), *idx), 34963), 5123, len(idx), "SCALAR")
        j["meshes"].append({"primitives": [{"attributes": {"POSITION": pos, "NORMAL": nor}, "indices": ix}]})
        j["nodes"].append({"name": f"Maison {k}", "mesh": k})
        j["scenes"][0]["nodes"].append(k)
    j["buffers"] = [{"byteLength": len(bn) + (-len(bn) % 4)}]
    jb = json.dumps(j).encode()
    jb += b" " * (-len(jb) % 4)
    bb = bytes(bn) + bytes(-len(bn) % 4)
    with open(chemin, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(jb) + 8 + len(bb)) + struct.pack("<II", len(jb), 0x4E4F534A) + jb + struct.pack("<II", len(bb), 0x004E4942) + bb)


def noms_fichier(chemin):
    """Noms des noeuds a maillage d'un GLB de tuile, lus dans son JSON."""
    b = pathlib.Path(chemin).read_bytes()
    jl = struct.unpack_from("<I", b, 12)[0]
    g = json.loads(b[20:20 + jl].decode("utf-8"))
    return set(n["name"].replace(" ", "_") for n in g["nodes"] if "mesh" in n and n.get("name"))   # three.js remplace les espaces des noms par « _ »


class Compte(http.server.SimpleHTTPRequestHandler):
    """http.server qui note chaque requete (methode, nom du fichier) : repond avec Last-Modified et sans Cache-Control, comme un serveur ordinaire."""
    journal = []

    def log_message(self, *a):
        pass

    def do_GET(self):
        Compte.journal.append(("GET", self.path.split("?")[0].split("/")[-1]))
        super().do_GET()

    def do_HEAD(self):
        Compte.journal.append(("HEAD", self.path.split("?")[0].split("/")[-1]))
        super().do_HEAD()


def nb(methode, nom):
    return sum(1 for m, n in Compte.journal if m == methode and n == nom)


# ---------- region : GLB -> tuiles -> page ----------
src = tmp / "source"
src.mkdir()
fabriquer_glb(src / "Cache.glb")
run(DIST / "glb2tiles.py", src / "Cache.glb", "--forcer", "--budget-tri", "100", "--min", "40", "--nopause", "--sans-references")
doc = json.loads((src / "Cache.tiles.json").read_text(encoding="utf-8"))
TILES = [t["file"] for t in doc["tiles"]]
rapport(len(TILES) >= 3, f"glb2tiles : {len(TILES)} tuiles (au moins 3)", len(TILES))
site = tmp / "site"
site.mkdir()
run(DIST / "glb2html.py", "-o", site / "Cache.html", "--shared-shell", "--tiles", src / "Cache.tiles.json", "--rotate", "0")
SERV = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Compte, directory=str(site)))
PORT = SERV.server_address[1]
threading.Thread(target=SERV.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{PORT}/index.html?region=Cache"

NOMS_VUE = """(f) => { const g = window.__viewer.scene.getObjectByName('tile:' + f); if (!g) return null; const o = [];
  g.traverse(n => { if (n.isMesh) o.push(n.name || (n.parent && n.parent.name) || ''); }); return o; }"""


async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        kw = dict(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        if os.environ.get("CHROMIUM"):
            kw["executable_path"] = os.environ["CHROMIUM"]
        br = await p.chromium.launch(**kw)
        ctx = await br.new_context(locale="fr-FR", viewport={"width": 700, "height": 500})   # une seule fenetre : le cache HTTP est partage par les rechargements
        errs = []

        async def charger(fichier=None):
            """Ouvre la page ; sans fichier : renvoie la premiere tuile prete ; sinon attend celle-la ; renvoie (fichier, noms des meshes)."""
            pg = await ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(BASE)
            await pg.wait_for_function("window.__viewer && window.__viewer.tilesState().total > 0", timeout=60000)
            cond = "window.__viewer.tilesState().ready.length >= 1" if fichier is None else f"window.__viewer.tilesState().ready.includes({json.dumps(fichier)})"
            await pg.wait_for_function(cond, timeout=60000)
            f = fichier or (await pg.evaluate("window.__viewer.tilesState().ready[0]"))
            noms = await pg.evaluate(NOMS_VUE, f)
            await pg.close()
            return f, set(noms or [])
        try:
            A, vue0 = await charger()
            chemin_a = site / A
            b0 = chemin_a.read_bytes()
            noms_a = noms_fichier(chemin_a)
            rapport(bool(noms_a) and noms_a <= vue0, f"1re ouverture : la tuile {A} montre ses maisons", (sorted(noms_a)[:3], sorted(vue0)[:3]))
            autres = [t for t in TILES if t != A and not noms_fichier(site / t) & noms_a]
            rapport(bool(autres), "une autre tuile au contenu different existe", TILES)
            B = autres[0]
            noms_b = noms_fichier(site / B)
            # 1. fichier plus VIEUX : contenu de B sous le nom de A, date d'il y a 100 jours
            chemin_a.write_bytes((site / B).read_bytes())
            t_vieux = time.time() - 100 * 86400
            os.utime(chemin_a, (t_vieux, t_vieux))
            _, vue1 = await charger(A)
            rapport(noms_b <= vue1 and not (noms_a & vue1), f"tuile {A} remplacee par le contenu de {B} (date ancienne) : le rechargement montre le nouveau contenu", (sorted(vue1)[:4], sorted(noms_b)[:4]))
            # 2. rien n'a change : pas de retelechargement
            g_avant = nb("GET", A.split("/")[-1])
            _, vue2 = await charger(A)
            rapport(nb("GET", A.split("/")[-1]) == g_avant and noms_b <= vue2, f"tuile inchangee : aucun GET de plus (avant {g_avant}, apres {nb('GET', A.split('/')[-1])})", nb("GET", A.split("/")[-1]))
            # 3. fichier plus RECENT : l'original remis, date du jour
            chemin_a.write_bytes(b0)
            os.utime(chemin_a, None)
            _, vue3 = await charger(A)
            rapport(noms_a <= vue3 and not (noms_b & vue3), f"tuile {A} d'origine remise (date du jour) : le rechargement montre l'original", (sorted(vue3)[:4], sorted(noms_a)[:4]))
            rapport(not errs, "aucune erreur JavaScript", errs[:3])
        finally:
            await br.close()
            SERV.shutdown()
            shutil.rmtree(tmp, ignore_errors=True)


asyncio.run(main())
print("\nRÉSULTAT : " + ("tout est passé" if not bad else f"{bad} échec(s)"))
sys.exit(1 if bad else 0)
