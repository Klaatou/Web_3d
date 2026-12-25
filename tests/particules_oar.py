#!/usr/bin/env python3
"""Tests 1.15.240 : systemes de particules des OAR (oar2glb : decodage du bloc PSBlock, X.particles.json, textures en PNG, --particles-only, --no-particles).

Verifie :
1.  particules_decoder : ancien format (86 octets) et nouveau (taille du systeme, eclat, melange) relus aux valeurs de la visionneuse (nombres a virgule fixe) ;
    crc 0 : systeme nul ; taille de systeme inconnue, octets en trop, bloc tronque : illisible ; bloc vide : nul ;
2.  particules_json : position et rotation monde en glTF (racine, puis partie liee : rotation racine x locale), omega et acceleration en glTF, couleurs de 0 a 1,
    drapeaux nommes, motif, cible d'un autre objet (position), cible = la prim elle-meme ou absente : pas de cle ; objet hors region ignore ; illisibles comptes ;
3.  oar2glb --particles-only sur un OAR fabrique : X.particles.json et X.particles/<uuid>.png (texture de l'OAR, reduite a 256 px, transparence gardee),
    texture absente de l'OAR : null ; deuxieme passage sans particules : fichier et dossier retires ; --particles-only avec --diag : refus.
Non teste : convoar (conversion complete : par tests/oars2site.py avec un faux convoar), vrais OAR, Windows. Lancer : python tests/particules_oar.py
"""
import base64, io, json, math, os, struct, subprocess, sys, tarfile, tempfile, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

sys.path.insert(0, str(ROOT / "tools"))
import oar2glb


def fx(v, signe, ib, fb):
    tot = ib + fb + (1 if signe else 0)
    n = int(round((v + ((1 << ib) if signe else 0)) * (1 << fb)))
    return struct.pack("<B" if tot <= 8 else "<H" if tot <= 16 else "<I", n)


U = lambda u: uuid.UUID(u).bytes
TEX = "11111111-2222-3333-4444-555555555555"
NUL = "00000000-0000-0000-0000-000000000000"


def sysb(crc=1, sflags=2, motif=8, tex=TEX, cible=NUL, accel=(0, 0, -0.5), omega=(0, 0, 0.25)):
    return (struct.pack("<IIB", crc, sflags, motif) + fx(0, 0, 8, 8) + fx(0, 0, 8, 8) + fx(0.25, 0, 3, 5) + fx(0.5, 0, 3, 5) + fx(0.1, 0, 8, 8) + fx(0.5, 0, 8, 8)
            + fx(0.5, 0, 8, 8) + fx(1.5, 0, 8, 8) + bytes([10]) + b"".join(fx(c, 1, 8, 7) for c in omega) + b"".join(fx(c, 1, 8, 7) for c in accel) + U(tex) + U(cible))


def partb(flags=0x103):
    return struct.pack("<I", flags) + fx(2, 0, 8, 8) + bytes([255, 128, 0, 255, 255, 0, 0, 0]) + fx(0.5, 0, 3, 5) + fx(0.25, 0, 3, 5) + fx(0.125, 0, 3, 5) + fx(0.125, 0, 3, 5)


ANCIEN = sysb() + partb()
NOUVEAU = struct.pack("<i", 68) + sysb(motif=2) + struct.pack("<i", 22) + partb(0x30500) + bytes([204, 51]) + bytes([7, 0])


def test_decodage():
    print("--- 1. decodage")
    d = oar2glb.particules_decoder(ANCIEN)
    rapport(len(ANCIEN) == 86 and d and d["pattern"] == 8 and abs(d["innerAngle"] - 0.25) < 1e-9 and abs(d["outerAngle"] - 0.5) < 1e-9 and d["burstCount"] == 10
            and abs(d["burstRate"] - 26 / 256) < 1e-9 and d["speedMin"] == 0.5 and d["speedMax"] == 1.5 and d["accel"] == [0, 0, -0.5] and d["omega"] == [0, 0, 0.25]
            and d["texture"] == TEX and d["maxAge"] == 2 and d["startColor"] == [255, 128, 0, 255] and d["startScale"] == [0.5, 0.25] and d["endScale"] == [0.125, 0.125]
            and d["pflags"] == 0x103 and d["sflags"] == 2, "ancien format (86 octets) : valeurs de la visionneuse", d)
    d = oar2glb.particules_decoder(NOUVEAU)
    rapport(d and d["pattern"] == 2 and d["glow"] == [0.8, 0.2] and d["blend"] == [7, 0] and d["pflags"] == 0x30500, "nouveau format : eclat et melange", d)
    nul = struct.pack("<i", 68) + sysb(crc=0) + struct.pack("<i", 18) + partb()
    rapport(oar2glb.particules_decoder(nul) == {} and oar2glb.particules_decoder(b"") == {}, "crc 0 ou bloc vide : systeme nul")
    mauvais = [struct.pack("<i", 70) + sysb(), struct.pack("<i", 68) + sysb() + struct.pack("<i", 20) + partb() + b"\0\0", NOUVEAU[:60], b"\0" * 200]
    rapport(all(oar2glb.particules_decoder(b) is None for b in mauvais), "taille de systeme inconnue, octets en trop, tronque, trop long : illisible")


def partie(nom, uu, pos, rot=(0, 0, 0, 1), ps=None):
    return {"name": nom, "uuid": uu, "wpos": list(pos), "gpos": list(pos), "rot": list(rot), "ps": ps}


def test_json():
    print("--- 2. particules_json")
    s2 = math.sqrt(0.5)
    a = oar2glb.particules_decoder(sysb(cible="aaaaaaaa-0000-0000-0000-000000000009") + partb())
    b = oar2glb.particules_decoder(sysb(cible="aaaaaaaa-0000-0000-0000-000000000002", tex=NUL) + partb(0x500))
    c = oar2glb.particules_decoder(sysb(cible="aaaaaaaa-0000-0000-0000-000000000099") + partb())
    scan = {"groups": [
        {"parts": [partie("racine", "aaaaaaaa-0000-0000-0000-000000000001", (10, 20, 30), (0, 0, s2, s2), a),
                   partie("enfant", "aaaaaaaa-0000-0000-0000-000000000002", (11, 20, 30), (s2, 0, 0, s2), b)]},
        {"parts": [partie("cible", "aaaaaaaa-0000-0000-0000-000000000009", (50, 60, 25))]},
        {"parts": [partie("absente", "aaaaaaaa-0000-0000-0000-000000000003", (5, 5, 5), ps=c)]},
        {"parts": [partie("loin", "aaaaaaaa-0000-0000-0000-000000000004", (9000, 5, 5), ps=a)]},
        {"parts": [partie("casse", "aaaaaaaa-0000-0000-0000-000000000005", (6, 6, 6), ps={"illisible": True})]}]}
    j, tex, ill = oar2glb.particules_json(scan, (256, 256), 4096)
    src = {e["name"]: e for e in j["sources"]} if j else {}
    rapport(set(src) == {"racine", "enfant", "absente"} and ill == 1 and tex == {TEX}, "trois sources (hors region ignoree), une illisible comptee, une texture voulue", (set(src), ill, tex))
    r, e = src.get("racine", {}), src.get("enfant", {})
    rapport(r.get("position") == [10.0, 30.0, -20.0] and all(abs(x - y) < 1e-4 for x, y in zip(r.get("rotation", []), [0, s2, 0, s2])),
            "racine : position glTF (X, Z, -Y), rotation de 90 deg autour de z d'OpenSim = autour de Y de glTF", r.get("rotation"))
    # enfant : racine (90 deg z) x locale (90 deg x) ; en glTF : (qx, qz, -qy, qw)
    q = oar2glb._q_mul([0, 0, s2, s2], [s2, 0, 0, s2])
    rapport(all(abs(x - y) < 1e-4 for x, y in zip(e.get("rotation", []), [q[0], q[2], -q[1], q[3]])), "partie liee : rotation monde = racine x locale, mise en glTF", e.get("rotation"))
    rapport(r.get("omega") == [0.0, 0.25, 0.0] and r.get("accel") == [0.0, -0.5, 0.0], "omega et acceleration en glTF (z d'OpenSim = Y)", (r.get("omega"), r.get("accel")))
    rapport(r.get("startColor") == [1.0, round(128 / 255, 4), 0.0, 1.0] and r.get("flags") == ["interpColor", "interpScale", "emissive"] and r.get("pattern") == "cone"
            and r.get("newAngle") is True and r.get("objectRelative") is False and r.get("texture") == TEX + ".png" and r.get("speed") == [0.5, 1.5],
            "couleurs de 0 a 1, drapeaux nommes, motif cone, nouveaux angles, texture", r)
    rapport(r.get("target") == [50.0, 25.0, -60.0] and "target" not in e and "target" not in src.get("absente", {}),
            "cible d'un autre objet : sa position ; cible = la prim elle-meme ou absente de l'OAR : pas de cle", (r.get("target"), e.get("target")))
    rapport(e.get("texture") is None and e.get("flags") == ["emissive", "ribbon"], "texture nulle : null (texture par defaut de la page) ; drapeau ruban", e)
    j2, _, _ = oar2glb.particules_json({"groups": [{"parts": [partie("x", "u", (1, 1, 1))]}]}, (256, 256), 4096)
    rapport(j2 is None, "aucune source : rien")


def faire_oar(chemin, avec=True):
    from PIL import Image
    im = Image.new("RGBA", (512, 512), (255, 200, 100, 0))
    for y in range(128, 384):
        for x in range(128, 384):
            im.putpixel((x, y), (255, 200, 100, 255))
    bo = io.BytesIO(); im.save(bo, "PNG"); png = bo.getvalue()
    absente = "99999999-0000-0000-0000-000000000000"
    def xml(nom, uu, pos, blk):
        return ("<SceneObjectGroup><RootPart><SceneObjectPart><UUID><Guid>%s</Guid></UUID><Name>%s</Name><GroupPosition><X>%s</X><Y>%s</Y><Z>%s</Z></GroupPosition>"
                "<OffsetPosition><X>0</X><Y>0</Y><Z>0</Z></OffsetPosition><RotationOffset><X>0</X><Y>0</Y><Z>0</Z><W>1</W></RotationOffset><Scale><X>1</X><Y>1</Y><Z>1</Z></Scale>"
                "<ParticleSystem>%s</ParticleSystem></SceneObjectPart></RootPart><OtherParts/></SceneObjectGroup>" % (uu, nom, pos[0], pos[1], pos[2], base64.b64encode(blk).decode())).encode()
    with tarfile.open(chemin, "w:gz") as t:
        def ajout(n, d):
            ti = tarfile.TarInfo(n); ti.size = len(d); t.addfile(ti, io.BytesIO(d))
        ajout("archive.xml", b"<archive><region_info><size_in_meters>256,256</size_in_meters></region_info></archive>")
        if avec:
            ajout("objects/feu.xml", xml("feu", "aaaaaaaa-0000-0000-0000-000000000001", (10, 20, 30), ANCIEN))
            ajout("objects/fumee.xml", xml("fumee", "aaaaaaaa-0000-0000-0000-000000000002", (12, 20, 30), sysb(tex=absente) + partb()))
            ajout("assets/%s_texture.jp2" % TEX, png)


def test_cli():
    print("--- 3. oar2glb --particles-only")
    try:
        import PIL  # noqa
    except ImportError:
        rapport(False, "Pillow absent : test 3 non joue")
        return
    d = pathlib.Path(tempfile.mkdtemp(prefix="particules_"))
    oar = d / "Region Test.oar"
    faire_oar(oar)
    r = subprocess.run([sys.executable, str(ROOT / "dist" / "oar2glb.py"), str(oar), "--particles-only", "--nopause", "--lang", "fr"], capture_output=True, text=True)
    pj, pd = d / "Region Test.particles.json", d / "Region Test.particles"
    j = json.loads(pj.read_text(encoding="utf-8")) if pj.exists() else {}
    src = {e["name"]: e for e in j.get("sources", [])}
    rapport(r.returncode == 0 and "[particules] 2 source(s), 1 texture(s) en PNG, 1 texture(s) absente(s)" in r.stdout and j.get("version") == 1 and j.get("frame") == "gltf",
            "X.particles.json ecrit, message du journal", (r.returncode, r.stdout[-400:], r.stderr[-400:]))
    rapport(src.get("feu", {}).get("texture") == TEX + ".png" and src.get("fumee", {}).get("texture") is None, "texture de l'OAR : PNG ; texture absente : null", src)
    png = pd / (TEX + ".png")
    if png.exists():
        from PIL import Image
        im = Image.open(png)
        rapport(im.size == (256, 256) and im.mode == "RGBA" and im.getpixel((10, 10))[3] == 0 and im.getpixel((128, 128))[3] == 255, "PNG reduit a 256 px, transparence gardee", (im.size, im.mode))
    else:
        rapport(False, "PNG de la texture ecrit", sorted(p.name for p in d.rglob("*")))
    faire_oar(oar, avec=False)
    r = subprocess.run([sys.executable, str(ROOT / "dist" / "oar2glb.py"), str(oar), "--particles-only", "--nopause", "--lang", "fr"], capture_output=True, text=True)
    rapport(r.returncode == 0 and not pj.exists() and not pd.exists() and "aucun système de particules" in r.stdout, "OAR sans particules : fichier et dossier retires", (r.stdout[-300:], sorted(p.name for p in d.iterdir())))
    r = subprocess.run([sys.executable, str(ROOT / "dist" / "oar2glb.py"), str(oar), "--particles-only", "--diag", "--nopause", "--lang", "fr"], capture_output=True, text=True)
    rapport(r.returncode != 0 and "--particles-only" in (r.stdout + r.stderr), "--particles-only avec --diag : refus", (r.returncode, (r.stdout + r.stderr)[-200:]))


test_decodage()
test_json()
test_cli()
sys.exit(1 if h37.bad else 0)
