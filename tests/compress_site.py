#!/usr/bin/env python3
"""Test 1.15.281 : compression des tuiles integree a la conversion.

- glb2tiles.py --compress-site SITE : --dry-run ne change rien ; tuiles et vue d'ensemble compressees, T_*.glb non cites par l'index retires, un autre fichier
  du dossier garde ; relance sans effet ; --only ; site absent, GLB et --compress-site ensemble : refus ; gltfpack qui ne marche pas : rien ne change ;
- NOM.lights.json : les faces d'un objet dont une partie seulement brille restent separees et dans l'ordre, celles des autres objets sont reunies ;
- images identiques octet pour octet dans une tuile : une seule reste ;
- sommets NaN (1.15.283) : la vue d'ensemble est ecrite sans eux ; une vue deja ecrite avec min NaN est reparee puis compressee ;
- Node qui plante en se fermant (Windows, 1.15.282) : fichier complet accepte, fichier incomplet refuse et original garde ;
- glb2html.py --tiles : les tuiles d'une conversion precedente sont retirees du dossier de la region.

Sans gltfpack (ni PATH, ni npx) : partie compression ignoree. Prerequis : python build.py avant. Lancer : python tests/compress_site.py
"""
import hashlib, json, os, shutil, struct, subprocess, sys

from h37 import DIST, html, rapport, resultat, tmp
import glbfab

ENV = dict(os.environ, WEB3D_LANG="fr", PYTHONIOENCODING="utf-8")


def lire(p):
    d = p.read_bytes()
    n = struct.unpack("<I", d[12:16])[0]
    return json.loads(d[20:20 + n].decode("utf-8")), d[28 + n:]


def ecrire(p, g, b):
    b += b"\0" * (-len(b) % 4)
    g["buffers"] = [{"byteLength": len(b)}]
    j = json.dumps(g).encode()
    j += b" " * (-len(j) % 4)
    p.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(b)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(b), b"BIN\0") + b)


def tuiles(*a, env=ENV):
    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), *map(str, a), "--nopause"], capture_output=True, text=True, encoding="utf-8", env=env, cwd=tmp)
    return r.returncode, r.stdout + r.stderr


def etat(d):
    return {str(f.relative_to(d)): hashlib.md5(f.read_bytes()).hexdigest() for f in sorted(d.rglob("*")) if f.is_file()}


def tuile_faces(p):
    """deux objets de 4 faces de la meme matiere, sous un noeud parent decale ; deux images identiques"""
    v, idx = [], []
    for k in range(4):
        v += [k, 0, 0, k + .9, 0, 0, k, 1 + k * .1, 0]
        idx.append(struct.pack("<3H", 3 * k, 3 * k + 1, 3 * k + 2) + b"\0\0")
    pos, uv = struct.pack("<36f", *v), struct.pack("<24f", *([0, 0, 1, 0, 0, 1] * 4))
    png = glbfab.png()
    b, vues = b"", []
    for x in [pos, uv] + idx + [png, png]:
        b += b"\0" * (-len(b) % 4)
        vues.append({"buffer": 0, "byteOffset": len(b), "byteLength": len(x)})
        b += x
    acc = [{"bufferView": 0, "componentType": 5126, "count": 12, "type": "VEC3", "min": [0, 0, 0], "max": [3.9, 1.3, 0]}, {"bufferView": 1, "componentType": 5126, "count": 12, "type": "VEC2"}]
    acc += [{"bufferView": 2 + k, "componentType": 5123, "count": 3, "type": "SCALAR"} for k in range(4)]
    prims = [{"attributes": {"POSITION": 0, "TEXCOORD_0": 1}, "indices": 2 + k, "material": 0} for k in range(4)]
    autre = [dict(q, material=1) for q in prims]
    mat = [{"doubleSided": True, "pbrMetallicRoughness": {"baseColorTexture": {"index": k}}} for k in range(2)]
    g = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}],
         "nodes": [{"name": "Racine", "translation": [10, 0, -5], "children": [1, 2, 3]}, {"name": "Lampe", "mesh": 0, "translation": [1, 2, 3]}, {"name": "Lampe", "mesh": 1, "translation": [40, 2, 3]},
                   {"name": "Entier", "mesh": 2, "translation": [60, 2, 3]}],
         "meshes": [{"primitives": prims}, {"primitives": autre}, {"primitives": prims}], "materials": mat, "textures": [{"source": 0}, {"source": 1}],
         "images": [{"mimeType": "image/png", "bufferView": 6}, {"mimeType": "image/png", "bufferView": 7}], "accessors": acc, "bufferViews": vues}
    ecrire(p, g, b)


def region(site, nom):
    d = site / nom
    (d / f"{nom}.tiles").mkdir(parents=True)
    src = tmp / f"src_{nom}"
    src.mkdir()
    glbfab.region(src / f"{nom}.glb", maisons=24, instances=40, petits=12)
    c, t = tuiles(src / f"{nom}.glb", "--force", "--budget-triangles", "3000", "--min", "64", "--output", d)
    assert c == 0, t[-500:]
    return d


site = tmp / "Site & essai"
A, B = region(site, "Alpha"), region(site, "Beta")
index = (A / "Alpha.tiles.json").read_bytes()
cites = [t["file"].split("/")[-1] for t in json.loads(index)["tiles"]]
vieille = A / "Alpha.tiles" / "T_9_9_9.glb"
shutil.copy(A / "Alpha.tiles" / cites[0], vieille)
(A / "Alpha.tiles" / "a_moi.glb").write_bytes(b"garde")
tuile_faces(A / "Alpha.tiles" / cites[1])
(A / "Alpha.lights.json").write_text(json.dumps({"version": 1, "lights": [{"name": "Lampe", "position": [11, 2, -2], "faces": [1, 3]}],
                                                 "bright": [{"name": "Entier", "position": [70, 2, -2], "faces": [0, 1, 2, 3, 4]}]}), encoding="utf-8")

# ---- 1. sans gltfpack ou avec un gltfpack en panne : rien ne change
avant = etat(site)
c, t = tuiles("--compress-site", site, "--dry-run")
rapport(c == 0 and etat(site) == avant and "1 ancienne(s) tuile(s) à retirer" in t and "2 région(s)" in t, "--dry-run : compte juste, rien ne change", (c, t[-400:]))
vide = tmp / "vide"
vide.mkdir()
c, t = tuiles("--compress-site", site, env=dict(ENV, PATH=str(vide)))
rapport(c != 0 and etat(site) == avant and "gltfpack est introuvable" in t, "gltfpack absent : refus, rien ne change", (c, t[-300:]))
if os.name != "nt":
    panne = tmp / "panne"
    panne.mkdir()
    (panne / "gltfpack").write_text("#!/bin/sh\necho oups; exit 7\n")
    (panne / "gltfpack").chmod(0o755)
    c, t = tuiles("--compress-site", site, env=dict(ENV, PATH=str(panne) + os.pathsep + os.environ["PATH"]))
    rapport(c != 0 and etat(site) == avant and "oups" in t, "gltfpack en panne : refus avant tout changement", (c, t[-300:]))
c1, t1 = tuiles("--compress-site", tmp / "absent")
c2, t2 = tuiles("x.glb", "--compress-site", site)
c3, t3 = tuiles()
rapport(c1 and c2 and c3 and "introuvable" in t1 and etat(site) == avant, "site absent, GLB en plus, ni l'un ni l'autre : refus", (c1, c2, c3))

# ---- 1 bis. sommets NaN dans le modele : vue d'ensemble lisible
def stricte(p):
    """JSON lu comme le navigateur : NaN et Infinity refuses"""
    d = p.read_bytes()
    n = struct.unpack("<I", d[12:16])[0]
    try:
        return json.loads(d[20:20 + n], parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
    except ValueError as e:
        return str(e)


N = tmp / "src_Nan"
N.mkdir()
glbfab.region(N / "Nan.glb", maisons=24, instances=40, petits=12)
g, b = lire(N / "Nan.glb")
b, vus = bytearray(b), 0
for m in g["meshes"]:
    a = g["accessors"][m["primitives"][0]["attributes"]["POSITION"]]
    v = g["bufferViews"][a["bufferView"]]
    if v.get("byteStride", 12) == 12:
        struct.pack_into("<f", b, v.get("byteOffset", 0) + a.get("byteOffset", 0), float("nan"))
        vus += 1
ecrire(N / "Nan.glb", g, bytes(b))
c, t = tuiles(N / "Nan.glb", "--force", "--budget-triangles", "3000", "--min", "64", "--output", N)
o = stricte(N / "Nan.overview.glb")
rapport(c == 0 and vus > 0 and isinstance(o, dict) and o.get("nodes"), "modele avec des sommets NaN : vue d'ensemble lisible par le navigateur", (c, vus, o if isinstance(o, str) else "", t[-300:]))

# ---- 2. glb2html retire les tuiles d'une conversion precedente
S2 = tmp / "s2" / "Beta"
html("-o", S2 / "Beta.html", "--shared-shell", S2.parent / "index.html", "--tiles", B / "Beta.tiles.json")
nb = len(list((S2 / "Beta.tiles").glob("*.glb")))
shutil.copy(vieille, S2 / "Beta.tiles" / "T_9_9_9.glb")
(S2 / "Beta.tiles" / "a_moi.glb").write_bytes(b"garde")
html("-o", S2 / "Beta.html", "--shared-shell", S2.parent / "index.html", "--tiles", B / "Beta.tiles.json", "--update")
reste = {f.name for f in (S2 / "Beta.tiles").glob("*.glb")}
rapport("T_9_9_9.glb" not in reste and "a_moi.glb" in reste and len(reste) == nb + 1 and nb >= 3, "glb2html --tiles : ancienne tuile retiree, les autres fichiers gardes", (nb, sorted(reste)))

# ---- 3. compression
if not (shutil.which("gltfpack") or shutil.which("npx")):
    print("ignore (gltfpack absent) : la partie compression n'a pas ete essayee")
else:
    c, t = tuiles("--compress-site", site, "--only", "^alpha$")
    glbs = [A / "Alpha.tiles" / n for n in cites] + [A / "Alpha.overview.glb"]
    rapport(c == 0 and all("EXT_meshopt_compression" in lire(f)[0].get("extensionsUsed", []) for f in glbs), "tuiles et vue d'ensemble compressees (dossier avec « & » et espace)", (c, t[-500:]))
    rapport(not vieille.exists() and (A / "Alpha.tiles" / "a_moi.glb").read_bytes() == b"garde", "ancienne tuile retiree, fichier etranger garde")
    rapport((A / "Alpha.tiles.json").read_bytes() == index and not list(A.rglob("*gltfpack*")), "index inchange, aucun fichier temporaire")
    rapport({k: v for k, v in etat(site).items() if k.startswith("Beta")} == {k: v for k, v in avant.items() if k.startswith("Beta")}, "--only : l'autre region ne change pas")
    g = lire(A / "Alpha.tiles" / cites[1])[0]

    def faces(k):
        """primitives du k-ieme objet (gltfpack peut mettre le mesh dans un noeud enfant sans nom)"""
        x = [n for n in g["nodes"] if n.get("name") in ("Lampe", "Entier")][k]
        for n in [x] + [g["nodes"][q] for q in x.get("children", [])]:
            if "mesh" in n:
                return g["meshes"][n["mesh"]]["primitives"]
        return []
    ordre = [p.get("extras", {}).get("face") for p in faces(0)]
    rapport(ordre == [0, 1, 2, 3], "objet dont 2 faces sur 4 brillent : faces separees, dans l'ordre", ordre)
    rapport(len(faces(1)) == 1, "objet du meme nom, ailleurs : faces reunies par gltfpack", len(faces(1)))
    rapport(len(faces(2)) == 1, "objet qui brille en entier : faces reunies", len(faces(2)))
    rapport(len(g["images"]) == 1 and len(g["materials"]) >= 1, "deux images identiques : une seule reste", len(g["images"]))
    fige = etat(site)
    c, t = tuiles("--compress-site", site, "--only", "^alpha$")
    rapport(c == 0 and etat(site) == fige and "déjà compressée" in t, "relance : rien ne change", (c, t[-300:]))
    c, t = tuiles(tmp / "src_Beta" / "Beta.glb", "--force", "--budget-triangles", "3000", "--min", "64", "--output", tmp / "src_Beta", "--compress")
    rapport(c == 0 and "EXT_meshopt_compression" in lire(next((tmp / "src_Beta" / "Beta.tiles").glob("T_*.glb")))[0]["extensionsUsed"], "--compress a la conversion", (c, t[-300:]))

    # vue d'ensemble deja ecrite avec un min NaN (conversions d'avant la 1.15.283)
    D = region(tmp / "s5", "Delta")
    ov = D / "Delta.overview.glb"
    g, b = lire(ov)
    b, a = bytearray(b), g["accessors"][g["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]
    struct.pack_into("<f", b, g["bufferViews"][a["bufferView"]].get("byteOffset", 0), float("nan"))
    a["min"][0] = float("nan")
    fin = a["max"]
    ecrire(ov, g, bytes(b))
    avant_nan = stricte(ov)
    c, t = tuiles("--compress-site", tmp / "s5")
    o = stricte(ov)
    rapport(isinstance(avant_nan, str) and c == 0 and isinstance(o, dict) and "EXT_meshopt_compression" in o["extensionsUsed"] and len(o["nodes"]) >= len(g["nodes"]),
            "vue d'ensemble avec un min NaN : reparee et compressee", (avant_nan if isinstance(avant_nan, str) else "", c, t[-300:]))

    # ---- 4. Node plante en se fermant (imite : un faux gltfpack lance le vrai, puis finit comme Node sous Windows)
    if os.name != "nt" and shutil.which("gltfpack"):
        vrai = shutil.which("gltfpack")
        S4 = tmp / "s4"
        for mode, suite in (("complet", ""), ("coupe", 'for x in *gltfpack-tmp.glb; do [ -f "$x" ] && head -c 900 "$x" > "$x.c" && mv "$x.c" "$x"; done\n')):
            G = region(S4 / mode, "Gamma_" + mode)
            av = etat(G)
            faux = tmp / f"faux_{mode}"
            faux.mkdir()
            (faux / "gltfpack").write_text(f'#!/bin/sh\n"{vrai}" "$@"\n{suite}echo "Assertion failed: !(handle->flags & UV_HANDLE_CLOSING), file src\\\\win\\\\async.c, line 76" >&2\nexit 9\n')
            (faux / "gltfpack").chmod(0o755)
            c, t = tuiles("--compress-site", S4 / mode, env=dict(ENV, PATH=str(faux) + os.pathsep + os.environ["PATH"]))
            glbs = list((G / f"Gamma_{mode}.tiles").glob("T_*.glb"))
            if mode == "complet":
                rapport(c == 0 and glbs and all("EXT_meshopt_compression" in lire(f)[0].get("extensionsUsed", []) for f in glbs), "Node plante en se fermant, fichier complet : compression faite", (c, t[-400:]))
            else:
                rapport(c == 3 and etat(G) == av, "Node plante, fichier incomplet : erreur, originaux gardes", (c, t[-400:]))

bad = resultat()
print()
print("RESULTAT : " + ("tout est passe" if not bad else f"ECHEC ({bad})"))
sys.exit(1 if bad else 0)
