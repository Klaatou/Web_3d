#!/usr/bin/env python3
"""Test 1.15.75 : relevé des lumières d'un OAR par oar2glb.py --diag (hors navigateur, sans convoar).

Vérifie : lecture de la lumière d'une prim depuis l'XML (<LightEntry> et ses valeurs), ou à défaut depuis le paramètre supplémentaire 0x20 ;
<LightEntry>false</LightEntry> l'emporte sur un 0x20 resté dans le bloc ; projecteur lu dans le paramètre 0x40 (texture, FOV, focus, ambiance) ;
puis oar2glb.py --diag sur un OAR fabriqué à la main : titre, une ligne par lumière (position monde d'une prim enfant, couleur, prim invisible),
axe -Z d'un projecteur enfant d'une racine tournée, en français et en anglais ; OAR sans lumière : une ligne qui le dit.

Lancer : python tests/lumieres_oar.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import base64, io, os, pathlib, struct, subprocess, sys, tarfile, tempfile, uuid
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

print("\n" + ("TOUT EST BON" if not bad else f"{bad} ECHEC(S)"))
sys.exit(1 if bad else 0)
