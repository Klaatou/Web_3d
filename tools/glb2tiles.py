#!/usr/bin/env python3
"""glb2tiles.py : découpe un GLB énorme en tuiles autonomes (un GLB valide par tuile).

Usage :  python glb2tiles.py --version
         python glb2tiles.py "Region.glb" --analyse
         python glb2tiles.py "Region.glb" [--budget 32] [--budget-triangles 1500000] [--min 16] [--output DOSSIER] [--no-overview]
         python glb2tiles.py "Region.glb" --overview-only [mêmes options de découpage] [--ov-budget 25] [--ov-threshold 3]

Python standard seulement. Le GLB d'entrée n'est jamais chargé en entier : l'en-tête JSON est lu, puis les accessors
et les images sont lus par seek/read, par morceaux, à la demande. Chaque tuile (quelques dizaines de Mo) est
assemblée en mémoire puis écrite.

Sorties (à côté du GLB, ou dans --output) : X.tiles/T_<niveau>_<i>_<j>.glb, X.tiles.json et (v31) X.overview.glb.
Le journal est glb2tiles.log, écrit à côté du script (sa première ligne donne la version).

Principe : quadtree adaptatif sur le plan X,Z (glTF : Y vers le haut), uniquement sur les cellules non vides. Une cellule
est subdivisée tant que son poids autonome dépasse --budget (Mo) ou ses triangles --budget-triangles, et que son côté dépasse
--min (m). Un objet racine (nœud de premier niveau) reste entier si son poids autonome ne dépasse pas --whole-weight (Mo)
ET si son étendue ne dépasse pas --whole-extent (m) ; sinon il est réparti instance par instance. Un objet portant un
skin n'est jamais réparti. Les meshes partagés entre tuiles sont dupliqués dans chaque tuile qui les utilise.
Les sommets de chaque primitive sont compactés (seuls les sommets indexés sont gardés). Coordonnées inchangées.

Images (v31) : une image embarquée de 0 octet, d'un autre format que PNG/JPEG/WebP ou tronquée fait échouer le chargement de la tuile
dans le navigateur ; elle est remplacée par un petit PNG gris (un seul par tuile). --analyse et le rapport en donnent le nombre.

Vue d'ensemble (v31, X.overview.glb) : toute la région en géométrie légère, sans image, un nœud par fichier de tuile ; chaque primitive
unique est simplifiée une seule fois (regroupement de sommets), le terrain est rééchantillonné sur un réseau commun. Écrite avec les
tuiles (--no-overview pour s'en passer) ou seule (--overview-only, mêmes options de découpage). Options --ov-*.

Hors lot : découpage par triangles d'un mesh unique plus grand qu'une cellule (terrain, mer), compression des tuiles.
Les GLB compressés (Draco, meshopt) sont refusés en entrée.

--compress (1.4.6) : après l'écriture des tuiles et de la vue d'ensemble, compresse chaque .glb produit avec gltfpack
(-cc -kn -ke -km -vpf -vtf ; jamais -tc) ; gltfpack est cherché dans le PATH, sinon par npx. Un fichier déjà compressé est sauté ;
X.tiles.json n'est pas modifié (ses « bytes » restent ceux d'avant la compression : le budget de chargement reste prudent).
--compress-site SITE (1.15.281) : la même chose pour toutes les régions en tuiles d'un site, déjà converties ; retire aussi les tuiles
d'une conversion précédente que X.tiles.json ne cite plus. 1.15.285 : et les régions en un seul GLB (NOM.glb sans NOM.tiles.json). --dry-run : montre sans rien changer. --only REGEX : certaines régions.
--overview-site SITE (1.17.2) : refait la vue d'ensemble des régions en tuiles d'un site d'après leurs tuiles publiées, même compressées, sans OAR ni GLB d'origine.

Les fonctions communes de mesure (lecture de l'en-tête, matrices, instances) viennent de glb-stats.py, qui doit se
trouver à côté de ce script (build.py le recopie dans dist/).
"""
import argparse
import array
import base64
import collections
import copy
import concurrent.futures
import hashlib
import importlib.util
import itertools
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import struct
import sys
import tempfile
import time
import traceback
import zlib
from pathlib import Path

# <<I18N_PY>>
def _i18n_boot():   # depuis les sources : charge src/i18n_py.py ; fabriqué par build.py (dist\) : ce bloc est remplacé par le texte de i18n_py.py avec les langues intégrées
    import importlib.util, pathlib
    here = pathlib.Path(__file__).resolve().parent
    for p in (here / "i18n_py.py", here.parent / "src" / "i18n_py.py"):
        if p.is_file():
            spec = importlib.util.spec_from_file_location("i18n_py", p)
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            return m
    raise SystemExit("i18n_py.py not found / introuvable")


_I18N = _i18n_boot()
_tr, i18n_add_common = _I18N._tr, _I18N.i18n_add_common
# <</I18N_PY>>

VERSION = "__VERSION__"      # remplacé par build.py (fichier VERSION) dans dist/glb2tiles.py
MARK = "__MARK__"      # empreinte du fichier fabriqué, inscrite par build.py ; reste telle quelle depuis tools/


def version_tag():
    """version, suivie de l'empreinte du fichier quand build.py l'a inscrite"""
    return VERSION if MARK.startswith("__") else _tr("py.common.version_mark", VERSION, MARK)
FORMAT_TUILES = 1            # version du format de X.tiles.json
MARQUES_SOURCE = ("sculptV", "sculptUV")    # 1.15.78 : marques d'oar2glb.py (asset.extras du GLB d'origine) recopiées dans X.tiles.json, chaque tuile et la vue d'ensemble
BLOC_LECTURE = 4 << 20       # octets lus d'un coup dans le GLB d'entrée (lectures toujours par morceaux)
MO = 1048576
LIMITE_GLB = 0xFFFFFFFF      # un GLB ne dépasse jamais 4 Go (longueurs sur 32 bits)
COMPRESSIONS = ("KHR_draco_mesh_compression", "EXT_meshopt_compression", "KHR_meshopt_compression")
CODE = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}
U32 = next(c for c in "IL" if array.array(c).itemsize == 4)
CODE[5125] = U32
TAILLE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}
LOG_PATH = None              # fixé par main() : fichier du journal (None = écran seulement)


class ErreurGlb(Exception):
    """Cas non géré ou fichier invalide : message clair pour l'utilisateur, arrêt propre."""


# ---------------------------------------------------------------- journal et avancement
def log(msg=""):
    print(msg, flush=True)
    if LOG_PATH:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(str(msg) + "\n")


class Progres:
    """Écrit l'avancement dans le journal toutes les 5 % ou 10 s."""

    def __init__(self, titre, total):
        self.titre, self.total = titre, max(1, total)
        self.t0 = self.t = time.time()
        self.pct = -5.0

    def avance(self, fait):
        pct = 100.0 * fait / self.total
        now = time.time()
        if pct - self.pct >= 5 or now - self.t >= 10:
            log(f"[{self.titre}] {pct:.0f} % ({fait}/{self.total}, {now - self.t0:.0f} s)")
            self.pct, self.t = pct, now


# ---------------------------------------------------------------- mesures communes (glb-stats.py)
_stats = None


def stats():
    global _stats
    if _stats is None:
        p = Path(__file__).resolve().with_name("glb-stats.py")
        if not p.is_file():
            raise ErreurGlb(_tr("py.glb2tiles.glb_stats_py_introuvable_a_cote", p.parent))
        spec = importlib.util.spec_from_file_location("glb_stats", p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _stats = m
    return _stats


def fmt(n):
    return stats().fmt(int(n))


def mo(o):
    return o / MO


def virg(x, nd=2):
    return f"{x:.{nd}f}".replace(".", ",")


# ---------------------------------------------------------------- lecture du GLB par morceaux
Acc = collections.namedtuple("Acc", "i comp ncomp count es stride off norm type mn mx")


class Glb:
    """Accès au GLB d'entrée : JSON en mémoire, données lues à la demande (compteurs pour les tests)."""

    def __init__(self, chemin):
        if sys.byteorder != "little":
            raise ErreurGlb(_tr("py.glb2tiles.machine_big_endian_non_geree"))
        self.chemin = str(chemin)
        self.taille = os.path.getsize(chemin)
        self.g, njson = stats().lire_json(self.chemin)
        self.njson = njson
        self.octets_lus = 20 + njson        # en-tête + JSON (lus par lire_json)
        self.plus_grande_lecture = 0
        self.nb_lectures = 0
        comp = [e for e in self.g.get("extensionsUsed", []) if e in COMPRESSIONS]
        if comp:
            raise ErreurGlb(_tr("py.glb2tiles.ce_glb_est_compresse") + ", ".join(comp) + _tr("py.glb2tiles.glb2tiles_ne_lit_pas_les_glb"))
        self.f = open(self.chemin, "rb")
        self.f.seek(20 + njson)
        ent = self.f.read(8)
        self.bin_off, self.bin_len = 0, 0
        if len(ent) == 8:
            ln, typ = struct.unpack("<II", ent)
            if typ == 0x004E4942:
                self.bin_off, self.bin_len = 28 + njson, ln
        self.octets_lus += len(ent)
        bufs = self.g.get("buffers", [])
        if bufs and "uri" in bufs[0]:
            raise ErreurGlb(_tr("py.glb2tiles.le_tampon_0_a_une_adresse"))
        self._acc = {}

    def fermer(self):
        self.f.close()

    def lire(self, off, n):
        """Lit n octets à partir de off (relatif au tampon BIN), par morceaux de BLOC_LECTURE."""
        if off < 0 or n < 0 or off + n > self.bin_len:
            raise ErreurGlb(_tr("py.glb2tiles.lecture_hors_du_tampon_du_glb", off, n))
        out = bytearray()
        self.f.seek(self.bin_off + off)
        reste = n
        while reste > 0:
            k = min(reste, BLOC_LECTURE)
            b = self.f.read(k)
            if len(b) != k:
                raise ErreurGlb(_tr("py.glb2tiles.fichier_glb_tronque"))
            self.octets_lus += k
            self.nb_lectures += 1
            self.plus_grande_lecture = max(self.plus_grande_lecture, k)
            out += b
            reste -= k
        return out

    def vue(self, i):
        bvs = self.g.get("bufferViews", [])
        if i is None or not (0 <= i < len(bvs)):
            raise ErreurGlb(_tr("py.glb2tiles.bufferview_0_inexistant", i))
        bv = bvs[i]
        if bv.get("buffer", 0) != 0:
            raise ErreurGlb(_tr("py.glb2tiles.bufferview_0_seul_le_tampon_0", i))
        return bv

    def acc(self, i):
        a = self._acc.get(i)
        if a is not None:
            return a
        accs = self.g.get("accessors", [])
        if i is None or not (0 <= i < len(accs)):
            raise ErreurGlb(_tr("py.glb2tiles.accessor_0_inexistant", i))
        x = accs[i]
        if "sparse" in x:
            raise ErreurGlb(_tr("py.glb2tiles.accessor_0_accessor_sparse_non_gere", i))
        if "bufferView" not in x:
            raise ErreurGlb(_tr("py.glb2tiles.accessor_0_sans_bufferview_valeurs_a", i))
        bv = self.vue(x["bufferView"])
        comp, typ = x.get("componentType"), x.get("type")
        if comp not in TAILLE or typ not in NCOMP:
            raise ErreurGlb(_tr("py.glb2tiles.accessor_0_type_1_2_inconnu", i, typ, comp))
        nc = NCOMP[typ]
        es = nc * TAILLE[comp]
        stride = bv.get("byteStride") or es
        off = bv.get("byteOffset", 0) + x.get("byteOffset", 0)
        count = x.get("count", 0)
        if stride < es:
            raise ErreurGlb(_tr("py.glb2tiles.accessor_0_bytestride_1_plus_petit", i, stride, es))
        if count and off + (count - 1) * stride + es > bv.get("byteOffset", 0) + bv.get("byteLength", 0):
            raise ErreurGlb(_tr("py.glb2tiles.accessor_0_depasse_son_bufferview_fichier", i))
        a = Acc(i, comp, nc, count, es, stride, off, bool(x.get("normalized")), typ, x.get("min"), x.get("max"))
        self._acc[i] = a
        return a

    def blocs_indices(self, ai):
        """Indices d'un accessor, par morceaux (array non signé)."""
        a = self.acc(ai)
        if a.comp not in (5121, 5123, 5125) or a.ncomp != 1:
            raise ErreurGlb(_tr("py.glb2tiles.accessor_0_type_d_indices_non", ai))
        if a.stride != a.es:
            raise ErreurGlb(_tr("py.glb2tiles.accessor_0_indices_avec_bytestride_non", ai))
        n_par = max(1, BLOC_LECTURE // a.es)
        for debut in range(0, a.count, n_par):
            n = min(n_par, a.count - debut)
            arr = array.array(CODE[a.comp])
            arr.frombytes(self.lire(a.off + debut * a.es, n * a.es))
            yield arr

    def rangee(self, a, r0, n):
        """Octets bruts de n lignes de l'accessor a à partir de la ligne r0 (longueur (n-1)*stride + es)."""
        if n <= 0:
            return bytearray()
        return self.lire(a.off + r0 * a.stride, (n - 1) * a.stride + a.es)


# ---------------------------------------------------------------- sommets utilisés
class Marques:
    """Ensemble des sommets indexés, sous forme de drapeaux sur la plage [base, base+len(flags))."""

    def __init__(self):
        self.base = 0
        self.flags = bytearray()

    def ajouter(self, arr):
        if not len(arr):
            return
        mn, mx = min(arr), max(arr)
        if not self.flags:
            self.base = mn
            self.flags = bytearray(mx - mn + 1)
        else:
            if mn < self.base:
                self.flags = bytearray(self.base - mn) + self.flags
                self.base = mn
            fin = self.base + len(self.flags)
            if mx >= fin:
                self.flags.extend(bytes(mx - fin + 1))
        src = map(self.base.__rsub__, arr) if self.base else arr
        collections.deque(map(self.flags.__setitem__, src, itertools.repeat(1)), maxlen=0)

    def compter(self):
        return self.flags.count(1)

    @property
    def imin(self):
        return self.base

    @property
    def imax(self):
        return self.base + len(self.flags) - 1


def tri_mode(mode, n):
    if mode == 4:
        return n // 3
    if mode in (5, 6):
        return max(0, n - 2)
    return 0


def taille_indices(used):
    return 2 if used <= 65535 else 4


def es_sortie(es):
    return (es + 3) // 4 * 4


def decode_norm(v, comp, norm):
    if not norm or comp == 5126:
        return v
    if comp in (5120, 5122):
        return max(v / (2 ** (8 * TAILLE[comp] - 1) - 1), -1.0)
    return v / (2 ** (8 * TAILLE[comp]) - 1)


def minmax_donnees(data, a, stride_out):
    """min/max par composante d'un tampon compact (lignes de stride_out octets) ; None si non fini."""
    arr = array.array(CODE[a.comp])
    arr.frombytes(bytes(data) if not isinstance(data, (bytes, bytearray)) else data)
    se = stride_out // TAILLE[a.comp]
    mins, maxs = [], []
    for k in range(a.ncomp):
        col = arr[k::se]
        if not len(col):
            return None
        mins.append(decode_norm(min(col), a.comp, a.norm))
        maxs.append(decode_norm(max(col), a.comp, a.norm))
    if a.comp == 5126 and not all(math.isfinite(v) for v in mins + maxs):
        return None
    return mins, maxs


class Prim:
    """Géométrie distincte (clé : mode, indices, attributs, cibles) ; les matériaux n'en font pas partie."""
    __slots__ = ("key", "mode", "indices", "attrs", "targets", "tri", "used", "n_idx", "imin", "imax", "lo", "hi", "cbytes", "vide")


def cle_prim(pr):
    attrs = tuple(sorted(pr.get("attributes", {}).items()))
    tg = tuple(tuple(sorted(t.items())) for t in pr.get("targets", ()))
    return (pr.get("mode", 4), pr.get("indices"), attrs, tg)


def parcourir_textures(obj, f):
    """Appelle f(dict) pour chaque référence de texture (clé finissant par « Texture », avec « index »)."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.endswith("Texture") and isinstance(v, dict) and isinstance(v.get("index"), int):
                f(v)
            parcourir_textures(v, f)
    elif isinstance(obj, list):
        for v in obj:
            parcourir_textures(v, f)


def images_de_texture(t):
    src = [t.get("source")]
    src += [e.get("source") for e in t.get("extensions", {}).values() if isinstance(e, dict)]
    return [s for s in src if isinstance(s, int)]


GRIS_IMAGE = 128             # niveau du gris des images remplacées (celui de oar2glb.py, GREY_PNG)
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def png_gris(niveau=GRIS_IMAGE, cote=4):
    """PNG RVB uni de cote x cote pixels (zlib et struct seulement)."""
    def chunk(typ, data):
        c = typ + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)
    ligne = b"\x00" + bytes([niveau]) * (3 * cote)
    return PNG_SIG + chunk(b"IHDR", struct.pack(">IIBBBBB", cote, cote, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(ligne * cote, 9)) + chunk(b"IEND", b"")


def image_valide(lecteur, n):
    """PNG, JPEG ou WebP complet (structure seulement, sans décoder) ; faux pour 0 octet, autre format ou image tronquée.
    lecteur(décalage, longueur) rend des octets, n est la taille de l'image : seuls l'en-tête, la fin et les en-têtes de blocs sont lus.
    Mesuré dans Chromium (createImageBitmap) : une image tronquée échoue comme une image vide, d'où la vérification de la fin du fichier :
    PNG = chaînage des blocs jusqu'à IEND ; JPEG = marqueur EOI (FFD9) en dernier, aux zéros et espaces de bourrage près, ou dans les 64
    derniers octets ; WebP = taille RIFF contenue dans le fichier."""
    tete = bytes(lecteur(0, min(n, 12)))
    if tete[:8] == PNG_SIG:
        p = 8
        for _ in range(100000):
            if p + 12 > n:
                return False
            ln, typ = struct.unpack(">I4s", bytes(lecteur(p, 8)))
            p += 12 + ln
            if typ == b"IEND":
                return p <= n
        return False
    if tete[:3] == b"\xff\xd8\xff":
        fin = bytes(lecteur(max(0, n - 64), min(n, 64)))
        return fin.rstrip(b"\x00 \r\n").endswith(b"\xff\xd9") or b"\xff\xd9" in fin
    if tete[:4] == b"RIFF" and tete[8:12] == b"WEBP":
        return struct.unpack("<I", tete[4:8])[0] + 8 <= n
    return False


def extensions_presentes(obj, out):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "extensions" and isinstance(v, dict):
                out.update(v.keys())
            extensions_presentes(v, out)
    elif isinstance(obj, list):
        for v in obj:
            extensions_presentes(v, out)


# ---------------------------------------------------------------- plan : mesures, objets racine, unités, quadtree
Mi = collections.namedtuple("Mi", "prims cles imgs tri lo hi poids")


class Inst:
    __slots__ = ("node", "mesh", "lo", "hi", "centre", "tri", "racine")


class Racine:
    __slots__ = ("id", "nodes", "insts", "cles", "imgs", "tri", "lo", "hi", "centre", "etendue", "poids", "skin", "entier", "terrain")


class Unite:
    __slots__ = ("racine", "node", "entier", "cles", "imgs", "tri", "cx", "cz", "ninst", "nom", "etendue")


class Tuile:
    def __init__(self, niveau, i, j, units):
        self.niveau, self.i, self.j, self.units = niveau, i, j, units
        self.nom = f"T_{niveau}_{i}_{j}"


def compiler_exclusions(motifs):
    """Expressions de --exclude compilées (insensibles à la casse) ; message clair si l'une est invalide."""
    res = []
    for m in motifs:
        try:
            res.append(re.compile(m, re.IGNORECASE))
        except re.error as e:
            raise ErreurGlb(_tr("py.glb2tiles.expression_reguliere_invalide_pour_exclure_0", m, e))
    return res


# 1.16.2 : « pas de découpage » sous ces valeurs. Le poids est celui du GLB avant compression ; compressé, il est environ 2,4 fois moindre (292 régions) :
# 350 Mo donnent environ 150 Mo à télécharger. Triangles : ceux de toute la région, dont la page ne dessine que ceux du champ (forêt de 16 M : 3,7 M dessinés, 60 images/s sur une GTX 1660)
SEUIL_MO, SEUIL_MO_COMPRESSE, SEUIL_TRI = 150.0, 350.0, 20000000


class Params:
    """Paramètres du découpage (les poids sont convertis en octets)."""

    def __init__(self, budget=32.0, budget_tri=1500000, cote_min=16.0, entier_poids=16.0, entier_etendue=256.0,
                 seuil=SEUIL_MO, seuil_tri=SEUIL_TRI, aberrant=1000.0, bloc=256.0, exclure=(), exclure_max_tri=24, exclure_max_meshes=1, references=True):
        self.budget_mo, self.budget = budget, budget * MO
        self.budget_tri = budget_tri
        self.cote_min = max(cote_min, 1e-3)
        self.entier_poids_mo, self.entier_poids = entier_poids, entier_poids * MO
        self.entier_etendue = entier_etendue
        self.seuil_mo, self.seuil_tri = seuil, seuil_tri
        self.aberrant = aberrant
        self.bloc = bloc
        self.exclure_motifs = list(exclure)             # expressions régulières (texte) ; vérifiées par compiler_exclusions
        self.exclure = compiler_exclusions(self.exclure_motifs)
        self.exclure_max_tri, self.exclure_max_meshes = exclure_max_tri, exclure_max_meshes
        self.references = references                    # v32 : extras.ref / extras.box sur chaque nœud copié (zones liées en mode tuiles)

    def dict(self):
        return {"budgetMB": self.budget_mo, "budgetTriangles": self.budget_tri, "minCell": self.cote_min,
                "wholeWeightMB": self.entier_poids_mo, "wholeExtent": self.entier_etendue,
                "thresholdMB": self.seuil_mo, "thresholdTriangles": self.seuil_tri, "outlier": self.aberrant}


class Plan:
    def __init__(self, glb, P):
        self.glb, self.P = glb, P
        g = glb.g
        self.nodes, self.meshes = g.get("nodes", []), g.get("meshes", [])
        self.mats, self.texs = g.get("materials", []), g.get("textures", [])
        self.avertissements = []
        self.parent = {}
        for i, n in enumerate(self.nodes):
            for c in n.get("children", []):
                self.parent.setdefault(c, i)
        scs = g.get("scenes", [])
        if len(scs) > 1:
            self.avertissements.append(_tr("py.glb2tiles.0_scenes_seule_la_scene_1", len(scs), g.get('scene', 0)))
        sc = scs[g.get("scene", 0)] if scs else {}
        self.racines_ids = sc.get("nodes") if scs else [i for i in range(len(self.nodes)) if i not in self.parent]
        self.cb = {}            # clé (primitive, skin) -> octets compactés
        self.prims = {}         # clé de primitive -> Prim
        self.img_oct = [self.glb.vue(i["bufferView"]).get("byteLength", 0) + 3 & ~3 if "bufferView" in i else 0
                        for i in g.get("images", [])]
        for i in g.get("images", []):
            if "bufferView" not in i and not str(i.get("uri", "")).startswith("data:"):
                raise ErreurGlb(_tr("py.glb2tiles.image_externe_uri_non_geree_seuls"))
        self._imgs_mat = {}
        self.parcourir()
        self.analyser_prims()
        self.construire_racines()
        self.construire_unites()
        self.verifier_images()
        self.calculer_references()

    # -- parcours de la scène
    def parcourir(self):
        S = stats()
        self.noeuds_racine = {}
        self.monde = {}
        ignores = set()
        vus = set()
        ident = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
        for r in self.racines_ids:
            lst = []
            pile = [(r, ident)]
            while pile:
                ni, pm = pile.pop()
                if ni in vus:
                    continue
                vus.add(ni)
                n = self.nodes[ni]
                m = S.mat_mul(pm, S.mat_noeud(n))
                lst.append(ni)
                if "mesh" in n:
                    self.monde[ni] = m
                if "camera" in n or "extensions" in n:
                    ignores.add(ni)
                for c in reversed(n.get("children", [])):
                    pile.append((c, m))
            self.noeuds_racine[r] = lst
        if ignores:
            self.avertissements.append(_tr("py.glb2tiles.0_nud_s_avec_camera_ou", len(ignores)))

    def textures_materiau(self, mi):
        res = self._imgs_mat.get(mi)
        if res is None:
            ts = set()
            parcourir_textures(self.mats[mi], lambda d: ts.add(d["index"]))
            res = set()
            for t in ts:
                if 0 <= t < len(self.texs):
                    res.update(images_de_texture(self.texs[t]))
            self._imgs_mat[mi] = res
        return res

    # -- primitives
    def analyser_prims(self):
        ext_prim = False
        self.mesh_prims = {}
        for ni in self.monde:
            m = self.nodes[ni]["mesh"]
            if m in self.mesh_prims:
                continue
            if not (0 <= m < len(self.meshes)):
                raise ErreurGlb(_tr("py.glb2tiles.nud_0_mesh_1_inexistant", ni, m))
            lst = []
            for pr in self.meshes[m].get("primitives", []):
                if "extensions" in pr:
                    ext_prim = True
                if "POSITION" not in pr.get("attributes", {}):
                    raise ErreurGlb(_tr("py.glb2tiles.mesh_0_primitive_sans_position_non", m))
                lst.append((cle_prim(pr), pr))
            self.mesh_prims[m] = lst
        if ext_prim:
            self.avertissements.append(_tr("py.glb2tiles.des_primitives_portent_des_extensions_elles"))
        cles = []
        vu = set()
        for lst in self.mesh_prims.values():
            for k, _ in lst:
                if k not in vu:
                    vu.add(k)
                    cles.append(k)
        log(_tr("py.glb2tiles.analyse_0_primitives_distinctes_a_mesurer", len(cles)))
        pg = Progres("primitives", len(cles))
        self.positions_lues = 0
        for n, k in enumerate(cles):
            self.prims[k] = self.analyser_prim(k)
            self.cb[k] = self.prims[k].cbytes
            pg.avance(n + 1)
        # meshes
        self.mesh_info = {}
        for m, lst in self.mesh_prims.items():
            cl, im, tri = [], set(), 0
            lo, hi = [1e30] * 3, [-1e30] * 3
            for k, pr in lst:
                p = self.prims[k]
                if p.vide:
                    continue
                cl.append(k)
                tri += p.tri
                for q in range(3):
                    lo[q], hi[q] = min(lo[q], p.lo[q]), max(hi[q], p.hi[q])
                if isinstance(pr.get("material"), int) and 0 <= pr["material"] < len(self.mats):
                    im |= self.textures_materiau(pr["material"])
            if cl:
                poids = sum(self.cb[k] for k in set(cl)) + sum(self.img_oct[i] for i in im)
                self.mesh_info[m] = Mi(cl, frozenset(cl), frozenset(im), tri, lo, hi, poids)

    def analyser_prim(self, key):
        glb = self.glb
        mode, ai, attrs, tg = key
        d = dict(attrs)
        pa = glb.acc(d["POSITION"])
        p = Prim()
        p.key, p.mode, p.indices, p.attrs, p.targets = key, mode, ai, d, [dict(t) for t in tg]
        for ac in list(d.values()) + [v for t in p.targets for v in t.values()]:
            if glb.acc(ac).count != pa.count:
                raise ErreurGlb(_tr("py.glb2tiles.primitive_les_attributs_n_ont_pas", pa.count, ac))
        mq = None
        if ai is None:
            p.n_idx = p.used = pa.count
            p.imin, p.imax = 0, pa.count - 1
        else:
            ia = glb.acc(ai)
            p.n_idx = ia.count
            mq = Marques()
            for bloc in glb.blocs_indices(ai):
                mq.ajouter(bloc)
            p.used = mq.compter()
            p.imin, p.imax = (mq.imin, mq.imax) if p.used else (0, -1)
            if p.used and p.imax >= pa.count:
                raise ErreurGlb(_tr("py.glb2tiles.accessor_0_un_indice_depasse_le", ai, pa.count))
        p.tri = tri_mode(mode, p.n_idx)
        p.vide = p.used == 0
        p.lo = p.hi = None
        p.cbytes = 0
        if p.vide:
            return p
        p.lo, p.hi = self.boite_prim(p, pa, mq)
        o = 0
        for ac in list(d.values()) + [v for t in p.targets for v in t.values()]:
            o += p.used * es_sortie(glb.acc(ac).es)
        if ai is not None:
            o += (p.n_idx * taille_indices(p.used) + 3) & ~3
        p.cbytes = o
        return p

    def boite_prim(self, p, pa, mq):
        """Boîte locale exacte des sommets utilisés (accessor min/max seulement s'il est exact)."""
        glb = self.glb
        if pa.mn and pa.mx and len(pa.mn) >= 3 and len(pa.mx) >= 3 and p.used == pa.count:
            return [float(v) for v in pa.mn[:3]], [float(v) for v in pa.mx[:3]]
        if pa.ncomp < 3 or pa.stride % TAILLE[pa.comp]:
            raise ErreurGlb(_tr("py.glb2tiles.accessor_0_positions_non_gerees", pa.i))
        lo, hi = [math.inf] * 3, [-math.inf] * 3
        se = pa.stride // TAILLE[pa.comp]
        lignes = max(1, BLOC_LECTURE // max(pa.stride, 1))
        r = p.imin
        while r <= p.imax:
            n = min(lignes, p.imax - r + 1)
            raw = bytes(glb.rangee(pa, r, n)) + bytes(pa.stride - pa.es)
            self.positions_lues += len(raw)
            arr = array.array(CODE[pa.comp])
            arr.frombytes(raw)
            fl = mq.flags[r - mq.base:r - mq.base + n] if mq is not None else None
            for k in range(3):
                col = arr[k::se]
                if fl is not None:
                    col = list(itertools.compress(col, fl))
                if len(col):
                    lo[k] = min(lo[k], min(col))
                    hi[k] = max(hi[k], max(col))
            r += n
        return ([decode_norm(v, pa.comp, pa.norm) for v in lo], [decode_norm(v, pa.comp, pa.norm) for v in hi])

    # -- objets racine
    def construire_racines(self):
        S = stats()
        self.racines = []
        self.insts = []
        self.exclus = []        # objets racine retirés par --exclude : {"nom", "tri", "meshes", "cles", "imgs"}
        self.gardes = 0         # noms qui correspondent à --exclude mais conservés par les garde-fous
        self.doublons_terrain = []      # 1.11.12 : « Terrain » de convoar encore posé sous les patches « Terrain i,j » (extras.terrain) : jamais tuilé
        a_patches = any(isinstance(self.nodes[r].get("extras"), dict) and self.nodes[r]["extras"].get("terrain") for r in self.racines_ids)
        for r in self.racines_ids:
            rac = Racine()
            rac.id, rac.nodes = r, self.noeuds_racine[r]
            rac.insts = []
            rac.skin = False
            ex = self.nodes[r].get("extras")
            rac.terrain = isinstance(ex, dict) and bool(ex.get("terrain"))      # pièce de terrain d'oar2glb.py (extras.terrain)
            cles, imgs = set(), set()
            for ni in rac.nodes:
                n = self.nodes[ni]
                if "mesh" not in n:
                    continue
                mi = self.mesh_info.get(n["mesh"])
                if mi is None:
                    continue
                it = Inst()
                it.node, it.mesh, it.tri, it.racine = ni, n["mesh"], mi.tri, rac
                pts = S.coins_monde(self.monde[ni], mi.lo, mi.hi)
                it.lo = [min(c[k] for c in pts) for k in range(3)]
                it.hi = [max(c[k] for c in pts) for k in range(3)]
                it.centre = [sum(c[k] for c in pts) / 8 for k in range(3)]
                rac.insts.append(it)
                cles |= mi.cles
                imgs |= mi.imgs
                if isinstance(n.get("skin"), int):
                    rac.skin = True
                    self.cle_skin(n["skin"], cles)
            if not rac.insts:
                continue
            rac.cles, rac.imgs = frozenset(cles), frozenset(imgs)
            rac.tri = sum(i.tri for i in rac.insts)
            if a_patches and not rac.terrain and self.nodes[r].get("name") == "Terrain" and "mesh" in self.nodes[r]:
                # même garde-fou que oar2glb.terrain_doublon : deux sols au même niveau se disputent l'écran (sol rayé), et la vue d'ensemble
                # les classe en « objet » (pas d'extras.terrain) : sa version simplifiée, grande et sombre, recouvre les patches
                self.doublons_terrain.append({"nom": "Terrain", "tri": rac.tri, "cles": rac.cles, "imgs": rac.imgs})
                continue
            if self.P.exclure:
                # décision sur le nom, le nombre de triangles et le nombre de meshes de l'objet racine ; JAMAIS sur l'étendue
                # (la boîte d'un petit mesh qui partage un tampon de sommets est gonflée)
                nd = self.nodes[r]
                nom = nd.get("name") or (self.meshes[nd["mesh"]].get("name") if "mesh" in nd else "") or ""
                if any(rx.search(nom) for rx in self.P.exclure):
                    if rac.tri <= self.P.exclure_max_tri and len(rac.insts) <= self.P.exclure_max_meshes:
                        self.exclus.append({"nom": nom or _tr("py.glb2tiles.nud_0", r), "tri": rac.tri, "meshes": len(rac.insts), "cles": rac.cles, "imgs": rac.imgs})
                        continue
                    self.gardes += 1
            rac.lo = [min(i.lo[k] for i in rac.insts) for k in range(3)]
            rac.hi = [max(i.hi[k] for i in rac.insts) for k in range(3)]
            rac.centre = [(rac.lo[k] + rac.hi[k]) / 2 for k in range(3)]
            rac.etendue = max(rac.hi[0] - rac.lo[0], rac.hi[2] - rac.lo[2])
            rac.poids = sum(self.cb[k] for k in rac.cles) + sum(self.img_oct[i] for i in rac.imgs)
            rac.entier = rac.skin or (rac.poids <= self.P.entier_poids and rac.etendue <= self.P.entier_etendue)
            self.racines.append(rac)
            self.insts.extend(rac.insts)
        # octets gagnés : géométrie et images qu'aucun objet conservé n'utilise
        ks, im = set(), set()
        for rac in self.racines:
            ks |= rac.cles
            im |= rac.imgs
        ek, ei = set(), set()
        for x in self.exclus:
            ek |= x["cles"]
            ei |= x["imgs"]
        self.octets_exclus = sum(self.cb[k] for k in ek - ks) + sum(self.img_oct[i] for i in ei - im)
        dk, di = set(), set()
        for x in self.doublons_terrain:
            dk |= x["cles"]
            di |= x["imgs"]
        self.octets_doublons = sum(self.cb[k] for k in dk - ks) + sum(self.img_oct[i] for i in di - im)
        # géométrie et images des exclus que des objets conservés utilisent aussi (même primitive, même texture) : retirer l'objet ne les économise pas
        self.octets_partages = sum(self.cb[k] for k in ek & ks) + sum(self.img_oct[i] for i in ei & im)

    def nom_noeud(self, ni):
        """Nom d'un nœud pour les références : son nom, sinon celui de son mesh (comme les objets nommés que voit le chargeur)."""
        n = self.nodes[ni]
        nm = n.get("name") or ""
        if not nm and isinstance(n.get("mesh"), int) and 0 <= n["mesh"] < len(self.meshes):
            nm = self.meshes[n["mesh"]].get("name") or ""
        return re.sub(r"[\x00-\x1f]", "", str(nm))

    def calculer_references(self):
        """Référence stable de chaque nœud dans le GLB ENTIER (v32), même règle que resolveMeshRef de core.js : le nom s'il est unique, sinon
        « nom#index », index = rang du nœud parmi les nœuds de ce nom dans l'ordre de parcours (pré-ordre, enfants dans l'ordre du fichier).
        Les nœuds exclus par --exclude comptent (la référence ne dépend pas de ce qu'on retire). Boîte (monde) de l'objet entier : union des
        boîtes de toutes les instances de ses descendants, y compris celles qui sont dans d'autres tuiles."""
        self.ref_de, self.box_de = {}, {}
        if not self.P.references:
            return
        ordre = [ni for r in self.racines_ids for ni in self.noeuds_racine.get(r, ())]
        noms = {ni: self.nom_noeud(ni) for ni in ordre}
        total = collections.Counter(nm for nm in noms.values() if nm)
        vu = collections.Counter()
        for ni in ordre:
            nm = noms[ni]
            if not nm:
                continue
            ref = nm if total[nm] == 1 else f"{nm}#{vu[nm]}"
            vu[nm] += 1
            if len(ref) <= 200:
                self.ref_de[ni] = ref
        for it in self.insts:
            n = it.node
            while n is not None:
                b = self.box_de.get(n)
                if b is None:
                    self.box_de[n] = [list(it.lo), list(it.hi)]
                else:
                    for k in range(3):
                        b[0][k] = min(b[0][k], it.lo[k])
                        b[1][k] = max(b[1][k], it.hi[k])
                n = self.parent.get(n)
        self.nb_refs, self.nb_partages = len(self.ref_de), sum(1 for nm, c in total.items() if c > 1)

    def est_terrain(self, rac):
        return rac.terrain

    def cle_skin(self, si, cles):
        skins = self.glb.g.get("skins", [])
        if not (0 <= si < len(skins)):
            raise ErreurGlb(_tr("py.glb2tiles.skin_0_inexistant", si))
        k = ("skin", si)
        if k not in self.cb:
            ib = skins[si].get("inverseBindMatrices")
            self.cb[k] = self.glb.acc(ib).count * 64 if ib is not None else 0
        cles.add(k)

    def construire_unites(self):
        self.unites = []
        for rac in self.racines:
            if rac.entier:
                u = Unite()
                u.racine, u.node, u.entier, u.cles, u.imgs, u.tri = rac, None, True, rac.cles, rac.imgs, rac.tri
                u.cx, u.cz, u.ninst, u.etendue = rac.centre[0], rac.centre[2], len(rac.insts), rac.etendue
                u.nom = self.nodes[rac.id].get("name") or _tr("py.glb2tiles.nud_0", rac.id)
                self.unites.append(u)
            else:
                for it in rac.insts:
                    mi = self.mesh_info[it.mesh]
                    u = Unite()
                    u.racine, u.node, u.entier, u.cles, u.imgs, u.tri = rac, it.node, False, mi.cles, mi.imgs, it.tri
                    u.cx, u.cz, u.ninst = it.centre[0], it.centre[2], 1
                    u.etendue = max(it.hi[0] - it.lo[0], it.hi[2] - it.lo[2])
                    u.nom = self.nodes[it.node].get("name") or self.meshes[it.mesh].get("name") or _tr("py.glb2tiles.nud_0", it.node)
                    self.unites.append(u)

    def donnees_image(self, ii):
        """Octets d'une image (bufferView lu dans le GLB, ou adresse data:) ; None si l'adresse data: est illisible."""
        src = self.glb.g["images"][ii]
        if "bufferView" in src:
            bv = self.glb.vue(src["bufferView"])
            return self.glb.lire(bv.get("byteOffset", 0), bv.get("byteLength", 0))
        try:
            return base64.b64decode(src["uri"].split(",", 1)[1], validate=False) if ";base64," in src["uri"][:80] else None
        except (ValueError, IndexError):
            return b""

    def verifier_images(self):
        """Images embarquées vides ou invalides (0 octet, autre format que PNG/JPEG/WebP, tronquées) parmi celles que les unités utilisent.
        img_ko = leurs numéros ; elles seront remplacées par un petit PNG gris dans chaque tuile qui les utilise."""
        utilisees = sorted({i for u in self.unites for i in u.imgs})
        self.img_ko = set()
        if not utilisees:
            return
        pg = Progres("images", len(utilisees))
        for n, ii in enumerate(utilisees):
            src = self.glb.g["images"][ii]
            if "bufferView" in src:
                bv = self.glb.vue(src["bufferView"])
                off, ln = bv.get("byteOffset", 0), bv.get("byteLength", 0)
                ok = image_valide(lambda o, k: self.glb.lire(off + o, k), ln)
            else:
                d = self.donnees_image(ii)
                ok = d is None or image_valide(lambda o, k: d[o:o + k], len(d))
            if not ok:
                self.img_ko.add(ii)
            pg.avance(n + 1)

    def images_remplacees(self, tuiles):
        """(images distinctes remplacées, occurrences) : une occurrence = une image invalide dans une tuile (elle y serait écrite une fois)."""
        tous = set()
        occ = 0
        for t in tuiles:
            im = {i for u in t.units for i in u.imgs} & self.img_ko
            tous |= im
            occ += len(im)
        return len(tous), occ

    # -- poids d'un groupe d'unités
    def poids(self, units):
        ks, im, tri = set(), set(), 0
        for u in units:
            ks |= u.cles
            im |= u.imgs
            tri += u.tri
        geo = sum(map(self.cb.__getitem__, ks))
        img = sum(self.img_oct[i] for i in im)
        return geo, img, tri

    # -- quadtree adaptatif sur X,Z
    def decouper(self):
        P = self.P
        units = self.unites
        if not units:
            return []
        x0, z0 = min(u.cx for u in units), min(u.cz for u in units)
        cote = max(max(u.cx for u in units) - x0, max(u.cz for u in units) - z0, 1e-6)
        res = []

        def rec(niveau, i, j, ox, oz, c, liste):
            geo, img, tri = self.poids(liste)
            if (geo + img > P.budget or tri > P.budget_tri) and c > P.cote_min and len(liste) > 1 and niveau < 40:
                demi = c / 2
                enf = {}
                for u in liste:
                    a = 1 if u.cx >= ox + demi else 0
                    b = 1 if u.cz >= oz + demi else 0
                    enf.setdefault((a, b), []).append(u)
                for (a, b), sous in sorted(enf.items()):
                    rec(niveau + 1, 2 * i + a, 2 * j + b, ox + a * demi, oz + b * demi, demi, sous)
            else:
                res.append(Tuile(niveau, i, j, liste))

        rec(0, 0, 0, x0, z0, cote, list(units))
        res.sort(key=lambda t: (t.niveau, t.i, t.j))
        return res

    def stats_tuiles(self, tuiles):
        out = []
        for t in tuiles:
            geo, img, tri = self.poids(t.units)
            out.append((geo, img, tri))
        return out

    def hors_budget(self, tuiles):
        """Avertissements pour les tuiles qui dépassent le budget (mesh unique trop lourd, cellule minimale atteinte)."""
        P = self.P
        res = []
        for t in tuiles:
            geo, img, tri = self.poids([*t.units])
            if geo + img <= P.budget and tri <= P.budget_tri:
                continue
            lourds = sorted(t.units, key=lambda u: -(sum(self.cb[k] for k in u.cles) + sum(self.img_oct[i] for i in u.imgs)))[:3]
            noms = "; ".join(f"« {u.nom} » {u.etendue:.0f} m, "
                             f"{mo(sum(self.cb[k] for k in u.cles) + sum(self.img_oct[i] for i in u.imgs)):.1f} Mo" for u in lourds)
            res.append(_tr("py.glb2tiles.tuile_0_hors_budget_1_1f", t.nom, mo(geo + img), fmt(tri), noms))
        return res

    def aberrantes(self):
        """Instances très éloignées du centre médian ou d'étendue démesurée."""
        if not self.insts:
            return [], (0, 0)
        mx = statistics.median(i.centre[0] for i in self.insts)
        mz = statistics.median(i.centre[2] for i in self.insts)
        lst = []
        for it in self.insts:
            d = math.hypot(it.centre[0] - mx, it.centre[2] - mz)
            ext = max(it.hi[k] - it.lo[k] for k in range(3))
            lst.append((d, ext, it))
        return lst, (mx, mz)


# ---------------------------------------------------------------- écriture d'une tuile
class Assemblage:
    """Construit un GLB de tuile en mémoire : nœuds, meshes, matériaux, textures, images, accessors."""

    def __init__(self, plan):
        self.plan, self.glb = plan, plan.glb
        self.g = plan.glb.g
        self.parts = []
        self.bin_len = 0
        self.views, self.accessors = [], []
        self.o_geo = self.o_img = 0
        self.gris, self.nb_remplacees = None, 0
        self.prim_out = {}
        self.mesh_idx, self.mat_idx, self.tex_idx, self.img_idx, self.samp_idx, self.skin_idx = {}, {}, {}, {}, {}, {}
        self.meshes_o, self.mats_o, self.texs_o, self.imgs_o, self.samps_o, self.skins_o = [], [], [], [], [], []

    def vue(self, data, cible=None, stride=None, geo=True):
        if self.bin_len % 4:
            pad = 4 - self.bin_len % 4
            self.parts.append(bytes(pad))
            self.bin_len += pad
        v = {"buffer": 0, "byteOffset": self.bin_len, "byteLength": len(data)}
        if stride:
            v["byteStride"] = stride
        if cible:
            v["target"] = cible
        self.parts.append(data)
        self.bin_len += len(data)
        reel = (len(data) + 3) & ~3
        if geo:
            self.o_geo += reel
        else:
            self.o_img += reel
        self.views.append(v)
        return len(self.views) - 1

    def accessor(self, vue, comp, count, typ, norm=False, mn=None, mx=None):
        d = {"bufferView": vue, "componentType": comp, "count": count, "type": typ}
        if norm:
            d["normalized"] = True
        if mn is not None:
            d["min"], d["max"] = mn, mx
        self.accessors.append(d)
        return len(self.accessors) - 1

    # -- compactage d'une primitive
    def prim(self, key):
        r = self.prim_out.get(key)
        if r is not None:
            return r
        glb = self.glb
        p = self.plan.prims[key]
        idx = None
        rel = None
        if p.indices is None:
            used, contiguo, imin = p.used, True, 0
            nouveau = None
        else:
            ia = glb.acc(p.indices)
            code = CODE[ia.comp]
            idx = array.array(code)
            mq = Marques()
            for bloc in glb.blocs_indices(p.indices):
                mq.ajouter(bloc)
                idx.extend(bloc)
            used, imin = mq.compter(), mq.imin
            contiguo = used == len(mq.flags)
            sortie = "H" if taille_indices(used) == 2 else U32
            if contiguo:
                if imin:
                    nouveau = array.array(sortie, map(imin.__rsub__, idx))
                elif sortie != code:
                    nouveau = array.array(sortie, idx)
                else:
                    nouveau = idx
            else:
                rel = list(itertools.compress(range(len(mq.flags)), mq.flags))
                remap = array.array(U32, bytes(4 * len(mq.flags)))
                collections.deque(map(remap.__setitem__, rel, range(len(rel))), maxlen=0)
                src = map(imin.__rsub__, idx) if imin else idx
                nouveau = array.array(sortie, map(remap.__getitem__, src))
            del idx
        res = {"targets": [], "indices": None}
        res["attrs"] = {nom: self.attribut(ai, nom == "POSITION", imin, used, contiguo, rel) for nom, ai in p.attrs.items()}
        for t in p.targets:
            res["targets"].append({nom: self.attribut(ai, False, imin, used, contiguo, rel) for nom, ai in t.items()})
        if nouveau is not None:
            v = self.vue(nouveau.tobytes(), 34963)
            res["indices"] = self.accessor(v, 5123 if nouveau.typecode == "H" else 5125, len(nouveau), "SCALAR")
        self.prim_out[key] = res
        return res

    def attribut(self, ai, avec_minmax, imin, used, contiguo, rel):
        glb = self.glb
        a = glb.acc(ai)
        es, so = a.es, es_sortie(a.es)
        n = used if rel is None else (rel[-1] + 1 if rel else 0)     # lignes de la plage lue
        raw = glb.rangee(a, imin, n)
        if contiguo and a.stride == so == es:
            data = bytes(raw[:used * es])
        else:
            mv = memoryview(raw)
            offs = range(0, used * a.stride, a.stride) if rel is None else [r * a.stride for r in rel]
            if so == es:
                data = b"".join([mv[o:o + es] for o in offs])
            else:
                pad = bytes(so - es)
                data = b"".join([bytes(mv[o:o + es]) + pad for o in offs])
        mm = minmax_donnees(data, a, so) if avec_minmax else None
        v = self.vue(data, 34962, stride=so if so != es else None)
        return self.accessor(v, a.comp, used, a.type, a.norm, mm[0] if mm else None, mm[1] if mm else None)

    # -- mesh, matériau, texture, image, skin
    def mesh(self, m):
        if m in self.mesh_idx:
            return self.mesh_idx[m]
        src = self.plan.meshes[m]
        prims = []
        for pr in src.get("primitives", []):
            key = cle_prim(pr)
            if self.plan.prims[key].vide:
                continue
            o = self.prim(key)
            d = {"attributes": dict(o["attrs"])}
            if o["indices"] is not None:
                d["indices"] = o["indices"]
            if pr.get("mode", 4) != 4:
                d["mode"] = pr["mode"]
            if isinstance(pr.get("material"), int) and 0 <= pr["material"] < len(self.plan.mats):
                d["material"] = self.materiau(pr["material"])
            if o["targets"]:
                d["targets"] = [dict(t) for t in o["targets"]]
            if "extras" in pr:
                d["extras"] = pr["extras"]
            prims.append(d)
        if not prims:
            self.mesh_idx[m] = None
            return None
        d = {"primitives": prims}
        for k in ("name", "weights", "extras"):
            if k in src:
                d[k] = src[k]
        self.meshes_o.append(d)
        self.mesh_idx[m] = len(self.meshes_o) - 1
        return self.mesh_idx[m]

    def materiau(self, mi):
        if mi in self.mat_idx:
            return self.mat_idx[mi]
        d = json.loads(json.dumps(self.plan.mats[mi]))

        def remap(t):
            t["index"] = self.texture(t["index"])
        parcourir_textures(d, remap)
        self.mats_o.append(d)
        self.mat_idx[mi] = len(self.mats_o) - 1
        return self.mat_idx[mi]

    def texture(self, ti):
        if ti in self.tex_idx:
            return self.tex_idx[ti]
        if not (0 <= ti < len(self.plan.texs)):
            raise ErreurGlb(_tr("py.glb2tiles.texture_0_inexistante", ti))
        d = json.loads(json.dumps(self.plan.texs[ti]))
        if isinstance(d.get("source"), int):
            d["source"] = self.image(d["source"])
        for e in d.get("extensions", {}).values():
            if isinstance(e, dict) and isinstance(e.get("source"), int):
                e["source"] = self.image(e["source"])
        if isinstance(d.get("sampler"), int):
            si = d["sampler"]
            if si not in self.samp_idx:
                self.samps_o.append(self.g["samplers"][si])
                self.samp_idx[si] = len(self.samps_o) - 1
            d["sampler"] = self.samp_idx[si]
        self.texs_o.append(d)
        self.tex_idx[ti] = len(self.texs_o) - 1
        return self.tex_idx[ti]

    def image(self, ii):
        if ii in self.img_idx:
            return self.img_idx[ii]
        if ii in self.plan.img_ko:
            # image vide, d'un autre format ou tronquée : un seul PNG gris par tuile, partagé par toutes ses références
            if self.gris is None:
                self.imgs_o.append({"name": "image-remplacee", "mimeType": "image/png", "bufferView": self.vue(png_gris(), geo=False)})
                self.gris = len(self.imgs_o) - 1
            self.img_idx[ii] = self.gris
            self.nb_remplacees += 1
            return self.gris
        src = self.g["images"][ii]
        d = {k: v for k, v in src.items() if k in ("name", "mimeType", "extras")}
        if "bufferView" in src:
            bv = self.glb.vue(src["bufferView"])
            data = self.glb.lire(bv.get("byteOffset", 0), bv.get("byteLength", 0))
            d["bufferView"] = self.vue(data, geo=False)
        else:
            d["uri"] = src["uri"]
        self.imgs_o.append(d)
        self.img_idx[ii] = len(self.imgs_o) - 1
        return self.img_idx[ii]

    def skin(self, si, new_id):
        if si in self.skin_idx:
            return self.skin_idx[si]
        src = self.g["skins"][si]
        d = {"joints": [new_id[j] for j in src["joints"]]}
        if isinstance(src.get("skeleton"), int) and src["skeleton"] in new_id:
            d["skeleton"] = new_id[src["skeleton"]]
        ib = src.get("inverseBindMatrices")
        if ib is not None:
            a = self.glb.acc(ib)
            raw = self.glb.rangee(a, 0, a.count)
            mv = memoryview(raw)
            data = b"".join([mv[o:o + a.es] for o in range(0, a.count * a.stride, a.stride)]) if a.stride != a.es else bytes(raw)
            d["inverseBindMatrices"] = self.accessor(self.vue(data), a.comp, a.count, a.type)
        if "name" in src:
            d["name"] = src["name"]
        self.skins_o.append(d)
        self.skin_idx[si] = len(self.skins_o) - 1
        return self.skin_idx[si]


def ecrire_tuile(plan, tuile, chemin):
    """Écrit le GLB d'une tuile ; renvoie sa fiche pour X.tiles.json."""
    nodes = plan.nodes
    asm = Assemblage(plan)
    affectes, avec_mesh, insts = set(), [], []
    for u in tuile.units:
        if u.entier:
            affectes.update(u.racine.nodes)
            insts.extend(u.racine.insts)
        else:
            affectes.add(u.node)
            insts.extend(i for i in u.racine.insts if i.node == u.node)
    avec_mesh = {i.node for i in insts}
    ens = set(affectes)
    for n in affectes:                         # joints d'un skin : dans la tuile, même hors de l'objet
        si = nodes[n].get("skin")
        if isinstance(si, int):
            sk = plan.glb.g["skins"][si]
            ens.update(j for j in sk["joints"])
            if isinstance(sk.get("skeleton"), int):
                ens.add(sk["skeleton"])
    for n in list(ens):                        # ancêtres : transformations d'origine conservées
        p = plan.parent.get(n)
        while p is not None and p not in ens:
            ens.add(p)
            p = plan.parent.get(p)
    racines = sorted(n for n in ens if plan.parent.get(n) not in ens)
    ordre = []
    pile = list(reversed(racines))
    while pile:
        n = pile.pop()
        ordre.append(n)
        pile.extend(reversed([c for c in nodes[n].get("children", []) if c in ens]))
    new_id = {n: k for k, n in enumerate(ordre)}
    nodes_o = []
    for n in ordre:
        src = nodes[n]
        d = {}
        if "name" in src:
            d["name"] = src["name"]
        for k in ("matrix", "translation", "rotation", "scale", "weights", "extras"):
            if k in src:
                d[k] = src[k]
        ref = plan.ref_de.get(n)
        if ref is not None and isinstance(d.get("extras", {}), dict):
            # v32 : référence stable dans le modèle d'origine et boîte monde de l'objet ENTIER (même quand il est réparti sur plusieurs tuiles)
            d["extras"] = dict(d.get("extras", {}), ref=ref)
            b = plan.box_de.get(n)
            if b is not None:
                d["extras"]["box"] = [round(v, 3) for v in b[0] + b[1]]
        if n in avec_mesh:
            mi = asm.mesh(src["mesh"])
            if mi is not None:
                d["mesh"] = mi
        if n in affectes and isinstance(src.get("skin"), int) and "mesh" in d:
            d["skin"] = asm.skin(src["skin"], new_id)
        ch = [new_id[c] for c in src.get("children", []) if c in ens]
        if ch:
            d["children"] = ch
        nodes_o.append(d)
    js = {"asset": {"version": "2.0", "generator": f"glb2tiles {VERSION}"}, "scene": 0,
          "scenes": [{"nodes": [new_id[n] for n in racines]}], "nodes": nodes_o}
    if getattr(plan, "copyright", ""):
        js["asset"]["copyright"] = plan.copyright
    if getattr(plan, "marques", None):
        js["asset"]["extras"] = dict(plan.marques)
    sons = getattr(plan, "sons_portes", None)            # 1.16.8 : sons des portes de cette tuile (extras.oarDoor)
    if sons:
        cites = {x[0] for d in nodes_o for x in (((d.get("extras") or {}).get("oarDoor") or {}).get("snd") or {}).values()}
        if cites & set(sons):
            js["asset"].setdefault("extras", {})["doorSounds"] = {k: sons[k] for k in sorted(cites & set(sons))}
    for nom, lst in (("meshes", asm.meshes_o), ("materials", asm.mats_o), ("textures", asm.texs_o), ("samplers", asm.samps_o),
                     ("images", asm.imgs_o), ("skins", asm.skins_o), ("accessors", asm.accessors), ("bufferViews", asm.views)):
        if lst:
            js[nom] = lst
    present = set()
    extensions_presentes(js, present)
    for cle in ("extensionsUsed", "extensionsRequired"):
        liste = [e for e in plan.glb.g.get(cle, []) if e in present]
        if liste:
            js[cle] = liste
    total_bin = (asm.bin_len + 3) & ~3
    js["buffers"] = [{"byteLength": total_bin}]
    jb = json.dumps(js, separators=(",", ":")).encode("utf-8")
    jb += b" " * (-len(jb) % 4)
    total = 12 + 8 + len(jb) + 8 + total_bin
    if total > LIMITE_GLB:
        raise ErreurGlb(_tr("py.glb2tiles.tuile_0_1_2f_go_au", tuile.nom, total / 1024 ** 3))
    tmp = str(chemin) + ".tmp"
    with open(tmp, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total))
        f.write(struct.pack("<II", len(jb), 0x4E4F534A))
        f.write(jb)
        f.write(struct.pack("<II", total_bin, 0x004E4942))
        for part in asm.parts:
            f.write(part)
        f.write(bytes(total_bin - asm.bin_len))
    os.replace(tmp, chemin)
    lo = [min(i.lo[k] for i in insts) for k in range(3)]
    hi = [max(i.hi[k] for i in insts) for k in range(3)]
    return {"file": None, "level": tuile.niveau, "i": tuile.i, "j": tuile.j, "min": lo, "max": hi,
            "instances": len(insts), "triangles": sum(i.tri for i in insts), "bytes": total,
            "geometryBytes": asm.o_geo, "imageBytes": asm.o_img, "replacedImages": asm.nb_remplacees}


# ---------------------------------------------------------------- rapports
def quantile(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, max(0, math.ceil(q * len(v)) - 1))] if v else 0


def recommandation(glb, plan, tuiles):
    P = plan.P
    tri = sum(i.tri for i in plan.insts)
    taille = glb.taille - getattr(plan, "octets_exclus", 0) - getattr(plan, "octets_doublons", 0)        # sans les objets exclus ni le terrain en double
    if mo(taille) <= P.seuil_mo and tri <= P.seuil_tri:
        return False, (_tr("py.glb2tiles.recommandation_pas_de_decoupage_necessaire_0", mo(taille), P.seuil_mo, fmt(tri), fmt(P.seuil_tri)))
    geo_u = sum(plan.cb[k] for k in {k for u in plan.unites for k in u.cles})
    st = plan.stats_tuiles(tuiles)
    dup = sum(s[0] for s in st) / geo_u if geo_u else 1.0
    return True, _tr("py.glb2tiles.recommandation_decouper_budget_0_g_mo", P.budget_mo, len(tuiles), virg(dup))


def lignes_exclusions(plan):
    """Récapitulatif de --exclude : nombre, 20 noms les plus fréquents, octets gagnés ; liste vide sans option."""
    P = plan.P
    if not P.exclure:
        return []
    out = [_tr("py.glb2tiles.objets_exclus_exclure_au_plus_0", P.exclure_max_tri, P.exclure_max_meshes, len(plan.exclus), fmt(sum(x['tri'] for x in plan.exclus)), fmt(plan.octets_exclus), mo(plan.octets_exclus))]
    if plan.exclus:
        out.append(_tr("py.glb2tiles.octets_des_exclus_qu_un_objet", fmt(plan.octets_partages), mo(plan.octets_partages)))
        if plan.octets_exclus == 0:
            out.append(_tr("py.glb2tiles.0_octet_gagne_toute_la_geometrie"))
    if plan.gardes:
        out.append(_tr("py.glb2tiles.0_objet_s_au_nom_correspondant", plan.gardes))
    for nom, n in collections.Counter(x["nom"] for x in plan.exclus).most_common(20):
        out.append(f"  - {n} x « {nom[:70]} »")
    return out


def ligne_images(plan, tuiles):
    """Images vides ou invalides remplacées par un PNG gris (une phrase)."""
    dist, occ = plan.images_remplacees(tuiles)
    return (_tr("py.glb2tiles.images_vides_ou_invalides_remplacees_par", GRIS_IMAGE, fmt(dist), fmt(occ)))


def rapport_analyse(glb, plan, tuiles):
    P = plan.P
    out = []
    out.append(_tr("py.glb2tiles.mesures_de_glb_stats"))
    out.extend(stats().rapport(glb.chemin, P.bloc, glb.g, glb.njson))
    out.append("")
    # meshes les plus lourds
    insts_mesh = collections.defaultdict(list)
    for it in plan.insts:
        insts_mesh[it.mesh].append(it)
    lourds = sorted(plan.mesh_info.items(), key=lambda kv: -sum(plan.cb[k] for k in set(kv[1].prims)))[:10]
    out.append(_tr("py.glb2tiles.les_10_meshes_les_plus_lourds"))
    for m, mi in lourds:
        o = sum(plan.cb[k] for k in set(mi.prims))
        its = insts_mesh.get(m, [])
        if its:
            e = its[0]
            dim = f"{e.hi[0] - e.lo[0]:.1f} x {e.hi[1] - e.lo[1]:.1f} x {e.hi[2] - e.lo[2]:.1f} m"
        else:
            dim = _tr("py.glb2tiles.sans_instance")
        nom = plan.meshes[m].get("name") or f"mesh {m}"
        out.append(_tr("py.glb2tiles.0_1_2f_mo_2_triangles", nom[:40], mo(o), fmt(mi.tri), dim, len(its)))
    # instances aberrantes
    lst, (mx, mz) = plan.aberrantes()
    out.append("")
    out.append(_tr("py.glb2tiles.les_10_instances_les_plus_eloignees", mx, mz))
    for d, ext, it in sorted(lst, key=lambda t: -t[0])[:10]:
        nom = plan.nodes[it.node].get("name") or _tr("py.glb2tiles.nud_0", it.node)
        out.append(_tr("py.glb2tiles.0_distance_1_0f_m_etendue", nom[:40], d, ext))
    # découpage prévu
    st = plan.stats_tuiles(tuiles)
    geo_u = sum(plan.cb[k] for k in {k for u in plan.unites for k in u.cles})
    img_u = sum(plan.img_oct[i] for i in {i for u in plan.unites for i in u.imgs})
    dup_g = sum(s[0] for s in st) / geo_u if geo_u else 1.0
    dup_i = sum(s[1] for s in st) / img_u if img_u else 1.0
    out.append("")
    out.append(_tr("py.glb2tiles.decoupage_prevu_budget_0_g_mo", P.budget_mo, fmt(P.budget_tri), P.cote_min))
    out.append(_tr("py.glb2tiles.tuiles_0_duplication_prevue_geometrie_1", len(tuiles), virg(dup_g), virg(dup_i)))
    if st:
        poids = [(s[0] + s[1]) / MO for s in st]
        tris = [s[2] for s in st]
        out.append(_tr("py.glb2tiles.poids_par_tuile_mo_mediane_0", quantile(poids, 0.5), quantile(poids, 0.9), max(poids)))
        out.append(_tr("py.glb2tiles.triangles_par_tuile_mediane_0_90", fmt(quantile(tris, 0.5)), fmt(quantile(tris, 0.9)), fmt(max(tris))))
    ent = sum(1 for r in plan.racines if r.entier)
    skin = sum(1 for r in plan.racines if r.skin)
    out.extend(lignes_exclusions(plan))
    if plan.doublons_terrain:
        out.append(_tr("py.glb2tiles.terrain_doublon_0_1", len(plan.doublons_terrain), fmt(sum(x["tri"] for x in plan.doublons_terrain)), mo(plan.octets_doublons)))
    out.append(ligne_images(plan, tuiles))
    out.append(_tr("py.glb2tiles.objets_racine_0_gardes_entiers_1", len(plan.racines), ent, skin, len(plan.racines) - ent))
    avert = plan.avertissements + signalements(plan) + plan.hors_budget(tuiles)
    if avert:
        out.append("Avertissements :")
        out.extend("  - " + a for a in avert)
    out.append(_tr("py.glb2tiles.lecture_0_octets_lus_sur_1", fmt(glb.octets_lus), fmt(glb.taille), fmt(glb.plus_grande_lecture), fmt(plan.positions_lues)))
    out.append("")
    out.append(recommandation(glb, plan, tuiles)[1])
    return out


def signalements(plan):
    """Valeurs aberrantes (distance au centre médian ou étendue au-delà de --outlier)."""
    lst, _ = plan.aberrantes()
    seuil = plan.P.aberrant
    mauvais = sorted([t for t in lst if t[0] > seuil or t[1] > seuil], key=lambda t: -max(t[0], t[1]))
    if not mauvais:
        return []
    ex = ", ".join(_tr("py.glb2tiles.0_1_0f_m_du_centre", (plan.nodes[t[2].node].get('name') or 'nœud ' + str(t[2].node))[:30], t[0], t[1]) for t in mauvais[:3])
    return [_tr("py.glb2tiles.0_instance_s_aberrante_s_a", len(mauvais), seuil, ex)]


# ---------------------------------------------------------------- vue d'ensemble (X.overview.glb)
# Une seule géométrie légère pour toute la région, sans image : un nœud par fichier de tuile (mêmes clés que X.tiles.json), pour que la
# coquille masque la partie d'une cellule dès que la tuile détaillée correspondante est affichée. Les couleurs sont des couleurs de sommets
# (COLOR_0) : un seul matériau, donc au plus un appel de dessin par tuile. Sans normales : la coquille (GLTFLoader) rend alors en ombrage plat.
# Chaque primitive UNIQUE est simplifiée une seule fois (regroupement de sommets sur une grille proportionnelle à sa boîte), puis recopiée
# avec la matrice de chaque instance. Le terrain est rééchantillonné à part sur un réseau régulier commun à toutes ses pièces.
OV_PAS_TERRAIN = 4.0
OV_SEUIL = 3.0
OV_SEUIL_MAX = 24.0
OV_RESOLUTION = 10
OV_BUDGET_MO = 25.0
OV_BUDGET_TRI = 1500000
OV_FINS = ((1.0, 30), (1.5, 20), (2.5, 14))      # 1.16.4, 1.16.23 : (objets de moins de N m omis, cellules), du plus fin au plus simple
OV_AISE_MO = 16.0
OV_AISE_TRI = 1500000        # 1.16.23 (avant : 500 000) : une région légère en octets peut être plus fine
OV_IMAGES, OV_IMAGE = 1024, 64      # 1.17.3 : vraies images de l'aperçu : 1 024 au plus, de 64 px : bien plus de surfaces couvertes que 256 images de 128 px, au même poids
OV_OMBRE = 0.8               # un feuillage éclairé par le haut seulement serait plus clair que le vrai
OV_PART_FEUILLES = 0.3       # place comptée : part des feuillages ; le reste, et ce qu'ils n'utilisent pas, va aux autres objets
OV_GRIS_DEFAUT = (0.8, 0.8, 0.8)
LUT_LIN = [(c / 255 / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4) for c in range(256)]


class ParamsOv:
    def __init__(self, budget_mo=OV_BUDGET_MO, budget_tri=OV_BUDGET_TRI, seuil=OV_SEUIL, seuil_max=OV_SEUIL_MAX, resolution=OV_RESOLUTION,
                 pas_terrain=OV_PAS_TERRAIN, images=OV_IMAGES):
        self.images = max(0, min(OV_IMAGES, int(images)))
        self.budget_mo, self.budget = budget_mo, budget_mo * MO
        self.budget_tri = budget_tri
        self.seuil, self.seuil_max = seuil, max(seuil, seuil_max)
        self.resolution = max(2, int(resolution))
        self.pas_terrain = max(0.25, float(pas_terrain))

    def dict(self):
        return {"budgetMB": self.budget_mo, "budgetTriangles": self.budget_tri, "minExtent": self.seuil, "maxExtent": self.seuil_max,
                "resolution": self.resolution, "terrainStep": self.pas_terrain, "images": self.images}


OV_VIGNETTE, OV_MARGE, OV_CASES_MAX = 112, 8, 256       # 1.16.4 : feuillages : vignettes de 112 px et marge de 8 px, 256 au plus (planche de 2 048 px)


def genre_alpha(d, N):
    """1.16.4 : « plein », « feuillage » (vrais trous aux bords francs) ou « translucide » (vitre, voile, ombre floue) : mêmes règles qu'alphaKind de la page (core.js)."""
    n = N * N
    vide = sum(a < 32 for a in d)
    if sum(a >= 240 for a in d) >= 0.995 * n:
        return "plein"
    reste = max(1, n - vide)
    if vide < 0.02 * n or sum(a >= 128 for a in d) < 0.5 * reste or sum(a >= 200 for a in d) < 0.2 * reste:
        return "translucide"
    mi = pas = 0
    for k, a in enumerate(d):
        if 32 <= a < 224:
            x = k % N
            mi += 1
            pas += max(abs(a - d[k - 1]) if x else 0, abs(a - d[k + 1]) if x < N - 1 else 0, abs(a - d[k - N]) if k >= N else 0, abs(a - d[k + N]) if k < n - N else 0)
    return "feuillage" if mi <= 20 or pas >= 40 * mi else "translucide"


def vignette(pil, im):
    """1.16.4 : petite image d'un feuillage : couleur étalée sous les zones vides (sinon un liseré sombre ou clair au loin), bords prolongés dans la marge."""
    from PIL import ImageChops
    bil, boite = getattr(getattr(pil, "Resampling", pil), "BILINEAR"), getattr(getattr(pil, "Resampling", pil), "BOX")
    c = OV_VIGNETTE
    a = im.getchannel("A")
    pre = pil.merge("RGB", [ImageChops.multiply(x, a) for x in im.split()[:3]])
    fond = None
    for t in (1, 4, 16, c):                      # du flou total vers le net : chaque niveau recouvre le précédent là où il y a de la matière
        p, q = pre.resize((t, t), boite), a.resize((t, t), boite)
        bp, ba, px = p.tobytes(), q.tobytes(), bytearray()
        for k, w in enumerate(ba):
            px += bytes(min(255, v * 255 // (w or 1)) for v in bp[3 * k:3 * k + 3]) + (b"\xff" if w > 8 else b"\0")
        n = pil.frombytes("RGBA", (t, t), bytes(px))
        coul, masque = n.convert("RGB").resize((c, c), bil if t < c else boite), n.getchannel("A").resize((c, c), boite)
        fond = coul if fond is None else pil.composite(coul, fond, masque.point(lambda v: 255 if v > 250 else 0))
    fond.putalpha(a.resize((c, c), boite))
    res = pil.new("RGBA", (c + 2 * OV_MARGE, c + 2 * OV_MARGE))
    for dx in (0, 2 * OV_MARGE, OV_MARGE):       # marge : l'image est posée décalée, puis à sa place
        for dy in (0, 2 * OV_MARGE, OV_MARGE):
            res.paste(fond, (dx, dy))
    res.paste(fond, (OV_MARGE, OV_MARGE))
    return res


class Peau:
    """1.17.3 : image d'une pièce de l'aperçu : numéro dans la pile d'images, teinte (octets RGBA) et UV des sommets simplifiés."""
    __slots__ = ("couche", "teinte", "uv")

    def __init__(self, couche, teinte, uv):
        self.couche, self.teinte, self.uv = couche, teinte, uv


def octets_part(q):
    """poids estimé d'une partie simplifiée : indices et sommets (feuillage, image ou couleur unie)"""
    return len(q[1]) * 2 + len(q[0]) // 3 * (24 if len(q) > 3 else 28 if isinstance(q[2], Peau) else 16)


class Couleurs:
    """Couleur unie (linéaire, octets RGBA) de chaque matériau : couleur moyenne de sa texture si Pillow est disponible, sinon couleur de base."""

    def __init__(self, plan):
        self.plan = plan
        self.cache, self.moy = {}, {}
        self.pil = None
        try:
            from PIL import Image
            self.pil = Image
        except ImportError:
            pass
        self.couches, self.pile_faite, self.peaux = {}, None, {}      # 1.17.3 : image -> couche ; octets de la pile ; (primitive, matériau) -> (couche, teinte, transformation des UV, jeu)
        self.planche_faite = None
        self.sans_pillow = self.illisibles = self.moyennes = 0
        self.pieces, self.reduites = {}, collections.OrderedDict()      # 1.16.104 : (primitive, matériau) -> couleur ; dernières images réduites lues
        self.decoupes, self.feuilles, self.cases = {}, {}, []      # 1.16.4 : feuillages : image -> vignette découpée ou None ; matériau -> ... ; vignettes gardées, dans l'ordre

    def decoupe(self, ii):
        """1.16.4 : (genre, vignette) d'une image : « feuillage » (vraies zones vides et vraies zones pleines), « plein » (presque tout opaque) ou « translucide »."""
        if ii in self.decoupes:
            return self.decoupes[ii]
        res = ("translucide", None)
        if self.pil is not None and ii not in self.plan.img_ko:
            try:
                import io
                import warnings
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    im = self.pil.open(io.BytesIO(bytes(self.plan.donnees_image(ii)))).convert("RGBA")
                genre = genre_alpha(im.getchannel("A").resize((128, 128), getattr(getattr(self.pil, "Resampling", self.pil), "NEAREST")).tobytes(), 128)
                res = (genre, vignette(self.pil, im) if genre == "feuillage" else None)
            except (OSError, ValueError, TypeError):
                self.illisibles += 1
        self.decoupes[ii] = res
        return res

    def feuillage(self, mi):
        """1.16.4 : None si le matériau n'est pas un feuillage, sinon (numéro de vignette, facteur RVB en octets, transformation des UV, jeu d'UV)."""
        if mi in self.feuilles:
            return self.feuilles[mi]
        res = None
        if mi is not None and 0 <= mi < len(self.plan.mats):
            m = self.plan.mats[mi]
            ta = (m.get("extras") or {}).get("texAnim")
            if isinstance(ta, dict) and not ta.get("cont"):      # 1.16.24 : planche de vignettes (eau, flamme) : l'image entière montrerait toutes les vignettes à la fois, en écailles
                self.feuilles[mi] = None
                return None
            pbr = m.get("pbrMetallicRoughness", {})
            fac, tex = pbr.get("baseColorFactor", [1, 1, 1, 1]), pbr.get("baseColorTexture")
            sg = m.get("extensions", {}).get("KHR_materials_pbrSpecularGlossiness")
            if isinstance(sg, dict):
                fac, tex = sg.get("diffuseFactor", [1, 1, 1, 1]), sg.get("diffuseTexture")
            if (m.get("alphaMode") in ("BLEND", "MASK") and isinstance(tex, dict) and isinstance(tex.get("index"), int) and 0 <= tex["index"] < len(self.plan.texs)
                    and isinstance(fac, list) and len(fac) == 4 and fac[3] >= 0.5):
                ii = next((i for i in images_de_texture(self.plan.texs[tex["index"]]) if 0 <= i < len(self.plan.glb.g.get("images", []))), None)
                genre, vig = self.decoupe(ii) if ii is not None else ("translucide", None)
                if genre == "feuillage" and (ii in self.cases or len(self.cases) < OV_CASES_MAX):
                    if ii not in self.cases:
                        self.cases.append(ii)
                    tr = tex.get("extensions", {}).get("KHR_texture_transform", {})
                    res = (self.cases.index(ii), tuple(int(min(1.0, max(0.0, float(v))) * OV_OMBRE * 255 + 0.5) for v in fac[:3]) + (255,),
                           (tuple(tr.get("offset", (0, 0))), float(tr.get("rotation", 0)), tuple(tr.get("scale", (1, 1)))), int(tr.get("texCoord", tex.get("texCoord", 0))), bool(m.get("doubleSided")))
        self.feuilles[mi] = res
        return res

    def par_sommet(self, key, pr, verts, col):
        """1.16.4 : très grande pièce (sol d'un seul tenant) : la couleur de l'image sous chaque sommet au lieu d'une seule couleur ; col si l'image se répète ou est illisible."""
        m = self.plan.mats[pr["material"]] if isinstance(pr.get("material"), int) and 0 <= pr["material"] < len(self.plan.mats) else {}
        pbr = m.get("pbrMetallicRoughness", {})
        tex, fac = pbr.get("baseColorTexture"), pbr.get("baseColorFactor", [1, 1, 1, 1])
        if self.pil is None or "COLOR_0" in pr.get("attributes", {}) or not isinstance(tex, dict) or not isinstance(tex.get("index"), int) or not 0 <= tex["index"] < len(self.plan.texs):
            return col
        tr = tex.get("extensions", {}).get("KHR_texture_transform", {})
        uv = lire_uv(self.plan, pr, int(tr.get("texCoord", tex.get("texCoord", 0))), (tuple(tr.get("offset", (0, 0))), float(tr.get("rotation", 0)), tuple(tr.get("scale", (1, 1)))))
        if uv is None or max(max(w) - min(w) for w in uv) > 1.05:
            return col
        try:
            import io
            im = self.pil.open(io.BytesIO(bytes(self.plan.donnees_image(images_de_texture(self.plan.texs[tex["index"]])[0])))).convert("RGB")
        except (OSError, ValueError, TypeError, IndexError):
            return col
        im = im.resize((64, 64), getattr(getattr(self.pil, "Resampling", self.pil), "BOX"))
        px = im.load()
        _, imin, flags, cols = lire_geometrie(self.plan, key)
        g, pas = {}, 2.0
        for r, (x, y, z) in enumerate(zip(*cols)):
            g.setdefault((int(x // pas), int(y // pas), int(z // pas)), []).append(r)
        out = bytearray()
        for k in range(0, len(verts), 3):
            x, y, z = verts[k:k + 3]
            c = (int(x // pas), int(y // pas), int(z // pas))
            v = [r for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1) for r in g.get((c[0] + a, c[1] + b, c[2] + d), ())]
            if not v:
                return col
            r = min(v, key=lambda r: (cols[0][r] - x) ** 2 + (cols[1][r] - y) ** 2 + (cols[2][r] - z) ** 2)
            q = px[min(63, max(0, int((uv[0][r] % 1.0 if not 0 <= uv[0][r] <= 1 else uv[0][r]) * 64))), min(63, max(0, int((uv[1][r] % 1.0 if not 0 <= uv[1][r] <= 1 else uv[1][r]) * 64)))]
            out += bytes(int(min(1.0, LUT_LIN[q[i]] * float(fac[i])) * 255 + 0.5) for i in range(3)) + b"\xff"
        return bytes(out)

    def planche(self):
        """1.16.4 : (image PNG, colonnes, rangées) de toutes les vignettes de feuillage."""
        import io
        n = len(self.cases)
        if self.planche_faite and self.planche_faite[0] == n:
            return self.planche_faite[1]
        cote = OV_VIGNETTE + 2 * OV_MARGE
        col = 1
        while col * col < n:
            col *= 2
        rang = 1
        while col * rang < n:
            rang *= 2
        im = self.pil.new("RGBA", (col * cote, rang * cote), (0, 0, 0, 0))
        for k, ii in enumerate(self.cases):
            im.paste(self.decoupes[ii][1], (k % col * cote, k // col * cote))
        f = io.BytesIO()
        # 1.16.23 : couleurs des zones vides à part (64 sur 256) : confondues avec les autres, elles devenaient une seule teinte (violette), qui bavait sur les feuillages vus de loin
        try:
            vide = im.getchannel("A").point(lambda v: 255 if v < 8 else 0)
            rvb = im.convert("RGB")
            rvb.paste((0, 0, 0), (0, 0), vide.point(lambda v: 255 - v))
            plein = im.copy()
            plein.paste((0, 0, 0, 0), (0, 0), vide)
            a, b = plein.quantize(191, method=2), rvb.quantize(64, method=0)
            coul, trans = a.getpalette("RGBA")[:4 * 191], b.getpalette("RGB")[:3 * 64]
            coul += [0] * (4 * 191 - len(coul))
            trans += [0] * (3 * 64 - len(trans))
            a, b = self.pil.frombytes("L", im.size, a.tobytes()), self.pil.frombytes("L", im.size, b.tobytes()).point(lambda v: min(255, v + 191))
            a.paste(b, (0, 0), vide)
            q = self.pil.frombytes("P", im.size, a.tobytes())
            q.putpalette([v for k in range(191) for v in coul[4 * k:4 * k + 3]] + trans + [0, 0, 0])
            q.save(f, "PNG", optimize=True, transparency=bytes(coul[4 * k + 3] for k in range(191)) + bytes(65))
        except (TypeError, ValueError, AttributeError):      # Pillow ancien (avant la 9.1)
            f = io.BytesIO()
            im.quantize(256, method=2).save(f, "PNG", optimize=True)
        self.planche_faite = n, (f.getvalue(), col, rang)
        return self.planche_faite[1]

    def moyenne_image(self, ii):
        """Couleur moyenne linéaire (r, v, b) d'une image, pondérée par l'opacité ; None si illisible."""
        if ii in self.moy:
            return self.moy[ii]
        res = None
        if self.pil is not None and ii not in self.plan.img_ko:
            try:
                import io
                import warnings
                d = self.plan.donnees_image(ii)
                if d:
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        im = self.pil.open(io.BytesIO(bytes(d)))
                        try:
                            im.draft("RGB", (32, 32))
                        except Exception:
                            pass
                        box = getattr(getattr(self.pil, "Resampling", self.pil), "BOX")
                        px = list(im.convert("RGBA").resize((8, 8), box).getdata())
                    sa = sum(p[3] for p in px)
                    if sa > 0:
                        res = tuple(sum(LUT_LIN[p[k]] * p[3] for p in px) / sa for k in range(3))
                        self.moyennes += 1
            except Exception:
                res = None
            if res is None:
                self.illisibles += 1
        self.moy[ii] = res
        return res

    def plein(self, m):
        """1.16.4 : matériau BLEND dont l'image est en fait opaque (image avec canal alpha inutile) : ce n'est pas du verre."""
        pbr = m.get("pbrMetallicRoughness", {})
        fac, tex = pbr.get("baseColorFactor", [1, 1, 1, 1]), pbr.get("baseColorTexture")
        if not (isinstance(tex, dict) and isinstance(tex.get("index"), int) and 0 <= tex["index"] < len(self.plan.texs) and isinstance(fac, list) and len(fac) == 4 and fac[3] >= 0.97):
            return False
        return any(self.decoupe(ii)[0] == "plein" for ii in images_de_texture(self.plan.texs[tex["index"]])[:1])

    def materiau(self, mi):
        """(r, v, b, a) en octets, ou None si le matériau est translucide (alphaMode BLEND : verre, effets), omis de la vue d'ensemble."""
        if mi is None or not (0 <= mi < len(self.plan.mats)):
            c = tuple(int(v * 255 + 0.5) for v in OV_GRIS_DEFAUT)
            return c + (255,)
        if mi in self.cache:
            return self.cache[mi]
        m = self.plan.mats[mi]
        res = None
        if m.get("alphaMode") != "BLEND" or self.plein(m):
            pbr = m.get("pbrMetallicRoughness", {})
            fac, tex = pbr.get("baseColorFactor", [1, 1, 1, 1]), pbr.get("baseColorTexture")
            sg = m.get("extensions", {}).get("KHR_materials_pbrSpecularGlossiness")
            if isinstance(sg, dict):
                fac, tex = sg.get("diffuseFactor", [1, 1, 1, 1]), sg.get("diffuseTexture")
            fac = [float(v) for v in fac[:3]] if isinstance(fac, list) and len(fac) >= 3 and all(isinstance(v, (int, float)) for v in fac[:3]) else [1.0, 1.0, 1.0]
            moy = None
            if isinstance(tex, dict) and isinstance(tex.get("index"), int) and 0 <= tex["index"] < len(self.plan.texs):
                if self.pil is None:
                    self.sans_pillow += 1
                else:
                    for ii in images_de_texture(self.plan.texs[tex["index"]]):
                        if 0 <= ii < len(self.plan.glb.g.get("images", [])):
                            moy = self.moyenne_image(ii)
                            break
            if moy is None:
                moy = (1.0, 1.0, 1.0)
            res = tuple(int(min(1.0, max(0.0, moy[k] * fac[k])) * 255 + 0.5) for k in range(3)) + (255,)
        self.cache[mi] = res
        return res

    def image_de(self, mi):
        """1.17.3 : (image, facteur RVB, transformation des UV, jeu d'UV) d'un matériau opaque dont l'image ne bouge pas ; None sinon."""
        if mi is None or not 0 <= mi < len(self.plan.mats) or self.pil is None or self.materiau(mi) is None:
            return None
        m = self.plan.mats[mi]
        pbr = m.get("pbrMetallicRoughness", {})
        fac, tex = pbr.get("baseColorFactor", [1, 1, 1, 1]), pbr.get("baseColorTexture")
        sg = m.get("extensions", {}).get("KHR_materials_pbrSpecularGlossiness")
        if isinstance(sg, dict):
            fac, tex = sg.get("diffuseFactor", [1, 1, 1, 1]), sg.get("diffuseTexture")
        if (m.get("extras") or {}).get("texAnim") or not isinstance(tex, dict) or not isinstance(tex.get("index"), int) or not 0 <= tex["index"] < len(self.plan.texs):
            return None
        ii = next((i for i in images_de_texture(self.plan.texs[tex["index"]]) if 0 <= i < len(self.plan.glb.g.get("images", []))), None)
        if ii is None or ii in self.plan.img_ko:
            return None
        tr = tex.get("extensions", {}).get("KHR_texture_transform", {})
        fac = [float(v) for v in fac[:3]] if isinstance(fac, list) and len(fac) >= 3 and all(isinstance(v, (int, float)) for v in fac[:3]) else [1.0, 1.0, 1.0]
        return ii, fac, (tuple(tr.get("offset", (0, 0))), float(tr.get("rotation", 0)), tuple(tr.get("scale", (1, 1)))), int(tr.get("texCoord", tex.get("texCoord", 0)))

    def choisir_images(self, insts, nb):
        """1.17.3 : les nb images qui comptent le plus dans l'aperçu : surface qu'elles couvrent x contraste. Une image presque unie n'apporte rien de plus que sa couleur."""
        plan, aires, surface, mats = self.plan, {}, collections.defaultdict(float), {}
        if self.pil is None or nb <= 0:
            return
        for it in insts:
            m = plan.monde[it.node]
            det = abs(m[0] * (m[5] * m[10] - m[6] * m[9]) - m[4] * (m[1] * m[10] - m[2] * m[9]) + m[8] * (m[1] * m[6] - m[2] * m[5]))
            for key, pr in plan.mesh_prims[it.mesh]:
                p, mi = plan.prims[key], pr.get("material")
                if p.vide or p.mode != 4 or self.feuillage(mi):
                    continue
                if mi not in mats:
                    mats[mi] = self.image_de(mi)
                im = mats[mi]
                if im is None or f"TEXCOORD_{im[3]}" not in pr.get("attributes", {}):
                    continue
                if key not in aires:
                    idx, imin, _, (xs, ys, zs) = lire_geometrie(plan, key)
                    nt, s = len(idx) // 3, 0.0
                    pas = max(1, -(-nt // 200))      # 200 triangles au plus : une estimation suffit pour classer
                    for t in range(0, nt, pas):
                        a, b, c = idx[3 * t] - imin, idx[3 * t + 1] - imin, idx[3 * t + 2] - imin
                        x1, y1, z1, x2, y2, z2 = xs[b] - xs[a], ys[b] - ys[a], zs[b] - zs[a], xs[c] - xs[a], ys[c] - ys[a], zs[c] - zs[a]
                        s += math.sqrt((y1 * z2 - z1 * y2) ** 2 + (z1 * x2 - x1 * z2) ** 2 + (x1 * y2 - y1 * x2) ** 2)
                    aires[key] = s * pas / 2 if math.isfinite(s) else 0.0
                surface[im[0]] += aires[key] * det ** (2 / 3)
        notes = []                               # (note, image), les meilleures
        for ii, s in sorted(surface.items(), key=lambda x: (-x[1], x[0])):
            if len(notes) >= nb and s * 64 <= notes[nb - 1][0]:
                break                            # même très contrastées, les suivantes couvrent trop peu : inutile de les lire
            px = self.reduite(ii)
            if px is None or self.moyenne_image(ii) is None:
                continue
            lum = [2 * px[k] + 5 * px[k + 1] + px[k + 2] for k in range(0, len(px), 4)]
            moy = sum(lum) / len(lum)
            ecart = math.sqrt(sum((v - moy) ** 2 for v in lum) / len(lum)) / 8
            if ecart >= 2:
                notes.append((s * min(64.0, ecart), ii))
                if len(notes) % 64 == 0 or len(notes) >= nb:
                    notes.sort(key=lambda x: (-x[0], x[1]))
                    del notes[nb:]
        self.couches = {ii: k for k, (_, ii) in enumerate(sorted(notes, key=lambda x: (-x[0], x[1])))}

    def peau(self, key, pr):
        """1.17.3 : (couche, teinte, transformation des UV, jeu d'UV) d'une pièce montrée avec sa vraie image, ou None : couleur unie."""
        mi = pr.get("material")
        if (key, mi) not in self.peaux:
            im = self.image_de(mi) if self.couches else None
            ok = im and im[0] in self.couches and f"TEXCOORD_{im[3]}" in pr.get("attributes", {})
            self.peaux[key, mi] = (self.couches[im[0]], tuple(int(min(1.0, max(0.0, v)) * 255 + 0.5) for v in im[1]) + (255,), im[2], im[3]) if ok else None
        return self.peaux[key, mi]

    def pile(self):
        """1.17.3 : (planche JPEG des images choisies, 32 par rangée ; ligne PNG de leurs couleurs moyennes, pour une page qui ne connaît pas la planche)."""
        if self.pile_faite is None:
            import io
            import warnings
            n, c = len(self.couches), OV_IMAGE
            im, moy = self.pil.new("RGB", (min(n, 32) * c, -(-n // 32) * c)), self.pil.new("RGB", (OV_IMAGES, 1))
            for ii, k in self.couches.items():
                m = [int(255 * (v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055) + 0.5) for v in self.moyenne_image(ii)]
                moy.putpixel((k, 0), tuple(m))
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    q = self.pil.open(io.BytesIO(bytes(self.plan.donnees_image(ii))))
                    q.draft("RGB", (2 * c, 2 * c))
                    q = q.convert("RGBA").resize((c, c), getattr(getattr(self.pil, "Resampling", self.pil), "BOX"))
                fond = self.pil.new("RGBA", (c, c), tuple(m) + (255,))      # zones vides de l'image : couleur moyenne
                fond.alpha_composite(q)
                im.paste(fond.convert("RGB"), (k % 32 * c, k // 32 * c))
            a, b = io.BytesIO(), io.BytesIO()
            im.save(a, "JPEG", quality=80, optimize=True)
            moy.save(b, "PNG")
            self.pile_faite = a.getvalue(), b.getvalue()
        return self.pile_faite

    def reduite(self, ii):
        """1.16.104 : image ramenée à 64 x 64 (octets RGBA), ou None ; les 1 000 dernières restent en mémoire (16 Mo)."""
        if ii in self.reduites:
            self.reduites.move_to_end(ii)
            return self.reduites[ii]
        res = None
        try:
            import io
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                im = self.pil.open(io.BytesIO(bytes(self.plan.donnees_image(ii))))
                im.draft("RGB", (128, 128))
                res = im.convert("RGBA").resize((64, 64), getattr(getattr(self.pil, "Resampling", self.pil), "BOX")).tobytes()
        except Exception:
            pass
        self.reduites[ii] = res
        if len(self.reduites) > 1000:
            self.reduites.popitem(last=False)
        return res

    def piece(self, key, pr):
        """1.16.104 : comme materiau(), mais moyenne de la seule partie de l'image que la pièce montre : une image a souvent de grandes zones noires inutilisées."""
        mi = pr.get("material")
        if (key, mi) in self.pieces:             # la clé d'une primitive ne dit pas sa matière
            return self.pieces[key, mi]
        res = self.materiau(mi)
        if res is not None and self.pil is not None and mi is not None and 0 <= mi < len(self.plan.mats):
            res = self.vue_par(key, pr, self.plan.mats[mi]) or res
        self.pieces[key, mi] = res
        return res

    def vue_par(self, key, pr, m):
        """1.16.104 : couleur de la partie d'image couverte par les UV (400 triangles au plus, 256 points environ, répartis selon leur surface) ; None : garder la moyenne de l'image."""
        pbr = m.get("pbrMetallicRoughness", {})
        fac, tex = pbr.get("baseColorFactor", [1, 1, 1, 1]), pbr.get("baseColorTexture")
        sg = m.get("extensions", {}).get("KHR_materials_pbrSpecularGlossiness")
        if isinstance(sg, dict):
            fac, tex = sg.get("diffuseFactor", [1, 1, 1, 1]), sg.get("diffuseTexture")
        if (m.get("extras") or {}).get("texAnim") or not isinstance(tex, dict) or not isinstance(tex.get("index"), int) or not 0 <= tex["index"] < len(self.plan.texs):
            return None
        ii = next((i for i in images_de_texture(self.plan.texs[tex["index"]]) if 0 <= i < len(self.plan.glb.g.get("images", []))), None)
        if ii is None or self.moyenne_image(ii) is None:
            return None
        px = self.reduite(ii)
        if px is None or all(max(px[k::4]) - min(px[k::4]) < 12 for k in range(3)):      # image unie : rien à gagner
            return None
        tr = tex.get("extensions", {}).get("KHR_texture_transform", {})
        uv = lire_uv(self.plan, pr, int(tr.get("texCoord", tex.get("texCoord", 0))), (tuple(tr.get("offset", (0, 0))), float(tr.get("rotation", 0)), tuple(tr.get("scale", (1, 1)))))
        if uv is None:
            return None
        us, vs = uv
        idx, imin, _, (xs, ys, zs) = lire_geometrie(self.plan, key)
        nt = len(idx) // 3
        tris = []
        for t in range(0, nt, max(1, -(-nt // 400))):
            a, b, c = idx[3 * t] - imin, idx[3 * t + 1] - imin, idx[3 * t + 2] - imin
            x1, y1, z1, x2, y2, z2 = xs[b] - xs[a], ys[b] - ys[a], zs[b] - zs[a], xs[c] - xs[a], ys[c] - ys[a], zs[c] - zs[a]
            s = math.sqrt((y1 * z2 - z1 * y2) ** 2 + (z1 * x2 - x1 * z2) ** 2 + (x1 * y2 - y1 * x2) ** 2)
            if 0 < s < math.inf:
                tris.append((s, a, b, c))
        total = sum(t[0] for t in tris)
        if not 0 < total < math.inf:
            return None
        som, poids = [0.0, 0.0, 0.0], 0.0
        for s, a, b, c in tris:
            m = max(1, round(math.sqrt(256 * s / total)))      # triangle partagé en m x m petits triangles égaux, un point au centre de chacun
            for n in range(m * m):
                i = int(math.sqrt(n))
                j = n - i * i                    # rangée i : 2i + 1 triangles, un sur deux renversé
                h = j % 2
                p, r = (i - j // 2 + (1 - 2 * h) / 3) / m, (j // 2 + (1 + h) / 3) / m
                u, v = us[a] + p * (us[b] - us[a]) + r * (us[c] - us[a]), vs[a] + p * (vs[b] - vs[a]) + r * (vs[c] - vs[a])
                u, v = u if 0 <= u <= 1 else u % 1.0, v if 0 <= v <= 1 else v % 1.0      # 1 reste le bord droit, pas le bord gauche
                o = 4 * (64 * min(63, int(v * 64)) + min(63, int(u * 64)))
                w = s / (m * m) * px[o + 3]
                poids += w
                for k in range(3):
                    som[k] += LUT_LIN[px[o + k]] * w
        if poids <= 0:
            return None
        fac = [float(v) for v in fac[:3]] if isinstance(fac, list) and len(fac) >= 3 and all(isinstance(v, (int, float)) for v in fac[:3]) else [1.0, 1.0, 1.0]
        return tuple(int(min(1.0, max(0.0, som[k] / poids * fac[k])) * 255 + 0.5) for k in range(3)) + (255,)


def lire_geometrie(plan, key):
    """Indices d'origine, plage de lignes et colonnes X, Y, Z des positions d'une primitive : (idx, imin, drapeaux, (xs, ys, zs))."""
    glb = plan.glb
    p = plan.prims[key]
    pa = glb.acc(p.attrs["POSITION"])
    if p.indices is None:
        idx, flags = array.array(U32, range(pa.count)), None
    else:
        idx, mq = array.array(CODE[glb.acc(p.indices).comp]), Marques()
        for bloc in glb.blocs_indices(p.indices):
            mq.ajouter(bloc)
            idx.extend(bloc)
        flags = mq.flags
    n = p.imax - p.imin + 1
    if pa.ncomp < 3 or pa.stride % TAILLE[pa.comp]:
        raise ErreurGlb(_tr("py.glb2tiles.accessor_0_positions_non_gerees", pa.i))
    raw = bytes(glb.rangee(pa, p.imin, n)) + bytes(pa.stride - pa.es)
    arr = array.array(CODE[pa.comp])
    arr.frombytes(raw)
    se = pa.stride // TAILLE[pa.comp]
    cols = [arr[k::se] for k in range(3)]
    if pa.comp != 5126 and pa.norm:
        cols = [[decode_norm(v, pa.comp, True) for v in c] for c in cols]
    if pa.comp == 5126 and not all(math.isfinite(sum(c)) for c in cols):   # 1.15.283 : sommets NaN ou infinis : triangles écartés, sommets posés sur un sommet valable
        mauvais = {i for i, v in enumerate(zip(*cols)) if not math.isfinite(sum(v))}
        q = next((i for i in range(n) if i not in mauvais), None)
        for c in cols:
            v = 0.0 if q is None else c[q]
            for i in mauvais:
                if i < len(c):
                    c[i] = v
        t = idx[:len(idx) // 3 * 3]
        idx = array.array(t.typecode, [i for k in range(0, len(t), 3) if not {t[k] - p.imin, t[k + 1] - p.imin, t[k + 2] - p.imin} & mauvais for i in t[k:k + 3]])
    return idx, p.imin, flags, cols


def regrouper(idx, imin, flags, cols, origine, cell):
    """Regroupement de sommets : un sommet par cellule de côté `cell` (moyenne des sommets de la cellule), triangles dégénérés et doublons
    retirés. cell=None : pas de regroupement (sommets utilisés seulement). Rend (sommets à plat array('f'), triangles à plat list d'indices)."""
    xs, ys, zs = cols
    n = len(xs)
    rows = list(itertools.compress(range(n), flags)) if flags is not None else range(n)
    ux, uy, uz = [xs[r] for r in rows], [ys[r] for r in rows], [zs[r] for r in rows]
    if cell is None:
        cid = list(range(len(ux)))
        nc = len(ux)
        px, py, pz = ux, uy, uz
    else:
        ox, oy, oz = origine
        inv = 1.0 / cell
        M = 4096
        keys = [(int((x - ox) * inv) * M + int((y - oy) * inv)) * M + int((z - oz) * inv) for x, y, z in zip(ux, uy, uz)]
        ids = {}
        cid = [ids.setdefault(k, len(ids)) for k in keys]
        nc = len(ids)
        sx, sy, sz, cnt = [0.0] * nc, [0.0] * nc, [0.0] * nc, [0] * nc
        for c, x, y, z in zip(cid, ux, uy, uz):
            sx[c] += x
            sy[c] += y
            sz[c] += z
            cnt[c] += 1
        px, py, pz = [a / b for a, b in zip(sx, cnt)], [a / b for a, b in zip(sy, cnt)], [a / b for a, b in zip(sz, cnt)]
    rowcid = array.array("i", bytes(4 * n))
    collections.deque(map(rowcid.__setitem__, rows, cid), maxlen=0)
    it = iter([rowcid[i - imin] for i in idx[:len(idx) // 3 * 3]])
    vus, tris = set(), []
    for a, b, c in zip(it, it, it):
        if a == b or b == c or a == c:
            continue
        k = (a, b, c) if a < b and a < c else ((b, c, a) if b < c else (c, a, b))
        if k in vus:
            continue
        vus.add(k)
        tris.append(a)
        tris.append(b)
        tris.append(c)
    # sommets réellement utilisés
    new = {}
    for c in tris:
        if c not in new:
            new[c] = len(new)
    verts = array.array("f")
    for c in new:
        verts.append(px[c])
        verts.append(py[c])
        verts.append(pz[c])
    return verts, [new[c] for c in tris]


def regrouper_uv(idx, imin, cols, origine, cell, uv):
    """1.17.3 : comme regrouper(), en gardant l'image en place : chaque coin d'un triangle reçoit l'UV que son triangle d'origine donne au point où le sommet a été déplacé ;
    un sommet n'est dédoublé que là où l'image change vraiment (arête d'un mur, couture). Rend (sommets, triangles, UV à plat)."""
    xs, ys, zs = cols
    us, vs = uv
    inv, M, (ox, oy, oz) = 1.0 / cell if cell else 0.0, 4096, origine
    ids, som, cid = {}, [], {}
    for r in dict.fromkeys(i - imin for i in idx):
        x, y, z = xs[r], ys[r], zs[r]
        k = (int((x - ox) * inv) * M + int((y - oy) * inv)) * M + int((z - oz) * inv) if cell else (x, y, z)
        c = cid[r] = ids.setdefault(k, len(ids))
        if c == len(som):
            som.append([0.0, 0.0, 0.0, 0])
        s = som[c]
        s[0] += x
        s[1] += y
        s[2] += z
        s[3] += 1
    verts, tris, out, deja, vus = array.array("f"), [], [], {}, set()
    for t in range(0, len(idx) // 3 * 3, 3):
        r = (idx[t] - imin, idx[t + 1] - imin, idx[t + 2] - imin)
        a, b, c = g = (cid[r[0]], cid[r[1]], cid[r[2]])
        if a == b or b == c or a == c:
            continue
        k = (a, b, c) if a < b and a < c else ((b, c, a) if b < c else (c, a, b))
        if k in vus:
            continue
        vus.add(k)
        r0, r1, r2 = r
        x0, y0, z0 = xs[r0], ys[r0], zs[r0]
        x1, y1, z1, x2, y2, z2 = xs[r1] - x0, ys[r1] - y0, zs[r1] - z0, xs[r2] - x0, ys[r2] - y0, zs[r2] - z0
        d11, d12, d22 = x1 * x1 + y1 * y1 + z1 * z1, x1 * x2 + y1 * y2 + z1 * z2, x2 * x2 + y2 * y2 + z2 * z2
        den = d11 * d22 - d12 * d12
        for n in range(3):
            sx, sy, sz, nb = som[g[n]]
            u, v = us[r[n]], vs[r[n]]
            if cell and den > 1e-6 * d11 * d22:
                px, py, pz = sx / nb - x0, sy / nb - y0, sz / nb - z0
                p1, p2 = px * x1 + py * y1 + pz * z1, px * x2 + py * y2 + pz * z2
                s, w = (d22 * p1 - d12 * p2) / den, (d11 * p2 - d12 * p1) / den
                if -1.5 < s < 2.5 and -1.5 < w < 2.5 and -1.5 < 1 - s - w < 2.5:
                    u, v = us[r0] + s * (us[r1] - us[r0]) + w * (us[r2] - us[r0]), vs[r0] + s * (vs[r1] - vs[r0]) + w * (vs[r2] - vs[r0])
            lst = deja.setdefault(g[n], [])
            for q in lst:
                if abs(q[0] - u) < 0.02 and abs(q[1] - v) < 0.02:
                    break
            else:
                q = (u, v, len(verts) // 3)
                lst.append(q)
                verts.extend((sx / nb, sy / nb, sz / nb))
                out += (u, v)
            tris.append(q[2])
    if out:                                      # tours entiers retirés et arrondi : UV petites, bien compressées
        fu, fv = math.floor(min(out[0::2])), math.floor(min(out[1::2]))
        out = [round((v - (fv if k % 2 else fu)) * 512) / 512 for k, v in enumerate(out)]
    return verts, tris, array.array("f", out)


def lire_uv(plan, pr, jeu, tr):
    """1.16.4 : UV (us, vs) de chaque ligne d'une primitive, transformation du matériau comprise ; None sans UV."""
    ai = pr.get("attributes", {}).get(f"TEXCOORD_{jeu}")
    if ai is None:
        return None
    glb = plan.glb
    a = glb.acc(ai)
    if a.ncomp != 2 or a.stride % TAILLE[a.comp]:
        return None
    p = plan.prims[cle_prim(pr)]
    n = p.imax - p.imin + 1
    arr = array.array(CODE[a.comp])
    arr.frombytes(bytes(glb.rangee(a, p.imin, n)) + bytes(a.stride - a.es))
    se = a.stride // TAILLE[a.comp]
    us, vs = [decode_norm(v, a.comp, a.norm) for v in arr[0::se][:n]], [decode_norm(v, a.comp, a.norm) for v in arr[1::se][:n]]
    (ox, oy), rot, (sx, sy) = tr
    if (ox, oy, rot, sx, sy) != (0, 0, 0, 1, 1):
        co, si = math.cos(rot), math.sin(rot)
        us, vs = [ox + co * sx * u + si * sy * v for u, v in zip(us, vs)], [oy - si * sx * u + co * sy * v for u, v in zip(us, vs)]
    for c in (us, vs):                           # 1.16.29 : UV NaN ou infinies dans le modèle : ramenées à 0, pour tous ceux qui les lisent
        if not math.isfinite(sum(c)):
            c[:] = [x if math.isfinite(x) else 0.0 for x in c]
    return us, vs


def couper(poly, axe, lim, sens):
    """Partie d'un polygone convexe où sens * (coordonnée - lim) >= 0."""
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        da, db = sens * (a[axe] - lim), sens * (b[axe] - lim)
        if da >= 0:
            out.append(a)
        if (da > 0 > db) or (da < 0 < db):
            k = da / (da - db)
            out.append(tuple(x + (y - x) * k for x, y in zip(a, b)))
    return out


OV_CARTES_MAX = 3.0          # 1.16.22 : une touffe gardée pour plusieurs n'est jamais agrandie plus que cela


def composantes(lignes, sommet):
    """1.16.22 : numéro de la pièce (rondelle de fleurs, touffe, feuille) de chaque triangle : deux triangles d'une même pièce partagent un sommet (même place, même point de l'image)."""
    par = {}

    def tete(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    nom = [sommet(r) for r in lignes]
    for c in nom:
        par.setdefault(c, c)
    for k in range(0, len(nom), 3):
        a = tete(nom[k])
        for c in nom[k + 1:k + 3]:
            b = tete(c)
            if a != b:
                par[b] = a
    num = {}
    return [num.setdefault(tete(nom[k]), len(num)) for k in range(0, len(nom), 3)]


def en_carre(pts, tris, grande=1e30):
    """1.16.22 : une pièce presque plate et posée droit sur l'image (rondelle, feuille) devient un seul carré : 4 sommets et ses triangles ; None sinon.
    Une pièce ronde de plus de `grande` mètres garde des angles coupés : un angle entier montrerait, en grand, le dessin voisin de l'image. pts : {ligne: (x, y, z, u, v)}."""
    q = list(pts.values())
    n = len(q)
    mo = [sum(w[k] for w in q) / n for k in range(5)]
    d = [[w[k] - mo[k] for k in range(5)] for w in q]
    uu, vv, uv = sum(w[3] * w[3] for w in d), sum(w[4] * w[4] for w in d), sum(w[3] * w[4] for w in d)
    det = uu * vv - uv * uv
    if det <= 1e-6 * uu * vv or det <= 0:
        return None
    A, B = [], []                                # place = moyenne + A * u + B * v, au mieux
    for k in range(3):
        a, b = sum(w[k] * w[3] for w in d), sum(w[k] * w[4] for w in d)
        A.append((a * vv - b * uv) / det)
        B.append((b * uu - a * uv) / det)
    ecart = sum((w[k] - A[k] * w[3] - B[k] * w[4]) ** 2 for w in d for k in range(3))
    if ecart > 0.06 * sum(w[k] * w[k] for w in d for k in range(3)):
        return None
    u0, u1, v0, v1 = min(w[3] for w in d), max(w[3] for w in d), min(w[4] for w in d), max(w[4] for w in d)
    plus = moins = 0.0
    for t in tris:
        a, b, c = (pts[r] for r in t)
        s = ((b[3] - a[3]) * (c[4] - a[4]) - (c[3] - a[3]) * (b[4] - a[4])) / 2
        plus, moins = plus + max(s, 0.0), moins + max(-s, 0.0)
    if max(plus, moins) < 0.55 * (u1 - u0) * (v1 - v0):      # le carré montrerait trop de ce que la pièce ne montre pas
        return None
    tour = (u0, v0), (u1, v0), (u1, v1), (u0, v1)
    if max(plus, moins) < 0.9 * (u1 - u0) * (v1 - v0) and max(max(w[k] for w in q) - min(w[k] for w in q) for k in range(3)) > grande:
        a, b = 0.29 * (u1 - u0), 0.29 * (v1 - v0)
        tour = (u0 + a, v0), (u1 - a, v0), (u1, v0 + b), (u1, v1 - b), (u1 - a, v1), (u0 + a, v1), (u0, v1 - b), (u0, v0 + b)
    som = [tuple(mo[k] + A[k] * u + B[k] * v for k in range(3)) + (mo[3] + u, mo[4] + v) for u, v in tour]
    out = [(0, k, k + 1) for k in range(1, len(tour) - 1)] if plus >= moins else []
    if moins > plus or moins > 0.55 * (u1 - u0) * (v1 - v0):
        out += [(0, k + 1, k) for k in range(1, len(tour) - 1)]
    return som, out


def eclaircir(pieces, cible, lo, hi):
    """1.16.22 : trop de pièces : on en garde une partie, répartie partout, les grandes d'abord ; chacune est agrandie pour couvrir autant. Jamais deux pièces réunies : l'image reste entière."""
    def aire(p):
        t = 0.0
        for a, b, c in ((p[0][i], p[0][j], p[0][k]) for i, j, k in p[1]):
            x, y = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
            t += math.sqrt((x[1] * y[2] - x[2] * y[1]) ** 2 + (x[2] * y[0] - x[0] * y[2]) ** 2 + (x[0] * y[1] - x[1] * y[0]) ** 2) / 2
        return t
    aires = [aire(p) for p in pieces]
    poids = [24 * len(p[0]) + 6 * len(p[1]) for p in pieces]
    total, tout = sum(aires), sum(poids)
    if tout <= cible or total <= 0:
        return pieces
    et = max(hi[k] - lo[k] for k in range(3)) or 1.0

    def rang(p):                                 # ordre qui garde les voisins ensemble : le choix régulier est alors réparti
        c = [min(1023, max(0, int((sum(w[k] for w in p[0]) / len(p[0]) - lo[k]) / et * 1023))) for k in range(3)]
        return sum((c[k] >> b & 1) << (3 * b + k) for b in range(10) for k in range(3))
    utiles, cumul = [], 0.0                      # les miettes (fleur seule au bord d'un massif) partent d'abord : agrandies, elles feraient des taches
    for i in sorted(range(len(pieces)), key=lambda i: -aires[i]):
        if cumul > 0.95 * total:
            break
        utiles.append(i)
        cumul += aires[i]
    total, tout = cumul, sum(poids[i] for i in utiles)
    ordre = sorted(utiles, key=lambda i: (rang(pieces[i]), i))
    n = max(1, min(len(utiles), len(utiles) * cible // tout))
    while True:
        pas, cumul, seuil, gardes = total / n, 0.0, total / n / 2, []
        for i in ordre:
            cumul += aires[i]
            if cumul > seuil:
                gardes.append(i)
                while seuil < cumul:
                    seuil += pas
        if n == 1 or sum(poids[i] for i in gardes) <= cible * 1.05:
            break
        n = max(1, int(n * 0.85))
    ech = total / sum(aires[i] for i in gardes)
    out = []
    for i in gardes:
        som, tris = pieces[i]
        e = min(OV_CARTES_MAX, max(1.0, math.sqrt(min(ech, pas / aires[i]) if aires[i] else 1.0)))
        c = [sum(w[k] for w in som) / len(som) for k in range(3)]
        q = [[c[k] + (w[k] - c[k]) * e for k in range(3)] for w in som]
        for k in range(3):                       # reste dans la boîte de l'objet : une fleur agrandie ne s'enfonce pas dans le sol
            a, b = min(w[k] for w in q), max(w[k] for w in q)
            d = (lo[k] + hi[k] - a - b) / 2 if b - a > hi[k] - lo[k] else max(0.0, lo[k] - a) - max(0.0, b - hi[k])
            for w in q:
                w[k] += d
        out.append(([tuple(w) + tuple(z[3:]) for w, z in zip(q, som)], tris))
    return out


def etager(pieces, lo, hi):
    """1.16.22 : massif plat : ses pièces, devenues toutes plates, se confondraient et scintilleraient ; les plus grandes restent dessous, les autres montent un peu (1 % de la largeur au plus)."""
    d = [hi[k] - lo[k] for k in range(3)]
    k = d.index(min(d))
    if len(pieces) < 2 or d[k] > 0.1 * max(d):
        return pieces
    a, b = [q for q in range(3) if q != k]

    def aire(p):                                 # surface vue de dessus, signée : le signe dit de quel côté le massif se voit
        t = sum((p[0][j][a] - p[0][i][a]) * (p[0][m][b] - p[0][i][b]) - (p[0][m][a] - p[0][i][a]) * (p[0][j][b] - p[0][i][b]) for i, j, m in p[1]) / 2
        return -t if k == 1 else t
    aires = [aire(p) for p in pieces]
    if abs(sum(aires)) < 0.5 * sum(abs(v) for v in aires):
        return pieces
    pas = math.copysign(0.01 * max(d) / (len(pieces) - 1), sum(aires))
    out = list(pieces)
    for n, i in enumerate(sorted(range(len(pieces)), key=lambda i: -abs(aires[i]))):
        out[i] = [tuple(v + pas * n if q == k else v for q, v in enumerate(w)) for w in pieces[i][0]], pieces[i][1]
    return out


def feuillage_simple(plan, key, pr, f, res):
    """1.16.4 : triangles d'un feuillage : (sommets, UV dans la vignette de 0 à 1, indices). Regroupement comme regrouper(), mais deux sommets ne se réunissent que
    s'ils sont aussi voisins dans l'image, et (1.16.22) dans la même pièce : avant, les rondelles d'un massif de fleurs étaient soudées entre elles et l'image s'étirait de l'une à l'autre. Chaque triangle est ramené dans une seule période de l'image ; s'il en couvre plusieurs, l'image y est montrée une fois."""
    uv = lire_uv(plan, pr, f[3], f[2])
    if uv is None:
        return None
    idx, imin, flags, (xs, ys, zs) = lire_geometrie(plan, key)
    p = plan.prims[key]
    us, vs = uv
    et = max(p.hi[k] - p.lo[k] for k in range(3))
    lignes = [i - imin for i in idx[:len(idx) // 3 * 3]]
    fin = 4 if res >= 7 else 2
    if p.tri > (200 if res > OV_RESOLUTION else 60) and et > 0:
        inv = res / et
        case = {r: (int((xs[r] - p.lo[0]) * inv), int((ys[r] - p.lo[1]) * inv), int((zs[r] - p.lo[2]) * inv), math.floor(us[r] * fin), math.floor(vs[r] * fin)) for r in set(lignes)}
        # poids voulu (octets, 24 par sommet et 2 par indice) : celui du regroupement par cases, toutes pièces confondues
        vus = {min(t, t[1:] + t[:1], t[2:] + t[:2]) for t in zip(*[(case[r] for r in lignes)] * 3) if len(set(t)) == 3}
        cible = 24 * len({c for t in vus for c in t}) + 6 * len(vus)
        num = composantes(lignes, lambda r: (round(xs[r], 5), round(ys[r], 5), round(zs[r], 5), round(us[r], 4), round(vs[r], 4)))
        parts = {}
        for k, c in enumerate(num):
            parts.setdefault(c, []).append(tuple(lignes[3 * k:3 * k + 3]))
        pieces = []
        for tris in parts.values():
            pts = {r: (xs[r], ys[r], zs[r], us[r], vs[r]) for t in tris for r in t}
            carre = en_carre(pts, tris, 0.6 * et) if len(tris) > 2 else None
            if carre is None and len(tris) > 2:
                g, ou, somme, vus = {}, {}, [], set()
                for r, w in pts.items():
                    c = ou[r] = g.setdefault(case[r], len(g))
                    if c == len(somme):
                        somme.append([0.0] * 6)
                    for k in range(5):
                        somme[c][k] += w[k]
                    somme[c][5] += 1
                for t in tris:
                    t = tuple(ou[r] for r in t)
                    if len(set(t)) == 3:
                        vus.add(min(t, t[1:] + t[:1], t[2:] + t[:2]))
                carre = [tuple(w[k] / w[5] for k in range(5)) for w in somme], sorted(vus)
            elif carre is None:
                g = {r: k for k, r in enumerate(pts)}
                carre = list(pts.values()), [tuple(g[r] for r in t) for t in tris]
            if carre[1]:
                pieces.append(carre)
        xs, ys, zs, us, vs, lignes = [], [], [], [], [], []
        for som, tris in etager(eclaircir(pieces, max(cible, 900), p.lo, p.hi), p.lo, p.hi):
            n = len(xs)
            for liste, k in ((xs, 0), (ys, 1), (zs, 2), (us, 3), (vs, 4)):
                liste.extend(w[k] for w in som)
            lignes += [n + r for t in tris for r in t]
    sommets, out, verts, uvs, vus = {}, [], array.array("f"), array.array("f"), set()

    def poser(pt, bu, bv, eu, ev):
        c = (round(pt[0], 4), round(pt[1], 4), round(pt[2], 4), round((pt[3] - bu) * eu, 3), round((pt[4] - bv) * ev, 3))
        n = sommets.get(c)
        if n is None:
            n = sommets[c] = len(sommets)
            verts.extend(pt[:3])
            uvs.extend((min(1.0, max(0.0, c[3])), min(1.0, max(0.0, c[4]))))
        return n
    it = iter(lignes)
    for t in zip(it, it, it):
        if t[0] == t[1] or t[1] == t[2] or t[0] == t[2]:
            continue
        k = min(t, t[1:] + t[:1], t[2:] + t[:2])
        if k in vus:
            continue
        vus.add(k)
        poly = [(xs[i], ys[i], zs[i], us[i], vs[i]) for i in t]
        u0, v0 = math.floor(min(q[3] for q in poly) + 2e-2), math.floor(min(q[4] for q in poly) + 2e-2)
        nu, nv = max(1, math.ceil(max(q[3] for q in poly) - u0 - 2e-2)), max(1, math.ceil(max(q[4] for q in poly) - v0 - 2e-2))
        if nu * nv > 16 and len(lignes) <= 180:  # 1.16.22 : grand tapis d'un ou deux triangles : au plus 4 x 4 images, moins étirées qu'une seule
            ku, kv = min(1.0, 4 / nu), min(1.0, 4 / nv)
            poly = [(q[0], q[1], q[2], (q[3] - u0) * ku, (q[4] - v0) * kv) for q in poly]
            u0 = v0 = 0
            nu, nv = min(nu, 4), min(nv, 4)
        if nu * nv == 1 or nu * nv > 16:         # une seule période, ou beaucoup trop : l'image est alors montrée une fois
            out.extend([poser(q, u0, v0, 1.0 / nu, 1.0 / nv) for q in poly])
            continue
        for iu in range(nu):                     # l'image se répète : le triangle est coupé à chaque répétition
            bande = couper(couper(poly, 3, u0 + iu, 1), 3, u0 + iu + 1, -1) if nu > 1 else poly
            for iv in range(nv):
                m = couper(couper(bande, 4, v0 + iv, 1), 4, v0 + iv + 1, -1) if nv > 1 else bande
                ns = [poser(q, u0 + iu, v0 + iv, 1.0, 1.0) for q in m]
                for k in range(1, len(ns) - 1):
                    if len({ns[0], ns[k], ns[k + 1]}) == 3:
                        out.extend((ns[0], ns[k], ns[k + 1]))
    if f[4]:                                     # matériau à deux faces : le dos est écrit aussi, avec la même normale vers le haut (jamais noir par-dessous)
        out += [i for k in range(0, len(out), 3) for i in (out[k], out[k + 2], out[k + 1])]
    return verts, uvs, array.array(U32, out)


class Simplif:
    """Primitives simplifiées, une fois chacune (clé : primitive, résolution), puis réutilisées par toutes les instances."""

    def __init__(self, plan, resolution):
        self.plan, self.res = plan, resolution
        self.cache = {}
        self.lus = 0

    def prim(self, key):
        r = self.cache.get(key)
        if r is not None:
            return r
        p = self.plan.prims[key]
        idx, imin, flags, cols = lire_geometrie(self.plan, key)
        etendue = max(p.hi[k] - p.lo[k] for k in range(3))
        cell = None if p.tri <= 24 or etendue <= 0 else etendue / self.res
        if cell and self.res > OV_RESOLUTION:    # 1.16.4 : grande pièce (sol, falaise, bâtiment d'un seul tenant) : jamais de cellule de plus de 4 m
            cell = min(cell, OV_PAS_TERRAIN)
        verts, tris = regrouper(idx, imin, flags, cols, p.lo, cell)
        self.lus += p.used
        r = (verts, array.array(U32, tris))
        self.cache[key] = r
        return r


    def prim_image(self, key, pr, peau):
        """1.17.3 : (sommets, triangles, Peau) d'une pièce montrée avec son image"""
        k = (key, pr.get("material"), "image")
        r = self.cache.get(k)
        if r is None:
            p = self.plan.prims[key]
            idx, imin, _, cols = lire_geometrie(self.plan, key)
            etendue = max(p.hi[c] - p.lo[c] for c in range(3))
            cell = None if p.tri <= 24 or etendue <= 0 else etendue / self.res
            if cell and self.res > OV_RESOLUTION:
                cell = min(cell, OV_PAS_TERRAIN)
            verts, tris, uv = regrouper_uv(idx, imin, cols, p.lo, cell, lire_uv(self.plan, pr, peau[3], peau[2]))
            self.lus += p.used
            r = self.cache[k] = (verts, array.array(U32, tris), Peau(peau[0], bytes(peau[1]), uv))
        return r


def matrice_pos(m, verts):
    """Positions à plat transformées par la matrice monde m (16 nombres, colonnes)."""
    it = iter(verts)
    out = array.array("f")
    m0, m1, m2, m4, m5, m6, m8, m9, m10, m12, m13, m14 = m[0], m[1], m[2], m[4], m[5], m[6], m[8], m[9], m[10], m[12], m[13], m[14]
    for x, y, z in zip(it, it, it):
        out.append(m0 * x + m4 * y + m8 * z + m12)
        out.append(m1 * x + m5 * y + m9 * z + m13)
        out.append(m2 * x + m6 * y + m10 * z + m14)
    return out


class AccTuile:
    """Géométrie de la vue d'ensemble pour une tuile : primitives de 65 535 sommets au plus (indices 16 bits)."""

    def __init__(self):
        self.morceaux = []        # chacun : [positions array('f'), couleurs bytearray, indices list]
        self.feuilles = []        # 1.16.4 : chacun : [positions, UV, couleurs, indices]
        self.images = []          # 1.17.3 : chacun : [positions, UV de l'image, couches (UV dans la ligne des moyennes), teintes, indices]
        self.tri = 0

    def ajouter_image(self, pos, peau, tris):
        nv = len(pos) // 3
        if not math.isfinite(sum(pos)) or nv > 65535:
            return
        if not self.images or len(self.images[-1][0]) // 3 + nv > 65535:
            self.images.append([array.array("f"), array.array("f"), array.array("H"), bytearray(), array.array(U32)])
        m = self.images[-1]
        base = len(m[0]) // 3
        m[0].extend(pos)
        m[1].extend(peau.uv)
        m[2].extend((int((peau.couche + 0.5) / OV_IMAGES * 65535 + 0.5), 32768) * nv)
        m[3].extend(peau.teinte * nv)
        m[4].extend(base + i for i in tris)

    def ajouter(self, pos, col, tris):
        nv = len(pos) // 3
        if not math.isfinite(sum(pos)):            # 1.15.283 : sommets NaN ou infinis dans le modèle : leurs triangles sont écartés, sinon le navigateur ne lit pas la vue d'ensemble (min NaN)
            bons = [math.isfinite(pos[3 * i] + pos[3 * i + 1] + pos[3 * i + 2]) for i in range(nv)]
            tris = [i for k in range(0, len(tris) - 2, 3) if bons[tris[k]] and bons[tris[k + 1]] and bons[tris[k + 2]] for i in tris[k:k + 3]]
            if not tris:
                return
            p0 = next(i for i in range(nv) if bons[i])
            for i in range(nv):
                if not bons[i]:
                    pos[3 * i:3 * i + 3] = pos[3 * p0:3 * p0 + 3]
        if not self.morceaux or (self.morceaux[-1][0] and len(self.morceaux[-1][0]) // 3 + nv > 65535):
            self.morceaux.append([array.array("f"), bytearray(), array.array(U32)])
        m = self.morceaux[-1]
        base = len(m[0]) // 3
        m[0].extend(pos)
        m[1].extend(col)
        m[2].extend(base + i for i in tris)
        self.tri += len(tris) // 3


def ajouter_feuilles(acc, pos, uvs, col, tris):
    nv = len(pos) // 3
    if not math.isfinite(sum(pos)) or nv > 65535:
        return
    if not acc.feuilles or len(acc.feuilles[-1][0]) // 3 + nv > 65535:
        acc.feuilles.append([array.array("f"), array.array("f"), bytearray(), array.array(U32)])
    m = acc.feuilles[-1]
    base = len(m[0]) // 3
    m[0].extend(pos)
    m[1].extend(uvs)
    m[2].extend(col)
    m[3].extend(base + i for i in tris)


def terrain_vue(plan, tuiles_de, couleurs, pas, acc):
    """Réseau régulier de pas `pas` commun à toutes les pièces du terrain : hauteur et couleur interpolées dans les triangles d'origine, donc
    aucune fente entre pièces (un point du réseau sur un bord commun reçoit la même hauteur des deux côtés). tuiles_de : liste (instance, tuile).
    Les pièces sont lues l'une après l'autre (jamais toutes en mémoire)."""
    if not tuiles_de:
        return 0
    ox = min(it.lo[0] for it, _ in tuiles_de)
    oz = min(it.lo[2] for it, _ in tuiles_de)
    ech = {}                      # (i, j) -> (y, couleur RGBA)
    e = 1e-6
    for it, nom in tuiles_de:
        for key, pr in plan.mesh_prims[it.mesh]:
            p = plan.prims[key]
            if p.vide or p.mode != 4:
                continue
            idx, imin, flags, cols = lire_geometrie(plan, key)
            n = len(cols[0])
            rows = list(itertools.compress(range(n), flags)) if flags is not None else range(n)
            m = plan.monde[it.node]
            xs, ys, zs = cols
            wx = [m[0] * xs[r] + m[4] * ys[r] + m[8] * zs[r] + m[12] for r in rows]
            wy = [m[1] * xs[r] + m[5] * ys[r] + m[9] * zs[r] + m[13] for r in rows]
            wz = [m[2] * xs[r] + m[6] * ys[r] + m[10] * zs[r] + m[14] for r in rows]
            col = couleur_sommets(plan, pr, rows, couleurs)
            ou = array.array("i", [-1]) * n
            collections.deque(map(ou.__setitem__, rows, itertools.count()), maxlen=0)
            t3 = [ou[i - imin] for i in idx[:len(idx) // 3 * 3]]
            for a, b, c in zip(t3[0::3], t3[1::3], t3[2::3]):
                x1, x2, x3, z1, z2, z3 = wx[a], wx[b], wx[c], wz[a], wz[b], wz[c]
                ia, ib = math.ceil((min(x1, x2, x3) - ox) / pas - e), math.floor((max(x1, x2, x3) - ox) / pas + e)
                ja, jb = math.ceil((min(z1, z2, z3) - oz) / pas - e), math.floor((max(z1, z2, z3) - oz) / pas + e)
                if ia > ib or ja > jb:
                    continue
                den = (z2 - z3) * (x1 - x3) + (x3 - x2) * (z1 - z3)
                if abs(den) < 1e-12:
                    continue
                for i in range(ia, ib + 1):
                    px = ox + i * pas
                    for j in range(ja, jb + 1):
                        if (i, j) in ech:
                            continue
                        pz = oz + j * pas
                        l1 = ((z2 - z3) * (px - x3) + (x3 - x2) * (pz - z3)) / den
                        l2 = ((z3 - z1) * (px - x3) + (x1 - x3) * (pz - z3)) / den
                        l3 = 1.0 - l1 - l2
                        if l1 < -e or l2 < -e or l3 < -e:
                            continue
                        ca, cb, cc = col[a], col[b], col[c]
                        ech[(i, j)] = (l1 * wy[a] + l2 * wy[b] + l3 * wy[c],
                                       bytes(int(l1 * ca[k] + l2 * cb[k] + l3 * cc[k] + 0.5) for k in range(4)))
    total = 0
    for it, nom in tuiles_de:
        # cases possédées par la pièce : coin bas dans [min, max[ (intervalle semi-ouvert : jamais deux pièces pour une case, jamais de case sans pièce)
        i0, i1 = math.ceil((it.lo[0] - ox) / pas - e), math.ceil((it.hi[0] - ox) / pas - e)
        j0, j1 = math.ceil((it.lo[2] - oz) / pas - e), math.ceil((it.hi[2] - oz) / pas - e)
        pos, cols, tris, local = array.array("f"), bytearray(), [], {}

        def sommet(i, j):
            v = local.get((i, j))
            if v is None:
                s = ech[(i, j)]
                v = local[(i, j)] = len(local)
                pos.extend((ox + i * pas, s[0], oz + j * pas))
                cols.extend(s[1])
            return v
        for i in range(i0, i1):
            for j in range(j0, j1):
                if (i, j) in ech and (i + 1, j) in ech and (i, j + 1) in ech and (i + 1, j + 1) in ech:
                    v00, v10, v01, v11 = sommet(i, j), sommet(i + 1, j), sommet(i, j + 1), sommet(i + 1, j + 1)
                    tris.extend((v00, v01, v10, v10, v01, v11))
        if tris:
            acc.setdefault(nom, AccTuile()).ajouter(pos, cols, tris)
            total += len(tris) // 3
    return total


def couleur_sommets(plan, pr, rows, couleurs):
    """Couleurs RGBA (octets) des sommets utilisés : COLOR_0 s'il existe (terrain d'oar2glb), sinon la couleur du matériau."""
    ai = pr.get("attributes", {}).get("COLOR_0")
    fond = couleurs.piece(cle_prim(pr), pr) or (200, 200, 200, 255)
    if ai is None:
        return [fond] * len(rows)
    glb = plan.glb
    a = glb.acc(ai)
    if a.ncomp not in (3, 4) or a.stride % TAILLE[a.comp]:
        return [fond] * len(rows)
    p = plan.prims[cle_prim(pr)]
    n = p.imax - p.imin + 1
    arr = array.array(CODE[a.comp])
    arr.frombytes(bytes(glb.rangee(a, p.imin, n)) + bytes(a.stride - a.es))
    se = a.stride // TAILLE[a.comp]
    out = []
    for r in rows:
        v = [decode_norm(arr[r * se + k], a.comp, a.norm) for k in range(3)]
        out.append(tuple(int(min(1.0, max(0.0, c)) * 255 + 0.5) for c in v) + (255,))
    return out


def fusionner(morceaux):
    """Regroupe les morceaux consécutifs tant que le total reste à 65 535 sommets au plus : une primitive (un appel de dessin) par tuile en général."""
    out = []
    for pos, col, idx in morceaux:
        nv = len(pos) // 3
        if out and len(out[-1][0]) // 3 + nv <= 65535:
            base = len(out[-1][0]) // 3
            out[-1][0].extend(pos)
            out[-1][1].extend(col)
            out[-1][2].extend(base + i for i in idx)
        else:
            out.append([array.array("f", pos), bytearray(col), array.array(U32, idx)])
    return out


OV_INSTANCE = 38             # 1.16.23 : octets d'une pose : tuile, forme, place, taille et orientation
OV_FORME = 1200              # octets d'en-tête d'une forme rangée à part


def teinte(c):
    """1.16.104 : couleur à peu près (pas égaux à l'œil), pour reconnaître une même forme malgré un écart de calcul."""
    return c and tuple(int(v ** 0.5 * 2 + 0.5) for v in c[:3])


class Formes:
    """1.16.23 : reconnaît les objets qui ont la même forme, même matière, même recopiés dans le fichier et même à une autre taille : forme(mesh) rend (mesh modèle, tailles, décalages),
    avec sommet = sommet du modèle * taille + décalage sur chaque axe."""

    def __init__(self, plan, couleurs):
        self.plan, self.couleurs, self.vus, self.groupes = plan, couleurs, {}, {}

    def signature(self, m):
        import hashlib
        plan, cles, pts = self.plan, [], []
        ps = [(key, pr) for key, pr in plan.mesh_prims[m] if not plan.prims[key].vide]
        if not ps:
            return None
        lo = [min(plan.prims[key].lo[k] for key, _ in ps) for k in range(3)]
        hi = [max(plan.prims[key].hi[k] for key, _ in ps) for k in range(3)]
        d = [hi[k] - lo[k] for k in range(3)]
        for key, pr in ps:
            p, mi = plan.prims[key], pr.get("material")
            idx, imin, _, cols = lire_geometrie(plan, key)
            f = self.couleurs.feuillage(mi)
            pe = None if f else self.couleurs.peau(key, pr)
            uv = lire_uv(plan, pr, f[3], f[2]) if f else lire_uv(plan, pr, pe[3], pe[2]) if pe else None
            cles.append((p.mode, len(cols[0]), hashlib.sha1((idx if not imin else array.array(U32, (i - imin for i in idx))).tobytes()).digest(), f or (("image", pe[0], teinte(pe[1])) if pe else teinte(self.couleurs.piece(key, pr))),
                         mi if max(d) >= 60 and not pe else None))          # grand sol : coloré d'après son image
            for i in range(0, len(cols[0]), max(1, len(cols[0]) // 40)):
                pts.append([(cols[k][i] - lo[k]) / d[k] if d[k] > 1e-6 else 0.0 for k in range(3)] + ([uv[0][i], uv[1][i]] if uv else []))
        return tuple(cles), pts, lo, d

    def forme(self, m):
        r = self.vus.get(m)
        if r is None:
            r = (m, (1.0, 1.0, 1.0), (0.0, 0.0, 0.0))
            g = self.signature(m)
            if g:
                cles, pts, lo, d = g
                for m0, pts0, lo0, d0 in self.groupes.setdefault(cles, []):
                    if all((a > 1e-6) == (b > 1e-6) for a, b in zip(d, d0)) and all(abs(x - y) < 4e-3 for a, b in zip(pts, pts0) for x, y in zip(a, b)):
                        e = [a / b if b > 1e-6 else 1.0 for a, b in zip(d, d0)]
                        if max(e) > 2 * min(q for q, b in zip(e, d0) if b > 1e-6):      # trop déformé (massif presque plat pris pour un massif bombé) : une forme de plus
                            continue
                        r = (m0, tuple(e), tuple(lo[k] - lo0[k] * e[k] for k in range(3)))
                        break
                else:
                    self.groupes[cles].append((m, pts, lo, d))
            self.vus[m] = r
        return r


def pose(m, e, o):
    """Matrice (colonnes, comme glTF) de « taille e et décalage o, puis matrice m »."""
    return [m[4 * c + k] * e[c] for c in range(3) for k in range(4)] + [sum(m[4 * c + k] * o[c] for c in range(3)) + m[12 + k] for k in range(4)]


def table_poses(poses):
    """Poses (forme, tuile, matrice) en base64 : par pose, forme et tuile (uint16), place (3 float32), échelle (float32), 9 int16 (matrice 3 x 3 divisée par l'échelle)."""
    import base64
    b = bytearray()
    for n, t, m in poses:
        q = [m[4 * c + k] for c in range(3) for k in range(3)]
        e = max(abs(v) for v in q) or 1.0
        b += struct.pack("<HH4f9h", n, t, m[12], m[13], m[14], e, *(int(round(v / e * 32767)) for v in q))
    return base64.b64encode(bytes(b)).decode("ascii")


def ecrire_vue_ensemble(plan, groupes, chemin, tuiles_fichiers, couleurs=None, formes=None, poses=None):
    """Écrit X.overview.glb : un nœud par tuile (nom = fichier de la tuile), un seul matériau (couleurs de sommets). Rend (octets, triangles, nœuds)."""
    parts, bin_len = [], 0
    views, accessors, meshes, nodes = [], [], [], []

    def vue(data, cible, pas=0):
        nonlocal bin_len
        if bin_len % 4:
            parts.append(bytes(4 - bin_len % 4))
            bin_len += 4 - bin_len % 4
        views.append({"buffer": 0, "byteOffset": bin_len, "byteLength": len(data), "target": cible, **({"byteStride": pas} if pas else {})})
        parts.append(bytes(data))
        bin_len += len(data)
        return len(views) - 1
    tri = 0
    formes, poses, tri_formes, noeuds_formes, avec_images = formes or [], poses or [], [], [], False
    cases = couleurs.planche() if couleurs is not None and any(a.feuilles for acc in groupes + [{0: a} for a in formes] for a in acc.values()) else None
    # 1.16.23 : après les tuiles, une forme par nœud (« nom » est alors son accumulateur)
    for nom in list(tuiles_fichiers) + formes:
        if isinstance(nom, str):
            morceaux = fusionner([m for acc in groupes for m in (acc[nom].morceaux if nom in acc else ())])
            feuilles = [m for acc in groupes for m in (acc[nom].feuilles if nom in acc else ()) if m[3]]
            images = [m for acc in groupes for m in (acc[nom].images if nom in acc else ()) if m[4]]
        else:
            morceaux, feuilles, images, avant = fusionner(nom.morceaux), [m for m in nom.feuilles if m[3]], [m for m in nom.images if m[4]], tri
        if not morceaux and not feuilles and not images:
            continue
        prims = []
        for pos, col, idx in morceaux:
            nv = len(pos) // 3
            if not idx:
                continue
            mn = [min(pos[k::3]) for k in range(3)]
            mx = [max(pos[k::3]) for k in range(3)]
            ap = len(accessors)
            accessors.append({"bufferView": vue(pos.tobytes(), 34962), "componentType": 5126, "count": nv, "type": "VEC3", "min": mn, "max": mx})
            accessors.append({"bufferView": vue(col, 34962), "componentType": 5121, "normalized": True, "count": nv, "type": "VEC4"})
            if nv <= 65535:
                ib, comp = array.array("H", idx).tobytes(), 5123
            else:
                ib, comp = array.array(U32, idx).tobytes(), 5125
            accessors.append({"bufferView": vue(ib, 34963), "componentType": comp, "count": len(idx), "type": "SCALAR"})
            prims.append({"attributes": {"POSITION": ap, "COLOR_0": ap + 1}, "indices": ap + 2, "material": 0, "mode": 4})
            tri += len(idx) // 3
        for pos, uvs, col, idx in feuilles:       # 1.16.4 : normales vers le haut : un feuillage n'est pas éclairé facette par facette
            nv = len(pos) // 3
            ap = len(accessors)
            accessors.append({"bufferView": vue(pos.tobytes(), 34962), "componentType": 5126, "count": nv, "type": "VEC3", "min": [min(pos[k::3]) for k in range(3)],
                              "max": [max(pos[k::3]) for k in range(3)]})
            accessors.append({"bufferView": vue(b"\0\x7f\0\0" * nv, 34962, 4), "componentType": 5120, "normalized": True, "count": nv, "type": "VEC3"})
            accessors.append({"bufferView": vue(col, 34962), "componentType": 5121, "normalized": True, "count": nv, "type": "VEC4"})
            accessors.append({"bufferView": vue(array.array("H", (int(v * 65535 + 0.5) for v in uvs)).tobytes(), 34962), "componentType": 5123, "normalized": True, "count": nv, "type": "VEC2"})
            accessors.append({"bufferView": vue(array.array("H", idx).tobytes(), 34963), "componentType": 5123, "count": len(idx), "type": "SCALAR"})
            prims.append({"attributes": {"POSITION": ap, "NORMAL": ap + 1, "COLOR_0": ap + 2, "TEXCOORD_0": ap + 3}, "indices": ap + 4, "material": 1, "mode": 4})
            tri += len(idx) // 3
        for pos, uvs, couches, col, idx in images:      # 1.17.3 : sans normales, comme les couleurs unies : ombrage plat
            nv, ap = len(pos) // 3, len(accessors)
            accessors.append({"bufferView": vue(pos.tobytes(), 34962), "componentType": 5126, "count": nv, "type": "VEC3", "min": [min(pos[k::3]) for k in range(3)],
                              "max": [max(pos[k::3]) for k in range(3)]})
            accessors.append({"bufferView": vue(col, 34962), "componentType": 5121, "normalized": True, "count": nv, "type": "VEC4"})
            accessors.append({"bufferView": vue(couches.tobytes(), 34962), "componentType": 5123, "normalized": True, "count": nv, "type": "VEC2"})
            accessors.append({"bufferView": vue(uvs.tobytes(), 34962), "componentType": 5126, "count": nv, "type": "VEC2"})
            accessors.append({"bufferView": vue(array.array("H", idx).tobytes(), 34963), "componentType": 5123, "count": len(idx), "type": "SCALAR"})
            prims.append({"attributes": {"POSITION": ap, "COLOR_0": ap + 1, "TEXCOORD_0": ap + 2, "TEXCOORD_1": ap + 3}, "indices": ap + 4, "material": 2 if cases else 1, "mode": 4})
            tri += len(idx) // 3
            avec_images = True
        if not prims:
            continue
        if not isinstance(nom, str):
            n = len(noeuds_formes)
            meshes.append({"name": "f%d" % n, "primitives": prims})
            noeuds_formes.append({"name": "f%d" % n, "mesh": len(meshes) - 1})
            tri_formes.append(tri - avant)
            tri = avant
            continue
        meshes.append({"name": "vue:" + nom, "primitives": prims})
        nodes.append({"name": nom, "mesh": len(meshes) - 1, "extras": {"tile": nom}})
    haut = list(range(len(nodes)))
    if noeuds_formes:                            # réduites à un point : une page d'avant la 1.16.23, qui ne sait pas les poser, ne montre rien de faux
        tri += sum(tri_formes[n] for n, _, _ in poses)
        haut.append(len(nodes))
        nodes.append({"name": "web3d-formes", "scale": [1e-6] * 3, "children": [len(nodes) + 1 + n for n in range(len(noeuds_formes))],
                      "extras": {"formes": 1, "tuiles": list(tuiles_fichiers), "poses": table_poses(poses)}})
        nodes += noeuds_formes
    js = {"asset": {"version": "2.0", "generator": f"glb2tiles {VERSION} (vue d'ensemble)"}, "scene": 0,
          "scenes": [{"nodes": haut}], "nodes": nodes, "meshes": meshes, "accessors": accessors, "bufferViews": views,
          "materials": [{"name": "vue-ensemble", "doubleSided": True,
                         "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0, "roughnessFactor": 1}}]}
    if cases:
        views.append({"buffer": 0, "byteOffset": (bin_len + 3) & ~3, "byteLength": len(cases[0])})
        parts.append(bytes(-bin_len % 4) + cases[0])
        bin_len = ((bin_len + 3) & ~3) + len(cases[0])
        js["extensionsUsed"] = js["extensionsRequired"] = ["KHR_mesh_quantization"]      # normales sur 3 octets
        js["images"] = [{"bufferView": len(views) - 1, "mimeType": "image/png", "name": "feuillages"}]
        js["samplers"] = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}]
        js["textures"] = [{"source": 0, "sampler": 0}]
        js["materials"].append({"name": "vue-feuillages", "alphaMode": "MASK", "alphaCutoff": 0.35,
                                "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0, "roughnessFactor": 1}})
    if avec_images:
        # 1.17.3 : la page découpe la planche (image « émissive », éteinte) en une pile et la lit avec TEXCOORD_1 et le numéro de couche ; une page plus ancienne
        # ne voit que la ligne des moyennes, lue avec TEXCOORD_0 : la couleur unie de chaque pièce. Aucune image ne demande TEXCOORD_1 (elle le perd sur les formes répétées) : gltfpack -kv le garde
        k = len(js.setdefault("images", []))
        for d, mime, nom in zip(couleurs.pile(), ("image/jpeg", "image/png"), ("apercu", "moyennes")):
            views.append({"buffer": 0, "byteOffset": (bin_len + 3) & ~3, "byteLength": len(d)})
            parts.append(bytes(-bin_len % 4) + d)
            bin_len = ((bin_len + 3) & ~3) + len(d)
            js["images"].append({"bufferView": len(views) - 1, "mimeType": mime, "name": nom})
        js.setdefault("samplers", []).append({"magFilter": 9728, "minFilter": 9728, "wrapS": 33071, "wrapT": 33071})
        js.setdefault("textures", []).extend({"source": k + i, "sampler": len(js["samplers"]) - 1} for i in range(2))
        js["materials"].append({"name": "vue-images", "doubleSided": True, "extras": {"images": len(couleurs.couches), "size": OV_IMAGE, "columns": 32, "row": OV_IMAGES},
                                "emissiveFactor": [0, 0, 0], "emissiveTexture": {"index": k},
                                "pbrMetallicRoughness": {"baseColorTexture": {"index": k + 1}, "metallicFactor": 0, "roughnessFactor": 1}})
    if getattr(plan, "copyright", ""):
        js["asset"]["copyright"] = plan.copyright
    if getattr(plan, "marques", None):
        js["asset"]["extras"] = dict(plan.marques)
    total_bin = (bin_len + 3) & ~3
    js["buffers"] = [{"byteLength": total_bin}]
    if not nodes:
        for k in ("meshes", "accessors", "bufferViews", "buffers"):
            js.pop(k)
    jb = json.dumps(js, separators=(",", ":")).encode("utf-8")
    jb += b" " * (-len(jb) % 4)
    total = 12 + 8 + len(jb) + (8 + total_bin if nodes else 0)
    if total > LIMITE_GLB:
        raise ErreurGlb(_tr("py.glb2tiles.la_vue_d_ensemble_depasse_la"))
    tmp = str(chemin) + ".tmp"
    with open(tmp, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total))
        f.write(struct.pack("<II", len(jb), 0x4E4F534A))
        f.write(jb)
        if nodes:
            f.write(struct.pack("<II", total_bin, 0x004E4942))
            for part in parts:
                f.write(part)
            f.write(bytes(total_bin - bin_len))
    os.replace(tmp, chemin)
    return total, tri, len({t["name"] for t in nodes if "extras" in t and "tile" in t["extras"]} | {tuiles_fichiers[t] for _, t, _ in poses})


def instances_de(plan, tuile):
    """(instances, terrain) d'une tuile : toutes les instances de ses unités, séparées selon que la racine est du terrain (extras.terrain)."""
    objets, terrain, vus = [], [], set()
    for u in tuile.units:
        lst = u.racine.insts if u.entier else [i for i in u.racine.insts if i.node == u.node]
        for it in lst:
            if it.node in vus:
                continue
            vus.add(it.node)
            (terrain if plan.est_terrain(u.racine) else objets).append(it)
    return objets, terrain


def vue_ensemble(plan, tuiles, noms, OP, chemin):
    """Construit et écrit la vue d'ensemble. noms : fichier de chaque tuile (même ordre que `tuiles`). Rend le dictionnaire du rapport."""
    t0 = time.time()
    log(_tr("py.glb2tiles.vue_d_ensemble_budget_0_g", OP.budget_mo, fmt(OP.budget_tri), OP.seuil, OP.resolution, OP.pas_terrain))
    couleurs = Couleurs(plan)
    fm = Formes(plan, couleurs)
    omis = {"petits": 0, "squelette": 0, "translucides": 0, "budget": 0}
    tp, cand = [], []             # pièces de terrain (instance, tuile) ; objets candidats (étendue, instance, tuile)
    for t, nom in zip(tuiles, noms):
        objets, terrain = instances_de(plan, t)
        tp += [(it, nom) for it in terrain]
        for it in objets:
            if isinstance(plan.nodes[it.node].get("skin"), int):
                omis["squelette"] += 1
                continue
            cand.append((max(it.hi[k] - it.lo[k] for k in range(3)), it, nom))
    couleurs.choisir_images([c[1] for c in cand if c[0] >= OP.seuil], OP.images)      # 1.17.3
    # terrain : au plus la moitié des budgets ; sinon le pas du réseau grossit (x 1,5) jusqu'à ce qu'il tienne
    pas = OP.pas_terrain
    while True:
        acc_t = {}
        tri_terrain = terrain_vue(plan, tp, couleurs, pas, acc_t) if tp else 0
        oct_terrain = sum(len(p) * 4 + len(c) + len(ix) * 2 for a in acc_t.values() for p, c, ix in a.morceaux)
        if not tp or (tri_terrain <= OP.budget_tri / 2 and oct_terrain <= OP.budget / 2) or pas > 4096:
            break
        pas *= 1.5
        log(_tr("py.glb2tiles.vue_d_ensemble_terrain_trop_lourd", pas))
    log(_tr("py.glb2tiles.vue_d_ensemble_terrain_0_piece", len(tp), fmt(tri_terrain), pas))
    res, fres_i = OP.resolution, 0
    # 1.16.4 : réglages d'origine (3 m, 10 cellules) : d'abord plus fin, gardé si toute la région tient alors dans OV_AISE_MO ; sinon les réglages demandés
    essais = [e for e in OV_FINS if (OP.seuil, OP.resolution) == (OV_SEUIL, OV_RESOLUTION)]
    while True:
        fin = essais.pop(0) if essais else None
        seuil, res = fin or (OP.seuil, res if fin is None and res < OP.resolution else OP.resolution)
        base = sorted((c for c in cand if c[0] >= seuil), key=lambda c: -c[0])
        omis["petits"] = len(cand) - len(base)
        simp = Simplif(plan, res)
        fres = fres_i or res
        mod = lambda c: fm.forme(c[1].mesh)[0]       # 1.16.23 : tout se compte et se simplifie par forme, plus par mesh
        meshes = sorted({mod(c) for c in base})
        pg = Progres("vue d'ensemble : primitives", len(meshes))
        semblables = collections.Counter(fm.forme(m)[0] for m in {c[1].mesh for c in base})
        combien = collections.Counter(mod(c) for c in base)
        cumul, plafond = 0, min(OP.budget_tri, OV_AISE_TRI) - tri_terrain
        cumul_oct, plafond_oct = 0, min(OP.budget, OV_AISE_MO * MO) - oct_terrain
        info, transl = {}, 0       # mesh -> (parties (sommets, triangles, couleur), triangles, sommets)
        for n, m in enumerate(meshes):
            parts, tri, nv, oc = [], 0, 0, 0
            for key, pr in plan.mesh_prims[m]:
                p = plan.prims[key]
                if p.vide or p.mode != 4:
                    continue
                f = couleurs.feuillage(pr.get("material"))
                fs = feuillage_simple(plan, key, pr, f, fres) if f else None
                if fs:
                    if len(fs[2]):
                        parts.append((fs[0], fs[2], f[1], fs[1], f[0]))
                        tri += len(fs[2]) // 3
                        nv += len(fs[0]) // 3
                        oc += len(fs[0]) // 3 * 20
                    continue
                pe = couleurs.peau(key, pr)
                if pe:
                    q = simp.prim_image(key, pr, pe)
                    if len(q[1]):
                        parts.append(q)
                        tri += len(q[1]) // 3
                        nv += len(q[0]) // 3
                    continue
                col = couleurs.piece(key, pr)
                if col is None:
                    transl += semblables[m]
                    continue
                v, tr = simp.prim(key)
                if len(tr):
                    if res > OV_RESOLUTION and max(p.hi[k] - p.lo[k] for k in range(3)) >= 60:
                        col = couleurs.par_sommet(key, pr, v, col)
                    parts.append((v, tr, col))
                    tri += len(tr) // 3
                    nv += len(v) // 3
            info[m] = (parts, tri, nv, oc)
            pg.avance(n + 1)
            cumul += tri * combien.get(m, 0)
            po = sum(octets_part(q) for q in parts)
            cumul_oct += min(po * combien[m], po + 2 * OV_FORME + combien[m] * OV_INSTANCE) * 0.8
            if (cumul > plafond or cumul_oct > plafond_oct) and fin:
                break                            # déjà trop pour ce niveau de finesse : inutile de lire le reste
        if fin and (cumul > plafond or cumul_oct > plafond_oct):
            continue
        omis["translucides"] = transl
        # les plus grands d'abord, tant que le budget le permet : le seuil effectif est l'étendue du dernier objet gardé
        # 1.16.4 : les feuillages (part[3:]) sont servis à part, sinon quelques grands arbres prennent la place de tous les bâtiments
        lim_tri, lim_oct = (min(OP.budget_tri, OV_AISE_TRI), min(OP.budget, OV_AISE_MO * MO)) if fin else (OP.budget_tri, OP.budget)
        lim_tri, lim_oct = max(0, lim_tri - tri_terrain), max(0, lim_oct - oct_terrain - 1800 * len(noms))      # 1.16.23 : en-tête de chaque tuile compté, sinon les plus petits objets partaient à la fin
        if couleurs.cases:
            lim_oct = max(0, lim_oct - len(couleurs.planche()[0]))
        if couleurs.couches:
            lim_oct = max(0, lim_oct - len(couleurs.pile()[0]))
        choisis, tri_tot, oct_tot, coupes = {}, 0, 0, []
        a_moi = lambda c, f: [q for q in info[mod(c)][0] if (len(q) > 3) == f]
        octets = lambda parts, f: sum(octets_part(q) for q in parts)
        apart = {(m, f) for m in meshes for f in (True, False) if combien[m] > 1 and (combien[m] - 1) * octets([q for q in info[m][0] if (len(q) > 3) == f], f) > 2 * OV_FORME + combien[m] * OV_INSTANCE}
        ranges = set()                           # formes déjà comptées
        reste = {f: [c for c in base if a_moi(c, f)] for f in (True, False)}
        for feuilles, part in ((True, 1.0 if fin else OV_PART_FEUILLES), (False, 1.0), (True, 1.0)):      # les feuillages reprennent ensuite ce que les autres laissent
            lst = reste[feuilles]
            for n0, c in enumerate(lst):
                parts = a_moi(c, feuilles)
                tri, ob, cle = sum(len(q[1]) // 3 for q in parts), octets(parts, feuilles), (mod(c), feuilles)
                if cle in apart:
                    ob = OV_INSTANCE * 4 // 3 + (0 if cle in ranges else ob + OV_FORME)
                if tri_tot + tri > lim_tri * part or oct_tot + ob > lim_oct * part:
                    break
                choisis.setdefault(id(c), (c, []))[1].append((cle, parts))
                if cle in apart:
                    ranges.add(cle)
                tri_tot += tri
                oct_tot += ob
            else:
                n0 = len(lst)
            reste[feuilles] = lst[n0:]
        coupes = reste[True] + reste[False]
        gardes = sorted(choisis.values(), key=lambda g: -g[0][0])
        if not fin and fres > 4 and reste[True]:
            fres_i = max(4, int(fres * 0.7))      # une forêt : tous les arbres, moins finement, plutôt qu'un tiers des arbres
            continue
        if fin and coupes:                       # trop de choses pour ce niveau de finesse : le suivant, puis les réglages d'origine
            continue
        limite = max((c[0] for c in coupes if any(len(q) == 3 for q in info[mod(c)][0])), default=0.0)
        if limite > OP.seuil_max and res > 3:
            res = max(3, int(res * 0.7))
            log(_tr("py.glb2tiles.vue_d_ensemble_budget_atteint_avant", limite, res))
            continue
        break

    def assembler(liste):
        acc, formes, num, poses, rang = {}, [], {}, [], {n: k for k, n in enumerate(noms)}
        lot = []
        for (e, it, nom), groupes in liste:
            _, taille, dec = fm.forme(it.mesh)
            m = pose(plan.monde[it.node], taille, dec)
            for cle, parts in groupes:
                if cle in apart and len(noms) < 65536 and (cle in num or len(num) < 65535):
                    if cle not in num:
                        num[cle] = len(formes)
                        formes.append(AccTuile())
                        lot.append((formes[-1], [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], parts))
                    poses.append((num[cle], rang[nom], m))
                else:
                    lot.append((acc.setdefault(nom, AccTuile()), m, parts))
        for a, m, parts in lot:
            for part in parts:
                v, tr, col = part[:3]
                if isinstance(col, Peau):
                    a.ajouter_image(matrice_pos(m, v), col, tr)
                    continue
                if len(part) == 3:
                    a.ajouter(matrice_pos(m, v), col if len(col) > 4 else bytes(col) * (len(v) // 3), list(tr))
                    continue
                uv = array.array("f", part[3])
                cu, cv, n = part[4] % ncol, part[4] // ncol, float(OV_VIGNETTE + 2 * OV_MARGE)
                for k in range(0, len(uv), 2):
                    uv[k] = (cu + (OV_MARGE + uv[k] * OV_VIGNETTE) / n) / ncol
                    uv[k + 1] = (cv + (OV_MARGE + uv[k + 1] * OV_VIGNETTE) / n) / nrang
                ajouter_feuilles(a, matrice_pos(m, v), uv, bytes(col) * (len(v) // 3), tr)
        return acc, formes, poses
    ncol, nrang = couleurs.planche()[1:] if couleurs.cases else (1, 1)
    acc_o, formes, poses = assembler(gardes)
    total, tri, nn = ecrire_vue_ensemble(plan, [acc_t, acc_o], chemin, noms, couleurs, formes, poses)
    while total > OP.budget and gardes:            # poids réel au-dessus du budget (estimation trop optimiste) : on retire les plus petits
        gardes = gardes[:len(gardes) - max(1, len(gardes) // 10)]
        acc_o, formes, poses = assembler(gardes)
        total, tri, nn = ecrire_vue_ensemble(plan, [acc_t, acc_o], chemin, noms, couleurs, formes, poses)
    omis["budget"] = len(base) - len(gardes) - sum(1 for c in base if not info[mod(c)][0])
    seuil_eff = min((g[0][0] for g in gardes), default=OP.seuil)
    log(_tr("py.glb2tiles.vue_d_ensemble_0_1f_mo", total / MO, fmt(tri), len(gardes), len(cand), nn, time.time() - t0))
    return {"file": chemin.name, "generator": f"glb2tiles {VERSION}", "bytes": total, "triangles": tri, "terrainTriangles": tri_terrain, "objects": len(gardes), "candidates": len(cand),
            "omitted": {"small": omis["petits"], "skinned": omis["squelette"], "translucentPrimitives": omis["translucides"], "budget": omis["budget"]},
            "effectiveMinExtent": round(seuil_eff, 2), "resolution": res, "effectiveTerrainStep": round(pas, 3), "seconds": round(time.time() - t0, 1),
            "foliage": {"images": len(couleurs.cases), "resolution": fres if couleurs.cases else 0},      # 1.16.4
            "images": {"count": len(couleurs.couches), "size": OV_IMAGE if couleurs.couches else 0, "bytes": len(couleurs.pile()[0]) if couleurs.couches else 0},      # 1.17.3
            "shapes": {"count": len(formes), "instances": len(poses)},      # 1.16.23
            "colors": {"textureAverages": couleurs.moyennes, "unreadable": couleurs.illisibles, "withoutPillow": couleurs.sans_pillow,
                       "pillow": couleurs.pil is not None},
            "params": OP.dict()}


def ecrire_tout(glb, plan, tuiles, sortie, nom):
    """Écrit les tuiles ; ensuite seulement, supprime les T_*.glb d'une exécution précédente qui ne figurent plus dans le nouvel index.
    Rend (fiches, dossier, nombre de fichiers supprimés)."""
    dossier = Path(sortie) / f"{nom}.tiles"
    dossier.mkdir(parents=True, exist_ok=True)
    fiches = []
    pg = Progres("tuiles", len(tuiles))
    for n, t in enumerate(tuiles):
        f = ecrire_tuile(plan, t, dossier / f"{t.nom}.glb")
        f["file"] = f"{nom}.tiles/{t.nom}.glb"
        fiches.append(f)
        pg.avance(n + 1)
    nouveaux = {Path(f["file"]).name for f in fiches}
    supprimes = 0
    for ancien in dossier.glob("T_*_*_*.glb"):
        if ancien.name not in nouveaux:
            ancien.unlink()
            supprimes += 1
    return fiches, dossier, supprimes


def lignes_taille_instances(plan):
    """Répartition des instances par étendue (plus grande dimension) : aide à choisir --ov-threshold de la vue d'ensemble."""
    out = [_tr("py.glb2tiles.etendue_des_instances_plus_grande_dimension")]
    tot_i, tot_t = len(plan.insts), sum(i.tri for i in plan.insts)
    for sv in (1, 2, 3, 4, 8, 16, 32, 64):
        n = t = 0
        for i in plan.insts:
            if max(i.hi[k] - i.lo[k] for k in range(3)) >= sv:
                n += 1
                t += i.tri
        out.append(f"  - au moins {sv} m : {fmt(n)} instances ({100 * n / max(1, tot_i):.0f} %), {fmt(t)} triangles ({100 * t / max(1, tot_t):.0f} %)")
    return out


# v43 : anciens noms d'options (avant la v43), toujours acceptés : remplacés avant la lecture de la ligne de commande
OLD_OPTIONS = {"--budget-tri": "--budget-triangles", "--entier-poids": "--whole-weight", "--entier-etendue": "--whole-extent", "--seuil": "--threshold",
               "--seuil-tri": "--threshold-triangles", "--aberrant": "--outlier", "--bloc": "--block", "--exclure": "--exclude",
               "--exclure-max-tri": "--exclude-max-triangles", "--exclure-max-meshes": "--exclude-max-meshes", "--sans-references": "--no-refs",
               "--sans-vue-ensemble": "--no-overview", "--vue-ensemble-seule": "--overview-only", "--ov-budget-tri": "--ov-budget-triangles",
               "--ov-seuil": "--ov-threshold", "--ov-seuil-max": "--ov-threshold-max", "--ov-terrain-pas": "--ov-terrain-step", "--forcer": "--force",
               "--sortie": "--output"}


def old_options(argv):
    """Remplace les anciens noms d'options par les nouveaux (« --nom=valeur » compris)."""
    out = []
    for x in argv:
        k, eq, v = str(x).partition("=")
        out.append(OLD_OPTIONS.get(k, k) + eq + v if k.startswith("--") else x)
    return out


def main(argv=None, log_path=None):
    global LOG_PATH
    LOG_PATH = log_path
    ap = argparse.ArgumentParser(description=_tr("py.glb2tiles.desc", VERSION), epilog=_tr("py.glb2tiles.epilog"), formatter_class=argparse.RawDescriptionHelpFormatter, add_help=False)
    i18n_add_common(ap)
    ap.add_argument("glb", nargs="?", help=_tr("py.glb2tiles.glb_d_entree"))
    ap.add_argument("--version", action="version", version=f"glb2tiles {version_tag()}", help=_tr("py.common.version"))
    ap.add_argument("--analyse", action="store_true", help=_tr("py.glb2tiles.lecture_seule_mesures_decoupage_prevu_recomm"))
    ap.add_argument("--budget", type=float, default=32.0, help=_tr("py.glb2tiles.mo_par_tuile_defaut_32"))
    ap.add_argument("--budget-triangles", metavar="BUDGET_TRIANGLES", dest="budget_tri", type=int, default=1500000, help=_tr("py.glb2tiles.triangles_par_tuile_defaut_1500000"))
    ap.add_argument("--min", metavar="MIN", type=float, default=16.0, dest="cote_min", help=_tr("py.glb2tiles.cote_minimal_d_une_cellule_en"))
    ap.add_argument("--whole-weight", metavar="WHOLE_WEIGHT", dest="entier_poids", type=float, default=16.0, help=_tr("py.glb2tiles.mo_un_objet_racine_plus_leger"))
    ap.add_argument("--whole-extent", metavar="WHOLE_EXTENT", dest="entier_etendue", type=float, default=256.0, help=_tr("py.glb2tiles.m_etendue_maximale_d_un_objet"))
    ap.add_argument("--threshold", metavar="THRESHOLD", dest="seuil", type=float, default=None, help=_tr("py.glb2tiles.mo_sous_ce_poids_et_sous"))
    ap.add_argument("--threshold-triangles", metavar="THRESHOLD_TRIANGLES", dest="seuil_tri", type=int, default=SEUIL_TRI, help=_tr("py.glb2tiles.triangles_pour_la_recommandation_pas_de"))
    ap.add_argument("--outlier", metavar="OUTLIER", dest="aberrant", type=float, default=1000.0, help=_tr("py.glb2tiles.m_distance_ou_etendue_au_dela"))
    ap.add_argument("--block", metavar="BLOCK", dest="bloc", type=float, default=256.0, help=_tr("py.glb2tiles.cote_des_blocs_de_la_section"))
    ap.add_argument("--exclude", dest="exclure", action="append", default=[], metavar="REGEX",
                    help=_tr("py.glb2tiles.retire_du_decoupage_les_objets_racine"))
    ap.add_argument("--exclude-max-triangles", metavar="EXCLUDE_MAX_TRIANGLES", dest="exclure_max_tri", type=int, default=24, help=_tr("py.glb2tiles.avec_exclure_triangles_au_plus_dans"))
    ap.add_argument("--exclude-max-meshes", metavar="EXCLUDE_MAX_MESHES", dest="exclure_max_meshes", type=int, default=1, help=_tr("py.glb2tiles.avec_exclure_meshes_au_plus_dans"))
    ap.add_argument("--copyright", metavar="TEXT", default="", help=_tr("py.glb2tiles.help.copyright"))   # 1.14.8 : asset.copyright de chaque tuile et de la vue d'ensemble
    ap.add_argument("--no-refs", dest="sans_references", action="store_true", help=_tr("py.glb2tiles.ne_pas_ecrire_extras_ref_extras"))
    ap.add_argument("--no-overview", dest="sans_vue_ensemble", action="store_true", help=_tr("py.glb2tiles.ne_pas_ecrire_x_overview_glb"))
    ap.add_argument("--overview-only", dest="vue_ensemble_seule", action="store_true", help=_tr("py.glb2tiles.n_ecrire_que_x_overview_glb"))
    ap.add_argument("--ov-budget", type=float, default=OV_BUDGET_MO, help=_tr("py.glb2tiles.mo_poids_maximal_de_la_vue"))
    ap.add_argument("--ov-budget-triangles", metavar="OV_BUDGET_TRIANGLES", dest="ov_budget_tri", type=int, default=OV_BUDGET_TRI, help=_tr("py.glb2tiles.triangles_de_la_vue_d_ensemble"))
    ap.add_argument("--ov-threshold", metavar="OV_THRESHOLD", dest="ov_seuil", type=float, default=OV_SEUIL, help=_tr("py.glb2tiles.m_les_objets_dont_la_plus"))
    ap.add_argument("--ov-threshold-max", metavar="OV_THRESHOLD_MAX", dest="ov_seuil_max", type=float, default=OV_SEUIL_MAX, help=_tr("py.glb2tiles.m_si_le_budget_oblige_a"))
    ap.add_argument("--ov-resolution", type=int, default=OV_RESOLUTION, help=_tr("py.glb2tiles.cellules_sur_la_plus_grande_dimension"))
    ap.add_argument("--ov-terrain-step", metavar="OV_TERRAIN_STEP", dest="ov_terrain_pas", type=float, default=OV_PAS_TERRAIN, help=_tr("py.glb2tiles.m_pas_du_reseau_du_terrain"))
    ap.add_argument("--ov-images", metavar="OV_IMAGES", dest="ov_images", type=int, default=OV_IMAGES, help=_tr("py.glb2tiles.ov_images"))   # 1.17.3
    ap.add_argument("--force", dest="forcer", action="store_true", help=_tr("py.glb2tiles.decouper_meme_si_la_recommandation_est"))
    ap.add_argument("--output", metavar="OUTPUT", dest="sortie", help=_tr("py.glb2tiles.dossier_de_sortie_defaut_a_cote"))
    ap.add_argument("--compress", action="store_true", help=_tr("py.glb2tiles.compress_aide"))
    ap.add_argument("--compress-site", metavar="SITE", dest="compress_site", help=_tr("py.glb2tiles.site_aide"))   # 1.15.281
    ap.add_argument("--overview-site", metavar="SITE", dest="apercu_site", help=_tr("py.glb2tiles.apercu_aide"))   # 1.17.2
    ap.add_argument("--only", metavar="REGEX", help=_tr("py.glb2tiles.site_only"))
    ap.add_argument("--dry-run", dest="dry_run", action="store_true", help=_tr("py.glb2tiles.site_dry"))
    ap.add_argument("--nopause", action="store_true", help=_tr("py.glb2tiles.ne_pas_attendre_entree_a_la"))
    a = ap.parse_args(old_options(sys.argv[1:] if argv is None else list(argv)))
    if a.compress_site or a.apercu_site:
        if a.glb or (a.compress_site and a.apercu_site):
            ap.error(_tr("py.glb2tiles.site_seul"))
        if a.compress_site:
            return compresser_site(a.compress_site, a.only, a.dry_run)
        return apercu_site(a.apercu_site, a.only, a.dry_run, a.forcer, ParamsOv(a.ov_budget, a.ov_budget_tri, a.ov_seuil, a.ov_seuil_max, a.ov_resolution, a.ov_terrain_pas, a.ov_images))
    if not a.glb:
        ap.error(_tr("py.glb2tiles.site_ou_glb"))
    if a.seuil is None:
        a.seuil = SEUIL_MO_COMPRESSE if a.compress else SEUIL_MO
    P = Params(a.budget, a.budget_tri, a.cote_min, a.entier_poids, a.entier_etendue, a.seuil, a.seuil_tri, a.aberrant, a.bloc,
               a.exclure, a.exclure_max_tri, a.exclure_max_meshes, not a.sans_references)
    OP = ParamsOv(a.ov_budget, a.ov_budget_tri, a.ov_seuil, a.ov_seuil_max, a.ov_resolution, a.ov_terrain_pas, a.ov_images)
    if a.sans_vue_ensemble and a.vue_ensemble_seule:
        raise ErreurGlb(_tr("py.glb2tiles.sans_vue_ensemble_et_vue_ensemble"))
    if a.compress and not a.analyse and not trouver_gltfpack():
        raise ErreurGlb(_tr("py.glb2tiles.compress_absent"))   # avant toute écriture : rien n'est modifié
    t0 = time.time()
    chemin = Path(a.glb)
    if not chemin.is_file():
        raise ErreurGlb(_tr("py.glb2tiles.glb_introuvable_0", chemin))
    glb = Glb(chemin)
    try:
        log(_tr("py.glb2tiles.glb2tiles_0_1_1f_mo", chemin.name, mo(glb.taille)))
        plan = Plan(glb, P)
        plan.copyright = (a.copyright or "").strip() or str(((glb.g.get("asset") or {}).get("copyright")) or "")   # 1.14.8 : option, sinon celle du GLB d'origine
        ex = (glb.g.get("asset") or {}).get("extras")
        plan.marques = {k: ex[k] for k in MARQUES_SOURCE if k in ex} if isinstance(ex, dict) else {}   # 1.15.78 : marques d'oar2glb.py (regions_a_refaire.py les lit)
        plan.sons_portes = ex.get("doorSounds") if isinstance(ex, dict) and isinstance(ex.get("doorSounds"), dict) else None
        if not plan.insts:
            raise ErreurGlb(_tr("py.glb2tiles.aucun_mesh_positionnable_dans_la_scene"))
        tuiles = plan.decouper()
        sortie = Path(a.sortie) if a.sortie else chemin.resolve().parent
        nom = chemin.stem
        if a.vue_ensemble_seule and not a.analyse:
            code = vue_ensemble_seule(glb, plan, tuiles, sortie, nom, OP, t0)
            return compresser_sortie(sortie, nom) if a.compress and not code else code
        decoupe, phrase = recommandation(glb, plan, tuiles)
        if a.analyse:
            for ligne in rapport_analyse(glb, plan, tuiles):
                log(ligne)
            for ligne in lignes_taille_instances(plan):
                log(ligne)
            ancien = sortie / f"{nom}.tiles.json"       # v32 : tuiles déjà écrites sans les références d'objets
            if ancien.is_file():
                try:
                    d_anc = json.loads(ancien.read_text(encoding="utf-8-sig"))
                except ValueError:
                    d_anc = {}
                if isinstance(d_anc, dict) and d_anc.get("tiles") and not d_anc.get("nodeRefs"):
                    log(_tr("py.glb2tiles.avertissement_0_existe_deja_mais_ses", ancien.name))
            log(_tr("py.glb2tiles.temps_0_1f_s", time.time() - t0))
            return 0
        log(phrase)
        if not decoupe and not a.forcer:
            log(_tr("py.glb2tiles.rien_n_est_ecrit_forcer_pour"))
            return 0
        fiches, dossier, supprimes = ecrire_tout(glb, plan, tuiles, sortie, nom)
        geo_u = sum(plan.cb[k] for k in {k for u in plan.unites for k in u.cles})
        dup = sum(f["geometryBytes"] for f in fiches) / geo_u if geo_u else 1.0
        ent = sum(1 for r in plan.racines if r.entier)
        avert = plan.avertissements + signalements(plan) + plan.hors_budget(tuiles)
        img_dist, img_occ = plan.images_remplacees(tuiles)
        lo = [min(i.lo[k] for i in plan.insts) for k in range(3)]
        hi = [max(i.hi[k] for i in plan.insts) for k in range(3)]
        doc = {"version": FORMAT_TUILES, "generator": f"glb2tiles {VERSION}", "source": chemin.name,
               "extent": {"min": lo, "max": hi}, "params": P.dict(), "warnings": avert,
               "roots": {"whole": ent, "split": len(plan.racines) - ent},
               "duplication": round(dup, 3), "nodeRefs": 1 if P.references else 0, "replacedImages": {"distinct": img_dist, "occurrences": img_occ, "grey": GRIS_IMAGE}, "tiles": fiches}
        bas = [i.hi[1] for r in plan.racines if (plan.nodes[r.id].get("extras") or {}).get("far") != 2 for i in r.insts]
        if len(bas) < len(plan.insts) and bas:
            doc["top"] = round(max(bas), 2)      # 1.16.15 : dessus de la region sans ses objets en altitude (extras.far = 2) : la page cadre la vue d'ensemble dessus
        eau = ((plan.glb.g.get("asset") or {}).get("extras") or {}).get("waterHeight")      # 1.10.26 : niveau d'eau inscrit par oar2glb.py, repris pour la mer automatique des pages
        if isinstance(eau, (int, float)) and not isinstance(eau, bool) and math.isfinite(eau):
            doc["waterHeight"] = float(eau)
        tx = ((plan.glb.g.get("asset") or {}).get("extras") or {}).get("texts")      # 1.15.263 : textes flottants des objets invisibles (aucune tuile ne les porte)
        if isinstance(tx, list) and tx:
            doc["texts"] = tx
        doc.update(getattr(plan, "marques", None) or {})        # 1.15.78 : X.tiles.json n'est pas compressé par gltfpack : la marque y est sûre
        if P.exclure:
            doc["excluded"] = {"patterns": P.exclure_motifs, "maxTriangles": P.exclure_max_tri, "maxMeshes": P.exclure_max_meshes,
                               "count": len(plan.exclus), "triangles": sum(x["tri"] for x in plan.exclus), "bytesSaved": plan.octets_exclus, "bytesShared": plan.octets_partages,
                               "names": dict(collections.Counter(x["nom"] for x in plan.exclus).most_common(20))}
        ov = None
        if not a.sans_vue_ensemble:
            ov = vue_ensemble(plan, tuiles, [f["file"] for f in fiches], OP, Path(sortie) / f"{nom}.overview.glb")
            doc["overview"] = ov
        else:
            ancien = Path(sortie) / f"{nom}.overview.glb"
            if ancien.is_file():
                log(_tr("py.glb2tiles.avertissement_0_d_une_execution_precedente", ancien.name))
        ecrire_index(Path(sortie) / f"{nom}.tiles.json", doc)
        poids = [x["bytes"] / MO for x in fiches]
        tris = [x["triangles"] for x in fiches]
        log("")
        log(_tr("py.glb2tiles.rapport"))
        log(_tr("py.glb2tiles.tuiles_0_dans_1", len(fiches), dossier))
        if supprimes:
            log(_tr("py.glb2tiles.tuiles_d_une_execution_precedente_absentes", supprimes))
        log(_tr("py.glb2tiles.poids_mo_mediane_0_1f_90", quantile(poids, 0.5), quantile(poids, 0.9), max(poids)))
        log(_tr("py.glb2tiles.triangles_mediane_0_90_sous_1", fmt(quantile(tris, 0.5)), fmt(quantile(tris, 0.9)), fmt(max(tris))))
        log(_tr("py.glb2tiles.duplication_reelle_de_la_geometrie_somme", virg(dup)))
        log(_tr("py.glb2tiles.objets_racine_gardes_entiers_0_repartis", ent, len(plan.racines) - ent))
        for ligne in lignes_exclusions(plan):
            log(ligne)
        log(ligne_images(plan, tuiles))
        if P.references:
            log(_tr("py.glb2tiles.references_d_objets_extras_ref_extras", fmt(plan.nb_refs), fmt(plan.nb_partages)))
        else:
            log(_tr("py.glb2tiles.references_d_objets_non_ecrites_sans"))
        if ov:
            for ligne in lignes_vue_ensemble(ov):
                log(ligne)
        for w in avert:
            log(_tr("py.glb2tiles.warning_prefix") + w)
        log(_tr("py.glb2tiles.temps_0_1f_s_1_octets", time.time() - t0, fmt(glb.octets_lus), fmt(glb.taille)))
        return compresser_sortie(sortie, nom) if a.compress else 0
    finally:
        glb.fermer()


# ---------------------------------------------------------------- 1.4.6 : compression des tuiles (--compress)

GLTFPACK_OPTIONS = ["-cc", "-kn", "-ke", "-km", "-vpf", "-vtf"]   # meshopt + quantification, noms et extras gardés, matériaux gardés ; -vtf : coordonnées de texture en flottants ; jamais -tc (KTX2 non lu)


def trouver_gltfpack():
    """Commande de gltfpack : le programme du PATH, sinon « npx -y gltfpack » (Node requis) ; None si ni l'un ni l'autre."""
    g = shutil.which("gltfpack")
    if g:
        return [g]
    n = shutil.which("npx")
    return [n, "-y", "gltfpack"] if n else None


def plantage_node(r):
    """1.15.282 : Node (gltfpack par npx) peut planter en se fermant sous Windows (« Assertion failed: !(handle->flags & UV_HANDLE_CLOSING) », code 0xC0000409),
    après avoir fait son travail : gltfpack écrit son fichier avant de quitter. Le code de sortie ne dit alors rien, seul le fichier compte."""
    return r.returncode != 0 and (r.returncode & 0xFFFFFFFF == 0xC0000409 or "UV_HANDLE_CLOSING" in (r.stdout or "") + (r.stderr or ""))


def glb_entier(chemin):
    """vrai si le GLB est complet : longueur annoncée égale à celle du fichier, blocs JSON et BIN qui la remplissent exactement"""
    try:
        t = os.path.getsize(chemin)
        with open(chemin, "rb") as f:
            en = f.read(12)
            if len(en) < 12 or en[:4] != b"glTF" or struct.unpack("<I", en[8:12])[0] != t:
                return False
            o = 12
            while o < t:
                f.seek(o)
                b = f.read(8)
                if len(b) < 8:
                    return False
                o += 8 + struct.unpack("<I", b[:4])[0]
            return o == t
    except OSError:
        return False


def essayer_gltfpack(commande):
    """1.15.281 : un premier lancement, avant de compresser à plusieurs : npx télécharge gltfpack une seule fois, et un gltfpack qui ne marche pas est vu tout de suite."""
    try:
        r = subprocess.run(commande + ["-v"], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if plantage_node(r):
            return                                 # il s'est lancé ; seule sa fermeture a planté
        code, txt = r.returncode, (r.stdout or "") + (r.stderr or "")
    except OSError as e:
        code, txt = -1, str(e)
    if code or "gltfpack" not in txt.lower():
        raise ErreurGlb(_tr("py.glb2tiles.compress_code", code, " ".join(txt.split())[:300]))


def extensions_glb(chemin):
    """extensionsUsed d'un GLB (lit seulement l'en-tête et le premier bloc JSON) ; None si illisible."""
    try:
        with open(chemin, "rb") as f:
            en = f.read(20)
            if len(en) < 20 or en[:4] != b"glTF":
                return None
            n, typ = struct.unpack("<I4s", en[12:20])
            if typ != b"JSON" or n > 256 << 20:
                return None
            return json.loads(f.read(n).decode("utf-8")).get("extensionsUsed", [])
    except (OSError, ValueError):
        return None


def faces_lumineuses(chemin):
    """1.15.281 : objets de X.lights.json dont les faces qui brillent sont données par leur numéro : {nom: [(position, faces)]}
    1.16.36 : et ceux de X.slides.json (même dossier) dont une seule face change d'image"""
    out = {}
    try:
        doc = json.loads(Path(str(chemin).replace(".lights.json", ".slides.json")).read_text(encoding="utf-8-sig"))
        for x in [x for e in doc["slides"] for x in e["on"] if x.get("f")]:
            out.setdefault(x["n"], []).append((x["p"], x["f"]))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    try:
        doc = json.loads(Path(chemin).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return out
    for cle in ("lights", "bright"):
        for l in (doc.get(cle) if isinstance(doc, dict) else None) or []:
            if isinstance(l, dict) and isinstance(l.get("faces"), list) and isinstance(l.get("position"), list) and len(l["position"]) == 3:
                out.setdefault(l.get("name"), []).append((l["position"], l["faces"]))
    return out


def reparer_nan(g, d, deb):
    """1.15.283 : positions NaN ou infinies d'un GLB (min et max alors écrits NaN : JSON que ni le navigateur ni gltfpack ne lisent) : les sommets fautifs sont
    posés sur un sommet valable et leurs triangles aplatis, min et max recalculés ; rien d'autre ne bouge. Rend (octets du GLB, vrai si réparé)."""
    accs, vues = g.get("accessors", []), g.get("bufferViews", [])

    def malade(a):
        return a.get("componentType") == 5126 and a.get("type") == "VEC3" and not all(math.isfinite(v) for v in a.get("min", []) + a.get("max", []))
    pris = [k for k, a in enumerate(accs) if malade(a) and "bufferView" in a and "byteStride" not in vues[a["bufferView"]]]
    if not pris:
        return d, False
    d = bytearray(d)

    def lire(a, t, n):
        o = deb + vues[a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0)
        return o, array.array(t, bytes(d[o:o + n * array.array(t).itemsize]))
    faux = {}
    for k in pris:
        a = accs[k]
        o, p = lire(a, "f", 3 * a["count"])
        bons = [math.isfinite(p[i] + p[i + 1] + p[i + 2]) for i in range(0, len(p), 3)]
        p0 = next((i for i, b in enumerate(bons) if b), None)
        q = p[3 * p0:3 * p0 + 3] if p0 is not None else array.array("f", (0, 0, 0))
        for i, b in enumerate(bons):
            if not b:
                p[3 * i:3 * i + 3] = q
        d[o:o + len(p) * 4] = p.tobytes()
        a["min"], a["max"] = [min(p[c::3]) for c in range(3)], [max(p[c::3]) for c in range(3)]
        faux[k] = {i for i, b in enumerate(bons) if not b}
    for m in g.get("meshes", []):
        for pr in m["primitives"]:
            f, ia = faux.get(pr["attributes"].get("POSITION")), pr.get("indices")
            if not f or ia is None or pr.get("mode", 4) != 4 or accs[ia]["componentType"] not in (5123, 5125):
                continue
            o, ix = lire(accs[ia], "H" if accs[ia]["componentType"] == 5123 else U32, accs[ia]["count"])
            for i in range(0, len(ix) - 2, 3):
                if ix[i] in f or ix[i + 1] in f or ix[i + 2] in f:
                    ix[i + 1] = ix[i + 2] = ix[i]
            d[o:o + len(ix) * ix.itemsize] = ix.tobytes()
    return bytes(d), True


def separer_partages(g):
    """1.16.14 : comme oar2glb.py : convoar donne parfois une meme piece a deux objets (un noeud enfant de deux parents : glTF invalide, gltfpack le refuse et la page ne montre la piece que dans un des deux) :
    chacun recoit la sienne. Rend le nombre de pieces recopiees."""
    noeuds, vus, n = g.get("nodes", []), set(), 0

    def copie(k, haut=()):
        if k in haut:
            raise ValueError("glTF : boucle")
        x = copy.deepcopy(noeuds[k])
        if x.get("children"):
            x["children"] = [copie(c, haut + (k,)) for c in x["children"]]
        noeuds.append(x)
        return len(noeuds) - 1
    pile = [s["nodes"] for s in g.get("scenes", [])[:1] if s.get("nodes")]
    while pile:
        fils = pile.pop()
        for i, c in enumerate(fils):
            if c in vus:
                fils[i] = copie(c)
                n += 1
            else:
                vus.add(c)
                if noeuds[c].get("children"):
                    pile.append(noeuds[c]["children"])
    return n


def preparer(ch, dest, lumineux, unique=False):
    """1.15.281 : copie d'une tuile, prête pour gltfpack (les octets ne changent pas, seulement l'en-tête) ; rend faux si rien n'est à préparer.
    - gltfpack réunit les faces d'un mesh qui ont la même matière ; X.lights.json désigne les faces qui brillent par leur numéro : les faces d'un objet
      dont une partie seulement brille reçoivent un extras différent, gltfpack les laisse alors séparées, dans le même ordre ;
    - positions NaN : réparées (reparer_nan) ;
    - images identiques octet pour octet : une seule est gardée, toutes les textures la montrent ;
    - unique (1.15.285, région en un seul GLB) : toutes les faces restent séparées. La page recentre la région sur la moyenne des origines de ses morceaux et nomme
      un morceau d'après son rang : des faces réunies déplaceraient tout le décor par rapport aux zones."""
    d = Path(ch).read_bytes()
    n = struct.unpack_from("<I", d, 12)[0]
    g = json.loads(d[20:20 + n].decode("utf-8"))
    deb = 28 + n                                   # début du bloc BIN
    d, change = reparer_nan(g, d, deb)
    if unique and separer_partages(g):
        change = True
    noeuds, meshes = g.get("nodes", []), g.get("meshes", [])
    parent = {c: k for k, x in enumerate(noeuds) for c in x.get("children", [])}
    if unique:
        for m in meshes:
            if len(m["primitives"]) > 1:
                change = True
                for f, pr in enumerate(m["primitives"]):
                    pr["extras"] = dict(pr.get("extras") or {}, face=f)
    elif lumineux:
        S = stats()
        vus = set()
        for k, x in enumerate(noeuds):
            m = x.get("mesh")
            if m is None or m in vus:
                continue
            prims = meshes[m]["primitives"]
            nom = (x.get("extras") or {}).get("name") or x.get("name")
            cands = lumineux.get(nom) if len(prims) > 1 else None
            if not cands:
                continue
            M, q = S.mat_noeud(x), parent.get(k)
            while q is not None:
                M, q = S.mat_mul(S.mat_noeud(noeuds[q]), M), parent.get(q)
            for p, faces in cands:
                nb = len({f for f in faces if isinstance(f, int) and 0 <= f < len(prims)})
                if 0 < nb < len(prims) and max(abs(M[12 + c] - p[c]) for c in range(3)) <= 0.05:
                    for f, pr in enumerate(prims):
                        pr["extras"] = dict(pr.get("extras") or {}, face=f)
                    vus.add(m)
                    change = True
                    break
    images, vues, premier, rempl = g.get("images", []), g.get("bufferViews", []), {}, {}
    for k, im in enumerate(images):
        if "bufferView" not in im or im.get("extras"):
            continue
        v = vues[im["bufferView"]]
        o = deb + v.get("byteOffset", 0)
        e = (im.get("mimeType"), hashlib.sha256(d[o:o + v["byteLength"]]).digest())
        if premier.setdefault(e, k) != k:
            rempl[k] = premier[e]
    if rempl:
        change = True
        garde = [k for k in range(len(images)) if k not in rempl]
        num = {k: i for i, k in enumerate(garde)}
        g["images"] = [images[k] for k in garde]
        for t in g.get("textures", []):
            if "source" in t:
                t["source"] = num[rempl.get(t["source"], t["source"])]
    if not change:
        return False
    js = json.dumps(g, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    js += b" " * (-len(js) % 4)
    with open(dest, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 20 + len(js) + len(d) - 20 - n) + struct.pack("<I4s", len(js), b"JSON"))
        f.write(js)
        f.write(memoryview(d)[20 + n:])
    return True


def lire_glb(ch):
    d = Path(ch).read_bytes()
    n = struct.unpack_from("<I", d, 12)[0]
    return json.loads(d[20:20 + n].decode("utf-8")), d[28 + n:]


def arbre(g):
    """nœuds de la scène dans l'ordre de la page : [(profondeur, nœud)] ; un nœud sans nom, sans mesh, sans extras et sans enfant ne compte pas (gltfpack le retire)"""
    noeuds = g.get("nodes", [])
    utile = {}
    for k in ordre_enfants_dabord(g):
        x = noeuds[k]
        utile[k] = bool(x.get("name") or "mesh" in x or x.get("extras") or any(utile.get(c) for c in x.get("children", [])))
    out, pile = [], [(0, k) for k in reversed(g["scenes"][g.get("scene", 0)].get("nodes", []))]
    while pile:
        p, k = pile.pop()
        if utile.get(k):
            out.append((p, noeuds[k]))
            pile.extend((p + 1, c) for c in reversed(noeuds[k].get("children", [])))
    return out


def ordre_enfants_dabord(g):
    noeuds, ordre, pile = g.get("nodes", []), [], list(g["scenes"][g.get("scene", 0)].get("nodes", []))
    while pile:
        k = pile.pop()
        ordre.append(k)
        pile.extend(noeuds[k].get("children", []))
    return reversed(ordre)


def face_vide(g, b, pr):
    """vrai si aucun triangle de la face n'a de surface : deux sommets au même endroit dans chacun (gltfpack retire une telle face)"""
    accs, vues = g["accessors"], g.get("bufferViews", [])
    if pr.get("mode", 4) != 4:
        return False
    a = accs[pr["attributes"]["POSITION"]]
    if "bufferView" not in a or a.get("componentType") != 5126:
        return False
    v = vues[a["bufferView"]]
    o, pas = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride", 12)
    ix = range(a["count"])
    if "indices" in pr:
        i = accs[pr["indices"]]
        t = {5121: "B", 5123: "H", 5125: "I"}[i["componentType"]]
        ix = struct.unpack_from("<%d%s" % (i["count"], t), b, vues[i["bufferView"]].get("byteOffset", 0) + i.get("byteOffset", 0)) if i["count"] else ()
    pt = [struct.unpack_from("<3f", b, o + k * pas) for k in ix]
    return all(p == q or q == r or p == r or not math.isfinite(sum(p) + sum(q) + sum(r)) for p, q, r in zip(pt[::3], pt[1::3], pt[2::3]))


def comparer_unique(ch, g, b, h, bh):
    """1.15.285 : région en un seul GLB : le fichier compressé (h, bh) doit donner à la page la même région que l'original (g, b) : mêmes nœuds, noms, extras et places,
    mêmes faces dans le même ordre. Une face sans surface, retirée par gltfpack, est remise (un triangle nul) : le nombre de morceaux fixe le centre de la région.
    1.16.13 : gltfpack réunit deux objets identiques à une seule face écrits en deux maillages (deux chevaux, deux tables) : chacun retrouve le sien, sur les mêmes données.
    Au moindre autre écart, ErreurGlb, avec ce qui diffère : l'original reste. Rend le nouveau bloc binaire."""
    def ecart(quoi):
        raise ErreurGlb(_tr("py.glb2tiles.compress_ecart", quoi))
    if g.get("skins") or g.get("animations"):
        ecart("skins / animations")
    S, A, B = stats(), arbre(g), arbre(h)
    if len(A) != len(B):
        ecart("%d / %d nodes" % (len(A), len(B)))
    meshes, sortis = h.setdefault("meshes", []), h.setdefault("accessors", [])
    finis, memes_mat = set(), len(g.get("materials", [])) == len(h.get("materials", []))
    vus, faits, vides, brut = {}, {}, [], {}   # mesh d'origine -> mesh compressé, et l'inverse ; brut : faces écrites par gltfpack, avant retouche
    for (p, x), (q, y) in zip(A, B):
        nom = x.get("name") or "?"
        if p != q or x.get("name") != y.get("name") or (x.get("extras") or None) != (y.get("extras") or None):
            ecart(nom + " : extras")
        if max(abs(u - v) for u, v in zip(S.mat_noeud(x), S.mat_noeud(y))) > 0.001:
            ecart(nom + " : matrix")
        m = x.get("mesh")
        if m is None:
            if "mesh" in y:
                ecart(nom + " : mesh")
            continue
        if m in vus and "mesh" not in y:           # mesh partagé dont toutes les faces sont sans surface
            y["mesh"] = vus[m]
        k = y.get("mesh")
        if k is None:
            k = y["mesh"] = len(meshes)
            meshes.append({"primitives": []})
        if faits.setdefault(k, m) != m:            # un mesh compressé pour deux meshes d'origine : 1.16.13 : chacun le sien, sinon les noms et les numéros des morceaux changeraient
            if m in vus:
                y["mesh"] = vus[m]
                continue
            meshes.append({"primitives": copy.deepcopy(brut[k])})
            k = y["mesh"] = len(meshes) - 1
            faits[k] = m
        if k in finis:
            continue
        finis.add(k)
        pa, pb = g["meshes"][m]["primitives"], meshes[k]["primitives"]
        brut[k] = copy.deepcopy(pb)
        rangs = [0] if len(pa) == 1 and len(pb) == 1 else [(r.get("extras") or {}).get("face", -1) for r in pb]
        if rangs != sorted(set(rangs)) or any(not 0 <= r < len(pa) for r in rangs):
            ecart(nom + " : faces %s / %d" % (rangs[:9], len(pa)))
        ici, neuf = dict(zip(rangs, pb)), []
        for f, r in enumerate(pa):
            s, a = ici.get(f), g["accessors"][r["attributes"]["POSITION"]]
            lo, hi = a.get("min", []), a.get("max", [])
            fini = len(lo) == 3 and len(hi) == 3 and all(math.isfinite(v) for v in lo + hi)
            if s is None:
                if not face_vide(g, b, r):
                    ecart(nom + " : face %d" % f)
                s = {"attributes": {"POSITION": len(vides)}}
                if "material" in r and memes_mat:
                    s["material"] = r["material"]
                elif pb and "material" in pb[0]:
                    s["material"] = pb[0]["material"]
                if r.get("extras"):
                    s["extras"] = r["extras"]
                vides.append((s, lo if fini else [0.0, 0.0, 0.0]))
            else:
                c = sortis[s["attributes"]["POSITION"]]
                tol = 0.01 + 0.001 * max((v - u for u, v in zip(lo, hi)), default=0) if fini else 0
                if fini and any(u < v - tol for u, v in zip(c["min"], lo)) or fini and any(u > v + tol for u, v in zip(c["max"], hi)):
                    ecart(nom + " : box %s %s / %s %s" % (lo, hi, c["min"], c["max"]))
                if len(pa) > 1:                    # numéro ajouté par preparer
                    if r.get("extras"):
                        s["extras"] = r["extras"]
                    else:
                        s.pop("extras", None)
            neuf.append(s)
        meshes[k]["primitives"] = neuf
        if m not in vus:
            vus[m] = k
        nm = g["meshes"][m].get("name") or ("mesh_%d" % m if k != m else None)      # nom que la page donne à un morceau
        if nm:
            meshes[k]["name"] = nm
    if vides:                                      # positions propres à chaque face ; normales, UV et triangle communs
        bh = bytearray(bh)
        bh += b"\0" * (-len(bh) % 4)
        v0, a0, o = len(h.setdefault("bufferViews", [])), len(sortis), len(bh)
        blocs = [b"".join(struct.pack("<3f", *lo) * 3 for _, lo in vides), struct.pack("<9f", *(0, 1, 0) * 3), bytes(24), struct.pack("<3H", 0, 1, 2) + bytes(2)]
        for i, x in enumerate(blocs):
            h["bufferViews"].append({"buffer": 0, "byteOffset": len(bh), "byteLength": 6 if i == 3 else len(x), "target": 34963 if i == 3 else 34962})
            bh += x
        sortis += [{"bufferView": v0 + 1, "componentType": 5126, "count": 3, "type": "VEC3"}, {"bufferView": v0 + 2, "componentType": 5126, "count": 3, "type": "VEC2"},
                   {"bufferView": v0 + 3, "componentType": 5123, "count": 3, "type": "SCALAR"}]
        for i, (s, lo) in enumerate(vides):
            s["attributes"] = {"POSITION": len(sortis), "NORMAL": a0, "TEXCOORD_0": a0 + 1}
            s["indices"] = a0 + 2
            sortis.append({"bufferView": v0, "byteOffset": 36 * i, "componentType": 5126, "count": 3, "type": "VEC3", "min": lo, "max": lo})
        h["buffers"][0]["byteLength"] = len(bh)
    return bytes(bh)


def finir(ch, tmp, unique):
    """1.15.285 : après gltfpack : le copyright du GLB d'origine est remis (gltfpack le perd) ; région en un seul GLB : comparée à l'original (comparer_unique)"""
    if unique:
        g, b = lire_glb(ch)
        separer_partages(g)
    else:
        g, b = entete_json(ch), b""
    droits = (g.get("asset") or {}).get("copyright")
    if not (unique or droits):
        return
    h, bh = lire_glb(tmp)
    if droits:
        h["asset"]["copyright"] = droits
    if unique:
        bh = comparer_unique(ch, g, b, h, bh)
    js = json.dumps(h, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    js += b" " * (-len(js) % 4)
    bh += b"\0" * (-len(bh) % 4)
    with open(tmp, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(bh)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bh), b"BIN\0"))
        f.write(bh)


def entete_json(ch):
    with open(ch, "rb") as f:
        t = f.read(20)
        return json.loads(f.read(struct.unpack_from("<I", t, 12)[0]).decode("utf-8"))


def defaut_glb(ch):
    """1.16.13 : gltfpack dit seulement « invalid GLTF » : les premiers défauts du fichier, à ajouter à son message ; vide si rien n'est trouvé"""
    try:
        g, _ = lire_glb(ch)
        noeuds, meshes, accs, vues = g.get("nodes", []), g.get("meshes", []), g.get("accessors", []), g.get("bufferViews", [])
        out, pere = [], {}
        nom = lambda k: "%d %s" % (k, noeuds[k].get("name") or "?") if 0 <= k < len(noeuds) else str(k)
        for s in g.get("scenes", []):
            for k in s.get("nodes", []):
                pere[k] = -1
        for k, x in enumerate(noeuds):
            for c in x.get("children", []):
                if c in pere:
                    out.append(_tr("py.glb2tiles.defaut_parents", nom(c), "scene" if pere[c] < 0 else nom(pere[c]), nom(k)))
                pere[c] = k
            if not 0 <= x.get("mesh", 0) < max(1, len(meshes)):
                out.append(_tr("py.glb2tiles.defaut_renvoi", nom(k), "mesh %s" % x["mesh"]))
            for c, n in (("translation", 3), ("rotation", 4), ("scale", 3), ("matrix", 16)):
                if c in x and len(x[c]) != n:
                    out.append(_tr("py.glb2tiles.defaut_renvoi", nom(k), "%s %s" % (c, x[c])))
        porte = {x["mesh"]: k for k, x in enumerate(noeuds) if "mesh" in x}
        for m, x in enumerate(meshes):
            for f, pr in enumerate(x["primitives"]):
                ou = "%s, face %d" % (nom(porte[m]) if m in porte else "mesh %d" % m, f)
                at = pr.get("attributes") or {}
                faux = [(c, i) for c, i in list(at.items()) + [("indices", pr.get("indices", 0)), ] if not 0 <= i < len(accs)] + [("material", pr["material"])] * (not 0 <= pr.get("material", 0) < max(1, len(g.get("materials", []))))
                if faux or not at:
                    out.append(_tr("py.glb2tiles.defaut_renvoi", ou, faux or "attributes"))
                elif len({accs[i]["count"] for i in at.values()}) > 1:
                    out.append(_tr("py.glb2tiles.defaut_sommets", ou, ", ".join("%s %d" % (c, accs[i]["count"]) for c, i in at.items())))
        for i, a in enumerate(accs):
            if not 0 <= a.get("bufferView", 0) < max(1, len(vues)):
                out.append(_tr("py.glb2tiles.defaut_renvoi", "accessor %d" % i, "bufferView %s" % a["bufferView"]))
        return "".join(" ; " + x for x in out[:3]) + (" ; +%d" % (len(out) - 3) if len(out) > 3 else "")
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError, struct.error) as e:
        return " ; %s : %s" % (type(e).__name__, e)


def compresser_un(commande, ch, lumineux, unique=False):
    """Compresse un GLB (fichier temporaire puis remplacement atomique) ; rend (état, octets avant, octets après, avertissements, lignes du journal)."""
    ch = Path(ch)
    ext = extensions_glb(ch)
    if ext is None:
        return "erreur", 0, 0, 0, [_tr("py.glb2tiles.compress_illisible", ch.name)]
    comp = [e for e in ext if e in COMPRESSIONS]
    if comp:
        return "saute", 0, 0, 0, [_tr("py.glb2tiles.compress_saute", ch.name, ", ".join(comp))]
    pret, tmp = ch.with_name(ch.stem + ".gltfpack-in.glb"), ch.with_name(ch.stem + ".gltfpack-tmp.glb")
    try:
        entree = pret if preparer(ch, pret, lumineux, unique) else ch
        # noms de fichiers seuls, depuis leur dossier : sous Windows npx est un .cmd, un chemin avec « & » et sans espace y serait coupé
        for _ in range(3):
            if tmp.exists():
                tmp.unlink()                       # reste d'un passage interrompu : ne doit pas passer pour le résultat
            r = subprocess.run(commande + ["-i", entree.name, "-o", tmp.name] + GLTFPACK_OPTIONS + ["-kv"] * ch.name.endswith(".overview.glb"), cwd=str(ch.parent), stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace")
            plante = plantage_node(r)
            if not plante or glb_entier(tmp):      # planté avec un fichier incomplet : nouvel essai
                break
        sortie = (r.stdout or "") + "\n" + (r.stderr or "")
        w = [x.strip() for x in sortie.splitlines() if re.match(r"\s*warning", x, re.I)]
        if (r.returncode != 0 and not plante) or not glb_entier(tmp):
            raise ErreurGlb(_tr("py.glb2tiles.compress_code", r.returncode, " ".join(sortie.split())[:300] + defaut_glb(entree)))
        if not [e for e in (extensions_glb(tmp) or []) if e in COMPRESSIONS]:
            raise ErreurGlb(_tr("py.glb2tiles.compress_pas_compresse"))
        finir(ch, tmp, unique)
        a, b = ch.stat().st_size, tmp.stat().st_size
        os.replace(tmp, ch)
        return "fait", a, b, len(w), [_tr("py.glb2tiles.compress_fait", ch.name, a / MO, b / MO, len(w))] + ["    " + x for x in w[:5]]
    except (ErreurGlb, OSError, ValueError, KeyError, IndexError, TypeError, struct.error) as e:
        return "erreur", 0, 0, 0, [_tr("py.glb2tiles.compress_erreur", ch.name, e)]
    finally:
        for t in (pret, tmp):
            try:
                t.unlink()
            except OSError:
                pass


def compresser_fichiers(commande, fichiers, lumineux=None, detail=log, unique=False):
    """Compresse chaque GLB de la liste, quelques-uns à la fois ; rend {fait, saute, erreur : nombres ; avant, apres : octets ; avert}."""
    t0 = time.time()
    b = {"fait": 0, "saute": 0, "erreur": 0, "avant": 0, "apres": 0, "avert": 0}
    with concurrent.futures.ThreadPoolExecutor(max(1, min(4, (os.cpu_count() or 2) // 2))) as ex:
        for etat, av, ap, w, lignes in ex.map(lambda f: compresser_un(commande, f, lumineux, unique), fichiers):
            b[etat] += 1
            b["avant"] += av
            b["apres"] += ap
            b["avert"] += w
            for x in lignes:
                (log if etat == "erreur" else detail)(x)
    detail(_tr("py.glb2tiles.compress_total", b["fait"], b["saute"], b["erreur"], b["avert"], b["avant"] / MO, b["apres"] / MO, time.time() - t0))
    return b


def fichiers_region(sortie, nom):
    """tuiles citées par X.tiles.json et X.overview.glb, ceux qui existent"""
    fichiers = []
    try:
        doc = json.loads((Path(sortie) / f"{nom}.tiles.json").read_text(encoding="utf-8-sig"))
        fichiers = [Path(sortie) / f["file"] for f in doc.get("tiles", []) if isinstance(f, dict) and f.get("file")]
    except (OSError, ValueError, AttributeError):
        pass
    return [f for f in fichiers + [Path(sortie) / f"{nom}.overview.glb"] if f.is_file()]


def compresser_sortie(sortie, nom):
    """--compress : compresse les tuiles de X.tiles.json (qui n'est pas modifié) et X.overview.glb ; 0, ou 3 si un fichier a échoué (il reste non compressé)."""
    commande = trouver_gltfpack()
    if not commande:
        raise ErreurGlb(_tr("py.glb2tiles.compress_absent"))
    fichiers = fichiers_region(sortie, nom)
    log("")
    log(_tr("py.glb2tiles.compress_debut", len(fichiers), " ".join(commande[:3] if len(commande) > 1 else commande[:1])))
    try:
        essayer_gltfpack(commande)
    except ErreurGlb as e:                         # les tuiles sont écrites et bonnes, seulement non compressées
        log(str(e))
        return 3
    return 3 if compresser_fichiers(commande, fichiers, faces_lumineuses(Path(sortie) / f"{nom}.lights.json"))["erreur"] else 0


def journal_seul(msg):
    if LOG_PATH:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(str(msg) + "\n")


def compresser_site(site, only, essai):
    """1.15.281 : --compress-site : chaque région en tuiles du site : tuiles compressées, tuiles d'une conversion précédente retirées ;
    1.15.285 : et chaque région en un seul GLB (NOM.glb, sans NOM.tiles.json) ; une ligne par région."""
    site = Path(site)
    if not site.is_dir():
        raise ErreurGlb(_tr("py.glb2tiles.site_absent", site))
    commande = trouver_gltfpack()
    if not commande and not essai:
        raise ErreurGlb(_tr("py.glb2tiles.compress_absent"))
    if not essai:
        essayer_gltfpack(commande)                 # avant tout changement
    rx = re.compile(only, re.I) if only else None
    regions = [d for d in sorted(site.iterdir()) if d.is_dir() and ((d / f"{d.name}.tiles.json").is_file() or (d / f"{d.name}.glb").is_file()) and (not rx or rx.search(d.name))]
    t0 = time.time()
    tot_av = tot_ap = erreurs = pretes = 0
    for k, d in enumerate(regions, 1):
        nom = d.name
        unique = not (d / f"{nom}.tiles.json").is_file()
        fichiers = [d / f"{nom}.glb"] if unique else fichiers_region(d, nom)
        utiles = {f.name for f in fichiers}
        tete = f"[{k}/{len(regions)}] {nom} : "
        if not unique and not [f for f in fichiers if f.parent != d]:
            erreurs += 1
            log(tete + _tr("py.glb2tiles.site_sans_tuile"))
            continue
        # anciennes : seulement les noms que ce programme écrit, dans NOM.tiles
        vieux = [f for f in (d / f"{nom}.tiles").glob("T_*_*_*.glb") if f.name not in utiles and not unique]
        faire = [f for f in fichiers if not [e for e in (extensions_glb(f) or []) if e in COMPRESSIONS]]
        avant = sum(f.stat().st_size for f in fichiers + vieux)
        if not faire and not vieux:
            pretes += 1
            tot_av += avant
            tot_ap += avant
            log(tete + _tr("py.glb2tiles.site_deja", avant / MO))
            continue
        if essai:
            tot_av += avant
            log(tete + _tr("py.glb2tiles.site_essai", avant / MO, len(faire), len(vieux), sum(f.stat().st_size for f in vieux) / MO))
            continue
        nv = 0
        for f in vieux:
            try:
                f.unlink()
                nv += 1
            except OSError as e:
                erreurs += 1
                log(f"  {f.name} : {e}")
        b = compresser_fichiers(commande, faire, faces_lumineuses(d / f"{nom}.lights.json"), journal_seul, unique)
        erreurs += b["erreur"]
        apres = sum(f.stat().st_size for f in fichiers + vieux if f.is_file())
        tot_av += avant
        tot_ap += apres
        log(tete + _tr("py.glb2tiles.site_fait", avant / MO, apres / MO, b["fait"], nv, b["erreur"]))
    if essai:
        log(_tr("py.glb2tiles.site_bilan_essai", len(regions), pretes, tot_av / MO))
    else:
        log(_tr("py.glb2tiles.site_bilan", len(regions), pretes, erreurs, tot_av / MO, tot_ap / MO, (time.time() - t0) / 60))
    return 3 if erreurs else 0


def options_gltfpack(commande, entree, dest, options):
    """1.17.2 : lance gltfpack dans le dossier de entree (noms seuls : un chemin avec « & » serait coupé par npx sous Windows) ; Node qui plante en se fermant : nouvel essai."""
    for _ in range(3):
        if dest.exists():
            dest.unlink()
        r = subprocess.run(commande + ["-i", entree.name, "-o", dest.name] + options, cwd=str(entree.parent), stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace")
        plante = plantage_node(r)
        if not plante or glb_entier(dest):
            break
    if (r.returncode != 0 and not plante) or not glb_entier(dest):
        raise ErreurGlb(_tr("py.glb2tiles.compress_code", r.returncode, " ".join(((r.stdout or "") + " " + (r.stderr or "")).split())[:300]))


def decompresser(commande, tuile, dossier, k):
    """1.17.2 : tuile lisible par ce programme, dans le dossier de travail : simple copie, ou décompressée par gltfpack (positions et UV en flottants, noms, extras et matières gardés)."""
    entree, dest = dossier / f"e{k}.glb", dossier / f"s{k}.glb"
    shutil.copyfile(tuile, entree)
    if not [e for e in (extensions_glb(entree) or []) if e in COMPRESSIONS]:
        return entree
    options_gltfpack(commande, entree, dest, ["-noq", "-kn", "-ke", "-km"])
    entree.unlink()
    return dest


def reunir_tuiles(commande, tuiles, dossier):
    """1.17.2 : un seul GLB avec toutes les tuiles (données identiques écrites une seule fois) ; rend (fichier, {objet racine: rang de sa tuile}).
    gltfpack donne plusieurs nœuds à un objet de plusieurs matières (nœud enfant nu, sans nom ni place) : ils sont réunis, sinon chaque morceau serait jugé seul, donc trop petit."""
    G = {k: [] for k in ("nodes", "meshes", "materials", "textures", "images", "samplers", "accessors", "bufferViews", "skins")}
    exts, racines, places, images, reunis = set(), {}, {}, {}, {}
    donnees, taille = dossier / "region.bin", 0

    def decaler(o, d):                           # numéros de textures d'une matière, extensions comprises
        for c, v in (o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else ()):
            if isinstance(c, str) and c.lower().endswith("texture") and isinstance(v, dict) and isinstance(v.get("index"), int):
                v["index"] += d
            decaler(v, d)
    with open(donnees, "wb") as sortie, concurrent.futures.ThreadPoolExecutor(max(1, min(4, (os.cpu_count() or 2) // 2))) as ex:
        for deb in range(0, len(tuiles), 8):     # huit à la fois : le dossier de travail reste petit
            lot = range(deb, min(len(tuiles), deb + 8))
            for rang, ch in zip(lot, list(ex.map(lambda k: decompresser(commande, tuiles[k], dossier, k), lot))):
                g, b = lire_glb(ch)
                ch.unlink()
                D = {k: len(v) for k, v in G.items()}
                exts |= set(g.get("extensionsUsed", []))
                for v in g.get("bufferViews", []):
                    o = v.get("byteOffset", 0)
                    d = b[o:o + v["byteLength"]]
                    e = (len(d), hashlib.sha256(d).digest())
                    if e not in places:
                        places[e] = taille
                        sortie.write(d)
                        sortie.write(b"\0" * (-len(d) % 8))
                        taille += len(d) + -len(d) % 8
                        if taille > LIMITE_GLB - (256 << 20):
                            raise ErreurGlb(_tr("py.glb2tiles.apercu_4go"))
                    v["buffer"], v["byteOffset"] = 0, places[e]
                    G["bufferViews"].append(v)
                for a in g.get("accessors", []):
                    if "bufferView" in a:
                        a["bufferView"] += D["bufferViews"]
                    G["accessors"].append(a)
                num = []
                for im in g.get("images", []):
                    v = G["bufferViews"][D["bufferViews"] + im["bufferView"]] if "bufferView" in im else None
                    e = (im.get("mimeType"), v["byteOffset"], v["byteLength"]) if v else (None, im.get("uri"))
                    if e not in images:
                        images[e] = len(G["images"])
                        if v:
                            im["bufferView"] += D["bufferViews"]
                        G["images"].append(im)
                    num.append(images[e])
                G["samplers"] += g.get("samplers", [])
                for t in g.get("textures", []):
                    for x in [t] + [x for x in (t.get("extensions") or {}).values() if isinstance(x, dict)]:
                        if "source" in x:
                            x["source"] = num[x["source"]]
                    if "sampler" in t:
                        t["sampler"] += D["samplers"]
                    G["textures"].append(t)
                for m in g.get("materials", []):
                    decaler(m, D["textures"])
                    G["materials"].append(m)
                for m in g.get("meshes", []):
                    for pr in m["primitives"]:
                        pr["attributes"] = {c: i + D["accessors"] for c, i in pr["attributes"].items()}
                        pr.pop("targets", None)
                        if "indices" in pr:
                            pr["indices"] += D["accessors"]
                        if "material" in pr:
                            pr["material"] += D["materials"]
                    m.pop("weights", None)
                    G["meshes"].append(m)
                for s in g.get("skins", []):
                    s["joints"] = [j + D["nodes"] for j in s["joints"]]
                    if "skeleton" in s:
                        s["skeleton"] += D["nodes"]
                    if "inverseBindMatrices" in s:
                        s["inverseBindMatrices"] += D["accessors"]
                    G["skins"].append(s)
                for x in g.get("nodes", []):
                    if "children" in x:
                        x["children"] = [c + D["nodes"] for c in x["children"]]
                    if "mesh" in x:
                        x["mesh"] += D["meshes"]
                    if "skin" in x:
                        x["skin"] += D["skins"]
                    G["nodes"].append(x)
                for x in g.get("nodes", []):
                    nus = [c for c in x.get("children", []) if set(G["nodes"][c]) == {"mesh"}] if "mesh" in x else []
                    if nus:
                        e = (x["mesh"],) + tuple(G["nodes"][c]["mesh"] for c in nus)
                        if e not in reunis:
                            reunis[e] = len(G["meshes"])
                            G["meshes"].append(dict(G["meshes"][e[0]], primitives=[pr for m in e for pr in G["meshes"][m]["primitives"]]))
                        x["mesh"] = reunis[e]
                        x["children"] = [c for c in x["children"] if c not in nus]
                scenes = g.get("scenes", [])
                for r in scenes[g.get("scene", 0)].get("nodes", []) if scenes else []:
                    racines[r + D["nodes"]] = rang
    doc = {k: v for k, v in G.items() if v}
    doc.update(asset={"version": "2.0"}, scene=0, scenes=[{"nodes": list(racines)}], buffers=[{"byteLength": taille}])
    if exts:
        doc["extensionsUsed"] = sorted(exts)
    js = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    js += b" " * (-len(js) % 4)
    if 28 + len(js) + taille > LIMITE_GLB:
        raise ErreurGlb(_tr("py.glb2tiles.apercu_4go"))
    ch = dossier / "region.glb"
    with open(ch, "wb") as f, open(donnees, "rb") as d:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + taille) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", taille, b"BIN\0"))
        shutil.copyfileobj(d, f, BLOC_LECTURE)
    donnees.unlink()
    return ch, racines


def refaire_apercu(commande, d, nom, doc, OP):
    """1.17.2 : X.overview.glb refait d'après les tuiles de X.tiles.json ; l'ancien n'est remplacé qu'à la fin, par un fichier complet. Rend la fiche de l'aperçu."""
    noms = [t["file"] for t in doc["tiles"]]
    manque = [f for f in noms if not (d / f).is_file()]
    if manque:
        raise ErreurGlb(_tr("py.glb2tiles.apercu_manque", len(manque), manque[0]))
    ancien = d / f"{nom}.overview.glb"
    compresse = bool([e for e in (extensions_glb(ancien) or []) if e in COMPRESSIONS])
    with tempfile.TemporaryDirectory(prefix="web3d_apercu_") as tmp:
        tmp = Path(tmp)
        besoin, libre = 3 * sum((d / f).stat().st_size for f in noms), shutil.disk_usage(tmp).free
        if libre < besoin:
            raise ErreurGlb(_tr("py.glb2tiles.apercu_place", tmp.parent, besoin / MO / 1024, libre / MO / 1024))
        ch, racines = reunir_tuiles(commande, [d / f for f in noms], tmp)
        glb = Glb(ch)
        try:
            plan = Plan(glb, Params())
            plan.copyright = str((entete_json(ancien).get("asset") or {}).get("copyright") or "")
            plan.marques, plan.sons_portes = {k: doc[k] for k in MARQUES_SOURCE if k in doc}, None
            unites = [[] for _ in noms]
            for u in plan.unites:
                unites[racines[u.racine.id]].append(u)
            vus, prevus = sum(u.ninst for u in plan.unites), sum(t.get("instances", 0) for t in doc["tiles"])
            if abs(vus - prevus) > 0.02 * prevus:    # une tuile mal relue : mieux vaut l'ancien aperçu
                raise ErreurGlb(_tr("py.glb2tiles.apercu_compte", vus, prevus))
            neuf = tmp / ancien.name
            ov = vue_ensemble(plan, [Tuile(t.get("level", 0), t.get("i", 0), t.get("j", 0), u) for t, u in zip(doc["tiles"], unites)], noms, OP, neuf)
        finally:
            glb.fermer()
        if compresse:
            etat, _, _, _, lignes = compresser_un(commande, neuf, faces_lumineuses(d / f"{nom}.lights.json"))
            if etat != "fait":
                raise ErreurGlb(" ".join(lignes))
        if not glb_entier(neuf):
            raise ErreurGlb(_tr("py.glb2tiles.compress_illisible", neuf.name))
        doc = dict(doc, overview=ov)
        idx = d / f"{nom}.tiles.json"
        a, b = ancien.with_name(ancien.stem + ".neuf-tmp.glb"), idx.with_name(idx.stem + ".neuf-tmp.json")
        try:
            shutil.copyfile(neuf, a)                 # d'abord les deux copies : disque plein, rien n'est remplacé
            ecrire_index(b, doc)
            os.replace(a, ancien)
            os.replace(b, idx)
        finally:
            for t in (a, b):
                try:
                    t.unlink()
                except OSError:
                    pass
    return ov


def apercu_site(site, only, essai, forcer, OP):
    """1.17.2 : --overview-site : refait l'aperçu (X.overview.glb) des régions en tuiles d'un site d'après les tuiles publiées, sans OAR ni GLB d'origine.
    Seuls X.overview.glb et la fiche « overview » de X.tiles.json changent. Un aperçu déjà fait par cette version est sauté (commande à relancer après un arrêt) ; --force le refait."""
    global log
    site = Path(site)
    if not site.is_dir():
        raise ErreurGlb(_tr("py.glb2tiles.site_absent", site))
    if importlib.util.find_spec("PIL") is None:
        raise ErreurGlb(_tr("py.glb2tiles.apercu_pillow"))      # sans lui, l'aperçu refait n'aurait ni feuillages ni couleurs d'images : moins bon que l'ancien
    commande = trouver_gltfpack()
    if not essai:
        if not commande:
            raise ErreurGlb(_tr("py.glb2tiles.compress_absent"))
        essayer_gltfpack(commande)
    rx = re.compile(only, re.I) if only else None
    regions = [d for d in sorted(site.iterdir()) if d.is_dir() and (d / f"{d.name}.tiles.json").is_file() and (not rx or rx.search(d.name))]
    if not regions:
        log(_tr("py.glb2tiles.apercu_aucune"))
        return 3
    t0, faits, sautes, erreurs, affiche = time.time(), 0, 0, 0, log
    for k, d in enumerate(regions, 1):
        nom, t1 = d.name, time.time()
        tete = f"[{k}/{len(regions)}] {nom} : "
        ancien = d / f"{nom}.overview.glb"
        try:
            doc = json.loads((d / f"{nom}.tiles.json").read_text(encoding="utf-8-sig"))
            if not doc["tiles"] or not all(isinstance(t["file"], str) for t in doc["tiles"]):
                raise ValueError("tiles")
        except (OSError, ValueError, KeyError, TypeError) as e:
            erreurs += 1
            log(tete + _tr("py.glb2tiles.apercu_echec", e))
            continue
        if not ancien.is_file() or not isinstance(doc.get("overview"), dict):      # --no-overview à la conversion : choix gardé
            sautes += 1
            log(tete + _tr("py.glb2tiles.apercu_sans"))
            continue
        if doc["overview"].get("generator") == f"glb2tiles {VERSION}" and not forcer:
            sautes += 1
            log(tete + _tr("py.glb2tiles.apercu_deja"))
            continue
        if essai:
            faits += 1
            log(tete + _tr("py.glb2tiles.apercu_essai", len(doc["tiles"]), ancien.stat().st_size / MO))
            continue
        log(tete + _tr("py.glb2tiles.apercu_debut", len(doc["tiles"])))
        avant = ancien.stat().st_size
        log = journal_seul                           # le détail de la fabrication va au journal, une ligne de résultat à l'écran
        try:
            ov = refaire_apercu(commande, d, nom, doc, OP)
        except (ErreurGlb, OSError, ValueError, KeyError, IndexError, TypeError, AttributeError, MemoryError, struct.error) as e:
            erreurs += 1
            journal_seul(traceback.format_exc())
            affiche("    " + _tr("py.glb2tiles.apercu_echec", e if isinstance(e, ErreurGlb) else f"{type(e).__name__} : {e}"))
            continue
        finally:
            log = affiche
        faits += 1
        log("    " + _tr("py.glb2tiles.apercu_fait", avant / MO, ancien.stat().st_size / MO, fmt(ov["objects"]), time.time() - t1))
    log(_tr("py.glb2tiles.apercu_bilan_essai", faits, sautes, erreurs) if essai else _tr("py.glb2tiles.apercu_bilan", faits, sautes, erreurs, (time.time() - t0) / 60))
    return 3 if erreurs else 0


def ecrire_index(chemin, doc):
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
        f.write("\n")


def lignes_vue_ensemble(ov):
    om = ov["omitted"]
    out = [_tr("py.glb2tiles.vue_d_ensemble_0_1_1f", ov['file'], ov['bytes'] / MO, fmt(ov['triangles']), fmt(ov['terrainTriangles']), fmt(ov['objects']), fmt(ov['candidates']), ov['seconds']),
           _tr("py.glb2tiles.objets_omis_0_trop_petits_etendue", fmt(om['small']), fmt(om['budget']), fmt(om['skinned']), fmt(om['translucentPrimitives'])),
           _tr("py.glb2tiles.etendue_minimale_effective_0_g_m", ov['effectiveMinExtent'], ov['params']['minExtent'], ov['resolution'], ov['effectiveTerrainStep'], ov['params']['terrainStep'])]
    c = ov["colors"]
    if c["pillow"]:
        out.append(_tr("py.glb2tiles.couleurs_moyenne_de_texture_pour_0", fmt(c['textureAverages']), fmt(c['unreadable'])))
    else:
        out.append(_tr("py.glb2tiles.couleurs_pillow_absent_couleur_de_base", fmt(c['withoutPillow'])))
    return out


def vue_ensemble_seule(glb, plan, tuiles, sortie, nom, OP, t0):
    """--overview-only : les tuiles et X.tiles.json existent ; le découpage recalculé doit correspondre à l'index (mêmes fichiers)."""
    idx = Path(sortie) / f"{nom}.tiles.json"
    if not idx.is_file():
        raise ErreurGlb(_tr("py.glb2tiles.0_introuvable_vue_ensemble_seule_suppose", idx, sortie))
    try:
        doc = json.loads(idx.read_text(encoding="utf-8-sig"))
    except ValueError as e:
        raise ErreurGlb(_tr("py.glb2tiles.0_illisible_1", idx, e))
    noms = [f"{nom}.tiles/{t.nom}.glb" for t in tuiles]
    index = {f.get("file"): f for f in doc.get("tiles", []) if isinstance(f, dict)}
    if set(noms) != set(index):
        raise ErreurGlb(_tr("py.glb2tiles.le_decoupage_recalcule_0_tuiles_ne", len(noms), idx.name, len(index)))
    for t, f in zip(tuiles, noms):
        if index[f].get("triangles") != sum(u.tri for u in t.units) or index[f].get("instances") != sum(u.ninst for u in t.units):
            raise ErreurGlb(_tr("py.glb2tiles.la_tuile_0_n_a_plus", f, idx.name))
    if not doc.get("nodeRefs"):
        log(_tr("py.glb2tiles.avertissement_ces_tuiles_ont_ete_ecrites"))
    ov = vue_ensemble(plan, tuiles, noms, OP, Path(sortie) / f"{nom}.overview.glb")
    doc["overview"] = ov
    ecrire_index(idx, doc)
    log("")
    log(_tr("py.glb2tiles.rapport"))
    for ligne in lignes_vue_ensemble(ov):
        log(ligne)
    log(_tr("py.glb2tiles.temps_0_1f_s_1_octets", time.time() - t0, fmt(glb.octets_lus), fmt(glb.taille)))
    return 0


if __name__ == "__main__":
    sys.argv = old_options(sys.argv)
    if "--version" in sys.argv[1:]:      # ni journal ni pause « Entrée »
        print(_tr("py.glb2tiles.glb2tiles_0_2", version_tag()))
        sys.exit(0)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    journal = Path(__file__).resolve().with_name("glb2tiles.log")
    with open(journal, "w", encoding="utf-8") as lf:
        lf.write(f"[glb2tiles] {version_tag()}\n")
    print(_tr("py.glb2tiles.glb2tiles_0", version_tag()))
    code = 0
    try:
        code = main(log_path=journal)
    except SystemExit as e:
        if isinstance(e.code, str):
            log(e.code)
        code = e.code if isinstance(e.code, int) else 1
    except ErreurGlb as e:
        log(_tr("py.glb2tiles.erreur_0", e))
        code = 2
    except Exception:
        log(traceback.format_exc())
        code = 1
    print(_tr("py.glb2tiles.log_0", journal))
    if "--nopause" not in sys.argv and "--help" not in sys.argv and "-h" not in sys.argv and sys.stdin and sys.stdin.isatty():      # ni console (script, tâche planifiée), ni aide (--help) : pas de pause
        try:
            input(_tr("py.glb2tiles.entree_pour_fermer"))
        except EOFError:
            pass
    sys.exit(code)
