#!/usr/bin/env python3
"""Test 1.15.75 : relevé des lumières d'un OAR par oar2glb.py --diag (hors navigateur, sans convoar).

Vérifie : lecture de la lumière d'une prim depuis l'XML (<LightEntry> et ses valeurs), ou à défaut depuis le paramètre supplémentaire 0x20 ;
<LightEntry>false</LightEntry> l'emporte sur un 0x20 resté dans le bloc ; projecteur lu dans le paramètre 0x40 (texture, FOV, focus, ambiance) ;
puis oar2glb.py --diag sur un OAR fabriqué à la main : titre, une ligne par lumière (position monde d'une prim enfant, couleur, prim invisible),
axe -Z d'un projecteur enfant d'une racine tournée, en français et en anglais ; OAR sans lumière : une ligne qui le dit.
1.15.81 : X.lights.json (lumieres_json : repère du GLB, valeurs, projecteur, prim invisible, objet hors région ignoré, rien sans lumière) ; conversion
complète avec un faux convoar : fichier écrit à côté du GLB, retiré à la reconversion d'un OAR sans lumière.

Lancer : python tests/lumieres_oar.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import base64, io, json, os, pathlib, struct, subprocess, sys, tarfile, tempfile, uuid
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import oar2glb as T  # noqa: E402

bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)), flush=True)


def U():
    return str(uuid.uuid4())


def ep(*params):
    # bloc <ExtraParams> : [(type, données)] -> base64
    d = bytes([len(params)])
    for typ, data in params:
        d += struct.pack("<Hi", typ, len(data)) + data
    return base64.b64encode(d).decode()


def p20(r, g, b, i, rayon, cutoff, falloff):
    return bytes([r, g, b, i]) + struct.pack("<fff", rayon, cutoff, falloff)


TEX = U()


def p40(fov, focus, amb):
    return uuid.UUID(TEX).bytes + struct.pack("<fff", fov, focus, amb)


def lum_xml(entry, r=1.0, g=0.5, b=0.0, i=0.8, rayon=10.0, falloff=0.75, cutoff=0.0):
    return (f"<LightColorR>{r}</LightColorR><LightColorG>{g}</LightColorG><LightColorB>{b}</LightColorB><LightColorA>1</LightColorA>"
            f"<LightRadius>{rayon}</LightRadius><LightCutoff>{cutoff}</LightCutoff><LightFalloff>{falloff}</LightFalloff>"
            f"<LightIntensity>{i}</LightIntensity><LightEntry>{entry}</LightEntry>")


def shape(inner):
    return ET.fromstring("<Shape>" + inner + "</Shape>")


# --- 1. lecture d'une forme
li = T.lumiere_partie(shape(lum_xml("true")))
rapport(li and li["color"] == [1.0, 0.5, 0.0] and li["intensity"] == 0.8 and li["radius"] == 10.0 and li["falloff"] == 0.75 and li["proj"] is None,
        "XML : LightEntry true et valeurs lues", li)
rapport(T.lumiere_partie(shape(lum_xml("false"))) is None, "XML : LightEntry false : pas de lumière")
rapport(T.lumiere_partie(shape(lum_xml("false") + "<ExtraParams>%s</ExtraParams>" % ep((0x20, p20(255, 0, 0, 255, 5, 0, 1))))) is None,
        "LightEntry false l'emporte sur un paramètre 0x20 resté dans le bloc")
li = T.lumiere_partie(shape("<ExtraParams>%s</ExtraParams>" % ep((0x80, b"\x00"), (0x20, p20(255, 0, 51, 128, 6.5, 0.1, 1.25)))))
rapport(li and li["color"] == [1.0, 0.0, 0.2] and abs(li["intensity"] - 128 / 255) < 1e-9 and li["radius"] == 6.5 and li["falloff"] == 1.25,
        "sans <LightEntry> : lumière lue dans le paramètre 0x20 (un autre paramètre avant, sauté)", li)
li = T.lumiere_partie(shape(lum_xml("true") + "<ExtraParams>%s</ExtraParams>" % ep((0x20, p20(255, 128, 0, 204, 10, 0, 0.75)), (0x40, p40(1.25, 2.0, 0.5)))))
pr = li and li["proj"]
rapport(pr and pr["tex"] == TEX and pr["fov"] == 1.25 and pr["focus"] == 2.0 and pr["amb"] == 0.5, "projecteur : paramètre 0x40 lu (texture, FOV, focus, ambiance)", li)
rapport(T.lumiere_partie(shape("<ExtraParams>%s</ExtraParams>" % ep((0x40, p40(1, 0, 0))))) is None, "projecteur sans lumière : pas de lumière")
rapport(T.lumiere_partie(shape("<ExtraParams>!!!</ExtraParams>")) is None and T.lumiere_partie(shape("")) is None
        and T.lumiere_partie(shape("<ExtraParams>%s</ExtraParams>" % base64.b64encode(b"\x01\x20\x00\x10\x00\x00\x00\x01").decode())) is None,
        "bloc illisible, absent ou tronqué : pas de lumière, sans exception")
rapport(T.extra_param(b"", 0x20) is None and T.extra_param(b"\x00", 0x20) is None, "extra_param : bloc vide -> None")


# --- 2. OAR complet et --diag
def part_xml(pid, name, gpos, off, rot, sh):
    v = lambda t, a, k="XYZ": f"<{t}>" + "".join(f"<{c}>{x}</{c}>" for c, x in zip(k, a)) + f"</{t}>"
    return (f"<SceneObjectPart><UUID><Guid>{pid}</Guid></UUID><Name>{name}</Name>{v('GroupPosition', gpos)}"
            f"{v('OffsetPosition', off)}{v('RotationOffset', rot, 'XYZW')}{v('Scale', [1, 1, 1])}<Shape><SculptType>0</SculptType>{sh}</Shape></SceneObjectPart>")


def group_xml(parts):
    return "<SceneObjectGroup><RootPart>" + parts[0] + "</RootPart><OtherParts>" + "".join(parts[1:]) + "</OtherParts></SceneObjectGroup>"


def te_invisible():
    # TextureEntry : texture par défaut (16 octets), fin de liste ; couleur : 4 octets avec alpha stocké inversé (255 = transparent), fin
    return base64.b64encode(uuid.UUID(U()).bytes + b"\x00" + b"\x00\x00\x00\xff" + b"\x00").decode()


I4 = [0, 0, 0, 1]
RX90 = [0.70710678, 0, 0, 0.70710678]          # 90° autour de X : l'axe -Z de l'enfant devient +Y
ID = dict(lampe=U(), racine=U(), spot=U(), cache=U(), rien=U())
GRP = [
    ("lampe", [(ID["lampe"], "Lampadaire", [10, 20, 30], [0, 0, 0], I4, lum_xml("true"))]),
    ("scene", [(ID["racine"], "Portique", [100, 100, 25], [0, 0, 0], RX90, ""),
               (ID["spot"], "Projo", [100, 100, 25], [0, 0, 2], I4,
                lum_xml("true", 1, 1, 1, 1, 20, 0.5) + "<ExtraParams>%s</ExtraParams>" % ep((0x20, p20(255, 255, 255, 255, 20, 0, 0.5)), (0x40, p40(1.0, 3.0, 0.25))))]),
    ("cache", [(ID["cache"], "Veilleuse", [50, 50, 22], [0, 0, 0], I4,
                "<TextureEntry>%s</TextureEntry>" % te_invisible() + "<ExtraParams>%s</ExtraParams>" % ep((0x20, p20(0, 0, 255, 255, 3, 0, 1))))]),
    ("rien", [(ID["rien"], "Caillou", [60, 60, 22], [0, 0, 0], I4, lum_xml("false"))]),
]


def make_oar(path, groupes):
    with tarfile.open(path, "w:gz") as t:
        def add(name, data):
            ti = tarfile.TarInfo(name)
            ti.size = len(data)
            t.addfile(ti, io.BytesIO(data))
        add("archive.xml", b"<archive><region_info><size_in_meters>256,256</size_in_meters></region_info></archive>")
        for i, (f, parts) in enumerate(groupes):
            add(f"objects/{f}_{i}.xml", ('<?xml version="1.0" encoding="utf-8"?>' + group_xml([part_xml(*p) for p in parts])).encode())


def diag(oar, lang):
    env = dict(os.environ, WEB3D_LANG=lang, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "oar2glb.py"), str(oar), "--diag", "--nopause"],
                       capture_output=True, env=env, timeout=120)
    return r.returncode, r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")


with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    oar = tmp / "Atoll.oar"
    make_oar(oar, GRP)
    scan = T.oar_scan(oar)
    parts = {p["uuid"]: p for g in scan["groups"] for p in g["parts"]}
    rapport(parts[ID["spot"]]["light"] and parts[ID["spot"]]["light"]["proj"] and parts[ID["lampe"]]["light"]
            and parts[ID["cache"]]["light"] and parts[ID["rien"]]["light"] is None and parts[ID["racine"]]["light"] is None,
            "oar_scan : clé light posée sur les bonnes parties")
    rc, out = diag(oar, "fr")
    lignes = out.splitlines()
    rapport(rc == 0, "--diag : code de retour 0", rc)
    rapport(any("[lumières] 3 prim(s) qui éclairent, dont 1 projecteur(s)" in l for l in lignes), "--diag : titre (3 lumières, 1 projecteur)", out[-1500:])
    l_lampe = [l for l in lignes if "Lampadaire" in l and "couleur" in l]
    rapport(l_lampe and "position (10, 20, 30)" in l_lampe[0] and "couleur #ff8000" in l_lampe[0] and "intensité 0.80" in l_lampe[0]
            and "rayon 10.0 m" in l_lampe[0] and "atténuation 0.75" in l_lampe[0] and "invisible" not in l_lampe[0], "--diag : ligne de la lampe", l_lampe)
    l_spot = [l for l in lignes if "Projo" in l and "couleur" in l]
    # enfant : décalage (0, 0, 2) tourné de 90° autour de X -> (0, -2, 0) ; position monde (100, 98, 25)
    rapport(l_spot and "position (100, 98, 25)" in l_spot[0], "--diag : position monde d'une prim enfant d'une racine tournée", l_spot)
    l_proj = [l for l in lignes if "projecteur : angle" in l]
    rapport(l_proj and "angle 1.00 rad (57°)" in l_proj[0] and "focus 3.00" in l_proj[0] and "ambiance 0.25" in l_proj[0] and TEX in l_proj[0]
            and "axe -Z de la prim (0, 1, 0)" in l_proj[0], "--diag : projecteur (angle, focus, ambiance, texture, axe -Z tourné par la racine)", l_proj)
    l_cache = [l for l in lignes if "Veilleuse" in l and "couleur" in l]
    rapport(l_cache and "couleur #0000ff" in l_cache[0] and "prim invisible" in l_cache[0], "--diag : lumière d'une prim invisible signalée", l_cache)
    rapport(not any("Caillou" in l and "couleur" in l for l in lignes), "--diag : LightEntry false non listée")
    rc, out = diag(oar, "en")
    rapport(rc == 0 and "[lights] 3 prim(s) giving light, 1 of them projector(s)" in out and "projector: angle 1.00 rad (57°)" in out,
            "--diag en anglais", out[-800:])
    oar2 = tmp / "Nuit.oar"
    make_oar(oar2, [GRP[3]])
    rc, out = diag(oar2, "fr")
    rapport(rc == 0 and "[lumières] aucune prim n'éclaire dans cet OAR" in out, "--diag : OAR sans lumière", out[-500:])

    # --- 1.15.81 : X.lights.json (repère du GLB : X, Z, -Y d'OpenSim)
    j = T.lumieres_json(scan, (256, 256), 600)
    L = {e["name"]: e for e in (j or {}).get("lights", [])}
    rapport(j and j["version"] == 1 and j["frame"] == "gltf" and j["generator"].startswith("oar2glb ") and sorted(L) == ["Lampadaire", "Projo", "Veilleuse"],
            "lights.json : version, repère, trois lumières (LightEntry false absente)", j)
    la = L.get("Lampadaire", {})
    rapport(la.get("position") == [10.0, 30.0, -20.0] and la.get("color") == [1.0, 0.5, 0.0] and la.get("intensity") == 0.8 and la.get("radius") == 10.0
            and la.get("falloff") == 0.75 and la.get("invisible") is False and "projector" not in la and la.get("uuid") == ID["lampe"], "lights.json : lampe (position glTF, valeurs)", la)
    pj = L.get("Projo", {})
    rapport(pj.get("position") == [100.0, 25.0, -98.0] and pj.get("projector", {}).get("direction") == [0.0, 0.0, -1.0] and pj["projector"].get("fov") == 1.0
            and pj["projector"].get("focus") == 3.0 and pj["projector"].get("ambiance") == 0.25 and pj["projector"].get("texture") == TEX,
            "lights.json : projecteur (position d'un enfant, axe -Z OpenSim (0, 1, 0) -> glTF (0, 0, -1))", pj)
    rapport(L.get("Veilleuse", {}).get("invisible") is True, "lights.json : prim invisible signalée")

    # --- 1.15.88 : faces fullbright ou glow (clé faces de X.lights.json)
    sign = "V0jezPYpRhyaNqNaIh/iHwAAAAAAH7u7uwAAAACAPwAAAIA/AAAAAAAAAAAAACAfAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="   # pavé d'un panneau réel : fullbright par défaut, retiré aux faces 0 à 4
    rapport(T.te_faces_lumineuses(sign) == [5, 6, 7, 8], "TextureEntry : fullbright par défaut, surchargé à 0 pour les faces 0 à 4 -> faces 5 à 8", T.te_faces_lumineuses(sign))
    z = b"\0"
    glow = base64.b64encode(bytes(16) + z + bytes(4) + z + bytes(4) + z + bytes(4) + z + bytes(2) + z + bytes(2) + z + bytes(2) + z + b"\0" + z + b"\0" + z + b"\0" + bytes([0x04, 0x80]) + z).decode()
    rapport(T.te_faces_lumineuses(glow) == [2], "TextureEntry : glow sur la seule face 2", T.te_faces_lumineuses(glow))
    rapport(T.te_faces_lumineuses(te_invisible()) is None and T.te_faces_lumineuses("!!") is None, "TextureEntry sans section matériau, ou illisible : None")
    rapport("faces" not in la and "faces" not in L.get("Veilleuse", {}), "lights.json : pas de clé faces quand les faces ne se lisent pas (pas de TextureEntry, ou incomplet)", (la, L.get("Veilleuse")))
    rapport(T.lumieres_json(T.oar_scan(oar2), (256, 256), 600) is None, "lights.json : OAR sans lumière -> rien")
    loin = tmp / "Loin.oar"
    make_oar(loin, [("loin", [(U(), "Lointaine", [4000, 20, 30], [0, 0, 0], I4, lum_xml("true"))]), GRP[0]])
    j2 = T.lumieres_json(T.oar_scan(loin), (256, 256), 600)
    rapport(j2 and [e["name"] for e in j2["lights"]] == ["Lampadaire"], "lights.json : objet hors région ignoré (règle de drop_far)", j2)

    # --- 1.15.94 : objet avec des caractères interdits en XML 1.0 (référence &#x1;, octet brut 0x02), qu'OpenSim écrit : relu, plus « illisible »
    sale = tmp / "Sale.oar"
    make_oar(sale, [("sale", [(U(), "Lam&#x1;pe&#9;", [30, 40, 22], [0, 0, 0], I4, lum_xml("true") + "<Media>a&#x1;b\x02c&#65;</Media>")]),
                    ("sale2", [(U(), "Tele\x02port", [31, 41, 22], [0, 0, 0], I4, lum_xml("true"))]), GRP[3]])
    import contextlib
    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        sc = T.oar_scan(sale)
    js = T.lumieres_json(sc, (256, 256), 600)
    rapport(js and sorted(e["name"] for e in js["lights"]) == ["Lampe", "Teleport"] and "illisible" not in tampon.getvalue()
            and "[OAR] 2 objet(s) : caractères interdits en XML (du type &#x1;) retirés avant lecture" in tampon.getvalue(),
            "1.15.94 : caractères interdits (&#x1;, octet 0x02) retirés, objets relus, lumières trouvées, un message", (js, tampon.getvalue()))
    rapport(T.xml_caracteres_valides(b"<a>&#x1F600;&#65;&#xD;&amp;#x1;</a>") == b"<a>&#x1F600;&#65;&#xD;&amp;#x1;</a>"
            and T.xml_caracteres_valides(b"<a>&#0;&#xFFFE;&#xD800;&#31;</a>") == b"<a></a>",
            "1.15.94 : caractères permis gardés (emoji, A, CR, &amp;#x1;), interdits retirés (0, FFFE, demi-codet, 31)")
    sys.path.insert(0, str(ROOT / "tools"))
    import regions_a_refaire as R
    rapport(R.analyser_oar(str(sale))[2] == 2, "1.15.94 : regions_a_refaire compte la lumière d'une forme qui contient &#x1;", R.analyser_oar(str(sale)))

    # --- 1.15.100 : objets fullbright sans lumière (clé bright de X.lights.json)
    fbte = "<TextureEntry>%s</TextureEntry>" % sign
    eclat = tmp / "Eclat.oar"
    make_oar(eclat, [("panneau", [(U(), "Panneau", [12, 22, 32], [0, 0, 0], I4, fbte)]),
                     ("halo", [(U(), "Halo", [13, 23, 33], [0, 0, 0], I4, "<TextureEntry>%s</TextureEntry>" % glow)]),
                     ("lampefb", [(U(), "LampeFB", [14, 24, 34], [0, 0, 0], I4, lum_xml("true") + fbte)]), GRP[3]])
    je = T.lumieres_json(T.oar_scan(eclat), (256, 256), 600)
    B = {e["name"]: e for e in (je or {}).get("bright", [])}
    rapport(je and sorted(B) == ["Panneau"] and B["Panneau"]["position"] == [12.0, 32.0, -22.0] and B["Panneau"]["faces"] == [5, 6, 7, 8]
            and [e["name"] for e in je["lights"]] == ["LampeFB"] and je["lights"][0]["faces"] == [5, 6, 7, 8],
            "1.15.100 : bright = objets fullbright sans lumière (position glTF, faces) ; glow seul non compté ; une lampe fullbright reste dans lights", je)
    rapport(T.te_faces_lumineuses(glow, True) == [] and T.te_faces_lumineuses(sign, True) == [5, 6, 7, 8], "1.15.100 : te_faces_lumineuses fullbright seul : le glow ne compte pas")
    rapport("bright" not in j, "1.15.100 : pas de clé bright sans objet fullbright (fichier identique à avant)", j)
    rapport(R.analyser_oar(str(eclat))[2:] == (1, 0, 1), "1.15.100 : regions_a_refaire compte l'objet fullbright sans lumière à part (lumières 1, projecteurs 0, fullbright 1)", R.analyser_oar(str(eclat)))
    seulfb = tmp / "SeulFB.oar"
    make_oar(seulfb, [("panneau", [(U(), "Panneau", [12, 22, 32], [0, 0, 0], I4, fbte)])])
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "oar2glb.py"), str(seulfb), "--nopause", "--lights-only"], capture_output=True, env=dict(os.environ, WEB3D_LANG="fr", PYTHONIOENCODING="utf-8"), timeout=120)
    out = r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")
    fj = tmp / "SeulFB.lights.json"
    rapport(r.returncode == 0 and fj.exists() and json.loads(fj.read_text(encoding="utf-8"))["lights"] == [] and len(json.loads(fj.read_text(encoding="utf-8"))["bright"]) == 1
            and "1 objet(s) fullbright sans lumière (éclat) écrit(s) dans" in out and "lumière(s), dont" not in out,
            "1.15.100 : --lights-only sur un OAR sans lumière mais avec un objet fullbright : fichier écrit (lights vide), message", (r.returncode, out[-400:]))

    # conversion complète avec un faux convoar : le fichier est écrit à côté du GLB, et retiré quand l'OAR n'a plus de lumière
    fc = tmp / "faux"
    (fc / "sortie").mkdir(parents=True)
    (fc / "sortie" / "scene.bin").write_bytes(struct.pack("<9f", 0, 0, 0, 1, 0, 0, 0, 1, 0))
    (fc / "sortie" / "scene.gltf").write_text(json.dumps({
        "asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "Boite", "translation": [10, 30, -20]}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}],
        "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3", "min": [0, 0, 0], "max": [1, 1, 0]}],
        "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 36}], "buffers": [{"byteLength": 36, "uri": "scene.bin"}]}), encoding="utf-8")
    (fc / "convoar_faux.py").write_text("#!/usr/bin/env python3\nimport sys, shutil, pathlib\na = sys.argv[1:]\nout = pathlib.Path(a[a.index('--outputdir') + 1]); out.mkdir(exist_ok=True)\n"
                                        "for f in pathlib.Path(__file__).with_name('sortie').iterdir():\n    shutil.copy(f, out / f.name)\n", encoding="utf-8")
    (fc / "convoar_faux.py").chmod(0o755)        # hors Windows, oar2glb lance le script tel quel
    conv = tmp / "conv"
    conv.mkdir()
    oc = conv / "Atoll.oar"
    make_oar(oc, GRP)

    def convertir():
        env = dict(os.environ, WEB3D_LANG="fr", PYTHONIOENCODING="utf-8")
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "oar2glb.py"), str(oc), "--nopause", "--no-pbr", "--convoar", str(fc / "convoar_faux.py")],
                           capture_output=True, env=env, timeout=300)
        return r.returncode, r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")
    rc, out = convertir()
    lj = conv / "Atoll.lights.json"
    ok = rc == 0 and (conv / "Atoll.glb").exists() and lj.exists()
    rapport(ok and json.loads(lj.read_text(encoding="utf-8")) == T.lumieres_json(T.oar_scan(oc), (256, 256), 600)
            and "3 lumière(s), dont 1 projecteur(s), écrite(s) dans Atoll.lights.json" in out, "conversion : Atoll.lights.json écrit à côté du GLB, message", (rc, out[-600:]))
    make_oar(oc, [GRP[3]])
    rc, out = convertir()
    rapport(rc == 0 and (conv / "Atoll.glb").exists() and not lj.exists() and "écrite(s) dans" not in out, "reconversion sans lumière : l'ancien Atoll.lights.json est retiré", (rc, out[-400:]))

    # --- 1.15.90 : --lights-only (relecture de l'OAR seulement, sans convoar ; le GLB n'est pas touche)
    def seul(*extra):
        env = dict(os.environ, WEB3D_LANG="fr", PYTHONIOENCODING="utf-8")
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "oar2glb.py"), str(oc), "--nopause", "--lights-only", "--convoar", str(tmp / "absent.exe"), *map(str, extra)],
                           capture_output=True, env=env, timeout=300)
        return r.returncode, r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")
    make_oar(oc, GRP)
    glb = conv / "Atoll.glb"
    avant = (glb.stat().st_mtime_ns, glb.read_bytes())
    rc, out = seul()
    rapport(rc == 0 and lj.exists() and json.loads(lj.read_text(encoding="utf-8")) == T.lumieres_json(T.oar_scan(oc), (256, 256), 600)
            and (glb.stat().st_mtime_ns, glb.read_bytes()) == avant and not (conv / "Atoll-GLTF").exists(),
            "--lights-only : Atoll.lights.json identique à celui de la conversion, sans convoar (absent), GLB intact", (rc, out[-500:]))
    autre = tmp / "site" / "Atoll" / "Atoll.lights.json"
    rc, out = seul("--output", autre)
    rapport(rc == 0 and autre.exists() and autre.read_text(encoding="utf-8") == lj.read_text(encoding="utf-8"), "--lights-only --output : fichier écrit ailleurs (dossiers créés)", (rc, out[-400:]))
    make_oar(oc, [GRP[3]])
    rc, out = seul()
    rapport(rc == 0 and not lj.exists() and "aucune prim n'éclaire dans cet OAR : rien n'est écrit (Atoll.lights.json retiré s'il existait)" in out,
            "--lights-only sans lumière : l'ancien fichier est retiré, message", (rc, out[-400:]))
    rc, out = seul("--diag")
    rapport(rc != 0 and "--lights-only ne se combine pas" in out, "--lights-only avec --diag : refusé", (rc, out[-300:]))

print("\n" + ("TOUT EST BON" if not bad else f"{bad} ECHEC(S)"))
sys.exit(1 if bad else 0)
