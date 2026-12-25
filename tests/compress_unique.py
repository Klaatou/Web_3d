#!/usr/bin/env python3
"""Test 1.15.285 : compression des regions en un seul GLB (glb2tiles.py --compress-site), relue par three.js comme dans la page (Chromium sans tete).

Regions fabriquees a partir de la salle de concert du paquet (vrai OAR) : telle quelle, puis avec des faces sans surface (une face, un objet entier, un mesh partage),
des maillages partages, une echelle negative, un maillage orphelin, un noeud vide sans nom ; copyright et asset.extras (niveau d'eau, textes) dans l'en-tete.
Apres compression : plus leger, meme centre (moyenne des origines des morceaux), memes references de tous les objets et morceaux, memes boites, extras et en-tete gardes.
Un GLB dont le resultat ne correspond pas (faux gltfpack qui perd un objet) ou qui a une animation : erreur, original garde. --dry-run et relance ne changent rien ;
un autre .glb du dossier n'est pas touche ; une tuile garde son copyright.
Sans gltfpack (ni PATH, ni npx) : test ignore. Non teste : Windows, Edge. Prerequis : python build.py ; pip install playwright.
Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/compress_unique.py
"""
import copy, hashlib, json, os, shutil, struct, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

if not (shutil.which("gltfpack") or shutil.which("npx")):
    print("ignore : gltfpack absent"); sys.exit(0)
X, ENV = "EXT_meshopt_compression", dict(os.environ, WEB3D_LANG="fr", PYTHONIOENCODING="utf-8")
SRC = ROOT / "paquets" / "salle-concert" / "site" / "concert.glb"
EX = {"waterHeight": 21.5, "sculptUV": 3, "texts": [{"t": "Entrée", "p": [1, 2, 3]}]}
LIRE = """(async u => { const g = await window.__l.parseAsync(await (await fetch(u)).arrayBuffer(), ''), r = g.scene, V = window.__v.camera.position; r.updateMatrixWorld(true);
  const by = new Map(), out = {}, s = [0, 0, 0]; let n = 0; r.traverse(o => { if (!by.has(o.name)) by.set(o.name, []); by.get(o.name).push(o); });
  for (const [k, a] of by) if (k) a.forEach((o, i) => { const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9], w = V.clone();
    o.traverse(c => { if (!c.isMesh || !c.geometry.boundingBox && !c.geometry.computeBoundingBox() && !c.geometry.boundingBox) return; const b = c.geometry.boundingBox; for (let q = 0; q < 8; q++) { w.set(q & 1 ? b.max.x : b.min.x, q & 2 ? b.max.y : b.min.y, q & 4 ? b.max.z : b.min.z).applyMatrix4(c.matrixWorld); ['x', 'y', 'z'].forEach((t, j) => { mn[j] = Math.min(mn[j], w[t]); mx[j] = Math.max(mx[j], w[t]); }); } });
    o.getWorldPosition(w); const u = Object.assign({}, o.userData); delete u.uniqueHash; out[a.length > 1 ? k + '#' + i : k] = [[w.x, w.y, w.z, ...mn, ...mx], JSON.stringify(Object.keys(u).sort().map(t => [t, u[t]])), o.isMesh && o.material.name]; });
  r.traverse(o => { if (o.isMesh) { const e = o.matrixWorld.elements; n++; s[0] += e[12]; s[1] += e[13]; s[2] += e[14]; } });
  return { out, n, c: s.map(v => v / n), a: g.asset }; })"""


def lire(p):
    d = p.read_bytes(); n = struct.unpack_from("<I", d, 12)[0]
    return json.loads(d[20:20 + n]), d[28 + n:]


def ecrire(p, g, b):
    b = bytes(b) + b"\0" * (-len(b) % 4); g["buffers"][0]["byteLength"] = len(b)
    j = json.dumps(g).encode(); j += b" " * (-len(j) % 4)
    p.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(b)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(b), b"BIN\0") + b)


def outil(*a, env=ENV):
    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), *map(str, a), "--nopause"], capture_output=True, text=True, encoding="utf-8", env=env, cwd=tmp)
    return r.returncode, r.stdout + r.stderr


def etat(d):
    return {str(f.relative_to(d)): hashlib.md5(f.read_bytes()).hexdigest() for f in sorted(d.rglob("*")) if f.is_file()}


site = tmp / "Site & essai"
def region(nom, f=None, s=site):
    (s / nom).mkdir(parents=True); g, b = lire(SRC); b = bytearray(b); g["asset"].update(extras=EX, copyright="Essai ©")
    if f: b = f(g, b) or b
    ecrire(s / nom / (nom + ".glb"), g, b); return s / nom / (nom + ".glb")


def multi(g, n=2): return [i for i, m in enumerate(g["meshes"]) if len(m["primitives"]) >= n]


def aplatir(g, b, p):
    """tous les triangles de la face p sur un seul sommet (indices a part, pour ne toucher qu'elle)"""
    a = g["accessors"][p["indices"]]; b += b"\0" * (-len(b) % 4)
    g["bufferViews"].append({"buffer": 0, "byteOffset": len(b), "byteLength": 2 * a["count"]}); b += bytes(2 * a["count"])
    g["accessors"].append({"bufferView": len(g["bufferViews"]) - 1, "componentType": 5123, "count": a["count"], "type": "SCALAR"}); p["indices"] = len(g["accessors"]) - 1


def poser(g, **k): g["nodes"].append(k); g["scenes"][0]["nodes"].append(len(g["nodes"]) - 1)


def vides(g, b):
    m = multi(g, 3)
    aplatir(g, b, g["meshes"][m[0]]["primitives"][0]); aplatir(g, b, g["meshes"][m[1]]["primitives"][2])
    for p in g["meshes"][m[2]]["primitives"]: aplatir(g, b, p)                        # objet entier
    seul = next(i for i, x in enumerate(g["meshes"]) if len(x["primitives"]) == 1); aplatir(g, b, g["meshes"][seul]["primitives"][0])
    poser(g, name="Partage vide", mesh=m[2], translation=[3, 4, 5]); poser(g, name="Partage troue", mesh=m[0], translation=[8, 4, 5], scale=[2, 1, 1])


def tordu(g, b):
    m = multi(g)
    for k in range(3): poser(g, name="Copie", mesh=m[k], translation=[k, 0, 0], extras={"ghost": True})
    poser(g, name="Miroir", mesh=m[0], scale=[-1, 1, 1]); poser(g, children=[]); poser(g, mesh=m[1], translation=[0, 9, 0])
    g["meshes"].insert(0, copy.deepcopy(g["meshes"][m[4]]))                            # orphelin en tete : tous les numeros changent
    for n in g["nodes"]:
        if "mesh" in n: n["mesh"] += 1


def jumeaux(g, b):
    """1.16.13 : objets identiques a une seule face, chacun dans son maillage (gltfpack les reunit), deux exemplaires de chaque"""
    seul = next(i for i, m in enumerate(g["meshes"]) if len(m["primitives"]) == 1)
    for k in range(3):
        g["meshes"].append(copy.deepcopy(g["meshes"][seul]))
        for j in range(2): poser(g, name=f"Jumeau {k}", mesh=len(g["meshes"]) - 1, translation=[k, 2 * j, 0])


def double_parent(g, b):
    g["nodes"].append({"name": "Second parent", "children": [0]}); g["scenes"][0]["nodes"].append(len(g["nodes"]) - 1)


def normales_courtes(g, b):
    p = g["meshes"][0]["primitives"][0]; a = copy.deepcopy(g["accessors"][p["attributes"]["NORMAL"]]); a["count"] -= 1
    g["accessors"].append(a); p["attributes"]["NORMAL"] = len(g["accessors"]) - 1


def anime(g, b):
    b += b"\0" * (-len(b) % 4); o = len(b); b += struct.pack("<2f6f", 0, 1, 0, 0, 0, 0, 1, 0)
    g["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": 32}); v = len(g["bufferViews"]) - 1; a = len(g["accessors"])
    g["accessors"] += [{"bufferView": v, "componentType": 5126, "count": 2, "type": "SCALAR", "min": [0], "max": [1]}, {"bufferView": v, "byteOffset": 8, "componentType": 5126, "count": 2, "type": "VEC3"}]
    g["animations"] = [{"channels": [{"sampler": 0, "target": {"node": 0, "path": "translation"}}], "samplers": [{"input": a, "output": a + 1}]}]


R = {n: region(n, f) for n, f in (("Entiere", None), ("Vides", vides), ("Tordue", tordu), ("Jumeaux", jumeaux))}
shutil.copy2(SRC, site / "Entiere" / "poste.glb")
orig = tmp / "orig"; orig.mkdir()
for n, f in R.items(): shutil.copy2(f, orig / (n + ".glb"))
av = etat(site); c, t = outil("--compress-site", site, "--dry-run")
rapport(c == 0 and etat(site) == av and "4 région(s)" in t, "--dry-run : quatre regions, rien ne change", t[-400:])
c, t = outil("--compress-site", site); ap = etat(site)
rapport(c == 0 and [k for k in av if av[k] != ap.get(k)] == sorted(str(f.relative_to(site)) for f in R.values()) and set(av) == set(ap), "les quatre GLB compresses, aucun autre fichier touche", (c, t[-600:]))
print("    " + "\n    ".join(l for l in t.splitlines() if l.startswith("[") and "/4]" in l))
c, t = outil("--compress-site", site); rapport(c == 0 and etat(site) == ap and t.count("déjà compressée (") == 4, "relance : rien ne change", t[-300:])

A = region("Anime", anime, tmp / "s2"); av = etat(tmp / "s2"); c, t = outil("--compress-site", tmp / "s2")
rapport(c == 3 and etat(tmp / "s2") == av and "animations" in t, "GLB anime : signale, original garde", (c, t[-300:]))
D2 = region("Double", double_parent, tmp / "Double"); enfant = lire(D2)[0]["nodes"][0].get("name"); c, t = outil("--compress-site", tmp / "Double"); g2 = lire(D2)[0]
fils = [k for x in g2["nodes"] for k in x.get("children", [])] + g2["scenes"][0]["nodes"]
rapport(c == 0 and X in g2["extensionsUsed"] and len(fils) == len(set(fils)) and sum(x.get("name") == enfant for x in g2["nodes"]) == sum(x.get("name") == enfant for x in lire(SRC)[0]["nodes"]) + 1, "piece donnee a deux objets : chacun la sienne, region compressee", (c, t[-500:]))
for nom, f, mot in (("Court", normales_courtes, "sommets"),):
    region(nom, f, tmp / nom); av = etat(tmp / nom); c, t = outil("--compress-site", tmp / nom)
    rapport(c == 3 and etat(tmp / nom) == av and mot in t, "fichier refuse par gltfpack : la cause est dite, original garde", (c, t[-500:]))
if os.name != "nt" and shutil.which("gltfpack"):
    F = region("Perd", None, tmp / "s3"); av = etat(tmp / "s3"); faux = tmp / "faux"; faux.mkdir()
    (faux / "g.py").write_text("import json,struct,subprocess,sys\na=sys.argv[1:]\nsubprocess.run([%r]+a)\nif '-o' in a:\n o=a[a.index('-o')+1];d=open(o,'rb').read();n=struct.unpack_from('<I',d,12)[0];g=json.loads(d[20:20+n]);k=next(x for x in g['nodes'] if x.get('children'));k['children'].pop();j=json.dumps(g).encode();j+=b' '*(-len(j)%%4);r=d[20+n:]\n open(o,'wb').write(struct.pack('<4sII',b'glTF',2,20+len(j)+len(r))+struct.pack('<I4s',len(j),b'JSON')+j+r)\n" % shutil.which("gltfpack"))
    (faux / "gltfpack").write_text(f'#!/bin/sh\nexec "{sys.executable}" "{faux}/g.py" "$@"\n'); (faux / "gltfpack").chmod(0o755)
    c, t = outil("--compress-site", tmp / "s3", env=dict(ENV, PATH=str(faux) + os.pathsep + os.environ["PATH"]))
    rapport(c == 3 and etat(tmp / "s3") == av and "ne redonne pas la même région" in t, "un objet perdu : erreur, original garde", (c, t[-400:]))
T = tmp / "t"; T.mkdir(); shutil.copy2(orig / "Entiere.glb", T / "T.glb"); c, t = outil(T / "T.glb", "--force", "--compress")
j = [lire(f)[0] for f in list((T / "T.tiles").glob("*.glb")) + [T / "T.overview.glb"]]
rapport(c == 0 and all(X in x["extensionsUsed"] and x["asset"].get("copyright") == "Essai ©" for x in j), "tuiles compressees : copyright garde", (c, [x["asset"] for x in j]))

w = tmp / "web"; w.mkdir(); sol_glb(w / "p.glb"); html(w / "p.glb", "-o", w / "p.html", "--modular", "--no-sea"); s = (w / "p.html").read_text(encoding="utf-8")
for a, b in (("const viewer = createViewer(", "const viewer = window.__v = createViewer("), ("const loader = new GLTFLoader();", "const loader = window.__l = new GLTFLoader();")): assert a in s; s = s.replace(a, b, 1)
(w / "p.html").write_text(s, encoding="utf-8")
for n, f in R.items(): shutil.copy2(orig / (n + ".glb"), w / (n + "_a.glb")); shutil.copy2(f, w / (n + "_b.glb"))
http, port = serveur(w)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
    br = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
    pg = br.new_page(); pg.goto(f"http://127.0.0.1:{port}/p.html"); pg.wait_for_function("window.__v && window.__l && window.__v.model", timeout=60000); pg.wait_for_timeout(500)
    for n in R:
        a, b = pg.evaluate(LIRE + f"('{n}_a.glb')"), pg.evaluate(LIRE + f"('{n}_b.glb')")
        dc = max(abs(x - y) for x, y in zip(a["c"], b["c"])); A, B = a["out"], b["out"]
        d = lambda k: max((abs(x - y) for x, y in zip(A[k][0], B[k][0]) if abs(x) < 1e8 or abs(y) < 1e8), default=0)
        rapport(a["n"] == b["n"] and dc < 0.001, f"{n} : {a['n']} morceaux, centre a {dc * 1000:.3f} mm", (a["n"], b["n"], a["c"], b["c"]))
        rapport(set(A) == set(B), f"{n} : {len(A)} references identiques", sorted(set(A) ^ set(B))[:8])
        dans = lambda k: all(x >= y - 0.02 for x, y in zip(B[k][0][3:6], A[k][0][3:6])) and all(x <= y + 0.02 for x, y in zip(B[k][0][6:], A[k][0][6:]))   # face aplatie par ce test : boite reduite a un point de l'ancienne
        e = [k for k in A if k in B and (max(abs(x - y) for x, y in zip(A[k][0][:3], B[k][0][:3])) > 0.001 or not (d(k) <= 0.02 or n == "Vides" and dans(k)))]
        rapport(not e, f"{n} : memes places, memes boites", [(k, A[k][0], B[k][0]) for k in e[:3]])
        rapport(not [k for k in A if k in B and A[k][1:] != B[k][1:]], f"{n} : memes extras et matieres", [(k, A[k][1:], B[k][1:]) for k in A if k in B and A[k][1:] != B[k][1:]][:3])
        rapport(b["a"].get("extras") == EX and b["a"].get("copyright") == "Essai ©", f"{n} : niveau d'eau, textes et copyright gardes", b["a"])
    br.close()
http.kill()
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})"))
sys.exit(1 if h37.bad else 0)
