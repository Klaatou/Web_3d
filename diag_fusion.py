#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""diag_fusion.py : pourquoi la « fusion des éléments » ne réduit pas les appels de dessin d'un GLB (lecture seule, hors dépôt).

Lit l'en-tête JSON du GLB (et seulement les octets des images, pour les comparer) : jamais la géométrie.
Applique les mêmes refus que la page (src/core.js, mergeBuild) : transparents, skinnés, instances GPU, morphs, tangentes,
noms ignorés (--walk-ignore, défaut « door, porte »), puis compte les groupes que la fusion peut faire :
un groupe = même objet matériau, même jeu d'attributs, indexé ou non (la page découpe en plus en cellules de 16 m : le chiffre est un MEILLEUR CAS).

Usage : python diag_fusion.py "Region.glb" [--walk-ignore "door, porte"] [--output rapport.txt]
"""
import argparse
import collections
import hashlib
import json
import re
import struct
import sys

FOLIAGE_KEYS = ['leaf', 'foliage', 'feuill', 'canopy', 'crown', 'branch', 'tree', 'bush', 'plant', 'palm', 'herbe', 'grass']
TRUNK_KEYS = ['bark', 'trunk', 'tronc', 'ecorce']
NONALNUM = re.compile(r'[^a-z0-9à-ÿ]+')
CAMEL = re.compile(r'([a-z0-9])([A-Z])')


def parse_ignore(s):
    return [x.strip() for x in re.split(r'[,;]+', str(s or '').lower()) if x.strip()]


def name_has(name, tokens):
    """copie de nameHas (src/core.js:5)"""
    if not name or not tokens:
        return False
    low = name.lower()
    words = [w for w in NONALNUM.split(CAMEL.sub(r'\1 \2', name).lower()) if w]
    compact = ''.join(words)
    for t in tokens:
        if t[0] == '=':
            if low == t[1:]:
                return True
        elif NONALNUM.search(t):
            if t in low:
                return True
        elif compact.startswith(t) or any(w.startswith(t) for w in words):
            return True
    return False


def lire_glb(chemin):
    with open(chemin, 'rb') as f:
        tete = f.read(12)
        if len(tete) < 12 or tete[:4] != b'glTF':
            sys.exit("Ce fichier n'est pas un GLB.")
        ln, typ = struct.unpack('<II', f.read(8))
        if typ != 0x4E4F534A:
            sys.exit("Le premier bloc du GLB n'est pas du JSON.")
        g = json.loads(f.read(ln).decode('utf-8'))
        pos = 12 + 8 + ln
        binoff = None
        while True:
            f.seek(pos)
            h = f.read(8)
            if len(h) < 8:
                break
            n, t = struct.unpack('<II', h)
            if t == 0x004E4942:
                binoff = pos + 8
                break
            pos += 8 + n + (-n % 4)
    return g, binoff


def hash_images(chemin, g, binoff):
    """empreinte du contenu de chaque image (une à la fois) ; None si illisible"""
    out = {}
    bvs = g.get('bufferViews', [])
    with open(chemin, 'rb') as f:
        for i, im in enumerate(g.get('images', [])):
            if 'bufferView' in im and binoff is not None:
                bv = bvs[im['bufferView']]
                f.seek(binoff + bv.get('byteOffset', 0))
                out[i] = hashlib.md5(f.read(bv['byteLength'])).hexdigest()
            else:
                out[i] = 'uri:' + str(im.get('uri', i))[:80]
    return out


def tex_sig(g, himg, idx):
    t = g.get('textures', [])[idx]
    src = t.get('source')
    if src is None:
        for ext in (t.get('extensions') or {}).values():
            if isinstance(ext, dict) and 'source' in ext:
                src = ext['source']
                break
    return (himg.get(src, 'img%s' % src), t.get('sampler'))


def mat_sig(g, himg, m):
    def norm(v, cle=''):
        if isinstance(v, dict):
            if 'index' in v and cle.endswith('Texture'):
                r = {k: norm(x, k) for k, x in v.items() if k != 'index'}
                r['_tex'] = tex_sig(g, himg, v['index'])
                return r
            return {k: norm(x, k) for k, x in sorted(v.items()) if k not in ('name', 'extras')}
        if isinstance(v, list):
            return [norm(x, cle) for x in v]
        return v
    return json.dumps(norm(m), sort_keys=True, default=str)


def main():
    ap = argparse.ArgumentParser(description="Pourquoi la fusion des éléments ne réduit pas les appels de dessin (lecture seule).")
    ap.add_argument('glb')
    ap.add_argument('--walk-ignore', default='door, porte', help="noms ignorés par la page (cfg.walkIgnore, défaut « door, porte »)")
    ap.add_argument('--output', help="écrit aussi le rapport dans ce fichier (UTF-8)")
    a = ap.parse_args()
    if hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass
    g, binoff = lire_glb(a.glb)
    himg = hash_images(a.glb, g, binoff)
    mats, meshes, nodes, accs = g.get('materials', []), g.get('meshes', []), g.get('nodes', []), g.get('accessors', [])
    tokens = parse_ignore(a.walk_ignore)

    def matinfo(i):
        if i is None:
            return ('-1', 'sans matériau', False)
        m = mats[i]
        nm = (m.get('name') or '').lower()
        foliage = not any(k in nm for k in TRUNK_KEYS) and any(k in nm for k in FOLIAGE_KEYS)
        transp = m.get('alphaMode') == 'BLEND' and not foliage
        return (i, m.get('name') or ('#%d' % i), transp)

    sigs = {}

    def sig_of(i):
        if i is None:
            return 'defaut'
        if i not in sigs:
            sigs[i] = mat_sig(g, himg, mats[i])
        return sigs[i]

    refus = collections.Counter()
    refus_noms = collections.Counter()
    elig = []   # (cle objet, cle contenu, nom materiau)
    total = 0
    sc = g.get('scenes', [{}])[g.get('scene', 0)] if g.get('scenes') else {}
    pile = [(n, []) for n in sc.get('nodes', [])]
    vus = 0
    while pile:
        ni, anc = pile.pop()
        nd = nodes[ni]
        vus += 1
        chaine = anc + [nd.get('name') or '']
        for c in nd.get('children', []):
            pile.append((c, chaine))
        if 'mesh' not in nd:
            continue
        me = meshes[nd['mesh']]
        prims = me.get('primitives', [])
        gpu = 'EXT_mesh_gpu_instancing' in (nd.get('extensions') or {})
        for p in prims:
            if p.get('mode', 4) not in (4, 5, 6):
                refus['pas un maillage (lignes, points)'] += 1
                continue
            total += 1
            attrs = p.get('attributes', {})
            noms = list(chaine)
            if len(prims) > 1:
                noms.append(me.get('name') or '')
            elif not nd.get('name') and me.get('name'):
                noms.append(me['name'])
            mi, mn, transp = matinfo(p.get('material'))
            if 'skin' in nd:
                refus['skinné'] += 1; continue
            if gpu:
                refus['instances GPU'] += 1; continue
            if transp:
                refus['transparent (BLEND)'] += 1; continue
            if 'targets' in p or 'TANGENT' in attrs:
                refus['morphs ou tangentes'] += 1; continue
            hit = next((n for n in noms if name_has(n, tokens)), None)
            if hit is not None:
                refus['nom ignoré par la page'] += 1; refus_noms[hit] += 1; continue
            variante = ('c' if 'COLOR_0' in attrs else '') + ('' if 'NORMAL' in attrs else 'f')
            jeu = ','.join('%s:%s' % (k, accs[v]['type']) for k, v in sorted(attrs.items())) + ('|i' if 'indices' in p else '|n')
            elig.append((('%s|%s|%s' % (mi, variante, jeu)), ('%s|%s|%s' % (sig_of(p.get('material')), variante, jeu)), mn))

    L = []
    P = L.append
    P("== Fusion des éléments : diagnostic de %s ==" % a.glb)
    P("Nœuds visités : %d | matériaux : %d | images : %d dont %d de contenu distinct" % (vus, len(mats), len(himg), len(set(himg.values()))))
    P("Pièces (primitives, instances comprises) : %d  = appels de dessin sans fusion (ordre de grandeur)" % total)
    P("")
    P("== Refusées par la page (jamais fusionnées) ==")
    if not refus:
        P("  aucune")
    for k, v in refus.most_common():
        P("  %-34s %d" % (k, v))
    if refus_noms:
        P("  noms qui déclenchent « nom ignoré » (jetons : %s) :" % ', '.join(tokens))
        for k, v in refus_noms.most_common(8):
            P("      %d x « %s »" % (v, k))
    n = len(elig)
    P("")
    P("== Fusionnables : %d pièces ==" % n)
    if n:
        g_obj = collections.Counter(e[0] for e in elig)
        g_con = collections.Counter(e[1] for e in elig)
        mats_obj = len(set(e[0].split('|')[0] for e in elig))
        mats_con = len(set(e[1].split('|')[0] for e in elig))
        seuls = sum(1 for v in g_obj.values() if v == 1)
        P("  objets matériau distincts : %d | de contenu distinct : %d" % (mats_obj, mats_con))
        P("  groupes (matériau x attributs x indexé) : %d par objet (ce que fait la page) | %d par contenu" % (len(g_obj), len(g_con)))
        P("  groupes d'une seule pièce (non fusionnés par la page) : %d" % seuls)
        reste = total - n
        P("")
        P("== Estimation des appels de dessin (MEILLEUR CAS : la page ajoute des cellules de 16 m) ==")
        P("  sans fusion                      : %d" % total)
        P("  avec la fusion actuelle (objet)  : %d au mieux" % (reste + len(g_obj)))
        P("  avec une fusion par contenu      : %d au mieux" % (reste + len(g_con)))
        top = collections.Counter()
        for e in elig:
            top[e[2]] += 1
        P("  matériaux les plus utilisés : " + ', '.join('« %s » %d' % (k, v) for k, v in top.most_common(5)))
        P("")
        P("== Lecture ==")
        if reste > 0.5 * total:
            P("  Plus de la moitié des pièces sont refusées : voir la première rubrique.")
        if len(g_obj) > 0.7 * n:
            if len(g_con) < 0.7 * len(g_obj):
                P("  Les matériaux sont presque tous des objets distincts, mais beaucoup ont le même contenu : une fusion par contenu gagnerait (%d groupes au lieu de %d)." % (len(g_con), len(g_obj)))
            else:
                P("  Les matériaux sont réellement distincts : la fusion ne peut presque rien regrouper (il faudrait un atlas de textures).")
        else:
            P("  Les groupes existent (%d groupes pour %d pièces) : la fusion devrait réduire les appels ; chercher ailleurs." % (len(g_obj), n))
    txt = '\n'.join(L)
    print(txt)
    if a.output:
        with open(a.output, 'w', encoding='utf-8') as f:
            f.write(txt + '\n')


main()
