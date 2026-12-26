#!/usr/bin/env python3
"""oars2site.py : un dossier d'OAR devient un site web Web_3d (faux convoar, aucun .exe ; utilise dist\\, donc lancer python build.py avant).

Un dossier de quatre OAR (dont un nom a espace, un qui echoue, un dont le GLB existe deja a cote) : deux regions converties, deux en echec sans bloquer les autres,
site complet (coquille, lib, default.json, regions.json), journaux et fichiers de travail hors du site, rapport JSON, OAR et GLB d'entree intacts ; second passage :
les regions faites sont sautees ; --force avec tuiles puis retour a un GLB seul (aucun ancien fichier) ; vignettes ; --tex-size, --tex-quality ; --keep-work ; --reuse-glb ;
--dry-run (rien d'ecrit) ; controle de version de oar2glb.py ; erreurs (dossier absent, vide, noms en double, outils introuvables, valeurs refusees) ; delai depasse ;
langues (--lang fr, --lang en, journaux dans la meme langue) ; --version ; carte.html copiee au debut si elle manque (jamais ecrasee) ; echec de glb2html sans
dossier a moitie fait (une region deja la reste intacte) ; 1.15.81 : NOM.lights.json suit la region dans le site (GLB seul ou tuiles), retire quand l'OAR n'a plus de lumiere ; 1.15.82 : convoar introuvable, arret avant le premier OAR ; oar2glb.py --check-convoar.
Prerequis : pip install pillow ; python build.py ; variable THREE_DIR hors ligne. Lancer : python tests/oars2site.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import base64, hashlib, io, json, os, pathlib, random, shutil, struct, subprocess, sys, tarfile, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
OUTIL = DIST / "oars2site.py"
from PIL import Image  # noqa: E402

tmp = pathlib.Path(tempfile.mkdtemp(prefix="oars2site_"))
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)))


def executer(args, **kw):
    return subprocess.run(args, capture_output=True, encoding="utf-8", errors="replace", env=ENV, cwd=tmp, stdin=subprocess.DEVNULL, **kw)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def octets(im, fmt, **kw):
    b = io.BytesIO(); im.save(b, fmt, **kw); return b.getvalue()


def photo(w, h):
    rnd = random.Random(w * 1000 + h)
    im = Image.new("RGB", (w, h))
    px = im.load()
    ok = lambda v: min(255, max(0, v))
    for y in range(h):
        for x in range(w):
            r, g, b = (x * 255) // max(w - 1, 1), (y * 255) // max(h - 1, 1), ((x + y) * 255) // max(w + h - 2, 1)
            px[x, y] = (ok(r + rnd.randint(-8, 8)), ok(g + rnd.randint(-8, 8)), ok(b + rnd.randint(-8, 8)))
    return im


def disque(w, h):
    im = photo(w, h).convert("RGBA")
    a = Image.new("L", (w, h), 0)
    ap = a.load()
    for y in range(h):
        for x in range(w):
            if (x - w / 2) ** 2 + (y - h / 2) ** 2 <= (min(w, h) / 2 - 2) ** 2:
                ap[x, y] = 255
    im.putalpha(a)
    return im


def lire_glb(chemin):
    d = pathlib.Path(chemin).read_bytes()
    assert d[:4] == b"glTF" and struct.unpack_from("<I", d, 8)[0] == len(d)
    ln = struct.unpack_from("<I", d, 12)[0]
    g = json.loads(d[20:20 + ln].decode("utf-8"))
    blob = d[28 + ln:]
    imgs = []
    for im in g.get("images", []):
        v = g["bufferViews"][im["bufferView"]]
        imgs.append(blob[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])
    return g, imgs


# ---------- les OAR et le faux convoar ----------
FAKE = '''#!/usr/bin/env python3
import sys, shutil, pathlib
a = sys.argv[1:]
if "bad" in " ".join(a):
    print("convoar : lecture impossible"); sys.exit(1)
out = pathlib.Path(a[a.index("--outputdir") + 1]); out.mkdir(exist_ok=True)
for f in pathlib.Path(__file__).with_name("fake_out").iterdir():
    shutil.copy(f, out / f.name)
print("fake convoar")
'''
zone = tmp / "convoar"; zone.mkdir()
fo = zone / "fake_out"; fo.mkdir()
(fo / "grande.png").write_bytes(octets(photo(512, 384), "PNG")); (fo / "feuille.png").write_bytes(octets(disque(512, 512), "PNG")); (fo / "petite.png").write_bytes(octets(photo(64, 64), "PNG"))
(fo / "scene.bin").write_bytes(struct.pack("<9f", 0, 0, 0, 1, 0, 0, 0, 1, 0))
(fo / "scene.gltf").write_text(json.dumps({
    "asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "Boite"}],
    "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "material": i} for i in range(3)]}],
    "materials": [{"pbrMetallicRoughness": {"baseColorTexture": {"index": i}}} for i in range(3)], "textures": [{"source": i} for i in range(3)],
    "images": [{"uri": "grande.png"}, {"uri": "feuille.png"}, {"uri": "petite.png"}],
    "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3", "min": [0, 0, 0], "max": [1, 1, 0]}],
    "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 36}], "buffers": [{"byteLength": 36, "uri": "scene.bin"}]}), encoding="utf-8")
fake = zone / "convoar_fake.py"; fake.write_text(FAKE); fake.chmod(0o755)
ARGS_CONVOAR = ["--oar2glb-arg=--convoar=" + str(fake), "--oar2glb-arg=--no-pbr"]


LAMPE = (b"<SceneObjectGroup><RootPart><SceneObjectPart><UUID><Guid>11111111-2222-3333-4444-555555555555</Guid></UUID><Name>Lampe</Name>"
         b"<GroupPosition><X>10</X><Y>20</Y><Z>30</Z></GroupPosition><OffsetPosition><X>0</X><Y>0</Y><Z>0</Z></OffsetPosition>"
         b"<RotationOffset><X>0</X><Y>0</Y><Z>0</Z><W>1</W></RotationOffset><Scale><X>1</X><Y>1</Y><Z>1</Z></Scale><Shape>"
         b"<LightColorR>1</LightColorR><LightColorG>1</LightColorG><LightColorB>1</LightColorB><LightRadius>10</LightRadius><LightCutoff>0</LightCutoff>"
         b"<LightFalloff>0.75</LightFalloff><LightIntensity>1</LightIntensity><LightEntry>true</LightEntry></Shape>"
         # 1.15.240 : systeme de particules (ancien format, 86 octets ; texture PS_TEX ci-dessous) -> NOM.particles.json et NOM.particles/
         b"<ParticleSystem>" + base64.b64encode(struct.pack("<IIB", 1, 2, 8) + bytes(6) + struct.pack("<H", 26) + bytes(6) + bytes([10]) + bytes(12)
                                                  + bytes.fromhex("11111111222233334444555555555555") + bytes(16)
                                                  + struct.pack("<IH", 0x103, 512) + bytes([255] * 8) + bytes([16] * 4)) + b"</ParticleSystem>"
         b"</SceneObjectPart></RootPart><OtherParts/></SceneObjectGroup>")
# 1.16.29 : un panneau de teleportation (place assise a 20 m) et le plancher ou il mene -> NOM.teleports.json
OBJET = (b"<SceneObjectGroup><RootPart><SceneObjectPart><UUID><Guid>%s</Guid></UUID><Name>%s</Name><GroupPosition><X>50</X><Y>%d</Y><Z>%d</Z></GroupPosition>"
         b"<OffsetPosition><X>0</X><Y>0</Y><Z>0</Z></OffsetPosition><RotationOffset><X>0</X><Y>0</Y><Z>0</Z><W>1</W></RotationOffset>"
         b"<Scale><X>10</X><Y>10</Y><Z>1</Z></Scale>%s<Shape/></SceneObjectPart></RootPart><OtherParts/></SceneObjectGroup>")
PANNEAU = OBJET % (b"22222222-2222-3333-4444-555555555555", b"Vers la tour", 50, 30, b"<SitTargetOrientation><X>0</X><Y>0</Y><Z>0</Z><W>1</W></SitTargetOrientation><SitTargetPosition><X>0</X><Y>20</Y><Z>0</Z></SitTargetPosition>")
PLANCHER = OBJET % (b"33333333-2222-3333-4444-555555555555", b"Plancher", 70, 28, b"")
PS_TEX = "11111111-2222-3333-4444-555555555555"


def faire_oar(chemin, lampe=False):
    with tarfile.open(chemin, "w:gz") as t:
        data = b"<archive><region_info><size_in_meters>256,256</size_in_meters></region_info></archive>"
        ti = tarfile.TarInfo("archive.xml"); ti.size = len(data)
        t.addfile(ti, io.BytesIO(data))
        if lampe:                       # 1.15.81 : une prim qui eclaire -> NOM.lights.json
            ti = tarfile.TarInfo("objects/Lampe.xml"); ti.size = len(LAMPE)
            t.addfile(ti, io.BytesIO(LAMPE))
            for n, x in (("Panneau", PANNEAU), ("Plancher", PLANCHER)):
                ti = tarfile.TarInfo("objects/%s.xml" % n); ti.size = len(x)
                t.addfile(ti, io.BytesIO(x))
            tx = octets(disque(64, 64), "PNG")   # 1.15.240 : texture des particules (PNG sous un nom de JPEG 2000 : Pillow lit le contenu)
            ti = tarfile.TarInfo("assets/%s_texture.jp2" % PS_TEX); ti.size = len(tx)
            t.addfile(ti, io.BytesIO(tx))


oars = tmp / "oars"; oars.mkdir()
for n in ("Alpha", "Beta Beach", "bad", "Gamma"):
    faire_oar(oars / (n + ".oar"), lampe=(n == "Alpha"))
(oars / "Gamma.glb").write_bytes(b"un GLB deja la")
sha_gamma = sha(oars / "Gamma.glb")
site = tmp / "site"
travail = tmp / "site_work"


def lancer(*args, dossier=oars, cible=site, tools=None):
    cmd = [sys.executable, str(OUTIL), str(dossier), str(cible), *vend, *ARGS_CONVOAR, *args]
    if tools:
        cmd += ["--tools", str(tools)]
    return executer(cmd)


def rapport_json():
    return {r["region"]: r for r in json.loads((travail / "conversion_report.json").read_text(encoding="utf-8"))["regions"]}


# ---------- --dry-run : rien d'ecrit ----------
r = lancer("--dry-run", "--lang", "fr")
rapport(r.returncode == 0 and "à convertir : Alpha.oar" in r.stdout and "à convertir : Beta Beach.oar" in r.stdout and not site.exists() and not travail.exists(), "--dry-run : liste les quatre OAR, n'ecrit rien (ni site ni dossier de travail)", (r.returncode, r.stdout[-400:], r.stderr[-200:]))
r = lancer("--dry-run", "--lang", "en")
rapport(r.returncode == 0 and "to convert: Alpha.oar" in r.stdout and "OAR(s)" in r.stdout, "--lang en : les messages sont en anglais", r.stdout[-300:])

# ---------- premier passage ----------
r = lancer("--lang", "en")
sortie = r.stdout
rapport(r.returncode == 1 and "[1/4]" in sortie and "[4/4]" in sortie and "done: 2 converted, 0 skipped, 2 failed" in sortie, "premier passage : 2 converties, 2 en echec, code de sortie 1", (r.returncode, sortie[-600:], r.stderr[-300:]))
rapport(all((site / n).exists() for n in ("index.html", "lib", "default.json", "regions.json")), "site : coquille commune, lib, default.json et regions.json a la racine", sorted(p.name for p in site.iterdir()) if site.exists() else None)
rapport((site / "Alpha" / "Alpha.glb").exists() and (site / "Alpha" / "Alpha.config.json").exists() and (site / "Beta_Beach" / "Beta_Beach.glb").exists(), "regions Alpha et Beta_Beach (nom a espace reduit en Beta_Beach) : GLB et config ecrits")
rapport(not (site / "bad").exists() and not (site / "Gamma").exists(), "regions en echec : aucun dossier dans le site")
rep = rapport_json() if (travail / "conversion_report.json").exists() else {}
rapport({k: v["status"] for k, v in rep.items()} == {"Alpha": "ok", "Beta_Beach": "ok", "bad": "failed", "Gamma": "failed"}, "rapport JSON : etats ok, ok, failed, failed", {k: v["status"] for k, v in rep.items()})
rapport("Gamma.glb already exists" in rep.get("Gamma", {}).get("message", "") and "oar2glb failed" in rep.get("bad", {}).get("message", ""), "messages d'echec : GLB deja present a cote ; oar2glb a echoue", {k: v["message"] for k, v in rep.items() if v["status"] == "failed"})
rapport(rep.get("Alpha", {}).get("address") == "index.html?region=Alpha/Alpha" and rep.get("Alpha", {}).get("mode") == "glb", "rapport : adresse de la region et mode glb")
regions = (site / "regions.json").read_text(encoding="utf-8") if (site / "regions.json").exists() else ""
rapport("Alpha" in regions and "Beta_Beach" in regions and "Gamma" not in regions, "regions.json : les deux regions converties, pas les autres", regions[:200])
rapport(not any(p.name.endswith("_work") or p.suffix == ".log" for p in site.rglob("*")), "journaux et dossier de travail : hors du site")
log = (travail / "logs" / "Alpha.log").read_text(encoding="utf-8") if (travail / "logs" / "Alpha.log").exists() else ""
rapport("[textures] 3 ordinary textures" in log and "glb2html" in log, "journal de la region : tableau des textures en anglais, appel de glb2html", log[:300])
rapport(not (travail / "Alpha").exists() and not (travail / "bad").exists(), "dossiers de travail des regions supprimes (aussi apres un echec)")
rapport(sha(oars / "Gamma.glb") == sha_gamma and not (oars / "Alpha.glb").exists() and not (oars / "Beta Beach.glb").exists(), "dossier d'entree : GLB d'origine intact, aucun GLB oublie a cote des OAR")

lj = site / "Alpha" / "Alpha.lights.json"
rapport(lj.exists() and json.loads(lj.read_text(encoding="utf-8")).get("lights", [{}])[0].get("position") == [10.0, 30.0, -20.0]
        and not (site / "Beta_Beach" / "Beta_Beach.lights.json").exists() and not (oars / "Alpha.lights.json").exists() and not (travail / "Alpha").exists(),
        "1.15.81 : Alpha.lights.json dans le site (pas a cote de l'OAR), aucun pour une region sans lumiere", sorted(p.name for p in (site / "Alpha").iterdir()) if (site / "Alpha").exists() else None)

tj = site / "Alpha" / "Alpha.teleports.json"
tp_la = lambda: tj.exists() and [e.get("n") for e in json.loads(tj.read_text(encoding="utf-8"))["teleports"]] == ["Vers la tour"] and not (oars / "Alpha.teleports.json").exists()
rapport(tp_la() and not (site / "Beta_Beach" / "Beta_Beach.teleports.json").exists(), "1.16.29 : Alpha.teleports.json dans le site (pas a cote de l'OAR), aucun pour une region sans panneau", (tj.exists(), sorted(p.name for p in oars.iterdir())))

pj = site / "Alpha" / "Alpha.particles.json"
rapport(pj.exists() and json.loads(pj.read_text(encoding="utf-8")).get("sources", [{}])[0].get("texture") == PS_TEX + ".png" and (site / "Alpha" / "Alpha.particles" / (PS_TEX + ".png")).exists()
        and not (site / "Beta_Beach" / "Beta_Beach.particles.json").exists() and not (oars / "Alpha.particles.json").exists() and not (oars / "Alpha.particles").exists(),
        "1.15.240 : Alpha.particles.json et Alpha.particles/ dans le site (pas a cote de l'OAR), aucun pour une region sans particules", sorted(p.name for p in (site / "Alpha").iterdir()) if (site / "Alpha").exists() else None)

# ---------- second passage ----------
r = lancer("--lang", "en")
rapport(r.returncode == 1 and r.stdout.count("SKIPPED") == 2 and "done: 0 converted, 2 skipped, 2 failed" in r.stdout, "second passage : les deux regions faites sont sautees, les deux en echec echouent encore", r.stdout[-500:])

# ---------- --force, tuiles puis retour a un GLB seul ----------
r = lancer("--only", "^Alpha$", "--force", "--split", "always", "--lang", "en")
rapport(r.returncode == 0 and (site / "Alpha" / "Alpha.tiles.json").exists() and (site / "Alpha" / "Alpha.overview.glb").exists() and not (site / "Alpha" / "Alpha.glb").exists() and rapport_json()["Alpha"]["mode"] == "tiles", "--force --split always : tuiles et vue d'ensemble, plus de GLB seul", (r.returncode, r.stdout[-400:], sorted(p.name for p in (site / "Alpha").iterdir())))
rapport(lj.exists(), "1.15.81 : region en tuiles : Alpha.lights.json toujours dans le site")
rapport(tp_la(), "1.16.29 : region reconvertie : ses panneaux de teleportation restent dans le site", sorted(p.name for p in oars.iterdir()))
r = lancer("--only", "^Alpha$", "--force", "--split", "never", "--lang", "en")
reste = sorted(p.name for p in (site / "Alpha").iterdir())
rapport(r.returncode == 0 and (site / "Alpha" / "Alpha.glb").exists() and not any("tiles" in n or "overview" in n for n in reste), "--force --split never : retour a un GLB seul, aucune ancienne tuile ni vue d'ensemble", reste)

# ---------- 1.16.2 : --split auto garde un seul GLB, meme si les seuils disent tuiles ----------
petit = ["--tiles-arg=--threshold", "--tiles-arg=0"]
r = lancer("--only", "^Alpha$", "--force", "--lang", "en", *petit)
rapport(r.returncode == 0 and rapport_json()["Alpha"]["mode"] == "glb" and "stays so" in rapport_json()["Alpha"]["message"] and not (site / "Alpha" / "Alpha.tiles.json").exists(), "region deja en un seul GLB, --split auto : elle le reste, et le rapport le dit", rapport_json()["Alpha"])
lancer("--only", "^Alpha$", "--force", "--split", "always", "--lang", "en")
r = lancer("--only", "^Alpha$", "--force", "--lang", "en", *petit)
rapport(r.returncode == 0 and rapport_json()["Alpha"]["mode"] == "tiles", "region en tuiles, au-dessus des seuils : elle reste en tuiles", rapport_json()["Alpha"])
r = lancer("--only", "^Alpha$", "--force", "--lang", "en")
rapport(r.returncode == 0 and rapport_json()["Alpha"]["mode"] == "glb" and (site / "Alpha" / "Alpha.glb").exists() and not (site / "Alpha" / "Alpha.tiles.json").exists(), "region en tuiles, sous les seuils : elle revient en un seul GLB", rapport_json()["Alpha"])

# ---------- carte.html ; echec de glb2html ----------
carte_dist = DIST / "carte.html"
rapport((site / "carte.html").exists() and sha(site / "carte.html") == sha(carte_dist), "carte.html : copiee a la racine du site (celle de dist)")
(site / "carte.html").write_text("ma carte a moi", encoding="utf-8")
r = lancer("--only", "^Alpha$", "--force", "--lang", "en")
rapport(r.returncode == 0 and (site / "carte.html").read_text(encoding="utf-8") == "ma carte a moi" and "carte.html copied" not in r.stdout, "carte.html deja presente : jamais ecrasee, pas de message de copie", (r.returncode, r.stdout[-300:]))
(site / "carte.html").unlink()
r = lancer("--only", "^Alpha$", "--lang", "en")
rapport(r.returncode == 0 and sha(site / "carte.html") == sha(carte_dist) and "carte.html copied into the site" in r.stdout, "carte.html supprimee : recopiee au passage suivant, avec son message", (r.returncode, r.stdout[-300:]))
r = lancer("--dry-run", "--lang", "en", cible=tmp / "site_dry")
rapport(r.returncode == 0 and "to copy: carte.html" in r.stdout and not (tmp / "site_dry").exists(), "--dry-run : annonce la copie de carte.html, n'ecrit rien", (r.returncode, r.stdout[-300:]))
sans_carte = tmp / "outils_sans_carte"; sans_carte.mkdir()
for n in ("glb2html.py", "glb2tiles.py", "oar2glb.py", "glb-stats.py"):
    shutil.copy(DIST / n, sans_carte / n)
r = lancer("--only", "^Alpha$", "--lang", "en", cible=tmp / "site_sans_carte", tools=sans_carte)
rapport(r.returncode == 0 and "carte.html not found" in r.stdout and not (tmp / "site_sans_carte" / "carte.html").exists() and (tmp / "site_sans_carte" / "Alpha" / "Alpha.glb").exists(), "outils sans carte.html : avertissement, la conversion continue, pas de carte", (r.returncode, r.stdout[-400:]))
vide = tmp / "vendor_vide"; vide.mkdir()      # three.js absent : glb2html echoue apres avoir cree le dossier de la region
r = lancer("--only", "^Alpha$", "--lang", "en", "--vendor", str(vide), cible=tmp / "site_echec")
rapport(r.returncode == 1 and "glb2html failed" in r.stdout and not (tmp / "site_echec" / "Alpha").exists(), "glb2html echoue sur une region nouvelle : aucun dossier a moitie fait dans le site", (r.returncode, r.stdout[-300:], sorted(p.name for p in (tmp / "site_echec").iterdir()) if (tmp / "site_echec").exists() else None))
avant = {n: sha(site / "Alpha" / n) for n in ("Alpha.glb", "Alpha.config.json", "Alpha.zones.json")}
r = lancer("--only", "^Alpha$", "--force", "--lang", "en", "--html-arg=--option-inexistante")      # le site a deja sa lib : l'echec vient de l'option refusee par glb2html
apres = {n: sha(site / "Alpha" / n) for n in ("Alpha.glb", "Alpha.config.json", "Alpha.zones.json") if (site / "Alpha" / n).exists()}
rapport(r.returncode == 1 and apres == avant, "glb2html echoue sur une region deja la : ses fichiers restent tels quels (rien supprime avant la reussite)", (r.returncode, avant, apres))

r = lancer("--only", "^Alpha$", "--force", "--split", "always", "--lang", "en", "--tiles-arg=--option-inexistante")      # 1.15.197 : --tiles-arg arrive a glb2tiles, qui refuse l'option
rapport(r.returncode == 1 and "glb2tiles failed" in r.stdout, "--tiles-arg : l'option est transmise a glb2tiles (qui la refuse ici)", (r.returncode, r.stdout[-300:]))
# 1.15.200 : noExport (bouton Exporter cache aux visiteurs) : defaut d'une region neuve, pas d'une mise a jour
cfg_alpha = site / "Alpha" / "Alpha.config.json"
cle_export = lambda: json.loads(cfg_alpha.read_text(encoding="utf-8")).get("noExport", "absent")
rapport(cle_export() is True, "1.15.200 : region convertie : noExport: true par defaut", cle_export())
r = lancer("--only", "^Alpha$", "--force", "--allow-export", "--lang", "en")
rapport(r.returncode == 0 and cle_export() == "absent", "1.15.200 : --allow-export : pas de cle noExport", (r.returncode, cle_export(), r.stdout[-200:]))
r = lancer("--only", "^Alpha$", "--force", "--html-arg=--update", "--lang", "en")
rapport(r.returncode == 0 and cle_export() == "absent", "1.15.200 : --html-arg=--update : la configuration existante est gardee (pas de noExport ajoute)", (r.returncode, cle_export(), r.stdout[-200:]))
r = lancer("--only", "^Alpha$", "--force", "--html-arg=--update", "--no-export", "--lang", "en")
rapport(r.returncode == 0 and cle_export() is True, "1.15.200 : --no-export donne avec --html-arg=--update : noExport: true", (r.returncode, cle_export(), r.stdout[-200:]))
r = lancer("--only", "^Alpha$", "--force", "--html-arg=--update", "--lang", "en")
rapport(r.returncode == 0 and cle_export() is True, "1.15.200 : --html-arg=--update sans option : noExport: true est garde", (r.returncode, cle_export(), r.stdout[-200:]))
r = lancer("--only", "^Alpha$", "--force", "--lang", "en")
rapport(r.returncode == 0 and cle_export() is True, "1.15.200 : region reconvertie sans --update : noExport: true de nouveau (defaut)", (r.returncode, cle_export(), r.stdout[-200:]))

# ---------- vignettes, textures ----------
miniatures = tmp / "vignettes"; miniatures.mkdir()
(miniatures / "Alpha.jpg").write_bytes(octets(photo(40, 30), "JPEG"))
r = lancer("--only", "^Alpha$", "--force", "--thumbs", str(miniatures), "--lang", "en")
rapport(r.returncode == 0 and (site / "Alpha" / "Alpha.jpg").exists() and "Alpha/Alpha.jpg" in (site / "regions.json").read_text(encoding="utf-8"), "--thumbs : la vignette est copiee a cote de la region et reprise par la carte", (r.returncode, r.stdout[-300:]))
r = lancer("--only", "^Alpha$", "--force", "--tex-size", "128", "--lang", "en")
g, imgs = lire_glb(site / "Alpha" / "Alpha.glb") if (site / "Alpha" / "Alpha.glb").exists() else ({}, [])
tailles = [max(Image.open(io.BytesIO(x)).size) for x in imgs]
rapport(r.returncode == 0 and tailles == [128, 128, 64], "--tex-size 128 : textures reduites dans le GLB du site (128, 128, 64)", (r.returncode, tailles, r.stdout[-300:]))
log = (travail / "logs" / "Alpha.log").read_text(encoding="utf-8")
rapport("2 of 3 reduced to 128 pixels" in log, "journal : compte rendu de la reduction")
r = lancer("--only", "^Alpha$", "--force", "--tex-quality", "40", "--lang", "en")
g, imgs = lire_glb(site / "Alpha" / "Alpha.glb")
tailles = [Image.open(io.BytesIO(x)).size for x in imgs]
rapport(r.returncode == 0 and tailles == [(512, 384), (512, 512), (64, 64)] and [i["mimeType"] for i in g["images"]] == ["image/jpeg", "image/png", "image/jpeg"], "--tex-quality 40 seul : pixels d'origine, JPEG pour les opaques, transparente inchangee", (r.returncode, tailles, [i["mimeType"] for i in g["images"]]))

# ---------- --keep-work, --reuse-glb ----------
r = lancer("--only", "^Alpha$", "--force", "--keep-work", "--lang", "en")
rapport(r.returncode == 0 and (travail / "Alpha" / "Alpha.glb").exists(), "--keep-work : le GLB de travail est garde", (r.returncode, list(travail.glob("*"))))
if shutil.which("gltfpack") or shutil.which("npx"):      # 1.15.285 : region en un seul GLB compressee d'office dans le site ; le GLB de travail reste ordinaire
    x = lambda f: "EXT_meshopt_compression" in lire_glb(f)[0].get("extensionsUsed", [])
    rapport(x(site / "Alpha" / "Alpha.glb") and not x(travail / "Alpha" / "Alpha.glb"), "GLB du site compresse, GLB de travail ordinaire")
shutil.copy(travail / "Alpha" / "Alpha.glb", oars / "Gamma.glb")
sha_g2 = sha(oars / "Gamma.glb")
r = lancer("--only", "^Gamma$", "--reuse-glb", "--no-compress", "--lang", "en")
rapport(r.returncode == 0 and (site / "Gamma" / "Gamma.glb").exists() and sha(oars / "Gamma.glb") == sha_g2 == sha(site / "Gamma" / "Gamma.glb"), "--reuse-glb, --no-compress : le GLB present a cote de l'OAR est utilise, et laisse en place (copie, pas deplacement)", (r.returncode, r.stdout[-400:]))

# ---------- 1.16.15 : regions qui ont perdu des objets en altitude ou autour ----------
r = lancer("--missing-objects", "--lang", "fr")
rapport(r.returncode == 0 and "0 région(s) à refaire" in r.stdout, "--missing-objects : rien a reprendre", (r.returncode, r.stdout[-300:]))
with open(travail / "logs" / "Alpha.log", "a", encoding="utf-8") as f:
    f.write("[hors région] node 7 'Plate-forme' à [10.0, 2500.0, -20.0] retiré\n")
r = lancer("--missing-objects", "--lang", "fr")
rapport(r.returncode == 0 and "1 région(s) à refaire, 1 objet(s) à reprendre" in r.stdout and "[1/1] Alpha.oar" in r.stdout and "OK (" in r.stdout, "--missing-objects : la region concernee seulement", (r.returncode, r.stdout[-500:]))
r = lancer("--missing-objects", "--lang", "fr")
rapport(r.returncode == 0 and "0 région(s) à refaire" in r.stdout, "--missing-objects : une region refaite ne l'est pas de nouveau", (r.returncode, r.stdout[-300:]))

# ---------- 1.16.16 : lumieres seules ----------
r = lancer("--lights-only", "--lang", "fr"); f = site / "Alpha" / "Alpha.lights.json"; avant = f.stat().st_mtime_ns
rapport(r.returncode == 0 and "1 lumière(s), dont 0 au clic" in r.stdout and "0 en échec" in r.stdout, "--lights-only : lumieres refaites, regions du site seulement", (r.returncode, r.stdout[-500:]))
r = lancer("--lights-only", "--lang", "fr")
rapport(r.returncode == 0 and "0 région(s) refaite(s)" in r.stdout and f.stat().st_mtime_ns == avant, "--lights-only relance : deja fait", (r.returncode, r.stdout[-500:]))

# ---------- langues ----------
r = lancer("--only", "^Alpha$", "--force", "--lang", "fr")
log = (travail / "logs" / "Alpha.log").read_text(encoding="utf-8")
rapport(r.returncode == 0 and "terminé : 1 convertie(s), 0 sautée(s), 0 en échec" in r.stdout and "OK (glb" in r.stdout and "textures ordinaires" in log.split("=== ")[-1], "--lang fr : messages du script et journal des outils en francais", (r.stdout[-300:], log[-300:]))

# ---------- controle de version de oar2glb.py ----------
vieux = tmp / "outils_vieux"; vieux.mkdir()
for n in ("glb2html.py", "glb2tiles.py", "glb-stats.py"):
    shutil.copy(DIST / n, vieux / n)


def faux_oar2glb(version):
    (vieux / "oar2glb.py").write_text("import sys\nif '--version' in sys.argv:\n    print('oar2glb %s (13/11/2026), fingerprint abcd1234')\n    sys.exit(0)\nprint('ne fait rien')\n" % version, encoding="utf-8")


faux_oar2glb("1.10.19")
r = lancer("--tex-size", "128", "--dry-run", "--lang", "en", tools=vieux)
rapport(r.returncode != 0 and "1.10.19" in (r.stdout + r.stderr) and "1.10.20" in (r.stdout + r.stderr) and "too old for --tex-size" in (r.stdout + r.stderr), "oar2glb 1.10.19 + --tex-size : refuse, dit la version trouvee et la version requise", (r.returncode, (r.stdout + r.stderr)[-300:]))
faux_oar2glb("1.10.20")
r1 = lancer("--tex-size", "128", "--dry-run", "--lang", "en", tools=vieux)
r2 = lancer("--tex-quality", "40", "--dry-run", "--lang", "en", tools=vieux)
rapport(r1.returncode == 0 and r2.returncode != 0 and "1.10.21" in (r2.stdout + r2.stderr), "oar2glb 1.10.20 : --tex-size accepte, --tex-quality refuse (1.10.21 requise)", (r1.returncode, r2.returncode, (r2.stdout + r2.stderr)[-200:]))
faux_oar2glb("1.10.21")
r = lancer("--tex-quality", "40", "--dry-run", "--lang", "en", tools=vieux)
rapport(r.returncode == 0, "oar2glb 1.10.21 : --tex-quality accepte", (r.returncode, (r.stdout + r.stderr)[-200:]))
(vieux / "oar2glb.py").write_text("print('sans version')\n", encoding="utf-8")
r = lancer("--tex-size", "128", "--dry-run", "--lang", "en", tools=vieux)
rapport(r.returncode != 0 and "unknown version" in (r.stdout + r.stderr), "oar2glb sans numero de version lisible : refuse avec « unknown version »", (r.returncode, (r.stdout + r.stderr)[-200:]))
r = lancer("--dry-run", "--lang", "en", tools=vieux)
rapport(r.returncode == 0, "sans option de textures : aucun controle de version", (r.returncode, (r.stdout + r.stderr)[-200:]))

# ---------- delai depasse ----------
(vieux / "oar2glb.py").write_text("import time\ntime.sleep(20)\n", encoding="utf-8")
travail2 = tmp / "site_delai_work"
r = executer([sys.executable, str(OUTIL), str(oars), str(tmp / "site_delai"), "--only", "^Alpha$", "--timeout-min", "0.03", "--tools", str(vieux), "--lang", "en"])
log2 = (travail2 / "logs" / "Alpha.log").read_text(encoding="utf-8") if (travail2 / "logs" / "Alpha.log").exists() else ""
rapport(r.returncode == 1 and "TIMEOUT after 0.03 min" in log2 and "FAILED" in r.stdout, "--timeout-min : une etape trop longue est arretee, notee dans le journal, la region echoue", (r.returncode, r.stdout[-300:], log2[-200:]))

# ---------- erreurs ----------
def erreur(args, attendu, nom):
    r = executer([sys.executable, str(OUTIL), *args, "--lang", "en"])
    rapport(r.returncode != 0 and attendu in (r.stdout + r.stderr), nom, (r.returncode, (r.stdout + r.stderr)[-250:]))


vide = tmp / "vide"; vide.mkdir()
erreur([str(tmp / "absent"), str(tmp / "s1")], "not a folder", "dossier d'OAR absent : message clair")
erreur([str(vide), str(tmp / "s2")], "no .oar or .tgz file", "dossier sans OAR : message clair")
dou = tmp / "doubles"; dou.mkdir(); faire_oar(dou / "A b.oar"); faire_oar(dou / "A_b.oar")
erreur([str(dou), str(tmp / "s3")], "several OARs give the same region name", "deux OAR de meme nom de region : refuse avant tout travail")
erreur([str(oars), str(tmp / "s4"), "--tools", str(vide)], "not found", "outils introuvables : message clair")
erreur([str(oars), str(tmp / "s5"), "--tex-size", "5"], "--tex-size must be 0", "--tex-size 5 refuse")
erreur([str(oars), str(tmp / "s6"), "--tex-quality", "0"], "--tex-quality must be between 1 and 95", "--tex-quality 0 refuse")
rapport(not any((tmp / n).exists() for n in ("s1", "s2", "s3", "s4", "s5", "s6")), "erreurs : aucun site cree")

# ---------- --version, aide ----------
r = executer([sys.executable, str(OUTIL), "--version"])
rapport(r.returncode == 0 and r.stdout.startswith("oars2site "), "--version : oars2site et son numero", r.stdout + r.stderr)
r = executer([sys.executable, str(OUTIL), "--help", "--lang", "fr"])
aide = " ".join(r.stdout.split())
rapport(r.returncode == 0 and "--tex-size" in aide and "--dry-run" in aide and "docs/fr/CONVERTIR_OARS.md" in aide and "py.oars2site" not in aide, "--help en francais : options, exemple, renvoi vers le mode d'emploi, aucune cle brute", aide[:300])

# ---------- 1.15.82 : convoar introuvable : arret avant le premier OAR ; oar2glb.py --check-convoar ----------
nope = str(tmp / "pas_de_convoar" / "convoar.exe")
r = lancer("--force", "--lang", "en", "--oar2glb-arg=--convoar=" + nope, cible=tmp / "s_convoar")
rapport(r.returncode != 0 and "cannot find convoar: no region is converted" in (r.stdout + r.stderr) and "[1/" not in r.stdout and not (tmp / "s_convoar").exists(),
        "1.15.82 : convoar introuvable : arret avant le premier OAR, aucun site cree", (r.returncode, (r.stdout + r.stderr)[-400:]))
journal = DIST / "oar2glb.log"
avant = journal.stat().st_mtime if journal.exists() else None
r1 = executer([sys.executable, str(DIST / "oar2glb.py"), "--check-convoar", "--convoar=" + str(fake)])
r2 = executer([sys.executable, str(DIST / "oar2glb.py"), "--check-convoar", "--convoar", nope])
rapport(r1.returncode == 0 and str(fake) in r1.stdout and r2.returncode == 1 and nope in r2.stdout and (journal.stat().st_mtime if journal.exists() else None) == avant,
        "1.15.82 : oar2glb.py --check-convoar : 0 si convoar existe, 1 sinon, aucun journal ecrit", (r1.returncode, r1.stdout[-200:], r2.returncode, r2.stdout[-200:]))

# ---------- 1.15.81 : OAR reconverti sans lumiere : l'ancien NOM.lights.json est retire du site ----------
faire_oar(oars / "Alpha.oar")
r = lancer("--only", "^Alpha$", "--force", "--lang", "en")
rapport(r.returncode == 0 and (site / "Alpha" / "Alpha.config.json").exists() and not lj.exists(), "1.15.81 : reconversion sans lumiere : Alpha.lights.json retire du site", (r.returncode, r.stdout[-300:]))
rapport(not tj.exists(), "1.16.29 : reconversion sans panneau : Alpha.teleports.json retire du site")
rapport(not pj.exists() and not (site / "Alpha" / "Alpha.particles").exists(), "1.15.240 : reconversion sans particules : Alpha.particles.json et Alpha.particles/ retires du site")

# ---------- 1.15.230 : vrai nom de l'OAR dans la carte (titre de la config) ; une mise a jour ne le donne pas ; noms_regions.py corrige un regions.json deja fait ----------
sn = tmp / "site_noms"
r = lancer("--only", "^Beta Beach$", "--lang", "en", cible=sn)
lire_j = lambda p: json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
cb = lire_j(sn / "Beta_Beach" / "Beta_Beach.config.json")
carte = {x.get("url"): x.get("name") for x in lire_j(sn / "regions.json").get("regions", [])}
rapport(r.returncode == 0 and cb.get("title") == "Beta Beach" and carte.get("index.html?region=Beta_Beach/Beta_Beach") == "Beta Beach",
        "1.15.230 : Beta Beach.oar : dossier Beta_Beach, titre et nom dans la carte « Beta Beach »", (r.returncode, cb.get("title"), carte))
cfa = lire_j(site / "Alpha" / "Alpha.config.json")
rapport("title" not in cfa, "1.15.230 : Alpha.oar : nom identique au dossier, pas de titre ajoute", cfa.get("title"))
cb["title"] = "Titre choisi"; (sn / "Beta_Beach" / "Beta_Beach.config.json").write_text(json.dumps(cb), encoding="utf-8")
r = lancer("--only", "^Beta Beach$", "--force", "--lang", "en", "--html-arg=--update", cible=sn)
lb = (tmp / "site_noms_work" / "logs" / "Beta_Beach.log").read_text(encoding="utf-8") if (tmp / "site_noms_work" / "logs" / "Beta_Beach.log").exists() else ""
appels = [l for l in lb.splitlines() if l.startswith("$ ") and "glb2html.py" in l and "--shared-shell" in l]
rapport(r.returncode == 0 and appels and "--title" not in appels[-1] and lire_j(sn / "Beta_Beach" / "Beta_Beach.config.json").get("title") == "Titre choisi",
        "1.15.230 : mise a jour (--html-arg=--update) : pas de --title, le titre de la config est garde", (r.returncode, appels[-1:] if appels else lb[-300:]))
NR = ROOT / "noms_regions.py"
rs = tmp / "noms_site"; rs.mkdir()
for n in ("Anawigi's Garden", "Green_Valley", "Manuel Nom"):
    faire_oar(rs / (n + ".oar"))
avant = {"showUrl": False, "regions": [{"id": "a", "name": "Anawigi_s_Garden", "url": "index.html?region=Anawigi_s_Garden/Anawigi_s_Garden"},
                                        {"id": "g", "name": "Green_Valley", "url": "index.html?region=Green_Valley/Green_Valley"},
                                        {"id": "m", "name": "Mon nom", "url": "index.html?region=Manuel_Nom/Manuel_Nom"},
                                        {"id": "s", "name": "Sans_Oar", "url": "index.html?region=Sans_Oar/Sans_Oar"},
                                        {"id": "x", "name": "Externe", "url": "https://exemple.invalid/index.html?region=Green_Valley/Green_Valley"}]}
brut = json.dumps(avant, ensure_ascii=False, indent=1).replace("\n", "\r\n").encode("utf-8")
(rs / "regions.json").write_bytes(brut)
r = executer([sys.executable, str(NR), str(rs), str(rs), "--dry-run"])
rapport(r.returncode == 0 and "Anawigi's Garden" in r.stdout and (rs / "regions.json").read_bytes() == brut and not list(rs.glob("regions.json.bak-*")),
        "noms_regions --dry-run : montre les noms, n'ecrit rien", r.stdout + r.stderr)
r = executer([sys.executable, str(NR), str(rs), str(rs)])
apres = (rs / "regions.json").read_bytes()
nm = {x["id"]: x["name"] for x in json.loads(apres.decode("utf-8"))["regions"]}
rapport(r.returncode == 0 and nm == {"a": "Anawigi's Garden", "g": "Green Valley", "m": "Mon nom", "s": "Sans_Oar", "x": "Externe"} and b"\r\n" in apres and apres.count(b"\n") == apres.count(b"\r\n")
        and len(list(rs.glob("regions.json.bak-*"))) == 1 and "Sans_Oar" in r.stdout,
        "noms_regions : noms d'OAR remis (apostrophe, _ en espaces) ; nom choisi, fiche sans OAR et fiche externe intacts ; fins de ligne CRLF gardees ; une copie", (nm, r.stdout + r.stderr))
r = executer([sys.executable, str(NR), str(rs), str(rs)])
rapport(r.returncode == 0 and "Rien a ecrire" in r.stdout and len(list(rs.glob("regions.json.bak-*"))) == 1, "noms_regions une seconde fois : rien a ecrire", r.stdout)

print("\nRÉSULTAT : " + ("tout est passé" if not bad else f"ÉCHEC ({bad})"))
sys.exit(1 if bad else 0)
