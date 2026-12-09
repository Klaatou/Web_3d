#!/usr/bin/env python3
"""Test 1.15.76 : tools/regions_a_refaire.py, critere des sculpts (sans option) et des lumieres (--lumieres). Ne lance ni convoar ni navigateur.
1.15.77 : la marque des sculpts est sculptUV ; une vue d'ensemble qui n'a que sculptV (1.15.15) est a refaire.

Verifie : sans option, une region a sculpts sans site est "pas encore dans le site", une region sans sculpt "ok" (comportement d'avant) ;
avec --lumieres, une region a lumieres est "A RESCANNER" avec son nombre de lumieres et de projecteurs (lumiere en XML, lumiere par le
parametre 0x20 seul, projecteur 0x40), LightEntry false non comptee, une region sans lumiere "ok", aucune commande oars2site donnee.

Lancer : python tests/regions_a_refaire.py
"""
import base64, io, pathlib, struct, subprocess, sys, tarfile, tempfile, uuid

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
    rapport("1 region(s) sur 3 ont des lumieres (3 en tout)" in out and "Regions : Scene" in out and "oars2site" not in out,
            "--lumieres : bilan, liste des regions, aucune commande oars2site", out)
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

print("\n" + ("TOUT EST BON" if not bad else "%d ECHEC(S)" % bad))
sys.exit(1 if bad else 0)
