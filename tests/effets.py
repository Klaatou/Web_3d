#!/usr/bin/env python3
"""Tests 1.16.41 : feux, fumees et fontaines qu'un clic allume et eteint (NOM.effects.json et NOM.effects/).

 1. oar2glb.effets_json : bougie, menu « Fire On / Fire Off », sous-menu, ordre passe a une autre partie, effet bref (minuterie, PSYS_SRC_MAX_AGE), feu eteint dans l'OAR ; laisses : toujours allume, vehicule, porte ;
 2. OAR complet : --effects-only (texture, son, anciens fichiers retires), puis oars2site.py --effects-only sur un site ;
 3. page : un clic eteint flammes, son et lampe ensemble ; feu eteint dans l'OAR : allume ; effet bref : s'arrete seul ; teleporteur a halo ; l'autre visiteur et l'arrivant ; case Particules ; bruit deja pose en zone ;
 4. fusion, tuiles, page autonome.
Non teste : Windows, Edge, carte graphique, son reellement entendu, conversion complete par convoar. Lancer : python tests/effets.py (apres python build.py)"""
import asyncio, functools, http.server, io, json, os, shutil, struct, subprocess, sys, tarfile, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import clic as C
from asseoir import Page, Handler
import oar2glb

F = "[PSYS_PART_FLAGS, PSYS_PART_EMISSIVE_MASK | PSYS_PART_INTERP_COLOR_MASK, PSYS_SRC_PATTERN, PSYS_SRC_PATTERN_ANGLE_CONE, PSYS_PART_START_COLOR, <1,1,0>, PSYS_PART_END_COLOR, <1,0,0>, PSYS_PART_START_ALPHA, 0.8, PSYS_PART_START_SCALE, <0.1,0.2,0>, PSYS_PART_MAX_AGE, 1.0, PSYS_SRC_ACCEL, <0,0,0.3>, PSYS_SRC_BURST_RATE, 0.0, PSYS_SRC_BURST_PART_COUNT, 10, PSYS_SRC_BURST_SPEED_MIN, 0.1, PSYS_SRC_BURST_SPEED_MAX, 0.5, PSYS_SRC_ANGLE_END, 0.5, PSYS_SRC_TEXTURE, \"flamme\"%s]"
S = {"bougie": "integer on; f(integer n) { if (n) { llParticleSystem(" + F % "" + "); llLoopSound(\"feu\", 0.5); llSetPrimitiveParams([PRIM_POINT_LIGHT, TRUE, <1,0.8,0.3>, 0.5, 2.0, 1.9]); } else { llParticleSystem([]); llStopSound(); llSetPrimitiveParams([PRIM_POINT_LIGHT, FALSE, ZERO_VECTOR, 0.0, 0.0, 0.0]); } on = n; } default { state_entry() { f(TRUE); } touch_end(integer n) { f(!on); } }",
     "menu": """integer c = -98; default { state_entry() { llParticleSystem([]); llListen(c, "", NULL_KEY, ""); } touch_start(integer n) { if (llDetectedKey(0) == llGetOwner()) llDialog(llDetectedKey(0), "?", ["Fire On", "Fire Off", "Reset"], c); }
        listen(integer x, string n, key k, string m) { if (m == "Fire On") { llParticleSystem(""" + F % "" + """); llLoopSound("feu", 1.0); llSetPrimitiveParams([PRIM_POINT_LIGHT, TRUE, <1,0.5,0>, 1.0, 10.0, 0.75]); }
          else if (m == "Fire Off") { llParticleSystem([]); llStopSound(); llSetPrimitiveParams([PRIM_POINT_LIGHT, FALSE, <1,0.5,0>, 1.0, 10.0, 0.75]); } else llResetScript(); } }""",
     "sous": """default { state_entry() { llListen(-9, "", "", ""); } touch_start(integer n) { llDialog(llDetectedKey(0), "?", ["Aide", "Feu..."], -9); }
        listen(integer x, string n, key k, string m) { if (m == "Feu...") llDialog(k, "?", ["Oui", "Non"], -9); else if (m == "Oui") llParticleSystem(""" + F % "" + """); else if (m == "Non") llParticleSystem([]); } }""",
     "bouton": 'integer on; default { touch_start(integer n) { on = !on; llMessageLinked(LINK_SET, on, "feu", NULL_KEY); } }',
     "foyer": 'default { link_message(integer s, integer n, string m, key k) { if (n) llParticleSystem(' + F % "" + '); else llParticleSystem([]); } }',
     "liens": 'integer on; default { touch_start(integer n) { on = !on; if (on) llLinkParticleSystem(LINK_ALL_CHILDREN, ' + F % "" + '); else llLinkParticleSystem(LINK_SET, []); } }',
     "pouf": 'default { touch_start(integer n) { llParticleSystem(' + F % "" + '); llSetTimerEvent(3.0); } timer() { llSetTimerEvent(0.0); llParticleSystem([]); } }',
     "jet": 'default { touch_start(integer n) { llParticleSystem(' + F % ", PSYS_SRC_MAX_AGE, 5.0" + '); } }',
     "fixe": 'default { state_entry() { llParticleSystem(' + F % "" + '); } touch_start(integer n) { llParticleSystem(' + F % "" + '); } }',
     "auto": 'integer on; default { state_entry() { llSetVehicleType(2); } touch_start(integer n) { on = !on; if (on) llParticleSystem(' + F % "" + '); else llParticleSystem([]); } }',
     "faux": "default { touch_start(integer n) { llParticleSystem( { }", "porte": "default { touch_start(integer n) { llSetRot(llGetRot()); } }"}
TEX, SON = "0f000000-0000-4000-8000-000000000001", "0f000000-0000-4000-8000-000000000002"
LI = {"color": [1, 0.8, 0.3], "intensity": 0.5, "radius": 2.0, "falloff": 1.9, "cutoff": 0.0, "proj": None}


def part(k, *scr, ps=False, light=None, snd=False, inv_=False, nom=None, scale=None, anim=False):
    return {"uuid": "u%d" % k, "name": nom or "p%d" % k, "desc": "", "gpos": [10, 10, 20], "off": [0, 0, k], "wpos": [10, 10, 20 + k], "rot": None, "scale": scale, "texanim": {"mode": "frames"} if anim else None, "invisible": inv_, "light": light,
            "ps": oar2glb.fx_regles([0, 0], {}, {}) if ps else None, "snd": {"asset": SON, "gain": 1.0, "radius": 12.0, "flags": 1} if snd else None, "inv": [("flamme", TEX, 0), ("feu", SON, 1)] + [(s, s, 10) for s in scr]}


def test_script():
    print("--- 1. scripts")
    def joue(*p): return oar2glb.effets_json({"scripts": S, "notes": {}, "sons": {SON: ("assets/x", 9)}, "groups": [{"parts": list(p)}]}, (256.0, 256.0), 1e4)[0]
    j = joue(part(0, "bougie", ps=True, light=LI)); f = j and j[0]
    rapport(len(j) == 1 and f["on"] and f["particles"] is True and f["sound"] == {"file": SON, "gain": 0.5, "radius": 20.0} and "light" not in f and "for" not in f and f["tap"] == [{"n": "p0", "p": [10.0, 20.0, -10.0]}], "bougie allumee : flamme et son ; sa lampe au clic reste a lights.json", j)
    j = joue(part(0, "bougie")); e = j and j[0]["particles"]
    rapport(j and not j[0]["on"] and e["pattern"] == "cone" and e["texture"] == TEX + ".png" and e["newAngle"] and e["burstRate"] == 0.01 and e["startColor"] == [1.0, 1.0, 0.0, 0.8] and e["endColor"] == [1.0, 0.0, 0.0, 1.0] and e["accel"] == [0.0, 0.3, 0.0] and e["flags"] == ["interpColor", "emissive"] and e["startScale"] == [0.1, 0.2], "eteinte dans l'OAR : la source vient du script", j)
    j = joue(part(0, "menu", ps=True, light=LI), part(1)); rapport(len(j) == 1 and j[0]["on"] and j[0]["particles"] is True and j[0]["sound"]["gain"] == 1.0 and j[0]["light"]["radius"] == 10.0 and [t["n"] for t in j[0]["tap"]] == ["p0", "p1"], "menu reserve au proprietaire : flammes, son et lampe", j)
    j = joue(part(0, "sous")); rapport(len(j) == 1 and not j[0]["on"] and j[0]["particles"]["pattern"] == "cone", "sous-menu", j)
    j = joue(part(0), part(1, "bouton"), part(2, "foyer", ps=True)); rapport(len(j) == 1 and j[0]["n"] == "p2" and [t["n"] for t in j[0]["tap"]] == ["p1"], "bouton et foyer : deux parties", j)
    j = joue(part(0, "liens"), part(1), part(2)); rapport([x["n"] for x in j] == ["p1", "p2"], "llLinkParticleSystem : les parties liees", j)
    j = joue(part(0, "pouf")); rapport(len(j) == 1 and not j[0]["on"] and 2.5 <= j[0]["for"] <= 3.6, "effet bref, arrete par sa minuterie", j)
    j = joue(part(0, "jet")); rapport(len(j) == 1 and j[0]["for"] == 5.0, "effet bref : PSYS_SRC_MAX_AGE", j)
    rapport(joue(part(0, "fixe", ps=True)) == [] and len(joue(part(0, "fixe"))) == 1, "un clic qui n'eteint jamais : rien ; eteint dans l'OAR : le clic l'allume")
    rapport(joue(part(0, "auto")) == [] and joue(part(0, "faux")) == [] and joue(part(0, "porte")) == [], "vehicule, script illisible, porte : rien")
    j = joue(part(0, "bougie", inv_=True), part(1)); rapport([t["n"] for t in j[0]["tap"]] == ["p1"], "flamme invisible : on clique la partie visible", j)
    j = joue(part(0, "bougie"), part(1, "bougie", ps=True), part(2, "porte")); rapport([(x["n"], x["on"], [t["n"] for t in x["tap"]]) for x in j] == [("p0", False, ["p0"]), ("p1", True, ["p1"])], "deux bougies d'un chandelier : chacune son clic ; pas la porte", j)
    j = joue(part(0, "menu", ps=True)); k = oar2glb.LslMonde; rapport(j and j[0]["light"]["intensity"] == 1.0, "lampe eteinte dans l'OAR : le menu l'allume", j)

    f = dict(ps=True, light=LI, scale=(0.01, 0.01, 0.03)); l = (part(0, scale=(0.2, 0.2, 0.4)), part(1, "bougie", **f), part(2, "bougie", **f)); j = joue(*l)      # 1.16.42
    rapport([[t["n"] for t in x["tap"]] for x in j] == [["p1", "p0"], ["p2", "p0"]], "chandelier : coeur de flamme de 3 cm : le pied se clique aussi", j)
    z = oar2glb.lampes_clic({"scripts": S, "notes": {}, "sons": {}, "groups": [{"parts": list(l)}]}); rapport(len(z) == 2 and [q["name"] for q in oar2glb.clic_visible(z["u1"]["tap"], l, [10, 10, 21], [10, 10, 20])] == ["p1", "p0"], "la meme regle pour les lampes", len(z))
    j = joue(part(0, "menu", ps=True, light=LI), part(1, anim=True), part(2, anim=True)); rapport(len(j) == 1 and [t["n"] for t in j[0]["hide"]] == ["p1"], "torche : flamme dessinee a 1 m cachee, a 2 m laissee", j)
    j = joue(part(0, "pouf"), part(1, anim=True)); rapport("hide" not in j[0], "effet bref : rien de cache", j)


def wav():
    d = struct.pack("<800h", *[(1200 if i // 20 % 2 else -1200) for i in range(800)]); return struct.pack("<4sI4s4sIHHIIHH4sI", b"RIFF", 36 + len(d), b"WAVE", b"fmt ", 16, 1, 1, 8000, 16000, 2, 16, b"data", len(d)) + d


def oar(path, *objets):
    from PIL import Image
    v = lambda t, a, c="XYZ": "<%s>%s</%s>" % (t, "".join("<%s>%s</%s>" % (x, y, x) for x, y in zip(c, a)), t); cle = lambda s: "5c%06x-0000-4000-8000-000000000000" % list(S).index(s)
    with tarfile.open(path, "w:gz") as t:
        def add(n, d): ti = tarfile.TarInfo(n); ti.size = len(d); t.addfile(ti, io.BytesIO(d))
        add("archive.xml", b"<archive><region_info><size_in_meters>256,256</size_in_meters></region_info></archive>")
        for k, (nom, s, pos) in enumerate(objets):
            it = "".join("<TaskInventoryItem><AssetID><UUID>%s</UUID></AssetID><Name>%s</Name><Type>%d</Type></TaskInventoryItem>" % x for x in ((TEX, "flamme", 0), (SON, "feu", 1), (cle(s), s, 10)))
            add("objects/o%d.xml" % k, ("<SceneObjectGroup><RootPart><SceneObjectPart><UUID><Guid>%08x-1111-4000-8000-000000000000</Guid></UUID><Name>%s</Name>%s%s%s%s<Shape></Shape><TaskInventory>%s</TaskInventory></SceneObjectPart></RootPart><OtherParts/></SceneObjectGroup>" % (k + 1, nom, v("GroupPosition", pos), v("OffsetPosition", (0, 0, 0)), v("RotationOffset", (0, 0, 0, 1), "XYZW"), v("Scale", (1, 1, 1)), it)).encode())
        for n, s in S.items(): add("assets/%s_script.lsl" % cle(n), s.encode())
        b = io.BytesIO(); Image.new("RGBA", (300, 300), (255, 160, 0, 128)).save(b, "JPEG2000"); add("assets/%s_texture.jp2" % TEX, b.getvalue()); add("assets/%s_sound.wav" % SON, wav())


def test_oar():
    print("--- 2. OAR complet, site"); d = tmp / "oars"; d.mkdir(); oar(d / "reg.oar", ("Lampe", "menu", (93, 103, 10.5))); env = dict(os.environ, WEB3D_LANG="fr", PYTHONIOENCODING="utf-8")
    py = lambda *a: subprocess.run([sys.executable, *map(str, a)], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    r = py(DIST / "oar2glb.py", d / "reg.oar", "--effects-only", "--nopause"); f = d / "reg.effects.json"; rapport(r.returncode == 0 and f.exists() and "1 objet(s)" in r.stdout, "--effects-only", r.stdout[-300:] + r.stderr[-500:]); j = json.loads(f.read_text(encoding="utf-8"))
    l = sorted(x.name for x in (d / "reg.effects").iterdir()); e = j["effects"][0]; rapport(l == [TEX + ".png", SON + ".wav"] and e["sound"]["file"] == SON + ".wav" and e["particles"]["texture"] == TEX + ".png" and e["p"] == [93.0, 10.5, -103.0], "texture et son dans le dossier", (l, e))
    g = tmp / "garde"; g.mkdir(); shutil.copy(f, g / "reg.effects.json"); shutil.copytree(d / "reg.effects", g / "reg.effects")
    s = tmp / "site_fx"; (s / "reg").mkdir(parents=True); (s / "reg" / "reg.config.json").write_text("{}", encoding="utf-8"); a = (d, s, "--tools", DIST, "--work", tmp / "fx_work", "--effects-only")
    r = py(DIST / "oars2site.py", *a); rapport(r.returncode == 0 and (s / "reg" / "reg.effects.json").exists() and len(list((s / "reg" / "reg.effects").iterdir())) == 2 and "1 effet(s) au clic dans 1 r" in r.stdout and sorted(x.name for x in (s / "reg").iterdir()) == ["reg.config.json", "reg.effects", "reg.effects.json"], "oars2site --effects-only", r.stdout[-500:] + r.stderr[-300:])
    r = py(DIST / "oars2site.py", *a); rapport("1 d\u00e9j\u00e0 faite(s)" in r.stdout, "deja faite : sautee", r.stdout[-300:])
    oar(d / "reg.oar", ("Rien", "porte", (93, 103, 10.5))); r = py(DIST / "oars2site.py", *a, "--force"); rapport(r.returncode == 0 and [x.name for x in (s / "reg").iterdir()] == ["reg.config.json"], "plus d'effet : anciens fichiers retires", (r.stdout[-300:], [x.name for x in (s / "reg").iterdir()])); return g


def prepare(g, s):
    """Lampe : feu a menu, eteint dans l'OAR (source, son, lampe) ; Bougie : allumee, sa lampe au clic est dans lights.json, son bruit deja pose en zone ; Borne : siege-teleporteur a halo bref"""
    C.region(s / "reg.glb"); f = s / "reg.lights.json"; j = json.loads(f.read_text(encoding="utf-8")); j["lights"] = j["lights"][1:]; f.write_text(json.dumps(j), encoding="utf-8")
    j = json.loads((g / "reg.effects.json").read_text(encoding="utf-8")); e = j["effects"][0]; shutil.copytree(g / "reg.effects", s / "reg.effects"); src = e["particles"]; B, T = [95, 10.5, -103], [94, 10.5, -101]
    m = json.loads((s / "reg.glb").read_bytes()[20:20 + struct.unpack_from("<I", (s / "reg.glb").read_bytes(), 12)[0]]); T = next(n["translation"] for n in m["nodes"] if n["name"] == "Borne")
    e["hide"] = [{"n": "Boule", "p": [116, 10.8, -100]}]      # 1.16.42 : flamme dessinee
    j["effects"] += [{"n": "Bougie", "p": B, "on": True, "particles": True, "sound": {"file": SON + ".wav", "gain": 1.0, "radius": 20.0}, "tap": [{"n": "Bougie", "p": B}, {"n": "Tabouret_forme", "p": [112, 10.2, -100]}]},
                     {"n": "Borne", "p": T, "on": False, "for": 5.0, "particles": dict(src, name="Borne", position=T), "tap": [{"n": "Borne_forme", "p": T}]}]
    (s / "reg.effects.json").write_text(json.dumps(j), encoding="utf-8"); (s / "reg.particles.json").write_text(json.dumps({"version": 1, "sources": [dict(src, name="Bougie", position=B, texture=None), dict(src, name="Autre", position=[97, 10.5, -103], texture=None)]}), encoding="utf-8")


X = "(() => { const o = {}; for (const f of window.__v.fxInfo()) o[f.key.split(':')[1]] = f; for (const l of window.__v.lampInfo()) o['L' + l.name] = l.on; for (const l of window.__v.fxLamps()) o['L' + l[0]] = l[1]; o.sons = (window.__amb || []).map(e => (e.z.fx ? 'fx ' : 'zone ') + (e.z.label || e.z.id)).sort(); return o; })()"
TOAST = "document.getElementById('toast').textContent"
dort = lambda v, n: v.pg.wait_for_timeout(n)


async def clic(v, nom, dy=0.1):
    b = await v.bulle(nom, dx=0, dy=dy, long=False); await dort(v, 500); return b


async def scenario(v, T, w=None, u=None):
    await v.pg.wait_for_function("window.__v.fxInfo().length === 3 && window.__v.fxInfo().every(f => f.src.length === 1) && window.__v.fxLamps().length === 1 && window.__v.lampInfo().length === 1", timeout=15000)
    await v.devant("Lampe", 2); await dort(v, 1500); x = await v.ev(X); rapport(not x["Lampe"]["on"] and x["Lampe"]["plans"] == [False] and x["Lampe"]["src"] == [0] and not x["LLampe"] and x["Bougie"]["on"] and x["Bougie"]["src"][0] > 0 and x["LBougie"], T("au depart : comme dans l'OAR"), x)
    b = await clic(v, "Lampe"); t = await v.ev(TOAST); await dort(v, 1200); x = await v.ev(X); rapport(x["Lampe"]["on"] and x["Lampe"]["src"][0] > 0 and x["LLampe"] and not b["txt"] and t == "En marche", T("feu eteint dans l'OAR : un clic l'allume, flammes et lampe, sans bulle"), (x, b, t))
    rapport("fx Lampe" in x["sons"], T("son bruit est joue"), x["sons"])
    await v.devant("Bougie", 2); await clic(v, "Bougie"); await dort(v, 1500); x = await v.ev(X); rapport(not x["Bougie"]["on"] and x["Bougie"]["src"] == [0] and not x["LBougie"], T("bougie : la flamme et la lampe s'eteignent ensemble"), x)
    if w:
        await dort(w, 1200); y = await w.ev(X); rapport(y["Lampe"]["on"] and y["LLampe"] and y["Lampe"]["src"][0] >= 0 and not y["Bougie"]["on"] and not y["LBougie"], T("l'autre visiteur voit les deux changer"), y)
        z = await u(); await z.pg.wait_for_function("window.__v.fxInfo().length === 3"); await dort(z, 900); y = await z.ev(X); rapport(y["Lampe"]["on"] and not y["Bougie"]["on"] and not y["LBougie"], T("un arrivant aussi"), y)
        await w.devant("Lampe", 2); await clic(w, "Lampe"); await dort(v, 800); x = await v.ev(X); rapport(not x["Lampe"]["on"] and not x["LLampe"], T("il l'eteint : je le vois"), x); await clic(w, "Lampe")
        rapport(not z.o.errs, T("aucune erreur chez l'arrivant"), z.o.errs); await z.pg.close(); await w.devant("Canape", 3); await v.devant("Bougie", 2)
    await clic(v, "Bougie"); await dort(v, 800); x = await v.ev(X); rapport(x["Bougie"]["on"] and x["Bougie"]["src"][0] > 0 and x["LBougie"], T("un autre clic la rallume"), x)
    rapport(x["Lampe"]["plans"] == [True], T("feu allume : sa flamme dessinee est la"), x["Lampe"]); await v.devant("Lampe", 2); await clic(v, "Lampe"); x = await v.ev(X); rapport(x["Lampe"]["plans"] == [False] and not x["LLampe"], T("feu eteint : elle est cachee"), x["Lampe"])
    await v.devant("Tabouret", 2); await clic(v, "Tabouret"); await dort(v, 600); x = await v.ev(X); rapport(not x["Bougie"]["on"] and not x["LBougie"], T("clic sur le pied : flamme et lampe s'eteignent"), x); await clic(v, "Tabouret")
    p = await v.ev("window.__v.getWalk().pos"); await v.devant("Borne", 3); await clic(v, "Borne", 0.2); x = await v.ev(X); q = await v.ev("window.__v.getWalk().pos"); y = (await w.ev(X)) if w else x
    rapport(x["Borne"]["on"] and y["Borne"]["on"] and abs(q[2] - p[2]) > 5, T("teleporteur a halo : il emmene, le halo part"), (x["Borne"], y["Borne"], p, q)); await dort(v, 5600); x = await v.ev(X); y = (await w.ev(X)) if w else x; rapport(not x["Borne"]["on"] and not y["Borne"]["on"], T("le halo s'arrete seul"), (x["Borne"], y["Borne"]))


async def main():
    from playwright.async_api import async_playwright
    test_script(); g = test_oar(); pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("; hook = lambda t: t.replace(a, "const viewer = window.__v = createViewer(", 1).replace("viewer.onAmbient = L => AMB.set(L);", "viewer.onAmbient = L => { window.__amb = L; AMB.set(L); };", 1)
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        def sert(s): sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); return f"http://127.0.0.1:{sv.server_address[1]}"
        try:
            for mode in ("un", "fusion", "tuiles"):
                print("--- page :", mode); s = tmp / ("fx_" + mode); s.mkdir(); prepare(g, s); src = [s / "reg.glb"]
                if mode == "tuiles":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0, r.stdout[-900:]
                    (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
                html(*src, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "fx" + mode, *(["--merge-static"] if mode == "fusion" else []))
                f = s / "index.html"; f.write_text(hook(f.read_text(encoding="utf-8")), encoding="utf-8"); url = sert(s) + "/index.html?region=reg"
                ouvre = lambda: Page().ouvrir(br, url, False); v = await ouvre(); w = await ouvre() if mode == "un" else None; await scenario(v, lambda x: f"[{mode}] " + x, w, ouvre)
                if mode == "un":
                    await v.ev("window.__v.setCfg({ oarParticles: false })"); await v.devant("Borne", 3); await clic(v, "Borne", 0.2); x = await v.ev(X); rapport(not x["Borne"]["on"], "case Particules decochee : le halo ne part plus", x["Borne"]); await v.ev("window.__v.setCfg({ oarParticles: true })")
                for k in (v, w):
                    if k: rapport(not k.o.errs, f"[{mode}] aucune erreur de page", k.o.errs); await k.pg.close()
            print("--- bruit deja pose en zone"); s = tmp / "fx_zone"; s.mkdir(); prepare(g, s); (s / "sons" / "feu").mkdir(parents=True); (s / "sons" / "feu" / "feu.wav").write_bytes(wav()); (s / "sons" / "feu" / "playlist.json").write_text('{"tracks": ["feu.wav"]}', encoding="utf-8")
            html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea"); f = s / "index.html"; f.write_text(hook(f.read_text(encoding="utf-8")), encoding="utf-8")
            (s / "reg.zones.json").write_text(json.dumps([{"id": "son-1", "label": "Feu", "x": 95, "y": 10.5, "z": -103, "oar": [95, 10.5, -103], "music": "sons/feu", "radius": 20, "ambient": True}]), encoding="utf-8")
            v = await Page().ouvrir(br, sert(s) + "/index.html?region=reg", False, False); await v.pg.wait_for_function("window.__v.fxInfo().length === 3"); await v.devant("Bougie", 2); await dort(v, 700); x = await v.ev(X); rapport(x["sons"] == ["zone Feu"], "un seul bruit : celui de la zone", x["sons"])
            await clic(v, "Bougie"); await dort(v, 700); x = await v.ev(X); rapport(x["sons"] == [], "bougie eteinte : la zone se tait", x["sons"]); rapport(not v.o.errs, "aucune erreur de page", v.o.errs); await v.pg.close()
            print("--- force des lumieres au depart"); c = s / "reg.config.json"; j = json.loads(c.read_text(encoding="utf-8")); rapport(j["oarLight"] == 0.2, "nouvelle region : 20 %", j["oarLight"]); url = sert(s) + "/index.html?region=reg"
            for ver, k, d in (("1.16.40 (26/12/2026)", 1, 0.2), ("1.16.40 (26/12/2026)", 0.5, 0.5), (j["version"], 1, 1)):
                c.write_text(json.dumps(dict(j, version=ver, oarLight=k)), encoding="utf-8"); v = await Page().ouvrir(br, url, False, False); x = await v.ev("[window.__v.cfg.oarLight, Number(document.getElementById('visOarLight').value)]"); rapport(x == [d, round(d * 100)], f"config {ver[:7]} a {k} : {round(d * 100)} %", x)
                if k == 1 and d == 0.2:
                    await v.ev("Object.keys(localStorage).filter(k => k.startsWith('glb2html_opts_')).length"); await v.ev("localStorage.setItem('glb2html_opts_' + (JSON.parse(document.getElementById('cfg')?.textContent || '{}').room || ROOM), JSON.stringify({ oarLight: 100 }))".replace("ROOM", json.dumps(j.get("room") or "x"))); await v.pg.reload(); await v.pg.wait_for_function("window.__v && document.getElementById('msg') === null"); x = await v.ev("window.__v.cfg.oarLight"); rapport(x == 0.2, "100 % retenu par un ancien navigateur : 20 %", x)
                    await v.ev("(() => { const r = document.getElementById('visOarLight'); r.value = 100; r.oninput(); })()"); await v.pg.reload(); await v.pg.wait_for_function("window.__v && document.getElementById('msg') === null"); x = await v.ev("window.__v.cfg.oarLight"); rapport(x == 1, "100 % choisi maintenant : garde", x)
                await v.pg.close()
            c.write_text(json.dumps(dict(j, version="1.16.40 (26/12/2026)", oarLight=1)), encoding="utf-8"); html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--update"); x = json.loads(c.read_text(encoding="utf-8")); rapport(x["oarLight"] == 0.2 and x["version"] == j["version"], "--update : 1 devient 0.2", x["oarLight"])
            print("--- page autonome"); s = tmp / "fx_seule"; s.mkdir(); prepare(g, s); html(s / "reg.glb", "-o", s / "reg.html", "--no-sea"); f = s / "reg.html"; f.write_text(hook(f.read_text(encoding="utf-8")), encoding="utf-8"); shutil.rmtree(s / "reg.effects"); [x.unlink() for x in s.glob("*.json")]
            v = await Page().ouvrir(br, sert(s) + "/reg.html", False, False); await scenario(v, lambda x: "[autonome] " + x); u = await v.ev("window.__amb.filter(e => e.z.fx).length ? window.__v.audioTracks(window.__amb.find(e => e.z.fx).z).then(l => l[0].url.slice(0, 15)) : ''"); rapport(u == "data:audio/wav;", "le son est dans la page", u); rapport(not v.o.errs, "[autonome] aucune erreur de page", v.o.errs)
        finally:
            await br.close(); pres.kill()
    print("\nR\u00c9SULTAT : " + ("tout est pass\u00e9" if not h37.bad else f"\u00c9CHEC ({h37.bad})")); sys.stdout.flush(); os._exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
