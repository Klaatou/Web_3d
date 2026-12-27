#!/usr/bin/env python3
"""Tests 1.16.16 : un clic simple allume ou eteint une lampe de l'OAR, ou emmene par un siege-teleporteur.

 1. oar2glb.lampes_clic et lumieres_json : le script est joue : plusieurs intensites, etats, ordre passe a une autre partie, bougie (PRIM_TYPE_SPHERE) ; menu, lampe qui ne s'eteint pas : rien ;
 2. page : main au survol, clic : allumee, eteinte, message ; lampe allumee dans l'OAR ; clic long : bulle ; lumiere vraiment posee ; panneau : un clic emmene ; trop loin : rien ; case Lumieres decochee ;
 3. deux visiteurs : l'autre la voit s'allumer, un arrivant aussi ; 4. fusion et tuiles.
Non teste : Windows, Edge, ecran tactile reel. Lancer : python tests/clic.py (apres python build.py)"""
import asyncio, functools, http.server, json, os, struct, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir
from asseoir import Page, Handler
import oar2glb

TREY = """vector C = <1,1,1>;
default { state_entry() { llSetPrimitiveParams([PRIM_POINT_LIGHT, FALSE, C, 1.0, 20.0, 2.0]); } touch_start(integer n) { llSay(0, "Light On!"); state haut; } }
state haut { state_entry() { llSetPrimitiveParams([PRIM_POINT_LIGHT, TRUE, C, 1.0, 20.0, 2.0]); } touch_start(integer n) { state bas; } }
state bas { state_entry() { llSetPrimitiveParams([PRIM_POINT_LIGHT, TRUE, C, 0.3, 5.0, 1.0]); } touch_start(integer n) { state default; } }"""
BOUTON = 'integer on; default { touch_start(integer n) { on = !on; llMessageLinked(LINK_SET, on, "feu", NULL_KEY); } }'
AMPOULE = 'default { link_message(integer s, integer n, string m, key k) { if (m == "feu") llSetPrimitiveParams([PRIM_FULLBRIGHT, ALL_SIDES, n, PRIM_POINT_LIGHT, n, <1,0.5,0>, 1.0, 10.0, 0.5]); } }'
BOUGIE = 'integer on; f(integer n) { llSetPrimitiveParams([PRIM_POINT_LIGHT, n, <1,0.8,0.3>, 0.5, 2.0, 1.9]); on = n; } default { state_entry() { llSetPrimitiveParams([PRIM_TYPE, PRIM_TYPE_SPHERE, 0, <0,1,0>, 0.0, ZERO_VECTOR, <0,1,0>, PRIM_SIZE, <0.01,0.01,0.03>]); f(TRUE); } touch_end(integer n) { f(!on); } }'
FIXE = 'default { touch_start(integer n) { llSetPrimitiveParams([PRIM_POINT_LIGHT, TRUE, <1,1,1>, 1.0, 10.0, 0.5]); } }'
# 1.16.40 : interrupteur et lampe dans deux objets : ordre par canal a toute la region, groupe lu dans la description ; appui long : menu
INTER = """integer on; float t; string g() { string s = llStringTrim(llGetObjectDesc(), STRING_TRIM); if (s == "") s = "Default"; return s; }
default { state_entry() { llRegionSay(-223, llList2CSV([g(), 0, <1,1,1>, 0.0])); llWhisper(0, "pret"); } touch_start(integer n) { t = llGetTime(); }
  touch_end(integer n) { if (llGetTime() - t > 1.0) { llDialog(llDetectedKey(0), "menu", ["On/Off"], -9); return; } on = !on; llRegionSay(-223, llList2CSV([g(), on, <1,0.9,0.8>, 0.5 * on])); } }"""
LAMPE = """string g() { string s = llStringTrim(llGetObjectDesc(), STRING_TRIM); if (s == "") s = "Default"; return s; }
default { state_entry() { state region; } } state region { state_entry() { llListen(-223, "", "", ""); }
  listen(integer c, string n, key id, string m) { list l = llCSV2List(m); if (llToLower(llList2String(l, 0)) != llToLower(g())) return; integer on = (integer)llList2String(l, 1); if (llGetOwnerKey(id) == llGetOwner())
    llSetPrimitiveParams([PRIM_POINT_LIGHT, on, (vector)llList2String(l, 2), (float)llList2String(l, 3), 10.0, 0.8, PRIM_COLOR, ALL_SIDES, <1,1,1>, 1.0 * on, PRIM_GLOW, ALL_SIDES, 0.0, PRIM_FULLBRIGHT, ALL_SIDES, on]); } }"""
VOIX = 'integer on; default { touch_start(integer n) { on = !on; llSay(-7, llList2String(["eteint", "allume"], on)); } }'      # 20 m
OREILLE = 'default { state_entry() { llListen(-7, "", "", "allume"); llListen(-7, "", "", "eteint"); } listen(integer c, string n, key id, string m) { llSetPrimitiveParams([PRIM_POINT_LIGHT, m == "allume", <1,1,1>, 1.0, 10.0, 0.5]); } }'
PORTE = 'default { touch_start(integer n) { llSetRot(llGetRot()); } }'
MENU = 'default { touch_start(integer n) { llDialog(llDetectedKey(0), "Lampe", ["on", "off"], -5); } listen(integer c, string n, key k, string m) { llSetPrimitiveParams([PRIM_POINT_LIGHT, m == "on", <1,1,1>, 1.0, 10.0, 0.5]); } }'


def test_script():
    print("--- 1. scripts")
    def part(k, *inv, light=None, inv_=False): return {"uuid": "u%d" % k, "name": "p%d" % k, "desc": "", "gpos": [10, 10, 20], "off": [0, 0, k], "rot": None, "scale": None, "inv": [("s", x, 10) for x in inv], "light": light, "invisible": inv_, "wpos": [10, 10, 20 + k]}
    S = {"t": TREY, "b": BOUTON, "a": AMPOULE, "c": BOUGIE, "f": FIXE, "m": MENU}
    def joue(*parts): return oar2glb.lampes_clic({"scripts": S, "notes": {}, "groups": [{"parts": list(parts)}]})
    r = joue(part(0, "t"), part(1)); rapport(list(r) == ["u0"] and r["u0"]["li"]["radius"] == 20 and [q["uuid"] for q in r["u0"]["tap"]] == ["u0", "u1"], "trois intensites : la plus forte ; clic sur tout l'objet", r)
    r = joue(part(0), part(1, "b"), part(2, "a")); rapport(list(r) == ["u2"] and r["u2"]["plein"] and r["u2"]["li"]["color"] == [1, 0.5, 0] and [q["uuid"] for q in r["u2"]["tap"]] == ["u1"], "bouton qui commande une autre partie", r)
    rapport(list(joue(part(0, "c"))) == ["u0"], "bougie : PRIM_TYPE_SPHERE compris"); rapport(joue(part(0, "f")) == {} and joue(part(0, "m")) == {} and joue(part(0, "a")) == {}, "jamais eteinte, menu, ordre venu d'ailleurs : rien")
    print("--- 1 bis. lampe commandee par un autre objet")
    S.update(i=INTER, l=LAMPE, v=VOIX, o=OREILLE, p=PORTE)
    def objet(k, *ps, x=10, desc=""):
        l = []
        for i, q in enumerate(ps):
            l.append(dict(part(0, *([q] if isinstance(q, str) and q else q or ())), uuid="o%d_%d" % (k, i), name="o%d_%d" % (k, i), desc=desc, gpos=[x, 10, 20], off=[0, 0, i], wpos=[x, 10, 20 + i]))
        return {"parts": l}
    monde = lambda *g: oar2glb.lampes_clic({"scripts": S, "notes": {}, "groups": list(g)}); taps = lambda r: {u: [q["uuid"] for q in x["tap"]] for u, x in r.items()}
    r = monde(objet(1, "i"), objet(2, "l", x=200), objet(3, "l", x=250), objet(4, "l", desc="Salon")); rapport(taps(r) == {"o2_0": ["o1_0"], "o3_0": ["o1_0"]} and r["o2_0"]["plein"] and r["o2_0"]["li"]["intensity"] == 0.5 and r["o2_0"]["li"]["color"] == [1, 0.9, 0.8], "un interrupteur, deux lampes au loin ; autre groupe : non", (taps(r), r.get("o2_0")))
    r = monde(objet(1, "i", desc="salon"), objet(2, "i"), objet(3, "i", desc="Salon"), objet(4, "l", desc="Salon"), objet(5, "l")); rapport(taps(r) == {"o4_0": ["o1_0", "o3_0"], "o5_0": ["o2_0"]}, "deux interrupteurs pour un groupe", taps(r))
    r = monde(objet(1, (), ("i",), ()), objet(2, "", "l")); rapport(taps(r) == {"o2_1": ["o1_1"]}, "interrupteur et lampe au milieu d'autres parties : seul le bouton se clique", taps(r))
    r = monde(objet(1, "i", "", "p"), objet(2, "l")); rapport(taps(r) == {"o2_0": ["o1_0", "o1_1"]}, "script a la racine : l'objet entier, sauf une porte", taps(r))
    r = monde(objet(1, "", "i", "l")); rapport(taps(r) == {"o1_2": ["o1_1"]}, "les deux dans le meme objet, par canal", taps(r))
    r = monde(objet(1, "v"), objet(2, "o", x=25), objet(3, "o", x=60)); rapport(taps(r) == {"o2_0": ["o1_0"]}, "llSay : 20 m, pas plus loin", taps(r))
    rapport(monde(objet(1, "l"), objet(2, "o"), objet(3, "m")) == {} and monde(objet(1, "i"), objet(2, "f")) == {}, "sans interrupteur, ou sans lampe qui ecoute : rien")
    g = [objet(1, "i"), objet(2, "l", x=200)]; g[0]["parts"][0]["invisible"] = True; g[0]["parts"].append(dict(objet(1, "", "")["parts"][1])); j = oar2glb.lumieres_json({"scripts": S, "notes": {}, "size": (256.0, 256.0), "groups": g}, (256.0, 256.0), 1e4)["lights"]
    rapport(len(j) == 1 and j[0]["click"] is False and j[0]["position"] == [200, 20, -10] and [t["n"] for t in j[0]["tap"]] == ["o1_1"] and j[0]["tap"][0]["p"] == [10, 21, -10], "lights.json : place du bouton, dans l'autre objet ; bouton invisible : sa voisine", j)
    sc = lambda *p: {"scripts": S, "notes": {}, "size": (256.0, 256.0), "groups": [{"parts": list(p)}]}
    li = {"color": [1, 1, 1], "intensity": 1.0, "radius": 10.0, "falloff": 0.5, "cutoff": 0.0, "proj": None}
    j = oar2glb.lumieres_json(sc(part(0, "t"), part(1)), (256.0, 256.0), 1e4)["lights"]; k = oar2glb.lumieres_json(sc(part(0, "t", light=li, inv_=True), part(1)), (256.0, 256.0), 1e4)["lights"]
    rapport(len(j) == 1 and j[0]["click"] is False and len(j[0]["tap"]) == 2 and j[0]["radius"] == 20 and k[0]["click"] is True and k[0]["radius"] == 10 and k[0]["tap"] == [{"n": "p1", "p": [10.0, 21.0, -10.0]}], "lights.json : eteinte ou allumee dans l'OAR ; partie invisible : clic sur une voisine", (j, k))


def region(path):
    asseoir.region(path); d = path.read_bytes(); n = struct.unpack_from("<I", d, 12)[0]; g = json.loads(d[20:20 + n]); b = d[28 + n:]
    for nom, x in (("Lampe", 93), ("Bougie", 95)):
        g["nodes"].append({"name": nom, "mesh": 0, "scale": [0.4, 1, 0.4], "translation": [x, 10.5, -103]}); g["scenes"][0]["nodes"].append(len(g["nodes"]) - 1)
    # 1.16.30 : tour d'Hometown : deux fleches de teleportation et un siege ordinaire dans le meme objet ; l'arrivee de la fleche de droite est la plus proche des deux
    k = len(g["nodes"]); g["nodes"] += [{"name": nom, "mesh": 0, "scale": t, "translation": p, "extras": {"sits": [{"p": s, "f": [1, 0, 0]}]}} for nom, p, t, s in (
        ("Fleche", [-1, 1.2, 0], [0.5, 0.7, 0.1], [-20, -0.5, -30]), ("Fleche2", [1, 1.2, 0], [0.5, 0.7, 0.1], [8, -0.5, 11]), ("Fauteuil", [2.4, 0.25, 0], [0.5, 0.5, 0.5], [0, 0.5, 0]))]
    g["nodes"].append({"name": "Tour", "translation": [100, 10, -84], "children": [k, k + 1, k + 2]}); g["scenes"][0]["nodes"].append(k + 3)
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4); path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(b)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(b), b"BIN\0") + b)
    e = lambda nom, x, on: {"name": nom, "position": [x, 10.5, -103], "color": [1, 1, 1], "intensity": 1.0, "radius": 10, "falloff": 1.0, "click": on, "faces": [0], "tap": [{"n": nom, "p": [x, 10.5, -103]}]}
    path.with_name(path.stem + ".lights.json").write_text(json.dumps({"version": 1, "lights": [e("Lampe", 93, False), e("Bougie", 95, True)]}), encoding="utf-8")


async def clic(v, nom, dy=0.1, long=False):
    b = await v.bulle(nom, dx=0, dy=dy, long=long); return b
L = "Object.fromEntries(window.__v.lampInfo().map(l => [l.name, l.on]))"
POS = "window.__v.getWalk().pos"


async def scenario(v, T):
    c = await v.devant("Lampe", 2); x = await v.ev(L); rapport(x == {"Lampe": False, "Bougie": True}, T("au depart : comme dans l'OAR"), x)
    n0 = await v.ev("(() => { let n = 0; window.__v.scene.traverse(o => { if (o.isPointLight && o.intensity > 0) n++; }); return n; })()")
    b = await clic(v, "Lampe"); await v.pg.wait_for_timeout(600); x = await v.ev(L); t = await v.ev("document.getElementById('toast').textContent")
    n1 = await v.ev("(() => { let n = 0; window.__v.scene.traverse(o => { if (o.isPointLight && o.intensity > 0) n++; }); return n; })()")
    rapport(x["Lampe"] and not b["txt"] and t == "Lampe allumée" and n1 == n0 + 1, T("un clic l'allume, sans bulle, avec le message ; une lumiere de plus"), (x, b, t, n0, n1))
    await clic(v, "Lampe"); x = await v.ev(L); rapport(not x["Lampe"] and x["Bougie"], T("un autre l'eteint"), x)
    b = await clic(v, "Lampe", long=True); x = await v.ev(L); rapport(b["acts"] and not x["Lampe"], T("clic long : la bulle, elle ne change pas"), (b, x))
    c = await v.devant("Borne", 3); await clic(v, "Borne", 0.2); await v.pg.wait_for_timeout(600); w = await v.ev(POS); rapport(abs(w[0] - c[0] + 28) < 1.6 and abs(w[2] - c[2] - 10) < 1.6, T("panneau : un clic emmene"), (w, c))
    for dx, x, z in ((-1, -21, -30), (1, 9, 11)):      # 1.16.30 : deux fleches et un siege ordinaire dans le meme objet (Hometown)
        c = await v.devant("Tour", 3); b = await v.bulle("Tour", dx=dx, dy=1.2, long=False); await v.pg.wait_for_timeout(600); w = await v.ev(POS)
        rapport(abs(w[0] - c[0] - x) < 1.6 and abs(w[2] - c[2] - z) < 1.6 and not b["acts"], T("fleche d'un batiment qui a aussi un siege : un clic emmene, a l'arrivee de cette fleche"), (w, c, b))


async def main():
    from playwright.async_api import async_playwright
    test_script()
    site = tmp / "site_clic"; site.mkdir(); region(site / "reg.glb"); pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("

    def coquille(d, src, salon, *extra):
        html(*src, "--shared-shell", d / "index.html", "-o", d / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", salon, *extra)
        t = (d / "index.html").read_text(encoding="utf-8"); (d / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    coquille(site, [site / "reg.glb"], "clic")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start(); web = f"http://127.0.0.1:{srv.server_address[1]}"; url = web + "/index.html?region=reg"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            print("--- 2. page"); v = await Page().ouvrir(br, url, False); await v.pg.wait_for_function("window.__v.lampInfo().length === 2"); await scenario(v, lambda s: s)
            await v.devant("Lampe", 2); q = await v.ev("(() => { const o = window.__v.scene.getObjectByName('Lampe').getWorldPosition(window.__v.camera.position.clone()).project(window.__v.camera); return [window.__v.clicAt(o.x, o.y), window.__v.clicAt(-0.95, 0.95)]; })()"); rapport(q == ["lamp", ""], "sous le pointeur : une lampe, rien a cote", q)
            await v.pg.mouse.move(5, 5); await v.pg.wait_for_timeout(200); r = await v.ev("(() => { const r = window.__v.renderer.domElement.getBoundingClientRect(), o = window.__v.scene.getObjectByName('Lampe').getWorldPosition(window.__v.camera.position.clone()).project(window.__v.camera); return [r.left + (o.x + 1) / 2 * r.width, r.top + (1 - o.y) / 2 * r.height]; })()"); await v.pg.mouse.move(*r); await v.pg.wait_for_timeout(300)
            rapport(await v.ev("window.__v.renderer.domElement.style.cursor") == "pointer", "la souris devient une main")
            await v.devant("Lampe", 17); await clic(v, "Lampe"); rapport(not (await v.ev(L))["Lampe"], "a plus de 15 m : rien")
            await v.ev("window.__v.setCfg({ spots: false })"); await v.devant("Lampe", 2); await clic(v, "Lampe"); rapport(not (await v.ev(L))["Lampe"], "case Lumieres decochee : rien"); await v.ev("window.__v.setCfg({ spots: true })")
            print("--- 3. deux visiteurs"); w = await Page().ouvrir(br, url, False); await v.devant("Lampe", 2); await clic(v, "Lampe"); await v.devant("Bougie", 2); await clic(v, "Bougie"); await w.pg.wait_for_timeout(700); x = await w.ev(L); rapport(x == {"Lampe": True, "Bougie": False}, "l'autre voit les deux changer", x)
            u = await Page().ouvrir(br, url, False); await u.pg.wait_for_timeout(500); x = await u.ev(L); rapport(x == {"Lampe": True, "Bougie": False}, "un arrivant aussi", x)
            await w.devant("Lampe", 2); await clic(w, "Lampe"); await v.pg.wait_for_timeout(700); x = await v.ev(L); rapport(not x["Lampe"], "l'autre l'eteint : je le vois", x)
            rapport(not v.o.errs and not w.o.errs and not u.o.errs, "aucune erreur de page", (v.o.errs, w.o.errs, u.o.errs))
            for x in (v, w, u): await x.pg.close()
            print("--- 3 bis. un interrupteur, quarante lampes"); s = tmp / "clic_gr"; s.mkdir(); region(s / "reg.glb"); f = s / "reg.lights.json"; j = json.loads(f.read_text(encoding="utf-8")); e = j["lights"][0]
            j["lights"] = [dict(e, name="L%d" % i, position=[93 + i % 8, 12 + i // 8, -103], click=False) for i in range(40)]; f.write_text(json.dumps(j), encoding="utf-8"); coquille(s, [s / "reg.glb"], "groupe")
            sg = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sg.serve_forever, daemon=True).start(); ug = f"http://127.0.0.1:{sg.server_address[1]}/index.html?region=reg"
            v, w = await Page().ouvrir(br, ug, False), await Page().ouvrir(br, ug, False); N = "window.__v.lampInfo().filter(l => l.on).length"; await v.devant("Lampe", 2); await clic(v, "Lampe"); x = await v.ev(N); await w.pg.wait_for_timeout(1500); y = await w.ev(N); rapport(x == 40 and y == 40, "un clic : les quarante, chez l'autre aussi", (x, y))
            await clic(v, "Lampe"); await w.pg.wait_for_timeout(2500); y = await w.ev(N); rapport(await v.ev(N) == 0 and y == 0, "un autre : toutes eteintes, chez l'autre aussi", y); rapport(not v.o.errs and not w.o.errs, "aucune erreur de page", (v.o.errs, w.o.errs)); await v.pg.close(); await w.pg.close()
            print("--- 4. fusion, tuiles")
            for d in ("fu", "tu"):
                s = tmp / ("clic_" + d); s.mkdir(); region(s / "reg.glb")
                if d == "tu":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0, r.stdout[-500:]
                    (s / "reg.glb").unlink(); coquille(s, ["--tiles", s / "reg.tiles.json"], d)
                else: coquille(s, [s / "reg.glb"], d, "--merge-static")
                sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start()
                v = await Page().ouvrir(br, f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg", False); await v.pg.wait_for_function("window.__v.lampInfo().length === 2"); await scenario(v, lambda x: f"[{d}] " + x); rapport(not v.o.errs, f"[{d}] aucune erreur", v.o.errs); await v.pg.close()
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})"))
    os._exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
