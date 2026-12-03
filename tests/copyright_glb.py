#!/usr/bin/env python3
"""Mention de droits (lot 1.14.8) : asset.copyright des GLB.

  - glb2tiles.py : la mention du GLB d'origine est reprise dans chaque tuile et dans la vue d'ensemble ;
  - glb2tiles.py --copyright TEXTE : la mention donnée l'emporte sur celle du GLB d'origine, et s'écrit même si le GLB n'en a pas ;
  - sans mention (ni dans le GLB, ni en option) : aucun champ asset.copyright n'est écrit ;
  - oar2glb.py et glb2tiles.py : l'option --copyright existe (--help).
Lancer : python tests/copyright_glb.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import json, pathlib, shutil, struct, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="copyright_glb_"))
bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)))


def ecrire_glb(chemin, copyright=None):
    """30 « maisons » (un triangle chacune) espacées de 10 m, un mesh par maison"""
    binb = bytearray(); vues = []; accs = []; meshes = []; nodes = []
    for i in range(30):
        v = [(0, 1, 5), (4, 1, 5), (0, 5, 5)]
        d = b"".join(struct.pack("<3f", *p) for p in v)
        vues.append({"buffer": 0, "byteOffset": len(binb), "byteLength": len(d), "target": 34962}); binb += d
        accs.append({"bufferView": len(vues) - 1, "componentType": 5126, "count": 3, "type": "VEC3", "min": [0, 1, 5], "max": [4, 5, 5]})
        ix = struct.pack("<3H", 0, 1, 2) + b"\0\0"
        vues.append({"buffer": 0, "byteOffset": len(binb), "byteLength": 6, "target": 34963}); binb += ix
        accs.append({"bufferView": len(vues) - 1, "componentType": 5123, "count": 3, "type": "SCALAR"})
        meshes.append({"primitives": [{"attributes": {"POSITION": len(accs) - 2}, "indices": len(accs) - 1}]})
        nodes.append({"name": "Maison %d" % i, "mesh": i, "translation": [10 * i, 0, 0]})
    asset = {"version": "2.0"}
    if copyright:
        asset["copyright"] = copyright
    j = {"asset": asset, "scene": 0, "scenes": [{"nodes": list(range(30))}], "nodes": nodes, "meshes": meshes, "accessors": accs,
         "bufferViews": vues, "buffers": [{"byteLength": len(binb)}]}
    js = json.dumps(j).encode(); js += b" " * (-len(js) % 4)
    bn = bytes(binb) + bytes(-len(binb) % 4)
    chemin.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(bn)) + struct.pack("<I4s", len(js), b"JSON") + js
                       + struct.pack("<I4s", len(bn), b"BIN\0") + bn)


def asset_de(f):
    raw = f.read_bytes()
    return json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]]).get("asset", {})


def cas(nom, source_copyright, option):
    d = tmp / nom; d.mkdir()
    ecrire_glb(d / "sol.glb", source_copyright)
    cmd = [sys.executable, str(TOOLS / "glb2tiles.py"), str(d / "sol.glb"), "--force", "--budget", "0.001", "--nopause"] + (["--copyright", option] if option else [])
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=d, timeout=180)
    tuiles = sorted((d / "sol.tiles").glob("*.glb")) if (d / "sol.tiles").exists() else []
    ov = d / "sol.overview.glb"
    fichiers = tuiles + ([ov] if ov.is_file() else [])
    rapport(r.returncode == 0 and len(tuiles) >= 2 and ov.is_file(), nom + " : plusieurs tuiles et une vue d'ensemble", (r.returncode, len(tuiles), r.stdout[-300:], r.stderr[-300:]))
    return [asset_de(f).get("copyright") for f in fichiers]


T = "© Test 2026, tous droits réservés"
vals = cas("herite", T, None)
rapport(vals and all(v == T for v in vals), "la mention du GLB d'origine est reprise dans chaque tuile et dans la vue d'ensemble", set(vals))
vals = cas("option", T, "© Autre")
rapport(vals and all(v == "© Autre" for v in vals), "--copyright l'emporte sur celle du GLB d'origine", set(vals))
vals = cas("ajout", None, "© Ajout")
rapport(vals and all(v == "© Ajout" for v in vals), "--copyright s'écrit même si le GLB d'origine n'en a pas", set(vals))
vals = cas("aucune", None, None)
rapport(vals and all(v is None for v in vals), "sans mention : aucun asset.copyright n'est écrit", set(vals))
for outil in ("oar2glb.py", "glb2tiles.py"):
    r = subprocess.run([sys.executable, str(TOOLS / outil), "--help"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    rapport("--copyright" in r.stdout, outil + " : l'option --copyright existe", r.stdout[-200:] + r.stderr[-200:])
shutil.rmtree(tmp, ignore_errors=True)
print("\n" + ("RÉSULTAT : tout est passé" if not bad else f"RÉSULTAT : ÉCHEC ({bad})"))
sys.exit(1 if bad else 0)
