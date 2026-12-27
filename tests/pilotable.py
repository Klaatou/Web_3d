#!/usr/bin/env python3
"""Tests 1.16.49 : objet rendu pilotable par le createur, bruits de moteur de la page.

 Bulle du createur seul ; genres, avant, vitesse, bruit ; partage avec l'autre visiteur, un arrivant et le serveur relance ; conduite, bruit entendu par l'autre ; place du conducteur gardee pour tous ; export de
 l'objet (puis import), de la region ou de la tuile : le fichier suffit ; retrait ; vehicule de l'OAR corrige puis remis ; sous-marin dans l'eau. Un seul GLB, puis tuiles.
Non teste : Windows, Edge, le son a l'oreille. Lancer : python tests/pilotable.py (apres python build.py)"""
import asyncio, functools, http.server, json, math, os, struct, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir as A
from asseoir import Page, Handler

dort = lambda v, n: v.pg.wait_for_timeout(n)
PIL = "window.__v.pilInfo()"
PAVE = "(() => { const m = document.getElementById('movePad'), k = m.querySelector('[data-act=keep]'); return m.hidden ? null : [!!k && !k.hidden]; })()"
YAW = "(() => { const o = window.__v.scene.getObjectByName('%s'), c = window.__v.pilInfo()[0], v = window.__v.camera.position.clone().set(...c.f).applyQuaternion(o.getWorldQuaternion(window.__v.camera.quaternion.clone())); return [Math.atan2(-v.x, -v.z), window.__v.getWalk().yaw]; })()"
ECOUTE = "(() => { window.__an = []; const c0 = AudioNode.prototype.connect; AudioNode.prototype.connect = function (d, ...r) { if (d === this.context.destination && !this.__a) { const a = this.context.createAnalyser(); a.fftSize = 32768; this.__a = a; c0.call(this, a); window.__an.push(a); } return c0.call(this, d, ...r); }; })()"
NIVEAU = "window.__an.map(a => { const t = new Float32Array(a.fftSize); a.getFloatTimeDomainData(t); let e = 0; for (const x of t) e += x * x; return 10 * Math.log10(e / t.length + 1e-12); })"
ang = lambda a, b: abs(math.atan2(math.sin(a - b), math.cos(a - b)))
OU = "(() => { const v = window.__v, i = v.adjustInfo(), c = v.camera; c.updateMatrixWorld(true); const p = c.position.clone().set(i.p[0], i.p[1] + 1.05, i.p[2]).project(c), r = v.renderer.domElement.getBoundingClientRect(); return [r.left + (p.x + 1) / 2 * r.width, r.top + (1 - p.y) / 2 * r.height]; })()"


def lit(d):
    n = struct.unpack("<I", d[12:16])[0]; return json.loads(d[20:20 + n])


async def ferme(v):
    await v.ev("document.getElementById('nameTag').hidden = true")


async def descend(v):
    await v.ev("window.__v.driving && window.__v.driveToggle()"); await dort(v, 500)


async def main():
    from playwright.async_api import async_playwright
    d_obj = tmp / "presence_objets"; pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("
    hook = lambda t: t.replace(a, "const viewer = window.__v = createViewer(", 1).replace("viewer.onMotor = x => SND.motor(x);", "window.__mot = []; viewer.onMotor = x => { window.__mot.push(x ? [x.ch || '', x.id, x.gain || 0, x.rate || 0] : null); SND.motor(x); };", 1).replace("  return { motorInfo, door,", "  window.__fait = (c, g) => decode(c, '@m:' + g + ':0').then(b => [b, MOTEUR_MP3[g][1], MOTEUR_M]); return { motorInfo, door,", 1)

    def pose(s, src, salon, *extra):
        html(*src, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--presence-url", f"ws://127.0.0.1:{port}", "--room", salon, *extra); f = s / "index.html"; t = hook(f.read_text(encoding="utf-8")); assert "__fait" in t and "__mot" in t; f.write_text(t, encoding="utf-8")
        sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); return f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for mode in os.environ.get("MODES", "un tuiles").split():
                T = lambda x: f"[{mode}] " + x; print("--- page :", mode); s = tmp / ("pil_" + mode); s.mkdir(); A.region(s / "reg.glb"); src = [s / "reg.glb"]
                (s / "reg.vehicles.json").write_text(json.dumps({"version": 1, "sounds": {}, "vehicles": [{"n": "Chaise", "p": [96, 10, -100], "t": "car", "v": [2, 10, 20], "r": 4, "f": [0, 0, 1], "s": [96, 10.9, -100], "d": [0, 0, 1]}]}), encoding="utf-8")
                if mode == "tuiles":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0, r.stdout[-900:]
                    (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
                url = pose(s, src, "pil" + mode, "--no-sea"); v = await Page().ouvrir(br, url, True); w = await Page().ouvrir(br, url, False); await w.devant("Chaise", 8)
                await w.devant("Banc", 4); b = await w.bulle("Banc", dy=0.2); rapport("drive" in b["acts"] and "pil" not in b["acts"], T("un visiteur n'a pas le bouton"), b); await ferme(w); await w.devant("Oblique", 9)
                await v.devant("Banc", 4); b = await v.bulle("Banc", dy=0.2); n0 = await v.ev("window.__v.marksCount().vehicle"); b2 = await v.bouton("pil"); rapport("Rendre pilotable" in b["txt"] and [x for x in b2["acts"] if x.startswith("pil:")] == ["pil:car", "pil:moto", "pil:boat", "pil:fly", "pil:heli", "pil:sub"], T("le createur : Rendre pilotable, six genres"), (b, b2))
                b = await v.bouton("pil:car"); x = await v.ev(PIL); fl = await v.ev("!!window.__v.scene.getObjectByName('pilFleche')"); rapport(len(x) == 1 and x[0]["t"] == "car" and x[0]["m"] == 20 and abs(x[0]["f"][0]) > 0.99 and "72 km/h" in b["txt"] and "● Voiture" in b["txt"] and fl, T("voiture : 72 km/h, avant dans la longueur, fleche"), (x, b, fl))
                if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + mode + "1.png")
                f0 = x[0]["f"]; b = await v.bouton("pil:av"); x = await v.ev(PIL); rapport(abs(sum(p * q for p, q in zip(f0, x[0]["f"]))) < 0.01, T("Tourner l'avant : un quart de tour"), (f0, x)); await v.bouton("pil:av")
                b = await v.bouton("pil:plus"); x = await v.ev(PIL); rapport(x[0]["m"] == 30 and "108" in b["txt"], T("Plus vite : 108 km/h"), (x, b)); await dort(v, 500)
                y = await w.ev(PIL); u = await Page().ouvrir(br, url, False); await dort(u, 700); z = await u.ev(PIL); rapport(y == x == z, T("l'autre visiteur et un arrivant ont le meme reglage"), (x, y, z)); await u.pg.close()
                m = await w.ev("window.__v.marksList(['vehicle'], 30).map(m => m.n)"); rapport("Banc" in m and "Chaise" in m, T("repere de vehicule"), m)

                # conduire
                await v.bouton("pil:try"); await dort(v, 700); i = await v.ev("window.__v.driveInfo"); q = await v.ev(YAW % "Banc"); rapport(i and len(i["gears"]) == 4 and i["gears"][-1] == 30 and ang(*q) < 0.02, T("Essayer : au volant, quatre rapports, cap vers l'avant choisi"), (i, q))
                k = await v.ev("window.__mot.slice(-1)[0]"); await v.pg.keyboard.down("ArrowUp"); await v.pg.wait_for_function("window.__v.driveInfo.v > 6", timeout=15000); await dort(v, 700); k2 = await v.ev("window.__mot.filter(Boolean).sort((a, b) => (a[1] < b[1] ? 1 : -1))[0]")   # le plus vite atteint : il peut buter ensuite sur une chaise
                await v.pg.keyboard.up("ArrowUp"); await dort(v, 300); kw_ = await w.ev("window.__mot.filter(x => x && x[0] && x[1].startsWith('@m:car')).length")
                rapport(k and k[1] == "@m:car:0" and k2[1] in ("@m:car:1", "@m:car:2") and k2[2] <= 0.7 and kw_ > 0, T("bruit : ralenti, puis en marche ; l'autre l'entend"), (k, k2, kw_)); R = await v.ev("window.__mot.filter(x => x && x[1].startsWith('@m:car')).map(x => x[3])"); rapport(k[3] == 0.8 and len(set(R)) > 8 and max(R) <= 1.8 and min(R) >= 0.8 and any(q < p - 0.2 for p, q in zip(R, R[1:])), T("1.16.53 : le regime monte avec la vitesse et retombe au rapport suivant"), R[:60]); await dort(v, 2500)
                m = v.pg.mouse; await m.move(*await v.ev(OU)); await m.down(); await dort(v, 800); await m.up(); await dort(v, 500); x = await v.ev(PAVE); rapport(x == [True], T("pave au volant : Garder cette place pour tous"), x)
                for c in ("adjustStep(0, 0, 1)",) * 5 + ("adjustTurn(Math.PI / 12)",) * 2 + ("adjustTilt(-0.2, 0.1)",): await v.ev("window.__v." + c)
                await dort(v, 300); i0 = await v.ev("window.__v.adjustInfo()"); q = await v.ev("(() => { const r = document.querySelector('#movePad [data-act=keep]').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()"); await m.click(*q); await dort(v, 500); i1 = await v.ev("window.__v.adjustInfo()"); rapport(math.dist(i0["p"], i1["p"]) < 0.01 and ang(i0["yaw"], i1["yaw"]) < 0.01 and i1["v"] == [0, 0, 0] and max(abs(a - b) for a, b in zip(i1["i"], (-0.2, 0.1))) < 0.001, T("place gardee : l'avatar ne bouge pas"), (i0, i1)); await v.ev("window.__v.adjusting = false"); await descend(v); await v.devant("Oblique", 9)
                h1 = i1["p"][1] - (await v.etat("Banc"))["p"][1]; await dort(w, 600); await w.ev("(() => { const p = window.__v.camera.position.clone(); window.__v.scene.getObjectByName('Banc').getWorldPosition(p); window.__v.teleportTo([p.x, p.y, p.z + 4], 0); })()"); await dort(w, 500); w.base["Banc"] = (await w.etat("Banc"))["p"]; b = await w.bulle("Banc", dy=0.2); await w.bouton("drive"); await dort(w, 700)
                j = await w.ev("window.__v.adjustInfo()"); rapport(j and abs(j["p"][1] - (await w.etat("Banc"))["p"][1] - h1) < 0.03 and j["v"] == [0, 0, 0] and ang(j["yaw"], i1["yaw"]) < 0.03 and abs(j["i"][0] + 0.2) < 0.001, T("un autre conducteur a cette place et ce sens"), (j, h1)); await descend(w); await w.devant("Oblique", 9)

                # exports
                await v.ev("(() => { const p = window.__v.camera.position.clone(); window.__v.scene.getObjectByName('Banc').getWorldPosition(p); window.__v.teleportTo([p.x, p.y, p.z + 4], 0); })()"); await dort(v, 700); v.base["Banc"] = (await v.etat("Banc"))["p"]; await v.bulle("Banc", dy=0.2); d = await v.export("pickExport()"); J = lit(d); e = J["scenes"][0]["extras"]["vehicle"]; rapport(e["syn"] == "car" and e["ex"] is True and e["v"][-1] == 30 and "snd" not in e, T("objet exporte seul : vitesses, place, bruit"), e); await ferme(v)
                x = await v.ev("(async a => { const r = await window.__v.importGLBFromFile(new File([new Uint8Array(a)], 'essai.glb')); return r && r.ok; })(%s)" % json.dumps(list(d))); await dort(v, 1500); await v.ev("window.__v.moving && window.__v.carryToggle()"); await dort(v, 500); n = await v.ev("window.__v.marksCount().vehicle"); rapport(x and n >= n0 + 2, T("importe : un vehicule de plus"), (x, n0, n))
                PF = "window.__v." + ("pickExportFull()" if mode == "un" else "exportModifiedTiles()")
                if mode == "un":
                    d = await v.export("pickExportFull()"); J = lit(d); pl = [n for n in J["nodes"] if n.get("extras", {}).get("pilote")]
                else:
                    import io, zipfile
                    z = bytes(await v.ev("(async () => { const r = await window.__v.exportModifiedTiles(); return Array.from(new Uint8Array(await r.blob.arrayBuffer())); })()")); Z = zipfile.ZipFile(io.BytesIO(z)); F = {n: Z.read(n) for n in Z.namelist()}; pl = [n for d in F.values() for n in lit(d)["nodes"] if n.get("extras", {}).get("pilote")]
                rapport(sorted(n["name"][:4] for n in pl) == ["Banc", "impo"] and all(n["extras"]["pilote"]["m"] == 30 and n["extras"]["pilote"]["s"] for n in pl), T("region ou tuiles exportees : l'objet et l'importe portent leur reglage"), ([n["name"] for n in pl], [(k, [n.get("name") for n in lit(d)["nodes"]]) for k, d in F.items()] if mode == "tuiles" else 0, await v.ev("(() => { const o = []; window.__v.scene.traverse(q => { if (q.userData.importRef) o.push([q.name, q.parent.name, q.position.toArray()]); }); return o; })()"), await v.ev("window.__v.modifiedTileFiles()")))
                s2 = tmp / ("pil2_" + mode); s2.mkdir()
                if mode == "un": (s2 / "reg.glb").write_bytes(d); u2 = pose(s2, [s2 / "reg.glb"], "pilb" + mode, "--no-sea")
                else:
                    import shutil
                    shutil.copytree(s, s2, dirs_exist_ok=True); (s2 / "index.html").unlink()
                    for n, d in F.items(): next(s2.glob("**/" + n.replace("-modifie", ""))).write_bytes(d)
                    u2 = pose(s2, ["--tiles", s2 / "reg.tiles.json"], "pilb" + mode, "--no-sea")
                u = await Page().ouvrir(br, u2, True); await dort(u, 1200); x = await u.ev(PIL); rapport(len(x) == 2 and all(q["m"] == 30 and q["s"] for q in x), T("fichier exporte ouvert ailleurs : pilotables, sans serveur"), x); g = await u.ev("window.__v.modsList().filter(m => m.kinds.includes('veh')).length"); rapport(g == 0, T("rien a exporter de nouveau"), g)
                await u.ev("(() => { const p = window.__v.camera.position.clone(); window.__v.scene.getObjectByName('Banc').getWorldPosition(p); window.__v.teleportTo([p.x, p.y, p.z + 4], 0); })()"); await dort(u, 700); u.base = {"Banc": (await u.etat("Banc"))["p"]}; await u.bulle("Banc", dy=0.2); await u.bouton("pil"); b = await u.bouton("pil:off"); await dort(u, 400); t = await Page().ouvrir(br, u2, False); await dort(t, 900); x = await t.ev(PIL); rapport(len(x) == 1, T("Ne plus piloter : retenu pour un arrivant, meme si le fichier le dit"), x); await t.pg.close(); await u.pg.close()

                # vehicule de l'OAR
                await v.devant("Chaise", 4, math.pi); b = await v.bulle("Chaise", dy=0.3); b2 = await v.bouton("pil"); rapport("Régler le véhicule" in b["txt"] and "72 km/h" in b2["txt"] and "pil:off" not in b2["acts"], T("vehicule de l'OAR : ses reglages"), (b, b2)); await v.bouton("pil:plus"); b = await v.bouton("pil:try"); await dort(v, 600); i = await v.ev("window.__v.driveInfo"); k = await v.ev("window.__mot.filter(Boolean).slice(-1)[0]"); rapport(i["gears"] == [3, 15, 30] and k[1] == "@m:car:0", T("ses rapports suivent la vitesse choisie ; son script n'a pas de bruit : celui de la page"), (i, k)); await descend(v)
                await v.devant("Chaise", 4, math.pi); v.base["Chaise"] = (await v.etat("Chaise"))["p"]; await v.devant("Chaise", 4, math.pi); b = await v.bulle("Chaise", dy=0.3); b = b if "pil:off" in b["acts"] else await v.bouton("pil"); b = await v.bouton("pil:off"); rapport("72 km/h" in b["txt"] and "pil:off" not in b["acts"], T("Reglages d'origine"), b)
                await v.ev("window.__mot.length = 0"); await v.bouton("pil:try"); await dort(v, 900); k = [await v.ev("window.__mot.filter(Boolean).slice(-1)[0]"), await v.ev("window.__v.adjustNoise()"), await v.ev("window.__v.motorOn")]; await dort(v, 800); k += [await v.ev("window.__mot.filter(Boolean).slice(-1)[0]"), await v.ev("window.__v.adjustNoise()"), await v.ev("window.__v.motorOn")]
                rapport(k[0] and k[0][1] == "@m:car:0" and k[1] is False and k[2] is False and k[3][1] == "" and k[4] is True and k[5] is True, T("1.16.51 : vehicule de l'OAR muet, sans reglage : le bruit de la page ; coupe et remis au volant"), k); await descend(v)
                rapport(not v.o.errs and not w.o.errs, T("aucune erreur de page"), (v.o.errs, w.o.errs)); await dort(v, 2500); await v.pg.close(); await w.pg.close()
            print("--- serveur"); L = [json.loads(f.read_text(encoding="utf-8")) for f in d_obj.glob("*.json")]; x = [list(j["veh"].values())[0]["v"]["m"] for j in L if j["room"] in ("pilun", "piltuiles")]; rapport(x == [30] * len(os.environ.get("MODES", "un tuiles").split()), "reglage ecrit sur le disque", x)
            print("--- bruits"); x = await br.new_page(); await x.goto(url); await x.wait_for_function("!!window.__fait")
            for g in ("car", "moto", "boat", "fly", "heli", "sub"):
                r = await x.evaluate("""async g => { const c = new OfflineAudioContext(1, 100, 44100), [b, L, M] = await window.__fait(c, g), d = b.getChannelData(0), i = Math.round(M * 44100), n = Math.round(L * 44100); let e = 0, p = 0, m = 0, q = 0; for (let k = i; k < i + n; k++) { e += d[k] * d[k]; p = Math.max(p, Math.abs(d[k])); m = Math.max(m, Math.abs(d[k + 1] - d[k])); q += (d[k - i + i] - d[Math.min(d.length - 1, k + n)]) ** 2 * (k < i + 4000); } let z = 0; for (let k = i; k < i + 4000; k++) z += d[k] * d[k]; return [Math.sqrt(e / n), p, Math.abs(d[i + n] - d[i]) / m, q / z, b.duration - L - 2 * M]; }""", g)
                rapport(0.08 < r[0] < 0.35 and r[1] <= 1.05 and r[2] < 0.6 and r[3] < 0.1 and abs(r[4]) < 0.06, f"{g} : enregistrement, niveau modere, boucle sans raccord", r)
            await x.close()
            print("--- moto, helicoptere")
            for g, t, nom in (("moto", "car", "Moto01"), ("heli", "fly", "Heli01")):   # le bouton (partage par le serveur), puis un vehicule de l'OAR reconnu a son nom
                s = tmp / ("pil_" + g); s.mkdir(); A.region(s / "reg.glb"); (s / "reg.glb").write_bytes((s / "reg.glb").read_bytes().replace(b"Chaise", nom.encode()))
                (s / "reg.vehicles.json").write_text(json.dumps({"version": 1, "sounds": {}, "vehicles": [{"n": nom, "p": [96, 10, -100], "t": t, "v": [2, 10, 20], "r": 4, "f": [0, 0, 1]}]}), encoding="utf-8")
                url = pose(s, [s / "reg.glb"], "pil" + g, "--no-sea"); v = await Page().ouvrir(br, url, True); w = await Page().ouvrir(br, url, False); await v.ev(ECOUTE)
                await v.devant("Banc", 4); await v.bulle("Banc", dy=0.2); await v.bouton("pil"); b = await v.bouton("pil:" + g); await dort(v, 500); y = await w.ev(PIL); await v.bouton("pil:try"); await dort(v, 700); k = await v.ev("window.__mot.filter(Boolean).slice(-1)[0]"); i = await v.ev("window.__v.driveInfo"); await dort(v, 1500); x = await v.ev(NIVEAU)
                rapport(len(y) == 1 and y[0]["t"] == g and k[1] == f"@m:{g}:0" and i["t"] == t and max(x) > -34, f"{g} : genre du createur, chez l'autre aussi, son bruit vraiment emis", (y, k, i, x)); await descend(v); await w.pg.close()
                await v.devant(nom, 4, math.pi); await v.bulle(nom, dy=0.3); b = await v.bouton("pil"); await v.bouton("pil:try"); await dort(v, 700); k = await v.ev("window.__mot.filter(Boolean).slice(-1)[0]"); rapport(k[1] == f"@m:{g}:0" and "● " + {"moto": "Moto", "heli": "Hélicoptère"}[g] in b["txt"], f"{nom} : vehicule de l'OAR reconnu a son nom", (k, b["txt"])); await descend(v); await v.pg.close()
            print("--- sous-marin"); s = tmp / "pil_eau"; s.mkdir(); A.region(s / "reg.glb"); url = pose(s, [s / "reg.glb"], "pileau", "--sea-m", "20"); v = await Page().ouvrir(br, url, True); await v.devant("Banc", 4); await v.bulle("Banc", dy=0.2); await v.bouton("pil"); await v.bouton("pil:sub"); await v.ev(ECOUTE); await v.bouton("pil:try"); await dort(v, 700); i = await v.ev("window.__v.driveInfo"); k = await v.ev("window.__mot.filter(Boolean).slice(-1)[0]"); rapport(i["sub"] and k[1] == "@m:sub:0", "sous-marin sans le nom : dans l'eau, il plonge et remonte, avec son bruit", (i, k)); await dort(v, 1500); x = await v.ev(NIVEAU); rapport(len(x) >= 1 and -30 < max(x) < -14, "1.16.50 : il sort vraiment du son de la page, au volume par defaut (dB)", x); await descend(v); await v.pg.close()
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.stdout.flush(); os._exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
