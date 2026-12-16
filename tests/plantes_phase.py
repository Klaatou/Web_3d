#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Plantes de sculpts recalees sur leur texture (1.15.193), hors navigateur : plantes_analyse, plantes_recaler et flip_sculpt_v de tools/oar2glb.py.
Pillow est necessaire (les cas de texture sont sautes sans lui).

  python .\\tests\\plantes_phase.py
"""
import base64, importlib.util, json, pathlib, struct, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
NB = 0


def rapport(ok, msg, detail=""):
    global NB
    print(("[OK]    " if ok else "[ECHEC] ") + msg + ("" if ok else "  " + str(detail)))
    if not ok:
        NB += 1


spec = importlib.util.spec_from_file_location("oar2glb_test", str(ROOT / "tools" / "oar2glb.py"))
M = importlib.util.module_from_spec(spec)
sys.modules["oar2glb_test"] = M
spec.loader.exec_module(M)


def grille(nu, motif, dv, v0):
    """motif : liste de booleens par rangee (True = rangee ecrasee en un point). Rend (uv, pos) dans l'ordre rangee par rangee."""
    uv, pos = [], []
    for r, ec in enumerate(motif):
        for c in range(nu):
            uv.append((c / (nu - 1.0), v0 + r * dv))
            a = 6.283185307 * c / (nu - 1.0)
            pos.append((0.0, 0.0, r * 0.1) if ec else (__import__("math").cos(a), __import__("math").sin(a), r * 0.1))
    return uv, pos


def phases(uv, dec, ecr_rangs=None):
    """phase (v apres decalage, modulo 1) de la premiere rangee de chaque plante : on regarde les rangees non ecrasees dont la precedente est ecrasee."""
    return [round((v + d) % 1.0, 4) for (u, v), d in zip(uv, dec)]


# ---- champ de 24 plantes (rangee ecrasee, 2 rangees de paroi, rangee ecrasee) + 33 rangees ecrasees ; la phase derive de 0,0219 par plante
dv = 128.7 / 128
motif = [r < 96 and r % 4 in (1, 2) for r in range(129)]
motif = [not x for x in motif]
motif = [(not (r < 96 and r % 4 in (1, 2))) for r in range(129)]
uv, pos = grille(9, motif, dv, 0.5054 - dv)
r = M.plantes_analyse(uv, pos)
rapport(r is not None and r["nb"] == 24, "champ : 24 plantes reconnues", None if r is None else r["nb"])
if r:
    rapport(abs((r["ph"] % 1.0) - 0.5054) < 1e-3 and abs(r["tex"] - round(r["tex"])) < 0.02, "champ : phase de la premiere plante 0,5054, une periode par plante", (r["ph"], r["tex"]))
    nv = 9
    fin = [round(uv[k][1] + r["dec"][k], 4) for k in range(len(uv)) if not motif[k // nv] and motif[k // nv - 1]]
    rapport(all(abs(x - round(x)) < 2e-4 for x in fin) and len(fin) == 24 * nv, "champ : la premiere rangee de chacune des 24 plantes tombe sur un entier", fin[:12])
    rapport(max(r["dec"]) - min(r["dec"]) > 0.4, "champ : les decalages different d'une plante a l'autre (pas un decalage unique)", (min(r["dec"]), max(r["dec"])))
    der = sorted({round(d, 4) for d in r["dec"]})
    rapport(len(der) >= 20, "champ : un decalage par plante", len(der))

# ---- plantes de 5 rangees, une periode exacte (pas 0,25), phase 0,75 : +0,25 comme le correctif valide sur les fleurs roses
motif = []
for p in range(40):
    motif += [True] + [False] * 5
uv, pos = grille(5, motif, 0.25, 0.75 - 0.25)
r = M.plantes_analyse(uv, pos)
rapport(r is not None and r["nb"] == 40 and abs(r["tex"] - 1.0) < 1e-6, "fleurs roses : 40 plantes d'une periode", None if r is None else (r["nb"], r["tex"]))
if r:
    fin = [round(uv[k][1] + r["dec"][k], 4) for k in range(len(uv)) if not motif[k // 5] and motif[k // 5 - 1]]
    rapport(all(abs(x - round(x)) < 2e-4 for x in fin), "fleurs roses : premieres rangees sur des entiers", fin[:6])
rapport(M.plantes_analyse(uv[:-3], pos[:-3]) is None, "grille incomplete : refusee")
uv2 = [(u, v + (0.013 if k % 7 == 0 else 0)) for k, (u, v) in enumerate(uv)]
rapport(M.plantes_analyse(uv2, pos) is None, "grille irreguliere : refusee")

# ---- textures et criteres
try:
    from PIL import Image
except ImportError:
    Image = None
    print("[SAUT]  Pillow absent : cas de texture non essayes")
if Image:
    def png(dossier, nom, marges):
        im = Image.new("RGBA", (32, 64), (200, 30, 30, 255))
        if marges:
            for y in list(range(0, 6)) + list(range(58, 64)):
                for x in range(32):
                    im.putpixel((x, y), (0, 0, 0, 0))
        im.save(str(dossier / nom))

    def monde(dossier, nom):
        g = {"materials": [{"pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}}], "textures": [{"source": 0}], "images": [{"uri": nom}]}
        return g, {"material": 0}

    with tempfile.TemporaryDirectory() as td:
        d = pathlib.Path(td)
        png(d, "marges.png", True)
        png(d, "pleine.png", False)
        uv, pos = grille(5, motif, 0.25, 0.75 - 0.25)
        for nom, att, texte in (("marges.png", True, "texture a marges transparentes : recalee"), ("pleine.png", False, "texture sans marges (herbe, ecorce) : inchangee")):
            g, pr = monde(d, nom)
            out, nb = M.plantes_recaler(uv, pos, g, d, pr, (1, 1, 0, 0, 0), {})
            rapport((nb > 0) == att and ((out != uv) == att), texte, nb)
        g, pr = monde(d, "marges.png")
        out, nb = M.plantes_recaler(uv, pos, g, d, pr, (1, 1, 0, 0, 1.5708), {})
        rapport(nb == 0 and out == uv, "texture tournee : inchangee")
        g, pr = monde(d, "absente.png")
        out, nb = M.plantes_recaler(uv, pos, g, d, pr, (1, 1, 0, 0, 0), {})
        rapport(nb == 0 and out == uv, "texture introuvable : inchangee")
        out, nb = M.plantes_recaler(uv, pos, {"materials": [{}]}, d, {"material": 0}, (1, 1, 0, 0, 0), {})
        rapport(nb == 0 and out == uv, "materiau sans texture : inchangee")
        uv1, pos1 = grille(5, [True] + [False] * 5 + [True], 0.25, 0.75 - 0.25)
        g, pr = monde(d, "marges.png")
        out, nb = M.plantes_recaler(uv1, pos1, g, d, pr, (1, 1, 0, 0, 0), {})
        rapport(nb == 1 and out != uv1, "une seule plante : recalee aussi (flammes, logo, oeil)", nb)
        uv0, pos0 = grille(5, motif, 0.25, 0.0 - 0.25)
        out, nb = M.plantes_recaler(uv0, pos0, g, d, pr, (1, 1, 0, 0, 0), {})
        rapport(nb == 0 and out == uv0, "phase deja nulle : inchangee")
        # ---- de bout en bout : flip_sculpt_v (v retourne par convoar : v_ecrit = 1 - v_final), puis lecture des UV ecrits
        nu, nvr = 5, len(motif)
        uvf, posf = grille(nu, motif, 0.25, 0.75 - 0.25)
        buf = bytearray()
        for p in posf:
            buf += struct.pack("<3f", *p)
        buf += b"".join(struct.pack("<2f", u, 1.0 - v) for u, v in uvf)
        idx = []
        for r_ in range(nvr - 1):
            for c in range(nu - 1):
                a, b_, c_, d_ = r_ * nu + c, r_ * nu + c + 1, (r_ + 1) * nu + c, (r_ + 1) * nu + c + 1
                idx += [a, b_, c_, b_, d_, c_]
        ioff = len(buf)
        buf += b"".join(struct.pack("<I", i) for i in idx)
        n = len(posf)
        g = {"asset": {"version": "2.0"},
             "buffers": [{"byteLength": len(buf), "uri": "data:application/octet-stream;base64," + base64.b64encode(bytes(buf)).decode()}],
             "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 12 * n}, {"buffer": 0, "byteOffset": 12 * n, "byteLength": 8 * n}, {"buffer": 0, "byteOffset": ioff, "byteLength": 4 * len(idx)}],
             "accessors": [{"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3"}, {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC2"},
                           {"bufferView": 2, "componentType": 5125, "count": len(idx), "type": "SCALAR"}],
             "materials": [{"pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}}], "textures": [{"source": 0}], "images": [{"uri": "marges.png"}],
             "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "TEXCOORD_0": 1}, "indices": 2, "material": 0, "mode": 4}]}],
             "nodes": [{"name": "fleurs", "mesh": 0}], "scenes": [{"nodes": [0]}], "scene": 0}
        scan = {"groups": [{"parts": [{"uuid": "u1", "sculpt": True, "uvt": (1.0, 1.0, 0.0, 0.0, 0.0)}]}]}
        M.match_nodes = lambda g_, s_: {"u1": (0, "test")}
        for recaler, att in ((True, True), (False, False)):
            import copy
            g2 = copy.deepcopy(g)
            nfl = M.flip_sculpt_v(g2, d, scan, recaler)
            T = M._Tampons(g2, d)
            try:
                pr = g2["meshes"][0]["primitives"][0]
                uvs = [u for u in T.lire(pr["attributes"]["TEXCOORD_0"], "<2f")]
                ps = T.lire(pr["attributes"]["POSITION"], "<3f")
            finally:
                T.fermer()
            premieres = [k for k in range(len(uvs)) if not motif[k // nu] and motif[k // nu - 1]]
            if att:
                ecart = max(abs(uvs[k][1] - round(uvs[k][1])) for k in premieres)
                ok = len(premieres) == 40 * nu and ecart < 2e-3
            else:
                ecart = max(abs(uvs[k][1] - uvf[k][1]) for k in range(len(uvs)))
                ok = ecart < 1e-5
            rapport(nfl == 1 and ok, "flip_sculpt_v (recaler=%s) : %s" % (recaler, "premieres rangees sur des entiers" if att else "UV identiques a l'original (comme avant)"), (nfl, ecart))
        # ---- 1.15.198 : repetition nulle (repeat 0) : pas de retournement de v, les plantes sont recalees quand meme (UV ecrits tels quels : v_ecrit = v_final)
        raw = base64.b64decode(g["buffers"][0]["uri"].split(",")[1])
        raw0 = raw[:12 * n] + b"".join(struct.pack("<2f", u, v) for u, v in uvf) + raw[20 * n:]
        scan0 = {"groups": [{"parts": [{"uuid": "u1", "sculpt": True, "uvt": (0.0, 0.0, 0.0, 0.0, 0.0)}]}]}
        for recaler, att in ((True, True), (False, False)):
            g2 = copy.deepcopy(g)
            g2["buffers"][0]["uri"] = "data:application/octet-stream;base64," + base64.b64encode(raw0).decode()
            nfl = M.flip_sculpt_v(g2, d, scan0, recaler)
            T = M._Tampons(g2, d)
            try:
                pr = g2["meshes"][0]["primitives"][0]
                uvs = [u for u in T.lire(pr["attributes"]["TEXCOORD_0"], "<2f")]
            finally:
                T.fermer()
            premieres = [k for k in range(len(uvs)) if not motif[k // nu] and motif[k // nu - 1]]
            marque = (g2.get("asset", {}).get("extras") or {}).get("sculptUV")
            if att:
                ecart = max(abs(uvs[k][1] - round(uvs[k][1])) for k in premieres)
                ok = ecart < 2e-3 and marque == 1
            else:
                ecart = max(abs(uvs[k][1] - uvf[k][1]) for k in range(len(uvs)))
                ok = ecart < 1e-5 and marque is None
            rapport(nfl == 0 and ok, "repeat 0 (recaler=%s) : %s" % (recaler, "plantes recalees, v non retourne" if att else "mesh intact"), (nfl, ecart, marque))
print("\nRESULTAT : " + ("tout est passe" if not NB else "%d echec(s)" % NB))
sys.exit(1 if NB else 0)
