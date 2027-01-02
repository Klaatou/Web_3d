#!/usr/bin/env python3
"""Sons d'ambiance des OAR -> zones musique (1.15.231).

oar2glb (sons_sources, sons_zones, sons_ecrire) : son en boucle inscrit dans une partie ; boite de Grey (script Environmental Effects) : une zone de jour,
une de nuit, la boite retiree du GLB ; script llLoopSound au demarrage ; lecteur sur minuterie qui tire au sort (au hasard, silence estime) ; sons au toucher
et scripts qui deplacent l'objet : non convertis, comptes ; portee plafonnee a 30 m (0 -> 20 m) ; dossiers partages par les memes sons ; --no-sounds.
oars2site (faux convoar) : zones ajoutees a NOM.zones.json, fichiers dans NOM/sons/, boite de Grey absente du GLB ; une reconversion (--html-arg=--update)
garde une zone changee a la main et n'ajoute rien en double.
Page (Chromium) : cle oar (repere du GLB brut) : la zone se place sur l'objet ; deplacee, elle perd oar ; Python et JavaScript nettoient et ecrivent oar pareil.
Prerequis : pip install playwright ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/sons_oar.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, functools, http.server, importlib.util, io, json, os, pathlib, struct, subprocess, sys, tarfile, tempfile, threading

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="sons_oar_"))
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)), flush=True)


def charger(nom, fichier):
    spec = importlib.util.spec_from_file_location(nom, fichier); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


U = lambda n: "%08d-0000-0000-0000-000000000000" % n
GREY, FEU, PIGEON, PORTE, VAGUE, MOTEUR = U(1), U(2), U(3), U(4), U(5), U(6)
A = {k: U(100 + i) for i, k in enumerate(("Robin", "Locust", "Cricket", "Great Horned Owl", "feu", "coo1", "coo2", "creak", "waves", "moteur"))}
S = {k: U(200 + i) for i, k in enumerate(("grey", "pigeon", "porte", "vague", "moteur"))}
LSL = {
    "grey": 'default { state_entry() { llSetTimerEvent(2); } timer() { vector s = llGetSunDirection(); if (s.z > 0) llPlaySound("Robin", 1.0); else llLoopSound("Cricket", 1.0); } }',
    "pigeon": 'default { state_entry() { llSetTimerEvent(5.0); } timer() { if (llFrand(1.0) < 0.2) llPlaySound("coo1", 1.0); } }',
    "porte": 'default { touch_start(integer n) { llPlaySound("creak", 1.0); } }',
    "vague": '// llPlaySound("x") en commentaire\ndefault { state_entry() { llLoopSound("waves", 0.8); } changed(integer c) { llResetScript(); } }',
    "moteur": 'default { state_entry() { llLoopSound("moteur", 1.0); llSetPos(llGetPos() + <0, 0, 1>); } }',
}


def item(nom, asset, ty):
    return f"<TaskInventoryItem><AssetID><UUID>{asset}</UUID></AssetID><Name>{nom}</Name><Type>{ty}</Type><InvType>{ty}</InvType></TaskInventoryItem>"


def objet(uuid, nom, pos, inv="", extra=""):
    return (f"<SceneObjectGroup><RootPart><SceneObjectPart><UUID><UUID>{uuid}</UUID></UUID><Name>{nom}</Name>"
            f"<GroupPosition><X>{pos[0]}</X><Y>{pos[1]}</Y><Z>{pos[2]}</Z></GroupPosition><OffsetPosition><X>0</X><Y>0</Y><Z>0</Z></OffsetPosition>"
            f"<RotationOffset><X>0</X><Y>0</Y><Z>0</Z><W>1</W></RotationOffset><Scale><X>0.6</X><Y>0.6</Y><Z>0.5</Z></Scale>"
            f"<TaskInventory>{inv}</TaskInventory><Shape></Shape>{extra}</SceneObjectPart></RootPart><OtherParts/></SceneObjectGroup>").encode()


def faire_oar(chemin):
    objs = {
        "grey.xml": objet(GREY, "Grey's nature sounds", (71, 76, 28), item("Environmental Effects", S["grey"], 10) + "".join(item(n, A[n], 1) for n in ("Robin", "Locust", "Cricket", "Great Horned Owl")),
                          f"<SoundID><UUID>{A['Cricket']}</UUID></SoundID><SoundGain>1</SoundGain><SoundRadius>20</SoundRadius><SoundFlags>1</SoundFlags>"),
        "feu.xml": objet(FEU, "Fire Prim ", (10, 20, 25), item("feu", A["feu"], 1), f"<SoundID><UUID>{A['feu']}</UUID></SoundID><SoundGain>0.5</SoundGain><SoundRadius>100</SoundRadius><SoundFlags>1</SoundFlags>"),
        "pigeon.xml": objet(PIGEON, "Pigeons", (100, 100, 22), item("Pigeon Ambient Sound", S["pigeon"], 10) + item("coo1", A["coo1"], 1) + item("coo2", A["coo2"], 1)),
        "porte.xml": objet(PORTE, "Porte", (50, 50, 22), item("door", S["porte"], 10) + item("creak", A["creak"], 1)),
        "vague.xml": objet(VAGUE, "Plage", (200, 10, 20), item("Loop Sound", S["vague"], 10) + item("waves", A["waves"], 1), "<SoundRadius>0</SoundRadius>"),
        "moteur.xml": objet(MOTEUR, "Bateau", (150, 150, 20), item("moteur script", S["moteur"], 10) + item("moteur", A["moteur"], 1)),
    }
    with tarfile.open(chemin, "w:gz") as t:
        def ajoute(n, d):
            ti = tarfile.TarInfo(n); ti.size = len(d); t.addfile(ti, io.BytesIO(d))
        ajoute("archive.xml", b"<archive><region_info><size_in_meters>256,256</size_in_meters></region_info></archive>")
        for n, d in objs.items():
            ajoute("objects/" + n, d)
        for n, u in A.items():
            ajoute(f"assets/{u}_sound.ogg", ("OggS " + n).encode())
        for n, u in S.items():
            ajoute(f"assets/{u}_script.lsl", LSL[n].encode())


oars = tmp / "oars"; oars.mkdir()
oar = oars / "Sons Test.oar"
faire_oar(oar)

# ---------- oar2glb : sources, zones, fichiers ----------
o2g = charger("o2g", DIST / "oar2glb.py")
scan = o2g.oar_scan(oar)
src, rej = o2g.sons_sources(scan, (256.0, 256.0), 600.0)
par = {}
for s in src:
    par.setdefault(s["label"], []).append(s)
rapport(sorted(par) == sorted(["Fire Prim", "Grey's nature sounds", "Pigeons", "Plage"]) and len(par["Grey's nature sounds"]) == 2,
        "sources : son inscrit (feu), boite de Grey (jour et nuit), lecteur sur minuterie (pigeons), llLoopSound au demarrage (plage)", {k: len(v) for k, v in par.items()})
rapport(rej == {"door": 1, "moteur script": 1}, "non convertis : son au toucher, script qui deplace l'objet ; comptes par nom de script", rej)
f = par["Fire Prim"][0]
rapport(f["mode"] == "loop" and f["radius"] == 30.0 and [n for n, _ in f["tracks"]] == ["feu"] and not f["gap"], "son inscrit : boucle, portee 100 m plafonnee a 30, piste nommee d'apres l'inventaire", f)
gj = [s for s in par["Grey's nature sounds"] if s["when"] == "day"][0]; gn = [s for s in par["Grey's nature sounds"] if s["when"] == "night"][0]
rapport(sorted(n for n, _ in gj["tracks"]) == ["Locust", "Robin"] and sorted(n for n, _ in gn["tracks"]) == ["Cricket", "Great Horned Owl"] and gj["mode"] == gn["mode"] == "random" and gj["gap"] == 40,
        "Grey : jour (oiseaux, criquet) et nuit (grillon, hibou), au hasard ; gagne sur le son inscrit", (gj, gn))
gp = [p for g in scan["groups"] for p in g["parts"] if p["uuid"] == GREY][0]
rapport(gp.get("son_retirer") is True and not any(p.get("son_retirer") for g in scan["groups"] for p in g["parts"] if p["uuid"] != GREY), "seule la boite de Grey est marquee pour etre retiree du GLB")
pg_ = par["Pigeons"][0]
rapport([n for n, _ in pg_["tracks"]] == ["coo1"] and pg_["mode"] == "random" and pg_["gap"] == 20 and pg_["estimate"] is True,
        "minuterie + llFrand : pistes citees par le script, au hasard, silence estime (2 x 10 s)", pg_)
pl = par["Plage"][0]
rapport(pl["mode"] == "loop" and [n for n, _ in pl["tracks"]] == ["waves"] and pl["radius"] == 20.0, "llLoopSound au demarrage (commentaire ignore, changed accepte) : boucle, portee 0 -> 20 m", pl)
zs, dos = o2g.sons_zones(src)
zi = {z["id"]: z for z in zs}
rapport(sorted(zi) == ["son-010-020-025", "son-071-076-028-jour", "son-071-076-028-nuit", "son-100-100-022", "son-200-010-020"]
        and zi["son-010-020-025"]["oar"] == [10.0, 25.0, -20.0] and zi["son-071-076-028-nuit"]["when"] == "night" and zi["son-071-076-028-jour"]["shuffle"] is True
        and "shuffle" not in zi["son-010-020-025"] and all(z["music"].startswith("sons/") and z.get("ambient") is True for z in zs),
        "zones : identifiants stables (position OpenSim), repere oar = GLB brut (X, Z, -Y), shuffle / gap / when", zi)
out_j, out_d = tmp / "x.sounds.json", tmp / "x.sounds"
o2g.sons_ecrire(oar, scan, src, rej, out_j, out_d)
j = json.loads(out_j.read_text(encoding="utf-8"))
d_feu = zi["son-010-020-025"]["music"]
pl_feu = json.loads((out_d / d_feu / "playlist.json").read_text(encoding="utf-8"))
rapport(j["frame"] == "gltf" and len(j["zones"]) == 5 and pl_feu == {"tracks": ["feu.ogg"]} and (out_d / d_feu / "feu.ogg").read_bytes() == b"OggS feu"
        and len(list(out_d.glob("sons/*"))) == 5, "sons_ecrire : X.sounds.json, un dossier par liste de sons, fichiers relus dans l'OAR, playlist.json", (j.get("frame"), pl_feu, sorted(p.name for p in out_d.glob("sons/*"))))
src2 = o2g.sons_sources({"groups": scan["groups"] + scan["groups"][1:2], "sons": scan["sons"], "scripts": scan["scripts"]}, (256.0, 256.0), 600.0)[0]
zs2, dos2 = o2g.sons_zones(src2)
rapport(len(dos2) == len(dos) and len({z["id"] for z in zs2}) == len(zs2), "deux objets aux memes sons : un seul dossier ; meme position : identifiants distincts (-2)", (len(dos2), [z["id"] for z in zs2]))
z1, _ = o2g.sons_zones([dict(src[0], tracks=[("b", "2"), ("a", "1")]), dict(src[0], tracks=[("a", "1"), ("b", "2")], pos=[5, 5, 5])])
rapport(z1[0]["music"] == z1[1]["music"], "1.15.232 : memes sons dans un autre ordre : meme dossier", [z["music"] for z in z1])

# ---------- oars2site, faux convoar ----------
FAKE = '''#!/usr/bin/env python3
import sys, shutil, pathlib
a = sys.argv[1:]
out = pathlib.Path(a[a.index("--outputdir") + 1]); out.mkdir(exist_ok=True)
for f in pathlib.Path(__file__).with_name("fake_out").iterdir():
    shutil.copy(f, out / f.name)
'''
zc = tmp / "convoar"; fo = zc / "fake_out"; fo.mkdir(parents=True)
(fo / "scene.bin").write_bytes(struct.pack("<9f", 0, 0, 0, 1, 0, 0, 0, 1, 0))
noeuds = [{"mesh": 0, "name": "Grey's nature sounds", "translation": [71, 28, -76], "extras": {"uuid": GREY}},
          {"mesh": 0, "name": "Fire Prim ", "translation": [10, 25, -20], "extras": {"uuid": FEU}},
          {"mesh": 0, "name": "sol", "translation": [128, 20, -128]}]
(fo / "scene.gltf").write_text(json.dumps({
    "asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0, 1, 2]}], "nodes": noeuds,
    "meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}],
    "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3", "min": [0, 0, 0], "max": [1, 1, 0]}],
    "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 36}], "buffers": [{"byteLength": 36, "uri": "scene.bin"}]}), encoding="utf-8")
fake = zc / "convoar_fake.py"; fake.write_text(FAKE); fake.chmod(0o755)
site = tmp / "site"


def lancer(*args):
    return subprocess.run([sys.executable, str(DIST / "oars2site.py"), str(oars), str(site), *vend, "--oar2glb-arg=--convoar=" + str(fake), "--oar2glb-arg=--no-pbr", "--lang", "fr", *args],
                          capture_output=True, encoding="utf-8", errors="replace", env=ENV, cwd=tmp, stdin=subprocess.DEVNULL)


def glb_noeuds(p):
    d = p.read_bytes(); lj = struct.unpack("<I", d[12:16])[0]
    return {n.get("name", ""): n for n in json.loads(d[20:20 + lj])["nodes"]}


r = lancer()
rg = site / "Sons_Test"
zf = rg / "Sons_Test.zones.json"
zl = json.loads(zf.read_text(encoding="utf-8")) if zf.exists() else []
nd = glb_noeuds(rg / "Sons_Test.glb") if (rg / "Sons_Test.glb").exists() else {}
rapport(r.returncode == 0 and len(zl) == 5 and all((rg / z["music"] / "playlist.json").exists() for z in zl) and "5 zone(s) ajout" in r.stdout,
        "oars2site : 5 zones ajoutees a NOM.zones.json, fichiers dans NOM/sons/", (r.returncode, r.stdout[-600:], r.stderr[-300:]))
rapport("mesh" not in nd.get("Grey's nature sounds", {}) and "mesh" in nd.get("Fire Prim ", {}) and not (oars / "Sons Test.sounds.json").exists() and not (oars / "Sons Test.sounds").exists(),
        "GLB : boite de Grey retiree, le feu reste ; rien d'oublie a cote de l'OAR", {k: "mesh" in v for k, v in nd.items()})
for z in zl:
    if z["id"] == "son-010-020-025":
        z["radius"] = 12
zf.write_text(json.dumps(zl, ensure_ascii=False, indent=1), encoding="utf-8")
r = lancer("--force", "--html-arg=--update")
zl2 = json.loads(zf.read_text(encoding="utf-8"))
rapport(r.returncode == 0 and len(zl2) == 5 and [z for z in zl2 if z["id"] == "son-010-020-025"][0]["radius"] == 12 and "0 zone(s) ajout" in r.stdout,
        "reconversion (--update) : zone changee a la main gardee, rien en double", (r.returncode, [z.get("radius") for z in zl2], r.stdout[-300:]))
r = subprocess.run([sys.executable, str(DIST / "oar2glb.py"), str(oar), "--nopause", "--no-pbr", "--no-sounds", "--convoar=" + str(fake)], capture_output=True, encoding="utf-8", errors="replace", env=ENV, cwd=tmp, stdin=subprocess.DEVNULL)
nd3 = glb_noeuds(oars / "Sons Test.glb") if (oars / "Sons Test.glb").exists() else {}
rapport(r.returncode == 0 and not (oars / "Sons Test.sounds.json").exists() and "mesh" in nd3.get("Grey's nature sounds", {}), "--no-sounds : ni sons ni boite retiree", (r.returncode, r.stdout[-300:]))

# ---------- 1.17.40 : lecteurs sans minuterie (llSleep dans une boucle sans fin) ----------
def lecteur(code, noms=("b1", "b2", "b3"), inv=None):
    sons = {U(300 + i): ("assets/x", 10) for i in range(len(noms))}
    p = {"uuid": U(9), "name": "Oiseaux", "gpos": [1, 2, 3], "inv": [("s", U(400), 10)] + [(n, U(300 + i), 1) for i, n in enumerate(noms)]}
    return o2g.sons_sources({"groups": [{"parts": [p]}], "sons": sons, "scripts": {U(400): code}}, (256.0, 256.0), 600.0)
CYBER = 'integer t=%s;\ndefault { state_entry() { @start; llPlaySound("b3",1.0); // llPlaySound("absent",1.0);\n llSleep(t); llPlaySound("b1",1.0); llSleep(t); llPlaySound("b2",1.0); llSleep(4); jump start; } }'
s, rj = lecteur(CYBER % "8.5"); rapport(len(s) == 1 and [n for n, _ in s[0]["tracks"]] == ["b3", "b1", "b2"] and s[0]["mode"] == "loop" and s[0]["gap"] == 0 and not rj, "1.17.40 : sons enchaines par llSleep et jump : dans l'ordre du script, sans silence", (s, rj))
s, rj = lecteur(CYBER % "40"); rapport(len(s) == 1 and s[0]["gap"] == 60, "pause de 40 s : 30 s de silence en moyenne", s)
s, rj = lecteur('default { state_entry() { while (TRUE) { llPlaySound(llGetInventoryName(INVENTORY_SOUND, (integer)llFrand(3)), 1.0); llSleep(5.0 + llFrand(3)); } } }'); rapport(len(s) == 1 and s[0]["mode"] == "random" and len(s[0]["tracks"]) == 3, "while (TRUE), son tire au sort : au hasard", s)
for nom, c in (("joue une seule fois", 'default { state_entry() { llPlaySound("b1", 1.0); llSleep(2); llPlaySound("b2", 1.0); } }'), ("au toucher", 'default { touch_start(integer n) { @a; llPlaySound("b1", 1.0); llSleep(2); jump a; } }'), ("jump vers la sortie", 'default { state_entry() { llPlaySound("b1", 1.0); llSleep(2); jump fin; @fin; } }')):
    s, rj = lecteur(c); rapport(not s and rj == {"s": 1}, "pas de son d'ambiance : " + nom, (s, rj))

# ---------- 1.17.40 : --sounds-only ----------
zl = json.loads(zf.read_text(encoding="utf-8")); zf.write_text(json.dumps([z for z in zl if z["id"] != "son-200-010-020"]), encoding="utf-8"); autres = {p.name: p.read_bytes() for p in rg.iterdir() if p.is_file() and not p.name.startswith("Sons_Test.zones")}
r = lancer("--sounds-only"); zl3 = json.loads(zf.read_text(encoding="utf-8"))
rapport(r.returncode == 0 and "1 son(s) ajouté(s), 4 déjà là" in r.stdout and len(zl3) == 5 and [z for z in zl3 if z["id"] == "son-010-020-025"][0]["radius"] == 12 and {p.name: p.read_bytes() for p in rg.iterdir() if p.is_file() and not p.name.startswith("Sons_Test.zones")} == autres,
        "--sounds-only : le son qui manque revient, le reste est garde, aucun autre fichier touche", (r.returncode, r.stdout[-400:], r.stderr[-300:]))
r = lancer("--sounds-only"); rapport(r.returncode == 0 and "1 déjà faite(s)" in r.stdout, "deuxieme fois : deja faite", r.stdout[-300:])
bon = zf.read_bytes(); zf.write_bytes(b'[{"id": '); r = lancer("--sounds-only", "--force"); rapport(r.returncode == 1 and zf.read_bytes() == b'[{"id": ' and "1 en échec" in r.stdout, "fichier des zones abime : laisse, et dit", r.stdout[-300:]); zf.write_bytes(bon)
r = lancer("--sounds-only", "--force", "--dry-run"); rapport(r.returncode == 0 and zf.read_bytes() == bon, "--dry-run : rien d'ecrit")

# ---------- page : cle oar ----------
g2h = charger("g2h", DIST / "glb2html.py")
CAS = [dict(id="s1", music="m", oar=[10, 2, -20], x=0, y=0, z=0, radius=5), dict(id="s2", music="m", oar=[1, "a", 3], x=1, y=1, z=1), dict(id="s3", arrival=True, oar=[1, 2, 3], x=0, y=0, z=0)]
msgs = []
pyz = g2h.clean_zones(CAS, "private", msgs)
pz = {z["id"]: z for z in pyz}
rapport(pz["s1"]["oar"] == [10, 2, -20] and "oar" not in pz["s2"] and g2h.zone_out(pz["s1"]).get("oar") == [10, 2, -20], "Python : oar lu (trois nombres), ecrit ; invalide retire", pz)


def glb_deux(path):
    pos = struct.pack("<12f", -60, 0, -60, 60, 0, -60, 60, 0, 60, -60, 0, 60)
    blob = pos + struct.pack("<6H", 0, 2, 1, 0, 3, 2) + b"\0\0"
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 48}, {"buffer": 0, "byteOffset": 48, "byteLength": 12}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-60, 0, -60], "max": [60, 0, 60]},
                       {"bufferView": 1, "componentType": 5123, "count": 6, "type": "SCALAR"}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
         "nodes": [{"mesh": 0, "name": "sol"}, {"mesh": 0, "name": "cible", "translation": [10, 2, -20], "scale": [0.01, 0.01, 0.01]}], "scenes": [{"nodes": [0, 1]}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * ((4 - len(js) % 4) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


async def page():
    from playwright.async_api import async_playwright
    w = tmp / "web"; w.mkdir()
    glb_deux(w / "d.glb")
    (w / "z.json").write_text(json.dumps(CAS[:2]), encoding="utf-8")
    r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(w / "d.glb"), "-o", str(w / "p.html"), "--zones", str(w / "z.json"), "--no-sea", *vend], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("[ECHEC] generation\n" + r.stdout + r.stderr)
    h = (w / "p.html").read_text(encoding="utf-8").replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1)
    (w / "p.html").write_text(h, encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(w)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        pg = await br.new_page(locale="fr-FR"); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/p.html")
        await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
        z = {q["id"]: q for q in await pg.evaluate("window.__v.getZones()")}
        # centre de la page = moyenne des origines des meshes ((0,0,0) et (10,2,-20)) = (5,1,-10), puis y + 15 : la cible est en (5, 16, -10)
        rapport([z["s1"]["x"], z["s1"]["y"], z["s1"]["z"]] == [5, 16, -10] and z["s1"]["oar"] == [10, 2, -20], "page : la zone oar se place sur l'objet (matrice du modele)", z["s1"])
        o = await pg.evaluate("window.__v.zoneOut(window.__v.getZones().find(q => q.id === 's1'))")
        rapport(o.get("oar") == [10, 2, -20] and o.get("x") == 5, "page : zoneOut garde oar d'une zone non deplacee", o)
        js = await pg.evaluate("(cas) => { const v = window.__v; const zz = v.getZones(); const z = v.setZones(cas, { editor: false }); const r = { z: z.map(q => { const c = Object.assign({}, q); delete c.oarAt; return c; }), m: v.zoneMessages() }; v.setZones(zz, { editor: false }); return r; }", CAS)
        jz = {q["id"]: q for q in js["z"]}
        rapport("oar" not in jz["s2"] and jz["s3"]["oar"] == [1, 2, 3] and sorted(map(tuple, js["m"])) == sorted(map(tuple, msgs)), "JavaScript : oar nettoye comme en Python, memes messages", (jz, js["m"], msgs))
        mv = await pg.evaluate("(() => { const v = window.__v; const zz = v.getZones(); zz.find(q => q.id === 's1').x += 3; const r = v.setZones(zz, { editor: true }); const s = r.find(q => q.id === 's1'); return { s, o: v.zoneOut(s) }; })()")
        rapport("oar" not in mv["s"] and mv["s"]["x"] == 8 and "oar" not in mv["o"], "page : zone deplacee (editeur) : perd oar, garde sa nouvelle place", mv)
        rapport(not errs, "aucune erreur JavaScript", errs[:3])
        await br.close()
    srv.shutdown()


asyncio.run(page())
print("\nRÉSULTAT : " + ("tout est passé" if not bad else f"ÉCHEC ({bad})"))
sys.exit(1 if bad else 0)
