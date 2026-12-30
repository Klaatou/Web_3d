#!/usr/bin/env python3
"""1.17.2 : glb2tiles.py --overview-site : l'aperçu d'une région refait d'après ses tuiles publiées (compressées ou non), sans OAR ni GLB d'origine.
Prérequis : pip install pillow ; gltfpack ou npx pour la partie compressée. Sans navigateur. Lancer : python tests/apercu_site.py (après python build.py)"""
import hashlib, io, json, os, shutil, struct, subprocess, sys
from PIL import Image
from h37 import DIST, rapport, resultat, tmp
from glbfab import B

ENV = dict(os.environ, WEB3D_LANG="fr", PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
PACK = shutil.which("gltfpack") or shutil.which("npx")


def outil(*a, env=ENV):
    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), *map(str, a), "--nopause"], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, cwd=tmp)
    return r.returncode, r.stdout + r.stderr


def etat(d):
    return {f.relative_to(d).as_posix(): hashlib.md5(f.read_bytes()).hexdigest() for f in sorted(d.rglob("*")) if f.is_file()}


def tete(p):
    d = p.read_bytes()
    return json.loads(d[20:20 + struct.unpack_from("<I", d, 12)[0]].decode("utf-8"))


def fiche(d):
    return json.loads((d / f"{d.name}.tiles.json").read_text(encoding="utf-8"))["overview"]


def png(c):
    f = io.BytesIO()
    Image.new("RGB", (16, 16), c).save(f, "PNG")
    return f.getvalue()


def source(p):
    """quatre quartiers d'objets à deux matières (texture et couleur unie) : gltfpack donne deux nœuds à chacun ; un morceau de 2 m sur un objet de 8 m"""
    b = B()
    b.j["images"], b.j["textures"], b.j["materials"] = [], [], [{"pbrMetallicRoughness": {"baseColorFactor": [0.1, 0.8, 0.1, 1]}}]
    for k, c in enumerate(((200, 30, 30), (30, 30, 200))):
        b.j["images"].append({"mimeType": "image/png", "bufferView": b.vue(png(c))})
        b.j["textures"].append({"source": k})
        b.j["materials"].append({"pbrMetallicRoughness": {"baseColorTexture": {"index": k}}})
    for q in range(4):
        for n in range(6):
            h = 8 + q + n / 10
            m = b.mesh([(0, 0, 0), (8, 0, 0), (0, h, 0), (8, h, 1)], [0, 1, 2, 2, 1, 3], 1 + q % 2)
            pr = b.j["meshes"][m]["primitives"]
            pr[0]["attributes"]["TEXCOORD_0"] = b.acc(b.vue(struct.pack("<8f", 0, 0, 1, 0, 0, 1, 1, 1), 34962), 5126, 4, "VEC2")
            m2 = b.mesh([(0, h, 0), (2, h, 0), (0, h, 2), (2, h, 2)], [0, 2, 1, 1, 2, 3], 0)
            pr += b.j["meshes"][m2]["primitives"]
            b.noeud("objet %d-%d" % (q, n), m, t=(300 * (q % 2) + 12 * n, 20, -300 * (q // 2)))
    p.parent.mkdir(parents=True)
    b.ecrire(str(p))


def region(site, nom, *options):
    source(tmp / f"src_{nom}" / f"{nom}.glb")
    d = site / nom
    d.mkdir(parents=True)
    c, t = outil(tmp / f"src_{nom}" / f"{nom}.glb", "--force", "--budget-triangles", "20", "--output", d, *options)
    assert c == 0 and len(list((d / f"{nom}.tiles").glob("T_*.glb"))) >= 4, t[-600:]
    (d / f"{nom}.config.json").write_text('{"title": "a moi"}')
    (d / f"{nom}.zones.json").write_text("[]")
    return d


def vieillir(d):
    """un aperçu d'une version plus ancienne : un autre fichier, sans marque de version"""
    f = d / f"{d.name}.tiles.json"
    doc = json.loads(f.read_text(encoding="utf-8"))
    doc["overview"].pop("generator", None)
    doc["overview"]["objects"] = 1
    doc["cleInconnue"] = [1, 2]
    f.write_text(json.dumps(doc), encoding="utf-8")


def essais(site, nom, *options):
    d = region(site, nom, *options)
    vrai, apercu = fiche(d), (d / f"{nom}.overview.glb").read_bytes()
    vieillir(d)
    avant = etat(site)
    c, t = outil("--overview-site", site, "--only", f"^{nom}$", "--dry-run")
    rapport(c == 0 and etat(site) == avant and "1 aperçu(s) à refaire" in t, f"{nom} : --dry-run ne change rien", (c, t[-400:]))
    c, t = outil("--overview-site", site, "--only", f"^{nom}$")
    apres = etat(site)
    change = {f for f in apres if apres[f] != avant.get(f)}
    rapport(c == 0 and set(apres) == set(avant) and change <= {f"{nom}/{nom}.overview.glb", f"{nom}/{nom}.tiles.json"} and f"{nom}/{nom}.tiles.json" in change, f"{nom} : seuls l'aperçu et sa fiche changent", (c, change, t[-400:]))
    f = fiche(d)
    cles = ("file", "objects", "candidates", "triangles", "terrainTriangles", "omitted", "effectiveMinExtent", "resolution")
    rapport({k: f[k] for k in cles} == {k: vrai[k] for k in cles}, f"{nom} : même aperçu que celui de la conversion (objets à deux matières compris)", (f, vrai))
    g, h = tete(d / f"{nom}.overview.glb"), json.loads(apercu[20:20 + struct.unpack_from("<I", apercu, 12)[0]])
    noms = lambda x: sorted(n.get("name", "") for n in x["nodes"])
    rapport(noms(g) == noms(h) and g.get("extensionsUsed") == h.get("extensionsUsed"), f"{nom} : mêmes tuiles désignées, même compression", (noms(g), noms(h)))
    doc = json.loads((d / f"{nom}.tiles.json").read_text(encoding="utf-8"))
    rapport(doc.get("cleInconnue") == [1, 2], f"{nom} : le reste de l'index est gardé")
    stable = etat(site)
    c, t = outil("--overview-site", site, "--only", f"^{nom}$")
    rapport(c == 0 and etat(site) == stable and "déjà à jour" in t, f"{nom} : relance sans effet", (c, t[-300:]))
    c, t = outil("--overview-site", site, "--only", f"^{nom}$", "--force")
    rapport(c == 0 and "1 aperçu(s) refait(s)" in t, f"{nom} : --force le refait", (c, t[-300:]))
    return d


site = tmp / "Site & essai"
c1, t1 = outil("--overview-site", tmp / "absent")
c2, t2 = outil("--overview-site", tmp, "--compress-site", tmp)
c3, t3 = outil("x.glb", "--overview-site", tmp)
rapport(c1 and c2 and c3 and "introuvable" in t1, "site absent, deux commandes à la fois, GLB en plus : refus", (c1, c2, c3))
if not PACK:
    print("gltfpack et npx absents : reste du test ignoré")
    sys.exit(1 if resultat() else 0)
essais(site, "Brute")
A = essais(site, "Serree", "--compress")

# ---- échecs : l'ancien aperçu reste, les autres régions sont traitées
vieillir(A)
vieillir(site / "Brute")
tuile = sorted((A / "Serree.tiles").glob("T_*.glb"))[0]
bon = tuile.read_bytes()
for cas, faire in (("tuile absente", tuile.unlink), ("tuile coupée", lambda: tuile.write_bytes(bon[:len(bon) // 2]))):
    vieillir(site / "Brute")
    faire()
    avant = etat(A)
    c, t = outil("--overview-site", site)
    rapport(c == 3 and etat(A) == avant and "ancien aperçu est gardé" in t and "1 aperçu(s) refait(s)" in t, f"{cas} : ancien aperçu gardé, région suivante faite", (c, t[-500:]))
    tuile.write_bytes(bon)
autre = sorted((A / "Serree.tiles").glob("T_*.glb"))[1]
g = json.loads((A / "Serree.tiles.json").read_text(encoding="utf-8"))
g["tiles"][0]["instances"] += 40
(A / "Serree.tiles.json").write_text(json.dumps(g), encoding="utf-8")
avant = etat(A)
c, t = outil("--overview-site", site, "--only", "Serree")
rapport(c == 3 and etat(A) == avant and "au lieu de" in t, "nombre d'objets différent de l'index : refus", (c, t[-300:]))
(A / "Serree.overview.glb").unlink()
c, t = outil("--overview-site", site, "--only", "Serree")
rapport(c == 0 and "sans aperçu" in t and not (A / "Serree.overview.glb").exists(), "région sans aperçu : laissée ainsi", (c, t[-300:]))
c, t = outil("--overview-site", site, "--only", "Personne")
rapport(c == 3 and "aucune région" in t, "aucune région ne correspond : dit", (c, t[-300:]))
sys.exit(1 if resultat() else 0)
