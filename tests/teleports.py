#!/usr/bin/env python3
"""Tests 1.16.25 a 1.16.27 : panneaux de teleportation des OAR (NOM.teleports.json), au clic et dans la fenetre Arrivees (touche L).

 1. oar2glb.teleports_json : siege-teleporteur, osTeleportAgent dans la region, vers ailleurs, un bouton par destination, passage ou l'on entre ; noms ;
 2. page : la liste montre les arrivees posees puis les panneaux, une ligne par destination ; un clic dans la liste ou sur le panneau emmene ; 3. region en tuiles : liste complete avant le chargement des tuiles.
Non teste : Windows, Edge, vraie region convertie. Lancer : python tests/teleports.py (apres python build.py)"""
import asyncio, functools, http.server, json, math, os, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir
from asseoir import Page, Handler
import oar2glb

MARIA = 'vector targetPos = <111, 204, 22>; default { state_entry() { llSitTarget((targetPos - llGetPos()) * (ZERO_ROTATION / llGetRot()), ZERO_ROTATION); llSetSitText("Teleport"); } changed(integer c) { llUnSit(llAvatarOnSitTarget()); } }'
ICI = 'string D = ""; vector P = <150, 100, 23>; default { touch_start(integer n) { osTeleportAgent(llDetectedKey(0), P, <1, 1, 0>); } }'
NOMMEE = 'string T; default { state_entry() { T = llGetRegionName(); } touch_start(integer n) { osTeleportAgent(llDetectedKey(0), T, <60, 70, 25>, <0, 1, 0>); } }'
AILLEURS = 'default { touch_start(integer n) { osTeleportAgent(llDetectedKey(0), "hg.exemple.org:80", <128, 128, 30>, <1, 1, 1>); } }'
CARTE = 'default { touch_start(integer n) { llMapDestination("Autre region", <126, 126, 40>, ZERO_VECTOR); } }'
ENTRE = 'string T; default { state_entry() { T = llGetRegionName(); } collision_start(integer n) { osTeleportAgent(llDetectedKey(0), T, <176, 135, 27>, <0, 0, -1>); } }'
BOUTONS = """list L = [<120,157,41>, <120,227,41>, <200,40,30>];
default { link_message(integer s, integer n, string t, key k) { vector c = llList2Vector(L, (integer)llGetLinkName(s) - 1); llSitTarget((c - llGetRootPosition()) / llGetRootRotation(), ZERO_ROTATION); } }"""
APPUI = 'default { touch_start(integer n) { llMessageLinked(LINK_ROOT, 0, "", NULL_KEY); } }'
S = {"m": MARIA, "i": ICI, "n": NOMMEE, "a": AILLEURS, "c": CARTE, "e": ENTRE, "b": BOUTONS, "p": APPUI, "x": "default { touch_start( {"}


def test_script():
    print("--- 1. scripts")

    def part(k, *inv, nom="Object", off=(0, 0, 0), **x):
        return dict({"uuid": "u%d" % k, "name": nom, "desc": "", "gpos": [100, 100, 22], "off": list(off), "wpos": [100 + off[0], 100 + off[1], 22 + off[2]], "rot": None, "scale": None, "inv": [("s", q, 10) for q in inv], "invisible": False, "text": None, "sit": None, "sitname": ""}, **x)

    def joue(*parts):
        j, b = oar2glb.teleports_json({"scripts": S, "notes": {}, "size": (256.0, 256.0), "groups": [{"parts": list(parts)}]}, (256.0, 256.0), 1e4); return (j or {}).get("teleports", []), b
    sit = {"p": [11, 104, 0], "q": [0, 0, 0, 1]}
    t, b = joue(part(0, "m", sit=sit, sitname="Unicorn temple")); rapport(len(t) == 1 and t[0]["n"] == "Unicorn temple" and t[0]["to"] == [111.0, 22.0, -204.0] and t[0]["f"] == [1.0, 0.0, 0.0] and "tap" not in t[0], "siege-teleporteur : destination, regard, nom pris au menu du script", t)
    t, _ = joue(part(0, "m", sit=sit, sitname="Teleport", text={"t": "Teleport to\nThe City", "c": [255, 255, 255, 255]})); rapport(t[0]["n"] == "The City", "nom pris au texte flottant, sans « Teleport to »", t)
    t, _ = joue(part(0, "m", sit=sit, sitname="Teleport")); rapport("n" not in t[0], "« Object » et « Teleport » ne sont pas des noms", t)
    r = part(0, sit={"p": [30, 0, 0], "q": [0, 0, 0, 1]}, rot=[0, 0, math.sin(math.pi / 4), math.cos(math.pi / 4)]); t, _ = joue(r); rapport(t[0]["to"] == [100.0, 22.0, -130.0] and t[0]["f"] == [0.0, 0.0, -1.0], "panneau tourne d'un quart de tour", t)
    t, b = joue(part(0, "i", nom="Central Plaza"), part(1, off=(1, 0, 0))); rapport(len(t) == 1 and t[0]["to"] == [150.0, 23.0, -100.0] and t[0]["n"] == "Central Plaza" and len(t[0]["tap"]) == 2 and b["objets"] == {"u0"}, "osTeleportAgent au clic, dans la region", (t, b))
    t, _ = joue(part(0, "n")); rapport(len(t) == 1 and t[0]["to"] == [60.0, 25.0, -70.0] and t[0]["f"] == [0.0, 0.0, -1.0], "nom de la region demande au serveur : c'est celle-ci", t)
    for x, d in (("a", "autre grille"), ("c", "autre region")): t, b = joue(part(0, x)); rapport(not t and b["ailleurs"] == 1, d + " : laisse, et compte", (t, b))
    t, _ = joue(part(0, "b"), part(1, "p", nom="1", off=(1, 0, 0)), part(2, "p", nom="2", off=(2, 0, 0)), part(3, "p", nom="3", off=(3, 0, 0)))
    rapport([e["to"] for e in t] == [[120.0, 41.0, -157.0], [120.0, 41.0, -227.0], [200.0, 30.0, -40.0]] and [e["tap"][0]["n"] for e in t] == ["1", "2", "3"], "un bouton par destination", t)
    rapport([(e.get("n"), e.get("no")) for e in t] == [(None, 1), (None, 2), (None, 3)], "boutons numerotes, panneau sans nom : le numero seul", t)
    t, _ = joue(part(0, "b", nom="Telport to Alpha Centauri"), part(1, "p", nom="01"), part(2, "p", nom="headlight switch"), part(3, "p", nom="9"))
    rapport([(e.get("n"), e.get("no"), e["to"][0]) for e in t] == [("Alpha Centauri", 1, 120.0), (None, None, 200.0)], "nom du panneau et numero ; un interrupteur ne donne pas de nom ; un bouton hors de la liste (0, 0, 0) est ecarte", t)
    haut = lambda z, *a, **k: oar2glb.teleports_json({"scripts": {"h": "default { touch_start(integer n) { osTeleportAgent(llDetectedKey(0), <150, 100, %s>, <1, 1, 0>); } }" % z}, "notes": {}, "terrain": (257, [21.0] * 257 * 257), "groups": [{"parts": [part(0, "h", nom="X")]}] + [{"parts": [q]} for q in a]}, (256.0, 256.0), 1e4)
    sol = lambda z: dict(part(9), gpos=[150, 120, z], wpos=[150, 120, z], scale=[60, 60, 1])
    r = [haut(25), haut(500), haut(500, sol(498)), haut(500, sol(400))]; rapport([bool(j) for j, _ in r] == [True, False, True, False] and [b["vide"] for _, b in r] == [0, 1, 0, 1], "dans le vide : ecartee et comptee ; au sol ou sur une plate-forme : gardee", r)
    r = [haut(500, dict(sol(z), wpos=[x, 100, z], gpos=[x, 100, z], scale=e)) for x, z, e in ((190, 500, [60, 60, 1]), (150, 508, [60, 60, 1]), (150, 480, [60, 60, 1]), (150, 505, [20, 20, 30]))]
    rapport([bool(j) for j, _ in r] == [False, False, False, True], "1.16.27 : plancher a cote, au-dessus ou trop bas : ecartee ; dans un vaisseau : gardee", r)
    # vrais scripts : fauteuil d'Undersea Observatory, « The City » de Lost City (panneau incline de 45 degres), panneaux des conferences (menu vers une autre region, vieille place assise)
    lance = lambda sc, *p: (lambda r: ((r[0] or {}).get("teleports", []), (r[0] or {}).get("not", []), r[1]))(oar2glb.teleports_json({"scripts": sc, "notes": {}, "groups": [{"parts": [q]} for q in p]}, (256.0, 256.0), 1e4))
    t, non, b = lance({"f": "default { touch_start(integer n) { llSitTarget(<10.26,-10,10.68>,<0,0,0>); } }"}, part(0, "f", nom="Designer Chair"), sol(30)); rapport(not t, "place assise posee au clic, avatar jamais releve : pas un teleporteur", (t, b))
    cite = "vector dest = <114,136,1066>; default { state_entry() { llSitTarget(dest-llGetPos(), <0,0,0,1>); } changed(integer c) { llUnSit(llAvatarOnSitTarget()); } }"; q = [0, math.sin(math.pi / 8), 0, math.cos(math.pi / 8)]
    ville = dict(sol(1065), gpos=[114, 136, 1065], wpos=[114, 136, 1065])
    t, non, b = lance({"v": cite}, part(0, "v", nom="Teleporter", rot=q, sit={"p": [14, 36, 1044], "q": [0, 0, 0, 1]}, text={"t": "Teleport to The City", "c": [255, 255, 255, 255]}), ville)
    rapport(len(t) == 1 and t[0]["to"] == [114.0, 1066.0, -136.0] and t[0]["n"] == "The City" and len(t[0]["tap"]) == 1 and not non, "panneau incline : le lieu ecrit dans le script", (t, non, b))
    menu = 'default { touch_start(integer n) { llDialog(llDetectedKey(0), "?", ["A"], -5); } listen(integer c, string n, key k, string m) { osTeleportAgent(k, "Community 2", <128,128,30>, <1,1,1>); } }'
    t, non, b = lance({"m": menu}, part(0, "m", nom="Teleport - Expo Zones", sit={"p": [30, 0, 1], "q": [0, 0, 0, 1]}), sol(21)); rapport(not t and len(non) == 1 and b["restes"] == 1, "menu vers une autre region : la vieille place assise n'est pas une destination, la page le sait", (t, non, b))
    t, _ = joue(part(0, "e", nom="Exit Boat")); rapport(len(t) == 1 and t[0]["in"] is True and t[0]["to"] == [176.0, 27.0, -135.0], "passage ou l'on entre : cliquable, marque", t)
    t, b = joue(part(0, "x")); rapport(not t, "script illisible : rien", (t, b))
    rapport([oar2glb.tp_nom(x) for x in ("Right click to teleport to Skybox", "TP to: Beach", "Teleporter", "`", "12", "Second Floor", "GO UP")] == ["Skybox", "Beach", "", "", "", "Second Floor", "GO UP"], "noms", [oar2glb.tp_nom(x) for x in ("Right click to teleport to Skybox", "TP to: Beach", "Teleporter", "`", "12", "Second Floor", "GO UP")])


def teleports(path, refus=True):
    a = lambda nom, x, y=10.5: {"at": [x, y, -100], "tap": [{"n": nom + "_forme", "p": [x, y, -100]}]}
    cache = dict(a("Vide", 124), n="Ailleurs", at=[124, 14, -100], to=[70, 10, -120], **{"in": True})   # 1.16.26 : bouton invisible, rattache a la meme partie visible, plus loin du point clique
    path.write_text(json.dumps({"version": 1, "frame": "gltf", "teleports": [dict(a("Vide", 124), n="Jardin", to=[82, 10, -92], f=[0, 0, -1]), cache, {"n": "Jardin", "at": [0, 0, 0], "to": [82.5, 10, -92]}, {"at": [0, 0, 0], "to": [92, 11, -90]},
                                {"n": "Etage", "at": [0, 0, 0], "to": [120, 10, -110]}, {"n": "Etage", "at": [0, 0, 0], "to": [76, 10, -110]}, {"n": "Piege", "at": [0, 0, 0], "to": [70, 10, -95], "in": True}, {"n": "Centre", "no": 7, "at": [0, 0, 0], "to": [110, 10, -80]}, {"n": "Centre", "no": 7, "at": [0, 0, 0], "to": [118, 10, -80]}, {"n": "Pose", "at": [0, 0, 0], "to": [100.5, 10, -96]}, {"n": "Chute", "at": [0, 0, 0], "to": [100, 900, -130]}, {"to": "faux"}], "not": [{"n": x, "p": [120, 10.5, -100]} for x in ("Borne", "Borne_forme")] if refus else []}), encoding="utf-8")


LISTE = "[...document.querySelectorAll('#spawnBody > *')].map(e => (e.tagName === 'BUTTON' ? '' : '# ') + e.textContent)"


async def scenario(v, T):
    await v.pg.wait_for_function("document.querySelector('.spGrp')", timeout=15000); l = await v.ev(LISTE)
    rapport(l[0] == "Accueil" and l[1] == "# Panneaux de la région" and len(l) == 8 and l[2] == "Centre n° 7" and l[3] == "Chute" and l[4].startswith("Etage (") and l[5].startswith("Etage (") and l[6] == "Jardin" and l[7].startswith("Panneau ("), T("liste : l'arrivee, puis une ligne par destination ; ni passage ni destination deja posee"), l)
    c = await v.devant("Vide", 3); await v.pg.keyboard.press("l"); await v.pg.wait_for_timeout(200); vis = await v.ev("document.getElementById('spawnInfo').hidden")
    if vis: await v.pg.keyboard.press("l"); await v.pg.wait_for_timeout(200)
    await v.ev("[...document.querySelectorAll('#spawnBody button')].find(b => b.textContent === 'Jardin').click()"); await v.pg.wait_for_timeout(700); w = await v.ev("window.__v.getWalk()")
    rapport(abs(w["pos"][0] - c[0] + 42) < 1.6 and abs(w["pos"][2] - c[2] - 8) < 1.6 and abs(math.sin(w["yaw"])) < 0.05 and math.cos(w["yaw"]) > 0.9, T("un clic dans la liste emmene, tourne comme prevu"), (w, c))
    await v.ev("[...document.querySelectorAll('#spawnBody button')].find(b => b.textContent === 'Chute').click()"); await v.pg.wait_for_timeout(500); w2 = await v.ev("window.__v.getWalk().pos"); m = await v.ev("document.getElementById('toast').textContent")
    rapport(math.dist(w["pos"], w2) < 0.5 and m == "Rien sous cette arrivée : téléportation annulée", T("rien sous l'arrivee : on reste sur place, avec un message"), (w["pos"], w2, m))
    await v.devant("Vide", 3); await v.bulle("Vide", dy=0.2, long=False); await v.pg.wait_for_timeout(600); w = await v.ev("window.__v.getWalk().pos"); rapport(abs(w[0] - c[0] + 42) < 1.6 and abs(w[2] - c[2] - 8) < 1.6, T("un clic sur le panneau aussi, au bouton le plus proche"), (w, c))
    c = await v.devant("Borne", 3); w = await v.ev("window.__v.getWalk().pos"); await v.bulle("Borne", dy=0.2, long=False); await v.pg.wait_for_timeout(600); w2 = await v.ev("window.__v.getWalk().pos")
    rapport(math.dist(w, w2) < 0.5, T("place assise lointaine refusee par l'outil : le clic n'emmene pas"), (w, w2)); await v.ev("document.getElementById('dock').style.display = ''")
    R = "(() => { const e = document.getElementById('spawnInfo'), r = e.getBoundingClientRect(); return [r.right, r.bottom, r.width, r.height, r.left, r.top, e.parentElement === document.body, getComputedStyle(e).resize]; })()"
    if await v.ev("document.getElementById('spawnInfo').hidden"): await v.pg.keyboard.press("l"); await v.pg.wait_for_timeout(200)
    await v.ev("document.getElementById('dock').style.display = ''"); await v.pg.wait_for_timeout(200)
    m = v.pg.mouse
    async def tire(dx, dy): r = await v.ev(R); await m.move(r[0] - 8, r[1] - 8); await m.down(); await m.move(r[0] - 8 + dx, r[1] - 8 + dy, steps=4); await m.up(); await v.pg.wait_for_timeout(200); return r, await v.ev(R)
    await tire(300, 0); a, b = await tire(-40, -60); rapport(a[2] > 300 and a[7] == "both" and abs(b[2] - a[2] + 40) < 3 and abs(b[3] - a[3] + 60) < 3 and not b[6], T("le coin regle la largeur et la hauteur, la fenetre reste dans sa pile"), (a, b))
    _, c = await tire(0, 600); haut = await v.ev("document.getElementById('hudL').getBoundingClientRect().top"); rapport(c[3] > b[3] + 40 and haut >= 0, T("agrandie : toute la liste, et la pile reste dans l'ecran"), (c, haut)); a, b = await tire(0, -70)
    if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"])
    k = await v.ev("[localStorage.getItem('glb2html_spawnW'), localStorage.getItem('glb2html_spawnHt')].map(Number)"); rapport(abs(k[0] - b[2]) < 2 and abs(k[1] - b[3]) < 2, T("taille retenue"), (k, b))
    await v.ev("document.getElementById('spawnHead').click()"); c = await v.ev(R); rapport(c[3] < 40 and c[7] == "none", T("repliee : la hauteur du titre seul"), c); await v.ev("document.getElementById('spawnHead').click()")


async def main():
    from playwright.async_api import async_playwright
    test_script(); pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for d in ("un", "fusion", "tuiles"):
                print("--- page :", d); s = tmp / ("tp_" + d); s.mkdir(); asseoir.region(s / "reg.glb"); teleports(s / "reg.teleports.json"); src = [s / "reg.glb"]
                if d == "tuiles":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0, r.stdout[-500:]
                    (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
                html(*src, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "tp" + d, *(["--merge-static"] if d == "fusion" else []))
                t = (s / "index.html").read_text(encoding="utf-8"); (s / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
                (s / "reg.zones.json").write_text(json.dumps([{"id": "accueil", "label": "Accueil", "arrival": True, "oar": [100, 10, -96], "x": 0, "y": 0, "z": 0}]), encoding="utf-8")
                sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start()
                v = await Page().ouvrir(br, f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg", False); await scenario(v, lambda x: f"[{d}] " + x); rapport(not v.o.errs, f"[{d}] aucune erreur de page", v.o.errs); await v.pg.close()
            print("--- page autonome"); s = tmp / "tp_seule"; s.mkdir(); asseoir.region(s / "reg.glb"); teleports(s / "reg.teleports.json"); html(s / "reg.glb", "-o", s / "reg.html", "--no-sea"); t = (s / "reg.html").read_text(encoding="utf-8"); rapport('"teleports"' in t and "Jardin" in t, "les destinations sont dans la page autonome")
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); os._exit(1 if h37.bad else 0)


asyncio.run(main())
