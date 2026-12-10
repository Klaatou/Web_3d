#!/usr/bin/env python3
"""Test 1.15.76 : tools/regions_a_refaire.py, critere des sculpts (sans option) et des lumieres (--lumieres). Ne lance ni convoar ni navigateur.
1.15.77 : la marque des sculpts est sculptUV ; une vue d'ensemble qui n'a que sculptV (1.15.15) est a refaire.
1.15.79 : avec le seul dossier des OAR, rapport par OAR (sculpts, dont a texture tournee de 90 ou 270 degres, lumieres, projecteurs), sans GLB ni site.
1.15.80 : commandes avec le dossier des outils (--outils, par defaut dist\\ du depot) : ligne PowerShell oar2glb.py sans site, oars2site.py avec site.
1.15.82 : pas de commande si oar2glb.py du dossier est trop ancien ou ne trouve pas convoar ; --lancer lance oar2glb.py OAR par OAR, ou oars2site.py
avec le site (faux outils qui notent leurs arguments).

Verifie : sans option, une region a sculpts sans site est "pas encore dans le site", une region sans sculpt "ok" (comportement d'avant) ;
avec --lumieres, une region a lumieres est "A RESCANNER" avec son nombre de lumieres et de projecteurs (lumiere en XML, lumiere par le
parametre 0x20 seul, projecteur 0x40), LightEntry false non comptee, une region sans lumiere "ok", aucune commande oars2site donnee.

Lancer : python tests/regions_a_refaire.py
"""
import base64, io, json, os, pathlib, struct, subprocess, sys, tarfile, tempfile, uuid

ROOT = pathlib.Path(__file__).resolve().parent.parent
bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)), flush=True)


def ep(*params):
    d = bytes([len(params)])
    for typ, data in params:
        d += struct.pack("<Hi", typ, len(data)) + data
    return base64.b64encode(d).decode()


LUM = ("<LightColorR>1</LightColorR><LightColorG>1</LightColorG><LightColorB>1</LightColorB><LightRadius>10</LightRadius>"
       "<LightCutoff>0</LightCutoff><LightFalloff>0.75</LightFalloff><LightIntensity>1</LightIntensity><LightEntry>%s</LightEntry>")
P20 = (0x20, bytes([255, 255, 255, 255]) + struct.pack("<fff", 10, 0, 0.75))
P40 = (0x40, uuid.uuid4().bytes + struct.pack("<fff", 1.0, 0, 0))


def part(nom, shape):
    v = lambda t, a, k="XYZ": "<%s>" % t + "".join("<%s>%s</%s>" % (c, x, c) for c, x in zip(k, a)) + "</%s>" % t
    return ("<SceneObjectPart><UUID><Guid>%s</Guid></UUID><Name>%s</Name>%s%s%s<Shape>%s</Shape></SceneObjectPart>"
            % (uuid.uuid4(), nom, v("GroupPosition", [10, 10, 25]), v("OffsetPosition", [0, 0, 0]), v("RotationOffset", [0, 0, 0, 1], "XYZW"), shape))


def oar(chemin, shapes):
    with tarfile.open(str(chemin), "w:gz") as t:
        def add(n, d):
            ti = tarfile.TarInfo(n)
            ti.size = len(d)
            t.addfile(ti, io.BytesIO(d))
        add("archive.xml", b"<archive/>")
        for i, sh in enumerate(shapes):
            add("objects/o_%d.xml" % i, ("<SceneObjectGroup><RootPart>%s</RootPart><OtherParts/></SceneObjectGroup>" % part("p%d" % i, sh)).encode())


def te(rot16):
    # TextureEntry minimal : texture, couleur, repetitions 1, decalages 0, rotation (uint16, 8192 = 90 degres)
    d = bytes(16) + b"\x00" + bytes(4) + b"\x00" + struct.pack("<f", 1) + b"\x00" + struct.pack("<f", 1) + b"\x00"
    d += struct.pack("<h", 0) + b"\x00" + struct.pack("<h", 0) + b"\x00" + struct.pack("<H", rot16) + b"\x00"
    return "<TextureEntry>%s</TextureEntry>" % base64.b64encode(d).decode()


def lancer(*args):
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "regions_a_refaire.py")] + [str(a) for a in args], capture_output=True, timeout=120)
    return r.returncode, r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")


with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    oars, site = tmp / "oars", tmp / "site"
    oars.mkdir()
    site.mkdir()
    oar(oars / "Arbres.oar", ["<SculptEntry>true</SculptEntry><SculptType>3</SculptType>"])
    oar(oars / "Scene.oar", [LUM % "true", LUM % "true" + "<ExtraParams>%s</ExtraParams>" % ep(P20, P40),
                             "<ExtraParams>%s</ExtraParams>" % ep(P20), LUM % "false" + "<ExtraParams>%s</ExtraParams>" % ep(P20)])
    oar(oars / "Vide.oar", ["<SculptType>0</SculptType>" + LUM % "false"])
    (site / "Scene").mkdir()
    (site / "Scene" / "Scene.config.json").write_text("{}", encoding="utf-8")

    rc, out = lancer(oars, site)
    lignes = out.splitlines()
    rapport(rc == 0 and any("pas encore dans le site" in l and "Arbres.oar" in l for l in lignes)
            and any(l.startswith("ok (aucun sculpt)") and "Scene.oar" in l for l in lignes), "sans option : critere des sculpts inchange", out)

    rc, out = lancer(oars, site, "--lumieres")
    lignes = out.splitlines()
    l_sc = [l for l in lignes if "Scene.oar" in l]
    rapport(rc == 0 and l_sc and "A RESCANNER (3 lumiere(s), dont 1 projecteur(s))" in l_sc[0] and "pas encore dans le site" not in l_sc[0],
            "--lumieres : 3 lumieres (XML, XML + 0x40, 0x20 seul), LightEntry false non comptee", out)
    rapport(any(l.startswith("ok (aucune lumiere)") and "Arbres.oar" in l for l in lignes)
            and any(l.startswith("ok (aucune lumiere)") and "Vide.oar" in l for l in lignes), "--lumieres : regions sans lumiere ok", out)
    rapport("3 OAR (sous-dossiers compris) : 1 a rescanner (3 lumiere(s) en tout" in out and "oars2site" not in out
            and ('"%s" --lights-only --output "%s"' % (oars / "Scene.oar", site / "Scene" / "Scene.lights.json")) in out,
            "--lumieres : bilan, commande oar2glb.py --lights-only vers site\\Scene\\Scene.lights.json (1.15.90), aucune commande oars2site", out)
    # 1.15.77 : marque des sculpts : sculptUV seule vaut correction (sculptV, 1.15.15, ne suffit plus)
    import json as _json
    def glb(chemin, extras):
        js = _json.dumps({"asset": {"version": "2.0", "extras": extras}}).encode()
        js += b" " * (-len(js) % 4)
        chemin.write_bytes(b"glTF" + struct.pack("<II", 2, 20 + len(js)) + struct.pack("<I4s", len(js), b"JSON") + js)
    (site / "Arbres").mkdir()
    (site / "Arbres" / "Arbres.config.json").write_text("{}", encoding="utf-8")
    glb(site / "Arbres" / "Arbres.overview.glb", {"sculptV": 3})
    rc, out = lancer(oars, site)
    rapport(any("A REFAIRE (ancien, marque)" in l and "Arbres.oar" in l for l in out.splitlines()), "marque sculptV seule (1.15.15) : a refaire", out)
    glb(site / "Arbres" / "Arbres.overview.glb", {"sculptUV": 3})
    rc, out = lancer(oars, site)
    rapport(any("ok (corrige, marque)" in l and "Arbres.oar" in l for l in out.splitlines()), "marque sculptUV (1.15.77) : corrigee", out)
    # 1.15.78 : X.tiles.json decide quand il est la (glb2tiles y recopie la marque ; la vue d'ensemble peut la perdre a la compression)
    (site / "Arbres" / "Arbres.tiles.json").write_text('{"version": 1, "tiles": []}', encoding="utf-8")
    rc, out = lancer(oars, site)
    rapport(any("A REFAIRE (ancien, marque)" in l and "Arbres.oar" in l for l in out.splitlines()), "1.15.78 : X.tiles.json sans marque : a refaire (meme si la vue d'ensemble l'a)", out)
    (site / "Arbres" / "Arbres.tiles.json").write_text('{"version": 1, "sculptUV": 3, "tiles": []}', encoding="utf-8")
    (site / "Arbres" / "Arbres.overview.glb").unlink()
    rc, out = lancer(oars, site)
    rapport(any("ok (corrige, marque)" in l and "Arbres.oar" in l for l in out.splitlines()), "1.15.78 : marque sculptUV dans X.tiles.json : corrigee", out)
    (site / "Arbres" / "Arbres.tiles.json").unlink()
    glb(site / "Arbres" / "Arbres.glb", {"sculptUV": 3})
    rc, out = lancer(oars, site)
    rapport(any("ok (corrige, marque)" in l and "Arbres.oar" in l for l in out.splitlines()), "1.15.78 : region sans tuiles, marque dans NOM.glb : corrigee", out)
    glb(site / "Arbres" / "Arbres.glb", {"sculptV": 3})
    rc, out = lancer(oars, site)
    rapport(any("A REFAIRE (ancien, marque)" in l and "Arbres.oar" in l for l in out.splitlines()), "1.15.78 : region sans tuiles, sculptV seule : a refaire", out)
    (site / "Scene" / "Scene.config.json").unlink()
    rc, out = lancer(oars, site, "--lumieres")
    rapport(any("Scene.oar" in l and "pas encore dans le site" in l for l in out.splitlines()), "--lumieres : region absente du site signalee", out)

# --- 1.15.79 : rapport sur les seuls OAR
with tempfile.TemporaryDirectory() as tmp:
    oars = pathlib.Path(tmp)
    SC = "<SculptEntry>true</SculptEntry><SculptType>3</SculptType>"
    oar(oars / "Palmes.oar", [SC + te(8192), SC + te(16384), SC, SC + te(24576) + LUM % "true", "<SculptEntry>false</SculptEntry><SculptType>3</SculptType>" + te(8192)])
    oar(oars / "Scene.oar", [LUM % "true", LUM % "true" + "<ExtraParams>%s</ExtraParams>" % ep(P20, P40)])
    oar(oars / "Vide.oar", ["<SculptType>0</SculptType>"])
    (oars / "Casse.oar").write_bytes(b"pas une archive")
    rc, out = lancer(oars)
    lignes = out.splitlines()
    l_pa = [l for l in lignes if "Palmes.oar" in l]
    rapport(rc == 0 and l_pa and l_pa[0].startswith("A RECONVERTIR") and "sculpts 4 (dont 2 a texture tournee), lumieres 1 (dont 0 projecteur(s))" in l_pa[0],
            "OAR seuls : sculpts comptes, tournes de 90 et 270 degres (pas 0 ni 180), lumiere", out)
    l_sc = [l for l in lignes if "Scene.oar" in l]
    rapport(l_sc and l_sc[0].startswith("lumieres (voir --lumieres)") and "lumieres 2 (dont 1 projecteur(s))" in l_sc[0], "OAR seuls : lumieres seules", out)
    rapport(any(l.startswith("rien") and "Vide.oar" in l for l in lignes) and any(l.startswith("ILLISIBLE") and "Casse.oar" in l for l in lignes), "OAR seuls : rien, illisible", out)
    rapport("4 OAR : 1 a reconvertir (sculpts), dont 1 avec des sculpts a texture tournee" in out and "2 avec des lumieres (3 en tout)" in out and "; 1 sans rien." in out
            and "A reconvertir : Palmes" in out and "oars2site" not in out, "OAR seuls : bilan", out[-600:])
    # 1.15.80 : une ligne PowerShell avec oar2glb.py du dossier des outils (par defaut dist\\ du depot)
    attendu = 'foreach ($o in @("%s")) { python "%s" $o --nopause }' % (oars / "Palmes.oar", ROOT / "dist" / "oar2glb.py")
    rapport(attendu in out.splitlines(), "1.15.80 : commande PowerShell, oar2glb.py de dist\\ par defaut, seul l'OAR a reconvertir", out[-500:])
    outils = pathlib.Path(tmp) / "outils $x"
    outils.mkdir()
    rc, out = lancer(oars, "--outils", outils)
    rapport(rc == 0 and "oar2glb.py introuvable dans %s : commande non donnee" % outils in out and "foreach" not in out, "1.15.80 : --outils sans oar2glb.py : commande non donnee, message", out[-400:])
    # 1.15.82 : faux oar2glb.py (version, --check-convoar selon convoar\\convoar.exe a cote, sinon note ses arguments) et faux oars2site.py
    FAUX = ("import sys, os, json\nici = os.path.dirname(os.path.abspath(__file__))\nif '--version' in sys.argv:\n    print('oar2glb %s (09/12/2026)')\n    sys.exit(0)\n"
            "if '--check-convoar' in sys.argv:\n    sys.exit(0 if os.path.exists(os.path.join(ici, 'convoar', 'convoar.exe')) else 1)\n"
            "open(os.path.join(ici, 'appels.txt'), 'a', encoding='utf-8').write(json.dumps([os.path.basename(__file__)] + sys.argv[1:]) + '\\n')\n"
            "sys.exit(3 if any('Casse' in a for a in sys.argv) else 0)\n")
    (outils / "oar2glb.py").write_text(FAUX % "1.15.81", encoding="utf-8")
    rc, out = lancer(oars, "--outils", outils)
    rapport(rc == 0 and "est en version 1.15.81 : 1.15.82 ou plus recente requise" in out and "foreach" not in out, "1.15.82 : oar2glb.py trop ancien : commande non donnee", out[-400:])
    (outils / "oar2glb.py").write_text(FAUX % "1.15.82", encoding="utf-8")
    rc, out = lancer(oars, "--outils", outils)
    rapport(rc == 0 and "ne trouve pas convoar : commande non donnee" in out and "foreach" not in out, "1.15.82 : convoar introuvable : commande non donnee", out[-400:])
    (outils / "convoar").mkdir()
    (outils / "convoar" / "convoar.exe").write_bytes(b"")
    rc, out = lancer(oars, "--outils", outils)
    rapport(rc == 0 and ('{ python "%s" $o --nopause }' % str(outils / "oar2glb.py").replace("$", "`$")) in out and "Palmes.oar" in out,
            "1.15.80 : --outils DOSSIER cite dans la commande ($ neutralise pour PowerShell)", out[-400:])
    site = pathlib.Path(tmp) / "site"
    site.mkdir()
    (site / "Palmes").mkdir()
    (site / "Palmes" / "Palmes.config.json").write_text("{}", encoding="utf-8")
    rc, out = lancer(oars, site, "--outils", outils, "--avant", "01/01/2100")
    rapport(rc == 0 and "oars2site.py introuvable" in out, "1.15.80 : avec site, oars2site.py absent du dossier des outils : message", out[-300:])
    (outils / "oars2site.py").write_text(FAUX % "1.15.82", encoding="utf-8")
    rc, out = lancer(oars, site, "--outils", outils, "--avant", "01/01/2100")
    rapport(rc == 0 and ('python "%s" "%s" "%s" --force --only "^(Palmes)$"' % (str(outils / "oars2site.py").replace("$", "`$"), oars, site)) in out,
            "1.15.80 : avec site, commande oars2site.py du dossier des outils", out[-400:])
    appels = outils / "appels.txt"
    rapport(not appels.exists(), "1.15.82 : sans --lancer, rien n'est lance")

    def lus():
        l = [json.loads(x) for x in appels.read_text(encoding="utf-8").splitlines()] if appels.exists() else []
        if appels.exists():
            appels.unlink()
        return l
    rc, out = lancer(oars, site, "--outils", outils, "--avant", "01/01/2100", "--lancer")
    rapport(rc == 0 and lus() == [["oars2site.py", str(oars), str(site), "--force", "--only", "^(Palmes)$"]], "1.15.82 : --lancer avec le site : oars2site.py lance une fois, memes arguments", out[-300:])
    rc, out = lancer(oars, "--outils", outils, "--lancer")
    rapport(rc == 0 and lus() == [["oar2glb.py", str(oars / "Palmes.oar"), "--nopause"]] and "--lancer : 1 OAR converti(s), 0 echec(s)" in out,
            "1.15.82 : --lancer sans site : oar2glb.py sur chaque OAR a reconvertir, bilan", out[-300:])
    oar(oars / "Casse2.oar", [SC])
    rc, out = lancer(oars, "--outils", outils, "--lancer")
    rapport(rc == 1 and len(lus()) == 2 and "--lancer : 1 OAR converti(s), 1 echec(s) : Casse2.oar" in out, "1.15.82 : --lancer : un echec est compte, code 1, les autres continuent", out[-300:])

    # --- 1.15.90 : --lumieres sans site, sous-dossiers compris ; oar2glb.py --lights-only (sans convoar) ; fichier a jour = generator 1.15.90 ou plus
    (oars / "Casse.oar").unlink()
    (oars / "Casse2.oar").unlink()
    (oars / "sous").mkdir()
    oar(oars / "sous" / "Lampes.oar", [LUM % "true"])
    (outils / "oar2glb.py").write_text(FAUX % "1.15.99", encoding="utf-8")
    rc, out = lancer(oars, "--lumieres", "--outils", outils)
    rapport(rc == 0 and "est en version 1.15.99 : 1.15.100 ou plus recente requise" in out and "--lights-only" not in out, "1.15.90 : --lumieres avec un oar2glb.py trop ancien : commande non donnee", out[-400:])
    (outils / "oar2glb.py").write_text(FAUX % "1.15.100", encoding="utf-8")
    (outils / "convoar" / "convoar.exe").unlink()
    (oars / "Scene.lights.json").write_text(json.dumps({"version": 1, "generator": "oar2glb 1.15.94 (10/12/2026)", "lights": []}), encoding="utf-8")
    (oars / "Palmes.lights.json").write_text(json.dumps({"version": 1, "generator": "oar2glb 1.15.100 (10/12/2026)", "lights": []}), encoding="utf-8")
    rc, out = lancer(oars, "--lumieres", "--outils", outils)
    lignes = out.splitlines()
    rapport(rc == 0 and any(l.startswith("A RESCANNER (2 lumiere(s), dont 1 projecteur(s))") and "Scene.oar" in l for l in lignes)
            and any(l.startswith("A RESCANNER (1 lumiere(s)") and os.path.join("sous", "Lampes.oar") in l for l in lignes)
            and any(l.startswith("ok (lumieres a jour, 1)") and "Palmes.oar" in l for l in lignes) and any(l.startswith("ok (aucune lumiere)") and "Vide.oar" in l for l in lignes),
            "1.15.90 : sans site, sous-dossier lu ; fichier d'avant 1.15.100 : a rescanner ; 1.15.100 : a jour ; sans lumiere : ok", out)
    ligne = 'python "%s" "%s" --lights-only --output "%s" --nopause; python "%s" "%s" --lights-only --output "%s" --nopause' % (
        outils / "oar2glb.py", oars / "Scene.oar", oars / "Scene.lights.json", outils / "oar2glb.py", oars / "sous" / "Lampes.oar", oars / "sous" / "Lampes.lights.json")
    rapport(ligne.replace("$", "`$") in lignes and not appels.exists(), "1.15.90 : une ligne, une commande par OAR a cote de l'OAR, sans convoar ; rien de lance sans --lancer", out[-600:])
    rc, out = lancer(oars, "--lumieres", "--outils", outils, "--lancer")
    rapport(rc == 0 and lus() == [["oar2glb.py", str(oars / "Scene.oar"), "--lights-only", "--output", str(oars / "Scene.lights.json"), "--nopause"],
                                  ["oar2glb.py", str(oars / "sous" / "Lampes.oar"), "--lights-only", "--output", str(oars / "sous" / "Lampes.lights.json"), "--nopause"]]
            and "--lancer : 2 OAR relu(s), 0 echec(s)" in out, "1.15.90 : --lancer : oar2glb.py --lights-only sur chaque OAR a rescanner, bilan", out[-400:])
    rc, out = lancer(oars, site, "--lumieres", "--outils", outils)
    lignes = out.splitlines()
    rapport(rc == 0 and any("pas encore dans le site (2 lumiere(s)) : rien a faire" in l and "Scene.oar" in l for l in lignes)
            and any(l.startswith("A RESCANNER (1 lumiere(s)") and "Palmes.oar" in l for l in lignes)
            and ('"%s" --lights-only --output "%s"' % (oars / "Palmes.oar", site / "Palmes" / "Palmes.lights.json")) in out,
            "1.15.90 : avec site, fichier cherche dans site\\NOM\\ (celui d'a cote de l'OAR ne compte pas), region absente : rien a faire", out[-600:])

    # --- 1.15.91 : OAR abime dont le flux gzip est invalide (zlib.error, ni TarError ni OSError) : ILLISIBLE, la liste continue
    import gzip, random, zlib
    brut, r0 = io.BytesIO(), random.Random(1)
    with tarfile.open(fileobj=brut, mode="w") as t:
        for i in range(40):
            d = "".join("<x>%d %d</x>" % (i, r0.randint(0, 99)) for k in range(3000)).encode()
            ti = tarfile.TarInfo("objects/o%d.xml" % i)
            ti.size = len(d)
            t.addfile(ti, io.BytesIO(d))
    gz = gzip.compress(brut.getvalue(), mtime=0)
    abime = None
    for graine in range(500):
        g = bytearray(gz)
        rnd = random.Random(graine)
        p0 = rnd.randint(len(g) // 3, 2 * len(g) // 3)
        for k in range(p0, p0 + 8):
            g[k] ^= rnd.randint(1, 255)
        try:
            with tarfile.open(fileobj=io.BytesIO(bytes(g)), mode="r:*") as t:
                for m in t:
                    pass
        except zlib.error:
            abime = bytes(g)
            break
        except Exception:
            pass
    rapport(abime is not None, "1.15.91 : OAR abime fabrique (flux gzip invalide : zlib.error)")
    if abime:
        (oars / "sous" / "Abime.oar").write_bytes(abime)
        for mode in (["--lumieres"], []):
            rc, out = lancer(oars, *mode, "--outils", outils)
            rapport(rc == 0 and "Traceback" not in out and any(l.startswith("ILLISIBLE") and "Abime.oar" in l for l in out.splitlines()) if mode else
                    rc == 0 and "Traceback" not in out, "1.15.91 : OAR au flux gzip invalide : %s, pas d'arret" % ("ILLISIBLE avec --lumieres" if mode else "sans option"), out[-500:])
        (oars / "sous" / "Abime.oar").unlink()

print("\n" + ("TOUT EST BON" if not bad else "%d ECHEC(S)" % bad))
sys.exit(1 if bad else 0)
