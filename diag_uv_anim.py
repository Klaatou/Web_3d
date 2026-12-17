#!/usr/bin/env python3
# -*- coding: ascii -*-
"""diag_uv_anim : liste les faces animees (materiau extras.texAnim, ecrit par oar2glb --anim-play) d'un GLB ou d'un dossier de tuiles, avec la plage de leurs UV.
Des UV hors de 0..1 sur une texture a bord etire donnent des trainees (la vignette n'est plus la face entiere).
Usage :  python .\\diag_uv_anim.py <fichier.glb | dossier>      (un dossier : tous les *.glb dedans, tuiles comprises). Ne modifie rien."""
import json, os, struct, sys

CT = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
NB = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def charger(chemin):
    with open(chemin, "rb") as fh:
        d = fh.read()
    if d[:4] != b"glTF":
        raise ValueError("pas un GLB")
    lj = struct.unpack("<I", d[12:16])[0]
    g = json.loads(d[20:20 + lj].decode("utf-8"))
    off, binaire = 20 + lj, b""
    while off + 8 <= len(d):
        ln, tp = struct.unpack("<I4s", d[off:off + 8])
        if tp == b"BIN\0":
            binaire = d[off + 8:off + 8 + ln]
            break
        off += 8 + ln
    return g, binaire


def lire(g, binaire, ia):
    a = g["accessors"][ia]
    bv = g["bufferViews"][a["bufferView"]]
    if g["buffers"][bv["buffer"]].get("uri"):
        return None                      # tampon externe : non lu
    fmt, taille = CT[a["componentType"]]
    n = NB[a["type"]]
    pas = bv.get("byteStride") or taille * n
    base = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    out = []
    for i in range(a["count"]):
        v = struct.unpack_from("<" + fmt * n, binaire, base + i * pas)
        if a.get("normalized"):
            div = {"b": 127.0, "B": 255.0, "h": 32767.0, "H": 65535.0}.get(fmt, 1.0)
            v = tuple(x / div for x in v)
        out.append(v)
    return out


def analyser(chemin, lignes, stat):
    g, binaire = charger(chemin)
    mats = g.get("materials", [])
    for ni, nd in enumerate(g.get("nodes", [])):
        if "mesh" not in nd:
            continue
        for j, pr in enumerate(g["meshes"][nd["mesh"]].get("primitives", [])):
            mi = pr.get("material")
            ex = (mats[mi].get("extras") or {}).get("texAnim") if mi is not None else None
            if not ex or "TEXCOORD_0" not in pr.get("attributes", {}):
                continue
            uv = lire(g, binaire, pr["attributes"]["TEXCOORD_0"])
            if not uv:
                continue
            if "indices" in pr:                       # seuls les sommets utilises par les indices
                idx = lire(g, binaire, pr["indices"])
                if idx:
                    uv = [uv[k[0]] for k in set(idx)]
            u0, u1 = min(p[0] for p in uv), max(p[0] for p in uv)
            v0, v1 = min(p[1] for p in uv), max(p[1] for p in uv)
            dehors = u0 < -0.001 or v0 < -0.001 or u1 > 1.001 or v1 > 1.001
            stat["total"] += 1
            stat["dehors"] += dehors
            if dehors:
                t = nd.get("translation")
                lignes.append("%s | noeud %d '%s' | primitive %d | U %.3f..%.3f V %.3f..%.3f | grille %dx%d | materiau %d '%s' | position %s"
                              % (os.path.basename(chemin), ni, nd.get("name", ""), j, u0, u1, v0, v1, ex.get("sx", 0), ex.get("sy", 0), mi,
                                 mats[mi].get("name", ""), [round(x, 1) for x in t] if t else "(matrice/parent)"))


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    cible = sys.argv[1]
    fichiers = []
    if os.path.isdir(cible):
        for rac, _, fs in os.walk(cible):
            fichiers += [os.path.join(rac, f) for f in sorted(fs) if f.lower().endswith(".glb")]
    else:
        fichiers = [cible]
    lignes, stat = [], {"total": 0, "dehors": 0}
    for f in fichiers:
        try:
            analyser(f, lignes, stat)
        except Exception as e:
            print("[illisible] %s : %s" % (f, e))
    print("%d fichier(s) GLB, %d face(s) animee(s) lue(s), %d avec des UV hors de 0..1" % (len(fichiers), stat["total"], stat["dehors"]))
    for l in lignes[:40]:
        print(l)
    if len(lignes) > 40:
        print("... %d autres lignes" % (len(lignes) - 40))
    return 0


if __name__ == "__main__":
    sys.exit(main())
