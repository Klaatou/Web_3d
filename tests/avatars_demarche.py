#!/usr/bin/env python3
"""Tests 1.16.74 et 1.16.75 : marche et repos captes sur de vraies personnes.

 1. mesures sur la femme livree : les animations viennent du fichier, pieds sur une ligne, epaules et tete calmes, pieds au sol, os a leur longueur, boucles sans saut ; repos : pieds immobiles, mains basses ;
 2. 1.16.75 : memes mesures sur l'homme livre quand la variante « feminin » est choisie ; page a deux visiteurs : la demarche suit la liste, chez lui et chez l'autre, pour un avatar personnel ; retour a celle du fichier en « masculin ».
Non teste : Windows, Edge.   Lancer : python tests/avatars_demarche.py (apres python build.py)"""
import asyncio, base64, functools, http.server, os, shutil, sys, threading
from math import dist
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from portes_createur import Handler
from asseoir import Page, region
from avatars_taille import MES as CORPS

MES = """async ([b64, f]) => { const v = window.__v; v.setMyAvatar(f ? 1 : 0); const u = Uint8Array.from(atob(b64), c => c.charCodeAt(0)), A = await v.avatarLire(u.buffer, 0); if (A.erreur) return A;
  const cv = document.createElement('canvas'); cv.width = cv.height = 32; const S = v.avatarScene(cv, A), V = v.scene.position.constructor, out = { fait: A.fait, d: {}, p: {} };
  for (const m of ['walk', 'run', 'idle']) { S.pose(m); const I = S.corps.userData.glb, a = I.ac[m]; for (const q in I.ac) I.ac[q].setEffectiveWeight(q === m ? 1 : 0); out.p[m] = []; out.d[m] = a.getClip().duration;
    for (let i = 0; i <= 48; i++) { a.time = Math.min(a.getClip().duration * i / 48, a.getClip().duration - 1e-4); I.mx.update(0); S.corps.rotation.x = 0; S.corps.position.set(0, 0, 0); S.corps.updateMatrixWorld(true); const r = {}; for (const [k, n] of [['tete', 'Head'], ['piedL', 'LeftFoot'], ['piedR', 'RightFoot'], ['cuisseL', 'LeftUpLeg'], ['cuisseR', 'RightUpLeg'], ['tibiaL', 'LeftLeg'], ['tibiaR', 'RightLeg'], ['mainL', 'LeftHand'], ['mainR', 'RightHand'], ['epL', 'LeftArm'], ['epR', 'RightArm']]) r[k] = S.corps.getObjectByName(n).getWorldPosition(new V()).toArray(); out.p[m].push(r); } }
  S.ferme(); v.avatarLibere(A); return out; }"""


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site_dem"; site.mkdir(); region(site / "reg.glb"); a = "const viewer = createViewer("
    shutil.copytree(DIST / "avatars", site / "avatars"); pres, port = lancer_presence("--max-per-ip", "50"); html(site / "reg.glb", "--shared-shell", site / "index.html", "-o", site / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "avd"); t = (site / "index.html").read_text(encoding="utf-8"); (site / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            url = f"http://127.0.0.1:{srv.server_address[1]}/index.html?region=reg"; pg = await br.new_page(); await pg.goto(url); await pg.wait_for_function("window.__v && window.__v.avatarLire", timeout=60000)
            r = {n + str(f): (await pg.evaluate(MES, [base64.b64encode((DIST / "avatars" / (n + ".glb")).read_bytes()).decode(), f])) for n, f in (("woman", 0), ("man", 0), ("man", 1))}; F, H, X = r["woman0"], r["man0"], r["man1"]
            rapport(all(F["fait"].values()) or (F["fait"]["idle"] and F["fait"]["walk"] and F["fait"]["run"]), "femme : repos, marche et course du fichier", F["fait"])
            def m(P):
                amp = lambda k, i: max(q[k][i] for q in P) - min(q[k][i] for q in P); app = lambda q: "L" if q["piedL"][1] < q["piedR"][1] else "R"; cx = sum((q["cuisseL"][0] + q["cuisseR"][0]) / 2 for q in P) / len(P)
                j = [dist(q["cuisse" + c], q["tibia" + c]) + dist(q["tibia" + c], q["pied" + c]) for q in P for c in "LR"]
                return {"ecart": sum(abs(q["pied" + app(q)][0] - cx) for q in P) / len(P), "tete": amp("tete", 0), "ep": max(abs(q["epL"][1] - q["epR"][1]) for q in P), "bas": min(min(q["piedL"][1], q["piedR"][1]) for q in P), "jambe": max(j) - min(j), "saut": max(dist(P[0][k], P[-1][k]) for k in P[0]), "pieds": max(amp(k, i) for k in ("piedL", "piedR") for i in (0, 1, 2)), "mains": max(q[k][1] for q in P for k in ("mainL", "mainR"))}
            w, h, i = m(F["p"]["walk"]), m(H["p"]["walk"]), m(F["p"]["idle"])
            rapport(w["ecart"] < 0.05 and w["ecart"] < h["ecart"] * 0.7, "marche : pieds sur une ligne, bien plus que ceux de l'homme", (w["ecart"], h["ecart"])); rapport(w["tete"] < 0.08 and w["ep"] < 0.08, "marche : tete et epaules calmes", w)
            rapport(w["jambe"] < 0.005 and w["saut"] < 0.03 and abs(w["bas"] - h["bas"]) < 0.04, "marche : os a leur longueur, boucle sans saut, pieds au sol", (w, h["bas"])); rapport(1.4 < F["d"]["walk"] < 2.1, "marche : un cycle de duree naturelle", F["d"])
            w2, i2 = m(X["p"]["walk"]), m(X["p"]["idle"]); rapport(w2["ecart"] < h["ecart"] * 0.7 and w2["tete"] < 0.065 and w2["ep"] < 0.08 and w2["jambe"] < 0.01 and w2["saut"] < 0.1 and abs(w2["bas"] - h["bas"]) < 0.04 and i2["jambe"] < 0.01 and i2["saut"] < 0.03 and 19 < X["d"]["idle"] < 21 and i2["mains"] < 1.25, "1.16.75 : l'homme en variante feminine : pieds sur une ligne, tete calme, repos long sans saut", (w2, i2, X["d"]))
            c2, c = m(X["p"]["run"]), m(H["p"]["run"]); rapport(abs(X["d"]["run"] - 0.75) < 0.01 and c2["ecart"] < 0.06 and c2["tete"] < 0.1 and c2["saut"] < 0.12 and c2["jambe"] < 0.01, "course feminine : pieds rapproches, tete calme", (c2, c))
            await pg.close(); v, q = Page(), Page(); await v.ouvrir(br, url, False); await q.ouvrir(br, url, False); await v.devant("Chaise", 3); await q.devant("Chaise", 5); DUR = "(g => g && g.userData.bodyG.userData.glb ? Math.round(g.userData.bodyG.userData.glb.ac.walk.getClip().duration * 100) : 0)(window.__v.scene.children.find(x => x.userData.bodyG && x.userData.bodyG %s window.__v.monCorps))"
            SEXE = "k => { const s = document.getElementById('visAvSex'); s.value = k; s.dispatchEvent(new Event('change')); }"; await v.ev("document.getElementById('visAvFile').click()"); await v.pg.set_input_files("#avInput", str(DIST / "avatars" / "man.glb")); await v.pg.wait_for_function("!document.getElementById('avUse').disabled", timeout=30000); await v.ev("document.getElementById('avUse').click()"); await v.ev("window.__v.setView('tps')")
            for k, d in (("0", H["d"]["walk"]), ("1", 1.083), ("2", H["d"]["walk"]), ("1", 1.083), ("0", H["d"]["walk"])):
                await v.ev(SEXE, k); d = round(d * 100); ok = True
                for pp, o in ((v, "==="), (q, "!==")):
                    try:
                        await pp.pg.wait_for_function("d => Math.abs((" + DUR % o + ") - d) <= 1", arg=d, timeout=15000)
                    except Exception:
                        ok = False
                rapport(ok, "avatar personnel, liste sur " + ("masculin", "feminin", "autre")[int(k)] + " : la demarche suit, chez l'autre aussi", (d, await v.ev(DUR % "==="), await q.ev(DUR % "!==")))
            ec = await v.ev("window.__v.monAvatar.ecart"); rapport(0.08 < ec["fem"] <= 0.3, "1.16.80 : bras ouverts selon la carrure de l'homme en blouson", ec)
            # 1.16.79 : marche souple au choix, sur « masculin »
            for k, d in (("1", 1.167), ("0", H["d"]["walk"])):
                await v.ev("k => { const s = document.getElementById('visAvGait'); s.value = k; s.dispatchEvent(new Event('change')); }", k); d = round(d * 100); ok = True
                for pp, o in ((v, "==="), (q, "!==")):
                    try:
                        await pp.pg.wait_for_function("d => Math.abs((" + DUR % o + ") - d) <= 1", arg=d, timeout=15000)
                    except Exception:
                        ok = False
                rapport(ok, "demarche " + ("de l'avatar", "souple")[int(k)] + ", chez l'autre aussi", (d, await v.ev(DUR % "==="), await q.ev(DUR % "!=="))); await v.pg.wait_for_timeout(400)
            await v.ev(SEXE, "1"); await v.pg.wait_for_timeout(2500); s = await v.ev(CORPS, False); rapport(abs(s["bas"]) < 0.03 and abs(s["haut"] - 1.75) < 0.06, "variante feminine au repos : semelles au sol", s)
            for n in ("woman",):
                await v.ev("i => document.getElementById('visAvR_' + i).click()", n); await v.pg.wait_for_function("window.__v.monAvatar.fichier.id", timeout=20000); await v.pg.wait_for_timeout(2500); s = await v.ev(CORPS, False); rapport(abs(s["bas"]) < 0.03, "la femme proposee aussi", s)
            faux = [x for x in v.o.errs + q.o.errs if "404" not in x]; rapport(not faux, "aucune erreur de page", faux[:3])
            rapport(i["pieds"] < 0.05 and i["saut"] < 0.03 and i["mains"] < 1.0 and i["tete"] < 0.12, "repos : pieds immobiles, mains basses, boucle sans saut", i)
        finally:
            await br.close(); pres.kill(); srv.shutdown()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
