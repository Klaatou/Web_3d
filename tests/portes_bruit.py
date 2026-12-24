#!/usr/bin/env python3
"""Tests 1.16.6 : bruit des portes.

 1. oar2glb.portes_json : son a l'ouverture et a la fermeture, avec fermeture automatique, sans (le deuxieme clic referme), script qui s'ouvre en demarrant ; script muet : rien ;
 2. OAR entier avec --doors-only : le son est ecrit dans NOM.doors.json ; son absent de l'OAR, ou trop gros : bruit ordinaire ;
 3. page (Chromium) : son de l'OAR ou bruit ordinaire (src/sons), a l'ouverture et a la fermeture, un son reellement emis ; silence de loin, son d'ambiance decoche ; un arrivant n'entend pas une porte
    deja ouverte ; porte du createur : Avec bruit, Sans bruit.
Non teste : a l'oreille. Lancer : python tests/portes_bruit.py (apres python build.py)"""
import asyncio, base64, functools, http.server, io, json, math, os, struct, subprocess, sys, tarfile, threading, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import portes_oar as P
from portes_createur import Page

A, B = "aaaaaaaa-0000-4000-8000-00000000000a", "bbbbbbbb-0000-4000-8000-00000000000b"
AUTO = """integer o; default { touch_start(integer n) { llTriggerSound("Ouvre", 0.4); llSetLocalRot(llEuler2Rot(<0, 0, -PI_BY_TWO>) * llGetLocalRot()); llSetTimerEvent(5.0); }
  timer() { llSetTimerEvent(0); llPlaySound("Ferme", 1.0); llSetLocalRot(llEuler2Rot(<0, 0, PI_BY_TWO>) * llGetLocalRot()); } }"""
CLIC = """integer o; default { touch_start(integer n) { if (o) { llPlaySound("Ferme", 1.0); llSetLocalRot(llEuler2Rot(<0, 0, PI_BY_TWO>) * llGetLocalRot()); }
  else { llPlaySound("Ouvre", 0.4); llSetLocalRot(llEuler2Rot(<0, 0, -PI_BY_TWO>) * llGetLocalRot()); } o = !o; } }"""
DEBUT = CLIC.replace("integer o;", "integer o = 1;").replace("default {", "default { state_entry() { llSetLocalRot(llEuler2Rot(<0, 0, -PI_BY_TWO>) * llGetLocalRot()); }")


def wav(ms=250, f=440):
    b = io.BytesIO(); w = wave.open(b, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050)
    w.writeframes(b"".join(struct.pack("<h", int(20000 * math.sin(2 * math.pi * f * i / 22050))) for i in range(22050 * ms // 1000))); w.close(); return b.getvalue()


def vrai(s, ms):
    """le son joue dure environ ms (le decodage d'un MP3 ajoute quelques dizaines de ms)"""
    return s.startswith("son") and abs(int(s[3:]) - ms) < 90


def test_json():
    print("--- 1. portes_json")

    def une(code, sons=((A, 900), (B, 900)), inv=(("Ouvre", A, 1), ("Ferme", B, 1))):
        p = P.partie("a", "Porte", (10, 20, 30), ["p"]); p["inv"] += list(inv)
        return P.oar2glb.portes_json({"scripts": {"p": code}, "sons": {a: ("x", n) for a, n in sons}, "groups": [{"parts": [p]}]}, (256, 256), 500)[0]["doors"][0]
    d = une(AUTO); rapport(d.get("snd") == {"open": [A, 0.4], "close": [B, 1.0]} and d["close"] == 5, "fermeture automatique : un son a l'ouverture, un a la fermeture", d)
    d = une(CLIC); rapport(d.get("snd") == {"open": [A, 0.4], "close": [B, 1.0]} and "close" not in d, "fermee par un deuxieme clic : les deux sons", d)
    d = une(DEBUT); rapport(d.get("snd") == {"open": [A, 0.4], "close": [B, 1.0]}, "script qui s'ouvre en demarrant : les sons ne sont pas inverses", d)
    d = une(CLIC, sons=(), inv=()); rapport(d.get("snd") == {"open": ["", 0.4], "close": ["", 1.0]}, "sons absents de l'OAR : bruit ordinaire, au volume du script", d)
    d = une(CLIC, sons=((A, 900), (B, 10 ** 7))); rapport(d["snd"]["close"] == ["", 1.0], "son trop gros : bruit ordinaire", d)
    d = une(CLIC.replace('"Ouvre"', '"%s"' % A.upper()), inv=()); rapport(d["snd"]["open"][0] == A, "son donne par son identifiant", d)
    d = une(CLIC, inv=()); rapport("snd" in d and d["snd"]["open"][0] == "", "region sans son de porte : rien d'invente", d)
    p, q = P.partie("a", "Porte", (10, 20, 30), ["p"]), P.partie("b", "Boite", (50, 20, 30)); s2 = lambda *i: (q.__setitem__("inv", list(i)), P.oar2glb.portes_json({"scripts": {"p": CLIC}, "sons": {A: ("x", 9), B: ("x", 9)}, "groups": [{"parts": [p]}, {"parts": [q]}]}, (256, 256), 500)[0])[1]
    j = s2(("ouvre", A, 1), ("Ferme", B, 1)); rapport(j["doors"][0]["snd"] == {"open": [A, 0.4], "close": [B, 1.0]} and j["default"] == {"open": A, "close": B}, "son absent de la porte : celui du meme nom, ailleurs dans la region", j)
    j = s2(("Door knock", "x", 1), ("Old door OPEN 2", A, 1), ("door_slam", B, 1)); rapport(j["doors"][0]["snd"] == {"open": [A, 0.4], "close": [B, 1.0]}, "sinon un son de porte de la region, d'apres son nom", j)
    j = s2(("Door", A, 1), ("cheval", B, 1)); rapport(j["doors"][0]["snd"] == {"open": [A, 0.4], "close": [A, 1.0]}, "un seul son de porte : pour les deux", j)
    j = s2(("cheval", A, 1)); rapport(j["doors"][0]["snd"]["open"][0] == "" and "default" not in j, "un cheval n'est pas une porte", j)
    d = une(P.PIVOT); rapport("snd" not in d, "script muet : porte silencieuse", d)
    d = une(P.GLISSE.replace("depart + ", "depart + ")); rapport("snd" not in d, "coulissante muette : pareil", d)


def test_oar():
    print("--- 2. OAR et --doors-only")
    src, dst = tmp / "s0.oar", tmp / "Bruit.oar"; P.fait_oar(src, [CLIC])
    with tarfile.open(src) as t, tarfile.open(dst, "w:gz") as o:
        def met(n, b):
            i = tarfile.TarInfo(n); i.size = len(b); o.addfile(i, io.BytesIO(b))
        for m in t:
            b = t.extractfile(m).read()
            if m.name.startswith("objects/"):
                it = "".join("<TaskInventoryItem><AssetID><UUID>%s</UUID></AssetID><ItemID><UUID>%s</UUID></ItemID><InvType>1</InvType><Name>%s</Name><Type>1</Type></TaskInventoryItem>" % (a, a, n) for n, a in (("Ouvre", A), ("Ferme", B)))
                b = b.replace(b"</TaskInventory>", it.encode() + b"</TaskInventory>")
            met(m.name, b)
        met("assets/%s_sound.wav" % A, wav())
    out = tmp / "Bruit.doors.json"
    r = subprocess.run([sys.executable, str(DIST / "oar2glb.py"), str(dst), "--doors-only", "--nopause", "--lang", "fr", "--output", str(out)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    j = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    rapport(j and j["doors"][0]["snd"] == {"open": [A[:8], 0.4], "close": ["", 1.0]} and j["default"] == {"open": A[:8]} and base64.b64decode(j["sounds"][A[:8]]) == wav(), "le son est ecrit dans NOM.doors.json, celui qui manque devient un bruit ordinaire", (r.stdout[-600:], str(j)[:300]))
    rapport("1 porte(s) avec bruit ; 1 son(s)" in r.stdout.decode("utf-8", "replace"), "le journal le dit", r.stdout[-400:])


ESPION = """window.__sons = []; window.__pic = 0; (() => { const st = AudioBufferSourceNode.prototype.start; AudioBufferSourceNode.prototype.start = function (...a) { window.__sons.push('son' + Math.round(this.buffer.duration * 1000)); return st.apply(this, a); };
  const c = AudioNode.prototype.connect; AudioNode.prototype.connect = function (d, ...a) { if (d instanceof AudioDestinationNode && !this.__an) { const an = d.context.createAnalyser(); an.fftSize = 2048; this.__an = an; c.call(this, an); const b = new Float32Array(2048); let n = 0; const t = setInterval(() => { an.getFloatTimeDomainData(b); for (const v of b) window.__pic = Math.max(window.__pic, Math.abs(v)); if (++n > 200) clearInterval(t); }, 15); } return c.call(this, d, ...a); }; })();"""


async def test_page():
    from playwright.async_api import async_playwright
    print("--- 3. page")
    site = tmp / "site_bruit"; site.mkdir(); P.region(site / "reg.glb")
    f = site / "reg.doors.json"; j = json.loads(f.read_text(encoding="utf-8")); j["default"] = {"open": "aaaaaaaa"}; j["sounds"] = {"aaaaaaaa": base64.b64encode(wav()).decode()}
    for d in j["doors"]:
        n = d["moves"][0]["parts"][0]["n"]
        if n == "Door":
            d["snd"] = {"open": ["aaaaaaaa", 0.8], "close": ["", 0.8]}
    f.write_text(json.dumps(j), encoding="utf-8")
    pres, port = lancer_presence("--max-per-ip", "50")
    html(site / "reg.glb", "--shared-shell", site / "index.html", "-o", site / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "bruit")
    a = "const viewer = createViewer("; t = (site / "index.html").read_text(encoding="utf-8"); (site / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(P.Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html?region=reg"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            async def page(crea):
                v = Page(); v.o = await Onglet(br).ouvrir(url, init=("window.__CREATOR__ = true;" if crea else "") + ESPION, viewer=False, viewport={"width": 1100, "height": 750}); v.pg, v.ev = v.o.pg, v.o.ev
                await v.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000); await v.ev("window.__v.walking || window.__v.toggleWalk()")
                await v.pg.wait_for_function("window.__v.walking && window.__v.doorInfo().length >= 3 && window.__v.getPresence().state === 'online'", timeout=30000); await v.pg.wait_for_timeout(500); return v
            vide = lambda v: v.ev("(() => { const r = [window.__sons, window.__pic]; window.__sons = []; window.__pic = 0; return r; })()")
            v = await page(True); w = await page(False)
            await w.devant("Door", 3); await w.pg.mouse.click(5, 5); await w.pg.wait_for_timeout(300)
            await v.devant("Door"); await vide(w); await v.bulle("Door", long=False); i = next(i for i, d in enumerate(await v.ev("window.__v.doorInfo()")) if d["key"].startswith("Door@"))
            await v.attendre(True, i); await v.pg.wait_for_timeout(500); s, pic = await vide(v); rapport(s == ["son250"] and pic > 0.02, "ouverture : le son de l'OAR, vraiment emis", (s, pic))
            s, pic = await vide(w); rapport(s == ["son250"], "l'autre visiteur l'entend aussi", s)
            u = await page(False); s, _ = await vide(u); ouv = (await u.porte(i))["open"]
            rapport(not s, "un arrivant n'entend pas une porte deja ouverte", (s, ouv)); await u.pg.close()
            await v.attendre(False, i, 9000); await v.pg.wait_for_timeout(500); s, pic = await vide(v); rapport(len(s) == 1 and vrai(s[0], 705) and pic > 0.02, "fermeture seule : bruit de porte ordinaire, vraiment emis", (s, pic))
            await vide(w); await w.devant("Door", 25); await v.devant("Door"); await v.bulle("Door", long=False); await v.attendre(True, i); await w.attendre(True, i); s, _ = await vide(w); rapport(not s, "a 25 m : rien", s)
            await v.attendre(False, i, 9000); await v.pg.wait_for_timeout(400); await vide(v)
            await v.ev("(() => { document.getElementById('optsBtn').click(); const c = document.getElementById('visAmbient'); c.checked = false; c.onchange(); })()"); await v.devant("Door"); await v.bulle("Door", long=False); await v.attendre(True, i); s, _ = await vide(v); rapport(not s, "sons d'ambiance decoches : silence", s)
            await v.ev("(() => { const c = document.getElementById('visAmbient'); c.checked = true; c.onchange(); document.getElementById('optsBtn').click(); })()")
            await v.attendre(False, i, 9000); await v.pg.wait_for_timeout(400); await vide(v)
            n = "Mur1"; await v.devant(n); await v.bulle(n); await v.bouton("door"); b = await v.bouton("door:l"); await v.pg.wait_for_timeout(600); s, pic = await vide(v)
            rapport("Avec bruit" in b["txt"] and s == ["son250"] and pic > 0.01, "porte du createur : le son des portes de la region", (s, pic, b["txt"][-120:]))
            await v.bouton("door:s"); await v.pg.wait_for_timeout(700); s, _ = await vide(v); rapport(len(s) == 1 and vrai(s[0], 734), "porte coulissante : bruit de glissement", s)
            b = await v.bouton("door:snd"); await v.pg.wait_for_timeout(1200); s, _ = await vide(v); rapport("Sans bruit" in b["txt"] and not s, "Sans bruit : silence", (s, b["txt"][-120:]))
            rapport(not v.o.errs and not w.o.errs, "aucune erreur de page", (v.o.errs, w.o.errs))
        finally:
            await br.close(); pres.kill()
    srv.shutdown()


if __name__ == "__main__":
    test_json(); test_oar(); asyncio.run(test_page())
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.exit(1 if h37.bad else 0)
