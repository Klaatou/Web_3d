#!/usr/bin/env python3
"""Tests 1.15.272 et 1.15.273 : portes et tiroirs des OAR (NOM.doors.json).

 1. oar2glb.LslScript / LslMonde : l'interprete LSL (calcul, listes, boucles, sauts, etats, minuteries, rotations d'une partie liee comme OpenSim) ;
 2. oar2glb.portes_json : porte qui pivote et se referme, script qui s'ouvre en demarrant, porte double par message, porte coulissante avec attente, capteur, zone invisible qui parle a
    une porte d'un autre objet, porte verrouillee, objet qui bouge seul, script illisible ou sans fin ;
 3. page (Chromium) : clic, clic long (bulle), fermeture seule, porte nommee « Door » solide fermee et ouverte laisse passer, contact, approche, case decochee, export ;
 4. deux visiteurs et un arrivant (presence_server.py) ; region en tuiles ;
 5. serveur : rafale, salon aux objets non modifiables, arrivant, messages mal formes.
Les scripts LSL de ce test sont ecrits pour lui. Non teste : Windows, Edge, ecran tactile reel. Lancer : python tests/portes_oar.py (apres python build.py)
"""
import asyncio, functools, http.server, io, json, math, os, struct, subprocess, sys, tarfile, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

sys.path.insert(0, str(ROOT / "tools"))
import oar2glb

PIVOT = """// porte qui pivote
float ferme = 3.0; integer ouverte = FALSE;
tourne(float a) { llSetLocalRot(llEuler2Rot(<0, 0, a * DEG_TO_RAD>) * llGetLocalRot()); }
default {
  touch_start(integer n) { if (ouverte) { tourne(90); llSetTimerEvent(0); } else { tourne(-90); llSetTimerEvent(ferme); } ouverte = !ouverte; }
  timer() { llSetTimerEvent(0); if (ouverte) { tourne(90); ouverte = FALSE; } } }"""
ETATS = """default { state_entry() { state ouvert; } }
state ouvert { state_entry() { llSetRot(llEuler2Rot(<0, 0, -PI_BY_TWO>) * llGetRot()); llSetTimerEvent(5.0); } touch_start(integer n) { state clos; } timer() { state clos; } }
state clos { state_entry() { llSetTimerEvent(0); llSetRot(llEuler2Rot(<0, 0, PI_BY_TWO>) * llGetRot()); } touch_start(integer n) { state ouvert; } collision_start(integer n) { state ouvert; } }"""
GLISSE = """vector depart; default { state_entry() { depart = llGetLocalPos(); } touch_end(integer n) { llSetPos(depart + <1.5, 0, 0> * llGetLocalRot()); llSleep(4.0); llSetPos(depart); } }  // porte coulissante"""
DOUBLE = """integer sens = %d; integer ouverte; default { touch_start(integer n) { llMessageLinked(LINK_SET, 77, "door", ""); }
  link_message(integer s, integer n, string m, key k) { if (n == 77) { ouverte = !ouverte; integer i; for (i = 0; i < 4; ++i) { llSetLinkPrimitiveParamsFast(LINK_THIS, [PRIM_ROT_LOCAL, llEuler2Rot(<0, 0, sens * PI / 8 * (2 * ouverte - 1)>) * llGetLocalRot()]); llSleep(0.2); } } } }"""
CAPTEUR = """vector p; default { state_entry() { p = llGetLocalPos(); llSensorRepeat("", NULL_KEY, AGENT, 4.0, PI, 1.0); } sensor(integer n) { llSetPos(p + <0, 0, 2.5>); } no_sensor() { llSetPos(p); } } // gate"""
ZONE = """default { state_entry() { llVolumeDetect(TRUE); } collision_start(integer n) { llWhisper(-4321, "open"); } }"""
ECOUTE = """integer ouverte; default { state_entry() { llListen(-4321, "", "", ""); } listen(integer c, string n, key k, string m) { if (m == "open" && !ouverte) { ouverte = TRUE; llSetLocalRot(llEuler2Rot(<0, 0, PI_BY_TWO>) * llGetLocalRot()); llSetTimerEvent(6); } }
  timer() { ouverte = FALSE; llSetTimerEvent(0); llSetLocalRot(llEuler2Rot(<0, 0, -PI_BY_TWO>) * llGetLocalRot()); } } // door"""
VERROU = """default { touch_start(integer n) { if (llGetObjectDesc() != "") { llSay(0, "locked"); return; } llSetPos(llGetPos() + <0, 0, 2>); } } // door"""
SEUL = """float a; default { state_entry() { llSetTimerEvent(1); } touch_start(integer n) { a = 0; } timer() { a += 0.1; llSetLocalRot(llEuler2Rot(<0, 0, a>)); } } // door"""


def quat(z):
    return [0.0, 0.0, math.sin(z / 2), math.cos(z / 2)]


def proche(a, b, e=1e-3):
    return len(a) == len(b) and all(abs(x - y) <= e for x, y in zip(a, b))


def memerot(a, b, e=1e-4):
    return abs(abs(sum(x * y for x, y in zip(a, b))) - 1) <= e


def marche(texte, rot=(0, 0, 0, 1), racine=(0, 0, 0, 1)):
    m, o = oar2glb.LslMonde(), oar2glb.LslObjet()
    m.objets.append(o)
    o.prims = [oar2glb.LslPrim("r", "Racine", "", (100, 100, 20), racine, (1, 1, 1), [], 1, o), oar2glb.LslPrim("p", "Partie", "rien", (1, 0, 0), rot, (1, 1, 1), [], 2, o)]
    s = oar2glb.LslMarche(m, o.prims[1], oar2glb.LslScript(texte), "s")
    o.scripts = [s]
    s.demarrer()
    m.jouer(60)
    return s, o.prims[1]


def test_lsl():
    print("--- 1. interprete LSL")
    s, p = marche("""integer n; float f; string t; list l; vector v; rotation q; integer j; integer k;
integer fact(integer x) { if (x < 2) return 1; return x * fact(x - 1); }
default { state_entry() { n = 7 / 2 + 7 % 4 * 2; f = 1 / 2.0; t = (string)f + (string)<1, 2, 3> + llGetSubString("abcdef", -2, -1); l = [1, 2.5, "x"] + <1, 0, 0>; j = llGetListLength(l) + fact(5);
  v = <1, 0, 0> * llEuler2Rot(<0, 0, PI_BY_TWO>); q = llEuler2Rot(<0.3, 0, 0>) * llEuler2Rot(<0, 0, 0.5>); v.z = 4; integer i; for (i = 0; i < 10; i++) { if (i == 5) jump fin; k += i; } @fin; k = k << 1;
  llSetTimerEvent(2); } timer() { state autre; } }
state autre { state_entry() { llSetTimerEvent(0); llSetObjectName("fini " + llList2String(llParseString2List("a;b;;c", [";"], []), 2)); } }""")
    g = s.g
    rapport(not s.mort and g["n"] == 9 and g["f"] == 0.5 and g["t"] == "0.500000<1.00000, 2.00000, 3.00000>ef" and g["j"] == 124 and g["k"] == 20, "calcul, textes, listes, fonction recursive, boucle et saut", g)
    rapport(proche(g["v"], [0, 1, 4]) and memerot(g["q"], oar2glb._rm(quat(0.5), [math.sin(0.15), 0, 0, math.cos(0.15)])), "vecteur tourne ; produit de rotations dans l'ordre de LSL", (g["v"], g["q"]))
    rapport(s.etat == "autre" and p.nom == "fini c", "minuterie et changement d'etat", (s.etat, p.nom))
    _, p = marche("default { state_entry() { llSetRot(llGetRot()); } }", quat(0.4), quat(1.0))
    rapport(memerot(p.rot, quat(2.4)), "llSetRot dans une partie liee : multipliee par la rotation de la racine, comme OpenSim", p.rot)
    ok = True
    for x in ("default { state_entry() { while (1) ; } }", "integer f() { return f(); } default { state_entry() { f(); } }", "default { state_entry() { llInconnu(); integer x = 1 / 0; } }", "default { state_entry() { x = 1; } }"):
        ok = ok and marche(x)[0].mort
    rapport(ok, "boucle sans fin, recursion sans fin, division par zero, variable inconnue : script abandonne, pas d'erreur")
    n = 0
    for x in ("default {", "pas du lsl", "default { state_entry() { <1, 2>; } }", '"'):
        try:
            oar2glb.LslScript(x)
        except oar2glb.LslErreur:
            n += 1
    rapport(n == 4, "texte qui n'est pas du LSL : LslErreur", n)


def partie(u, nom, pos, scripts=(), rot=(0, 0, 0, 1), ech=(1, 0.1, 2), off=(0, 0, 0), monde=None, desc="", inv=False):
    return {"uuid": u, "name": nom, "desc": desc, "gpos": list(pos), "off": list(off), "wpos": list(monde or pos), "rot": list(rot), "scale": list(ech), "invisible": inv, "inv": [("s%d" % i, a, 10) for i, a in enumerate(scripts)]}


def joue(groupes, scripts):
    return oar2glb.portes_json({"scripts": scripts, "groups": [{"parts": g} for g in groupes]}, (256, 256), 500)


def test_json():
    print("--- 2. NOM.doors.json")
    j, _ = joue([[partie("a", "Porte", (10, 20, 30), ["p"], quat(0.3))]], {"p": PIVOT})
    d = j["doors"][0]
    k = d["moves"][0]["k"]
    rapport(len(j["doors"]) == 1 and d["close"] == 3 and d["touch"] == [{"n": "Porte", "p": [10, 30, -20]}] and k[0] == [0, 0, 0, 0, 0, 0, 0, 1] and memerot(k[-1][4:], [0, -math.sqrt(0.5), 0, math.sqrt(0.5)]) and d["d"] == 0.6 and "bump" not in d,
            "porte qui pivote : -90 degres autour de la verticale, se referme en 3 s", d)
    j, _ = joue([[partie("a", "Hinge", (10, 20, 30), ["p"], inv=True), partie("b", "Panneau", (10, 20, 30), off=(0.5, 0, 0), monde=(10.5, 20, 30))]], {"p": ETATS + " // door"})
    d = j["doors"][0]
    rapport(len(j["doors"]) == 1 and d["close"] == 5 and d["bump"] is True and memerot(d["moves"][0]["k"][-1][4:], [0, -math.sqrt(0.5), 0, math.sqrt(0.5)]) and d["moves"][0]["parts"] == [{"n": "Panneau", "p": [10.5, 30, -20]}]
            and d["moves"][0]["c"] == [10, 30, -20] and d["touch"] == [{"n": "Panneau", "p": [10.5, 30, -20]}], "script qui s'ouvre en demarrant ; charniere invisible : le panneau visible tourne autour d'elle", d)
    j, _ = joue([[partie("r", "Mur", (10, 20, 30)), partie("g", "Gauche", (10, 20, 30), ["g"], off=(-1, 0, 0), monde=(9, 20, 30)), partie("d", "Droite", (10, 20, 30), ["d"], off=(1, 0, 0), monde=(11, 20, 30))]], {"g": DOUBLE % 1, "d": DOUBLE % -1})
    d = j["doors"][0]
    rapport(len(j["doors"]) == 1 and len(d["moves"]) == 2 and len(d["touch"]) == 2 and 0.6 < d["d"] < 1.7 and "close" not in d and len(d["moves"][0]["k"]) == 5, "porte double : les deux battants ensemble, quel que soit le battant touche, a la vitesse du script", d)
    j, _ = joue([[partie("r", "Mur", (10, 20, 30), rot=quat(math.pi / 2)), partie("g", "Glisse", (10, 20, 30), ["g"], off=(2, 0, 0), monde=(10, 22, 30))]], {"g": GLISSE})
    d = j["doors"][0]
    rapport(proche(d["moves"][0]["k"][-1][1:4], [0, 0, -1.5]) and d["close"] == 4, "porte coulissante dans un batiment tourne : 1,5 m dans le bon sens, fermee apres l'attente du script", d)
    j, _ = joue([[partie("g", "Herse", (10, 20, 30), ["c"])]], {"c": CAPTEUR})
    d = j["doors"][0]
    rapport(d["near"] == [{"p": [10, 30, -20], "r": 4}] and proche(d["moves"][0]["k"][-1][1:4], [0, 2.5, 0]), "capteur : s'ouvre a moins de 4 m", d)
    j, b = joue([[partie("z", "Zone", (10, 18, 30), ["z"], ech=(4, 5, 1), inv=True)], [partie("p", "Porte", (10, 20, 30), ["e"])], [partie("q", "Loin", (90, 90, 30), ["e"])]], {"z": ZONE, "e": ECOUTE})
    d = j["doors"][0]
    rapport(len(j["doors"]) == 1 and d["moves"][0]["parts"][0]["n"] == "Porte" and d["zones"] == [{"p": [10, 30, -18], "q": [0, 0, 0, 1], "h": [2, 0.5, 2.5]}] and d["close"] == 6, "zone invisible qui parle a la porte voisine (pas a celle a 100 m)", d)
    j, b = joue([[partie("a", "Porte", (10, 20, 30), ["v"], desc="Cle")], [partie("b", "Girouette", (20, 20, 30), ["s"])], [partie("c", "Porte", (30, 20, 30), ["x"])], [partie("d", "Porte", (9000, 20, 30), ["p"])]],
                {"v": VERROU, "s": SEUL, "p": PIVOT, "x": "default { touch_start(integer n) { llSetPos( door"})
    rapport(j is None and b["illisibles"] == 1, "porte verrouillee, objet qui bouge seul, script illisible, objet hors region : rien", (j, b))


def test_gond():
    print("--- gond (1.16.20)")
    r2, b = math.sqrt(0.5), 1.0                        # battant de 2 m tourne de 90 degres autour de son bord : son milieu va de (0, 0) a (-1, -1)
    for nom, code in (("un seul appel", "llSetPrimitiveParams([PRIM_POSITION, llGetPos() + <-1, -1, 0>, PRIM_ROTATION, llEuler2Rot(<0, 0, PI_BY_TWO>)]);"),
                      ("rotation d'abord", "llSetPrimitiveParams([PRIM_ROTATION, llEuler2Rot(<0, 0, PI_BY_TWO>), PRIM_POSITION, llGetPos() + <-1, -1, 0>]);"),
                      ("llSetPos puis llSetRot", "llSetPos(llGetPos() + <-1, -1, 0>); llSetRot(llEuler2Rot(<0, 0, PI_BY_TWO>));")):
        j, _ = joue([[partie("a", "Porte", (10, 20, 30), ["p"], ech=(2, 0.1, 2))]], {"p": "default { touch_start(integer n) { " + code + " } } // door"})
        m = j["doors"][0]["moves"][0] if j else {"k": [], "c": None}; k = m["k"]
        rapport(len(k) == 2 and proche(k[-1][1:4], [0, 0, 0]) and memerot(k[-1][4:], [0, r2, 0, r2]), nom + " : une seule etape, sans quitter le gond", m)
        w = oar2glb._rv(k[-1][4:], [a - c for a, c in zip([10, 30, -20], m["c"])]) if k else (0, 0, 0)
        rapport(m["c"] and proche([a + c for a, c in zip(w, m["c"])], [9, 30, -19]), nom + " : arrive au meme endroit", (m, w))
    j, _ = joue([[partie("a", "Porte", (10, 20, 30), ["p"])]], {"p": "default { touch_start(integer n) { llSetPos(llGetPos() + <1, 0, 0>); llSleep(1.0); llSetPos(llGetPos() + <0, 1, 0>); } } // door"})
    rapport(j and len(j["doors"][0]["moves"][0]["k"]) == 3, "deux glissades de suite : toujours deux etapes", j)


def test_vitesse():
    print("--- 2 bis. vitesse (1.15.273)")
    boucle = "default { state_entry() { llSetTimerEvent(0.1); } timer() { integer i; for (i = 0; i < 200; i++) llGetPos(); } touch_start(integer n) { llSetLocalRot(llEuler2Rot(<0, 0, 1>) * llGetLocalRot()); } } // door"
    compte = "integer n; float a; default { state_entry() { llSetTimerEvent(0.5); } touch_start(integer k) { n = 1; } timer() { if (n > 0) { ++n; if (n == 6) { llSetLocalRot(llEuler2Rot(<0, 0, 1>)); } if (n == 16) { llSetLocalRot(ZERO_ROTATION); n = 0; } } } } // door"
    t = time.time(); j, b = joue([[partie(str(i), "Porte", (10 + i, 20, 30), ["b"])] for i in range(30)], {"b": boucle}); t = time.time() - t
    rapport(len(j["doors"]) == 30 and t < 10, "30 portes dont la minuterie tourne pour rien : elle dort (moins de 10 s)", t)
    j, b = joue([[partie("a", "Porte", (10, 20, 30), ["c"])]], {"c": compte}); d = j["doors"][0]
    rapport(len(j["doors"]) == 1 and abs(d["close"] - 5) < 0.6, "minuterie endormie reveillee par le clic : ouverte puis refermee par elle, 5 s apres", d)
    lourd = "integer c; default { state_entry() { llSetTimerEvent(0.05); } timer() { integer i; for (i = 0; i < 4000; i++) c += i; } touch_start(integer n) { llSetPos(llGetPos() + <1, 0, 0>); } } // door"
    vieux, oar2glb.LSL_PAS_TOTAL = oar2glb.LSL_PAS_TOTAL, 600000
    try:
        j, b = joue([[partie("a", "Moulin", (10, 20, 30), ["l"])], [partie("b", "Porte", (20, 20, 30), ["p"])]], {"l": lourd, "p": PIVOT})
    finally:
        oar2glb.LSL_PAS_TOTAL = vieux
    rapport(b["limite"] == ["Moulin"] and len(j["doors"]) == 1, "script trop lourd : arrete a la limite et nomme, les autres portes sont faites", b)


def fait_oar(path, scripts):
    """petit OAR : un objet « Porte » par script"""
    def ajoute(tar, nom, b):
        i = tarfile.TarInfo(nom); i.size = len(b); tar.addfile(i, io.BytesIO(b))
    v = lambda n, a: "<%s>%s</%s>" % (n, "".join("<%s>%s</%s>" % (c, x, c) for c, x in zip("XYZW", a)), n)
    with tarfile.open(path, "w:gz") as tar:
        ajoute(tar, "archive.xml", b'<?xml version="1.0"?><archive major_version="0" minor_version="8"><region_info><size_in_meters>256,256</size_in_meters></region_info></archive>')
        for i, s in enumerate(scripts):
            u, a = "%08d-0000-4000-8000-000000000001" % i, "%08d-0000-4000-8000-000000000002" % i
            ajoute(tar, "assets/%s_script.lsl" % a, s.encode())
            inv = ("<TaskInventory><TaskInventoryItem><AssetID><UUID>%s</UUID></AssetID><ItemID><UUID>%s</UUID></ItemID><InvType>10</InvType><Name>s</Name><Type>10</Type></TaskInventoryItem></TaskInventory>" % (a, a))
            sop = "<SceneObjectPart><UUID><UUID>%s</UUID></UUID><Name>Porte</Name>%s<LinkNum>0</LinkNum>%s%s%s%s</SceneObjectPart>" % (
                u, inv, v("GroupPosition", (20 + 10 * i, 20, 30)), v("OffsetPosition", (0, 0, 0)), v("RotationOffset", (0, 0, 0, 1)), v("Scale", (1, 0.1, 2)))
            ajoute(tar, "objects/Porte_%d__%s.xml" % (i, u), ("<SceneObjectGroup><RootPart>%s</RootPart><OtherParts /></SceneObjectGroup>" % sop).encode())


def test_serie():
    print("--- 2 ter. oars2site.py --doors-only (1.15.273)")
    oars, site = tmp / "oars", tmp / "sitep"
    oars.mkdir()
    fait_oar(oars / "Alpha Un.oar", [PIVOT, GLISSE]); fait_oar(oars / "Bravo.oar", ["default { state_entry() { llSay(0, \"x\"); } }"]); fait_oar(oars / "Charlie.oar", [PIVOT]); (oars / "Delta.oar").write_bytes(b"abime")
    for n in ("Alpha_Un", "Bravo", "Delta"):
        (site / n).mkdir(parents=True); (site / n / (n + ".config.json")).write_text("{}", encoding="utf-8")

    def lance(*x):
        r = subprocess.run([sys.executable, str(DIST / "oars2site.py"), str(oars), str(site), "--tools", str(DIST), "--doors-only", "--lang", "fr", *x], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        return r.returncode, r.stdout.decode("utf-8", "replace")
    c, s = lance()
    rapport(c == 1 and "[1/3] Alpha Un : 2 porte(s)" in s and "[2/3] Bravo : aucune porte" in s and "[3/3] Delta : ÉCHEC" in s and "2 porte(s) dans 1 région(s)" in s and "1 OAR sans région" in s, "une ligne par region, compteur, bilan ; region absente du site laissee ; OAR abime signale", s)
    rapport(len(json.loads((site / "Alpha_Un" / "Alpha_Un.doors.json").read_text(encoding="utf-8"))["doors"]) == 2 and not (site / "Charlie").exists() and (site / "Alpha_Un" / "Alpha_Un.config.json").read_text() == "{}"
            and (tmp / "sitep_work" / "logs" / "Delta.doors.log").exists(), "fichier ecrit dans le site, config intacte, un journal par region")
    c, s = lance("--only", "Alpha"); c2, s2 = lance("--only", "Alpha", "--force")
    rapport(c == 0 and "déjà fait" in s and c2 == 0 and "2 porte(s)" in s2, "deuxieme passage : saute, sauf --force", (s, s2))


# ---- page : sol, mur perce de trois passages. Porte A (« Door ») : clic, se referme en 3 s ; B : contact ; C : approche
def region(path):
    c = [(-0.5, -0.5, -0.5), (0.5, -0.5, -0.5), (0.5, 0.5, -0.5), (-0.5, 0.5, -0.5), (-0.5, -0.5, 0.5), (0.5, -0.5, 0.5), (0.5, 0.5, 0.5), (-0.5, 0.5, 0.5)]
    pos = struct.pack("<24f", *[v for p in c for v in p])
    blob = pos + struct.pack("<36H", 0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4, 3, 6, 2, 3, 7, 6, 0, 7, 3, 0, 4, 7, 1, 2, 6, 1, 6, 5)
    N = [("Sol", (100, 9.5, -100), (60, 1, 60))] + [("Mur%d" % i, (x, 11.5, -100), (l, 3, 0.3)) for i, (x, l) in enumerate(((94.5, 2), (98.75, 2.5), (103.5, 5), (109, 4)))]
    portes = [("Door", 96.5, "p", {}), ("Battante", 100.5, "e", {}), ("Rideau", 106.5, "c", {})]
    N += [(n, (x, 11.5, -100), (2 if n == "Door" else 1, 3, 0.1)) for n, x, _, _ in portes]
    nodes = [{"name": n, "translation": list(t), "children": [len(N) + i]} for i, (n, t, _) in enumerate(N)] + [{"name": n + "_forme", "mesh": 1 if n == "Sol" else 0, "scale": list(s)} for n, _, s in N]
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 96}, {"buffer": 0, "byteOffset": 96, "byteLength": 72}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 8, "type": "VEC3", "min": [-0.5] * 3, "max": [0.5] * 3}, {"bufferView": 1, "componentType": 5123, "count": 36, "type": "SCALAR"}],
         "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.7, 0.4, 0.3, 1]}}, {"pbrMetallicRoughness": {"baseColorFactor": [0.5, 0.5, 0.5, 1]}}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": i}]} for i in (0, 1)], "nodes": nodes, "scenes": [{"nodes": list(range(len(N)))}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    j, _ = joue([[partie(n, n, (x, 100, 11.5), [s], ech=(1, 0.1, 3))] for n, x, s, _ in portes], {"p": PIVOT, "e": ETATS + " // door", "c": CAPTEUR})
    path.with_suffix(".doors.json").write_text(json.dumps(j), encoding="utf-8")


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


ORI = "(n => { const o = window.__v.scene.getObjectByName(n); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return [e[12], e[13], e[14]]; })"
BULLE = "(() => { const t = document.getElementById('nameTag'); return t.hidden ? '' : t.textContent; })()"


class Visiteur:
    async def ouvrir(self, br, url, init="window.__CREATOR__ = true"):
        self.o = await Onglet(br).ouvrir(url, init=init, viewer=False, viewport={"width": 1100, "height": 750}); self.pg, self.ev = self.o.pg, self.o.ev
        await self.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
        await self.ev("window.__v.walking || window.__v.toggleWalk()"); await self.pg.wait_for_function("window.__v.walking && window.__v.doorInfo().length === 3 && window.__v.doorInfo().every(d => d.n === 1)", timeout=30000)
        return self

    async def porte(self, nom):
        return next(d for d in await self.ev("window.__v.doorInfo()") if d["key"].startswith(nom + "@"))

    async def devant(self, nom, z=3.0):
        c = await self.ev(ORI + "('%s')" % nom); self.c = c
        await self.ev(f"window.__v.teleportTo([{c[0]}, {c[1] - 1.4}, {c[2] + z}], 0)"); await self.pg.wait_for_timeout(500); return c

    async def xy(self, dx=0.0):
        c = [self.c[0] + dx, self.c[1] + 0.4, self.c[2]]
        return await self.ev("(p => { const v = window.__v; v.camera.updateMatrixWorld(true); const q = v.camera.position.clone().set(p[0], p[1], p[2]).project(v.camera), r = v.renderer.domElement.getBoundingClientRect(); return [r.left + (q.x + 1) / 2 * r.width, r.top + (1 - q.y) / 2 * r.height]; })(%s)" % json.dumps(c))

    async def attendre(self, nom, ouverte, ms=6000):
        try:
            await self.pg.wait_for_function("([n, o]) => { const d = window.__v.doorInfo().find(d => d.key.startsWith(n + '@')); return d.open === o && Math.abs(d.s - (o ? d.d : 0)) < 1e-6; }", arg=[nom, ouverte], timeout=ms); return True
        except Exception:
            return False

    async def avance(self, ms):
        await self.pg.keyboard.down("ArrowUp"); await self.pg.wait_for_timeout(ms); await self.pg.keyboard.up("ArrowUp"); return (await self.ev("window.__v.getWalk().pos"))[2] - self.c[2]


async def test_page():
    from playwright.async_api import async_playwright
    site = tmp / "site_portes"; site.mkdir(); region(site / "reg.glb")
    rapport(len(json.loads((site / "reg.doors.json").read_text(encoding="utf-8"))["doors"]) == 3, "region d'essai : 3 portes")
    pres, port = lancer_presence()
    html(site / "reg.glb", "--shared-shell", site / "index.html", "-o", site / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "portes")
    a = "const viewer = createViewer("; t = (site / "index.html").read_text(encoding="utf-8"); assert a in t
    (site / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html?region="
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            print("--- 3. page")
            v = await Visiteur().ouvrir(br, url + "reg")
            await v.devant("Door", 1.5)
            z = await v.avance(1500)
            rapport(z > 0.2, "porte fermee : solide, meme nommee « Door »", z)
            await v.devant("Door"); x, y = await v.xy(); await v.pg.mouse.move(x, y); await v.pg.wait_for_timeout(300)
            rapport(await v.ev("window.__v.renderer.domElement.style.cursor") == "pointer", "main au survol")
            await v.pg.mouse.click(x, y); await v.pg.wait_for_timeout(150); b = await v.ev(BULLE)
            ok = await v.attendre("Door", True, 2500); d = await v.porte("Door")
            rapport(ok and not b and memerot(d["q"][0], [0, -math.sqrt(0.5), 0, math.sqrt(0.5)]), "clic simple : elle s'ouvre, sans bulle", (d, b))
            await v.devant("Door", 1.5); await v.ev("window.__v.teleportTo([%f, %f, %f], 0)" % (v.c[0] - 0.5, v.c[1] - 1.4, v.c[2] + 1.5)); z = await v.avance(1300)
            rapport(await v.attendre("Door", False, 6000), "elle se referme seule")
            rapport(z < -0.5, "ouverte : on passe", z)
            await v.devant("Door"); x, y = await v.xy()
            await v.pg.mouse.move(x, y); await v.pg.mouse.down(); await v.pg.wait_for_timeout(900); b = await v.ev(BULLE); await v.pg.mouse.up(); await v.pg.wait_for_timeout(300)
            d = await v.porte("Door")
            rapport("Door" in b and "Effacer" in b and not d["open"], "clic long : la bulle, la porte ne bouge pas", (b, d))
            await v.devant("Battante", 3); d0 = await v.porte("Battante"); await v.avance(1600)
            rapport(not d0["open"] and await v.attendre("Battante", True, 2500), "contact : on la pousse, elle s'ouvre", await v.porte("Battante"))
            await v.devant("Rideau", 12); rapport(await v.attendre("Rideau", False, 12000), "capteur : ferme a 12 m")
            await v.devant("Rideau", 3); ok = await v.attendre("Rideau", True, 2500); await v.pg.wait_for_timeout(9500); d = await v.porte("Rideau")
            rapport(ok and d["open"], "capteur : ouvert a 3 m, et tant qu'on reste", d)
            await v.devant("Rideau", 12); rapport(await v.attendre("Rideau", False, 5000), "capteur : il se referme quand on s'eloigne")
            await v.devant("Door"); x, y = await v.xy(); await v.pg.mouse.click(x, y); await v.attendre("Door", True, 2500)
            raw = await v.ev("(async () => { const r = await window.__v.pickExportFull(); return r && r.data ? Array.from(new Uint8Array(r.data)) : null; })()")
            raw = bytes(raw or [0] * 24); n = {q["name"]: q for q in json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]])["nodes"]} if len(raw) > 24 else {}
            rapport(n and proche(n["Door"].get("rotation", [0, 0, 0, 1]), [0, 0, 0, 1]), "export de region porte ouverte : porte fermee dans le fichier", n.get("Door"))
            await v.ev("document.getElementById('optsBtn').click()"); await v.ev("document.getElementById('optOarDoors').click()"); ok = await v.attendre("Door", False, 2500)
            await v.devant("Door", 1.5); z = await v.avance(1500)
            rapport(ok and z < -0.5, "case « Portes » decochee : fermees, et on les traverse comme avant", z)
            await v.ev("document.getElementById('optOarDoors').click()")
            rapport(not v.o.errs, "aucune erreur de page", v.o.errs)
            print("--- 4. deux visiteurs, un arrivant, tuiles")
            w = await Visiteur().ouvrir(br, url + "reg", None)
            await v.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=15000); await w.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=15000)
            await w.devant("Rideau", 14); await v.devant("Battante", 6); await v.attendre("Battante", False, 8000); x, y = await v.xy(); await v.pg.mouse.click(x, y)
            rapport(await w.attendre("Battante", True, 4000), "ouverte par l'un, ouverte chez l'autre")
            u = await Visiteur().ouvrir(br, url + "reg", None)
            d = await u.porte("Battante")
            rapport(d["open"] or await u.attendre("Battante", False, 1), "un arrivant la voit ouverte (ou deja refermee si l'ouverture a pris trop de temps)", d)
            rapport(await w.attendre("Battante", False, 12000) and await v.attendre("Battante", False, 3000), "elle se referme chez les deux")
            rapport(not w.o.errs and not u.o.errs, "aucune erreur de page", (w.o.errs, u.o.errs))
            for q in (v, w, u):
                await q.pg.close()
            (site / "tu").mkdir(); (site / "tu" / "tu.glb").write_bytes((site / "reg.glb").read_bytes())
            run(ROOT / "tools" / "glb2tiles.py", site / "tu" / "tu.glb", "--force", "--nopause")
            html("--tiles", site / "tu" / "tu.tiles.json", "--shared-shell", site / "tu" / "index.html", "-o", site / "tu" / "tu.html", "--no-sea")
            t = (site / "tu" / "index.html").read_text(encoding="utf-8"); (site / "tu" / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
            (site / "tu" / "tu.doors.json").write_bytes((site / "reg.doors.json").read_bytes())
            v = await Visiteur().ouvrir(br, url.replace("/index", "/tu/index") + "tu"); await v.devant("Door", 1.5); await v.pg.wait_for_timeout(1500); z = await v.avance(1500)
            await v.devant("Door"); x, y = await v.xy(); await v.pg.mouse.click(x, y)
            rapport(z > 0.2 and await v.attendre("Door", True, 2500), "region en tuiles : solide fermee, s'ouvre au clic", z)
            rapport(not v.o.errs, "aucune erreur de page", v.o.errs)
        finally:
            await br.close(); pres.kill()
    srv.shutdown()


async def test_serveur():
    import websockets
    print("--- 5. serveur de presence")
    pres, port = lancer_presence()

    async def entre(nom, **kw):
        ws = await websockets.connect(f"ws://127.0.0.1:{port}"); await ws.send(json.dumps({"t": "hello", "room": "p", "name": nom, "uid": nom[0].lower() * 20, "noEdit": True, **kw}))
        while True:
            m = json.loads(await asyncio.wait_for(ws.recv(), 5))
            if m.get("t") == "welcome":
                return ws, m

    async def recu(ws, n, delai=2.0):
        l = []
        try:
            while len(l) < n:
                m = json.loads(await asyncio.wait_for(ws.recv(), delai))
                if m.get("t") == "door":
                    l.append(m)
        except asyncio.TimeoutError:
            pass
        return l
    try:
        a, m = await entre("Alpha"); b, _ = await entre("Bravo")
        rapport(m.get("doors") == [], "salon neuf : aucune porte ouverte", m.get("doors"))
        for i in range(12):
            await a.send(json.dumps({"t": "door", "k": "P%d" % i, "open": True, **({"c": 1} if i == 0 else {})}))
        l = await recu(b, 12)
        rapport([x["k"] for x in l] == ["P%d" % i for i in range(12)] and l[0]["c"] == 1, "douze portes ouvertes d'un coup, objets non modifiables : toutes transmises", l)
        await b.send(json.dumps({"t": "door", "k": "P1", "open": False})); l = await recu(a, 1); await asyncio.sleep(2.2)
        c, m = await entre("Charlie")
        rapport(l and l[0]["open"] is False and sorted(x["k"] for x in m["doors"]) == sorted("P%d" % i for i in range(2, 12)), "arrivant : sans la porte refermee ni celle dont le delai est passe", m["doors"])
        for x in ({"k": 3, "open": True}, {"k": "", "open": True}, {"k": "x" * 200, "open": True}, {"k": "Z", "open": 1}):
            await a.send(json.dumps({"t": "door", **x}))
        s, _ = await entre("Spectre", spectator=True); await s.send(json.dumps({"t": "door", "k": "Z", "open": True}))
        rapport(not await recu(b, 1, 1.0), "message mal forme ou spectateur : ignore")
        for w in (a, b, c, s):
            await w.close()
        await asyncio.sleep(0.5); d, m = await entre("Delta"); await d.close()
        rapport(m["doors"] == [], "salon vide : tout est oublie", m["doors"])
    finally:
        pres.kill()


if __name__ == "__main__":
    test_lsl()
    test_json()
    test_gond()
    test_vitesse()
    test_serie()
    asyncio.run(test_page())
    asyncio.run(test_serveur())
    sys.exit(1 if h37.bad else 0)
