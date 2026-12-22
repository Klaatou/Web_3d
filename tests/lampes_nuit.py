#!/usr/bin/env python3
"""Tests 1.15.271 : lampes qu'un script d'OAR allume la nuit (cles night, nightColor, dayColor de NOM.lights.json).

 1. oar2glb.script_nuit : script qui lit le soleil et allume une lumiere : valeurs en clair, en constantes, sur une autre partie de l'objet ; les autres scripts : None ;
 2. oar2glb.lumieres_json : lampe sauvegardee allumee ou eteinte ; lampe ordinaire inchangee ;
 3. page (Chromium) : jour : lampe de nuit eteinte, a sa couleur eteinte ; nuit (case Nuit) : allumee ; lampe ordinaire toujours allumee ; case Lumieres decochee : tout eteint.
Non teste : Windows, Edge. Prerequis : pip install playwright ; python build.py avant. Lancer : python tests/lampes_nuit.py
"""
import asyncio, functools, http.server, json, os, struct, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

sys.path.insert(0, str(ROOT / "tools"))
import oar2glb

AUTO = """
vector vColOn = <1.00, 0.75, 0.50>; // allumee
vector vColOff = <0.9, 1.00, 1.00>;
float portee = 12.0;
default {
  state_entry() { llSetPrimitiveParams([PRIM_COLOR, ALL_SIDES, vColOff, 1, PRIM_FULLBRIGHT, ALL_SIDES, FALSE, PRIM_GLOW, ALL_SIDES, 0]); llSetTimerEvent(5.0); }
  timer() { vector s = llGetSunDirection();
    if (s.z < 0) { llSetPrimitiveParams([PRIM_POINT_LIGHT, TRUE, <1, 1, 1>, 1.0, portee, 0.75]); llSetPrimitiveParams([PRIM_COLOR, ALL_SIDES, vColOn, 1, PRIM_FULLBRIGHT, ALL_SIDES, TRUE]); }
    else { llSetPrimitiveParams([PRIM_POINT_LIGHT, FALSE, <1, 1, 1>, 1.0, 10.0, 0.75]); } } }"""
UNE = "default { timer() { vector s = llGetSunDirection(); llSetLinkPrimitiveParamsFast(2, [PRIM_FULLBRIGHT, ALL_SIDES, s.z < 0, PRIM_POINT_LIGHT, s.z < 0, <1,1,1>, 1.0, 10.0, 0.5]); } }"
LIEN = "default { timer() { vector s = llGetSunDirection(); if (s.z < 0) llSetLinkPrimitiveParamsFast(2, [PRIM_POINT_LIGHT, TRUE, <1,0.5,0>, 1.0, 10.0, 0.5]); else llSetLinkPrimitiveParamsFast(2, [PRIM_POINT_LIGHT, FALSE, <1,1,1>, 0, 0, 0]); } }"


def test_script():
    print("--- 1. script")
    f = oar2glb.script_nuit
    a = f(AUTO)
    rapport(a and not a["lien"] and a["plein"] and a["nuit"] == [1, 0.75, 0.5] and a["jour"] == [0.9, 1, 1] and a["li"]["radius"] == 12 and a["li"]["falloff"] == 0.75 and a["li"]["color"] == [1, 1, 1],
            "script a constantes : lumiere, couleurs allumee et eteinte", a)
    b = f(LIEN)
    rapport(b and b["lien"] and b["li"]["color"] == [1, 0.5, 0], "script qui agit sur une autre partie", b)
    rapport([f(None), f(""), f(AUTO.replace("llGetSunDirection()", "<0,0,1>")), f("default { timer() { vector s = llGetSunDirection(); llSay(0, (string)s); } }"), f("// llGetSunDirection() PRIM_POINT_LIGHT")] == [None] * 5,
            "lampe sans soleil, soleil sans lampe, mots en commentaire : None")
    ok = True
    for s in (UNE, AUTO[:300], "llGetSunDirection( PRIM_POINT_LIGHT llSetPrimitiveParams([PRIM_POINT_LIGHT, TRUE, <1"):
        try:
            f(s)
        except Exception as e:
            ok = repr(e)
    rapport(ok is True, "script calcule ou coupe : pas d'erreur", ok)


LI = {"color": [1, 1, 1], "intensity": 1.0, "radius": 10.0, "falloff": 0.75, "cutoff": 0.0, "proj": None}


def partie(u, nom, x, light, inv, **k):
    return dict({"uuid": u, "name": nom, "gpos": [x, 5, 3], "wpos": [x, 5, 3], "rot": [0, 0, 0, 1], "light": light, "inv": [("s", inv, 10)] if inv else [], "invisible": False, "glowfaces": [0, 1] if light else [], "fbfaces": []}, **k)


def test_json():
    print("--- 2. NOM.lights.json")
    scan = {"scripts": {"a": AUTO, "l": LIEN, "x": "default { }"}, "groups": [{"parts": [partie("1", "Allumee", 10, LI, "a")]}, {"parts": [partie("2", "Eteinte", 20, None, "a")]}, {"parts": [partie("3", "Ordinaire", 30, LI, "x")]},
                                                                             {"parts": [partie("4", "Mat", 40, None, "l"), partie("5", "Globe", 41, LI, None)]}]}
    e = {x["name"]: x for x in oar2glb.lumieres_json(scan, (256, 256), 500)["lights"]}
    rapport(sorted(e) == ["Allumee", "Eteinte", "Globe", "Ordinaire"], "lampe eteinte dans l'OAR : ecrite aussi ; mat du lampadaire : non", sorted(e))
    rapport(e["Allumee"]["night"] is True and e["Allumee"]["nightColor"] == [1, 0.75, 0.5] and e["Allumee"]["dayColor"] == [0.9, 1, 1] and e["Allumee"]["faces"] == [0, 1] and e["Allumee"]["radius"] == 10, "allumee : lumiere de l'OAR, couleurs du script", e["Allumee"])
    rapport(e["Eteinte"]["night"] and e["Eteinte"]["radius"] == 12 and e["Eteinte"]["faces"] == list(range(9)), "eteinte : lumiere lue dans son script", e["Eteinte"])
    rapport(e["Globe"].get("night") and "nightColor" not in e["Globe"], "globe allume par le script du mat", e["Globe"])
    rapport(not {"night", "nightColor", "dayColor"} & set(e["Ordinaire"]), "lampe ordinaire : inchangee", e["Ordinaire"])


NOMS = ("Allumee", "Eteinte", "Ordinaire")


def region(path):
    blob = struct.pack("<12f", -1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0) + struct.pack("<12f", *([0, 0, 1] * 4)) + struct.pack("<6H", 0, 1, 2, 0, 2, 3)
    coul = ([1, 0.75, 0.5, 1], [0.5, 0.5, 0.5, 1], [0.2, 0.3, 0.4, 1])
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 48}, {"buffer": 0, "byteOffset": 48, "byteLength": 48}, {"buffer": 0, "byteOffset": 96, "byteLength": 12}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-1, -1, 0], "max": [1, 1, 0]}, {"bufferView": 1, "componentType": 5126, "count": 4, "type": "VEC3"}, {"bufferView": 2, "componentType": 5123, "count": 6, "type": "SCALAR"}],
         "materials": [{"doubleSided": True, "pbrMetallicRoughness": {"metallicFactor": 0, "baseColorFactor": c}} for c in coul],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "indices": 2, "material": i}]} for i in range(3)],
         "nodes": [{"mesh": i, "name": n, "translation": [i * 4, 3, 0]} for i, n in enumerate(NOMS)], "scenes": [{"nodes": [0, 1, 2]}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    lum = {"version": 1, "frame": "gltf", "lights": [{"name": n, "position": [i * 4, 3, 0], "color": [1, 1, 1], "intensity": 1, "radius": 5, "falloff": 1, "faces": [0]} for i, n in enumerate(NOMS)]}
    for e in lum["lights"][:2]:
        e.update(night=True, nightColor=[1, 0.75, 0.5], dayColor=[0.9, 1, 1])
    path.with_suffix(".lights.json").write_text(json.dumps(lum), encoding="utf-8")


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


ETAT = """(() => { const r = {}; for (const e of window.__v.oarGlowInfo()) r[e.name] = { e: e.emissive !== '000000', c: e.color.map(v => Math.round(v * 100) / 100) };
  return { l: r, n: window.__v.oarLightInfo().filter(q => q.intensity > 0).length }; })()"""


async def test_page():
    from playwright.async_api import async_playwright
    print("--- 3. page")
    site = tmp / "site_nuit"; site.mkdir(); region(site / "reg.glb"); html(site / "reg.glb", "-o", site / "reg.html", "--modular", "--no-sea")
    t = (site / "reg.html").read_text(encoding="utf-8"); m = "const viewer = createViewer("; assert m in t
    (site / "reg.html").write_text(t.replace(m, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            o = await Onglet(br).ouvrir(f"http://127.0.0.1:{srv.server_address[1]}/reg.html", init=None, viewer=False)
            await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v && window.__v.oarGlowInfo().length === 3", timeout=60000)

            async def etat(cfg):
                await o.ev(f"window.__v.setCfg({cfg})"); await o.pg.wait_for_timeout(900); return await o.ev(ETAT)
            j = await etat("{ night: false }")
            rapport(not j["l"]["Allumee"]["e"] and not j["l"]["Eteinte"]["e"] and j["l"]["Allumee"]["c"] == [0.9, 1, 1] and j["l"]["Eteinte"]["c"] == [0.9, 1, 1], "jour : lampes de nuit eteintes, couleur eteinte", j)
            rapport(j["l"]["Ordinaire"]["e"] and j["l"]["Ordinaire"]["c"] == [0.2, 0.3, 0.4] and j["n"] == 1, "jour : la lampe ordinaire seule eclaire", j)
            n = await etat("{ night: true }")
            rapport(all(x["e"] for x in n["l"].values()) and n["l"]["Allumee"]["c"] == [1, 0.75, 0.5] == n["l"]["Eteinte"]["c"] and n["n"] == 3, "nuit : toutes allumees, couleur allumee", n)
            d = await etat("{ spots: false }")
            rapport(not any(x["e"] for x in d["l"].values()) and d["n"] == 0, "nuit, case Lumieres decochee : tout est eteint", d)
            await etat("{ spots: true }")
            rapport(await etat("{ night: false }") == j, "retour au jour : comme au debut")
            rapport(not o.errs, "aucune erreur de page", o.errs)
        finally:
            await br.close()
    srv.shutdown()


test_script()
test_json()
asyncio.run(test_page())
sys.exit(1 if h37.bad else 0)
