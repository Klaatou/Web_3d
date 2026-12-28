#!/usr/bin/env python3
"""Tests 1.16.73 : demarches feminine et catwalk des avatars.

 1. mesures sur la femme livree : pieds rapproches puis sur une ligne, bassin qui bascule, tete droite, bras plus pres du corps, pieds au sol, longueur des jambes gardee, boucle sans saut ;
    repos sur une jambe ; demarche notee dans le fichier ; squelette sans colonne : choix absent ;
 2. page : choix dans Reglages, retenu apres rechargement, vu par l'autre visiteur, retour a l'origine ; avatar personnel.
Non teste : Windows, Edge.   Lancer : python tests/avatars_demarche.py (apres python build.py)"""
import asyncio, base64, functools, http.server, os, shutil, sys, threading
from math import dist
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from portes_createur import Handler
from asseoir import Page, region
from avatar_perso import bonhomme

MES = """async ([b64, al]) => { const v = window.__v, u = Uint8Array.from(atob(b64), c => c.charCodeAt(0)), A = await v.avatarLire(u.buffer, 0, al || undefined); if (A.erreur) return A;
  const cv = document.createElement('canvas'); cv.width = cv.height = 32; const S = v.avatarScene(cv, A), V = v.scene.position.constructor, out = { allure: A.allure, peut: A.peut, p: {} };
  for (const m of ['walk', 'run', 'idle']) { S.pose(m); const I = S.corps.userData.glb, a = I.ac[m]; if (!a) continue; for (const q in I.ac) I.ac[q].setEffectiveWeight(q === m ? 1 : 0); out.p[m] = [];
    for (let i = 0; i <= 24; i++) { a.time = Math.min(a.getClip().duration * i / 24, a.getClip().duration - 1e-4); I.mx.update(0); S.corps.rotation.x = 0; S.corps.position.set(0, 0, 0); S.corps.updateMatrixWorld(true); const r = {}; for (const k in A.os) r[k] = S.corps.getObjectByName(A.os[k].name).getWorldPosition(new V()).toArray(); out.p[m].push(r); } }
  S.ferme(); v.avatarLibere(A); return out; }"""


def mesures(P):
    moy = lambda l: sum(l) / len(l); app = lambda q: "L" if q["piedL"][1] < q["piedR"][1] else "R"
    cx = moy([(q["cuisseL"][0] + q["cuisseR"][0]) / 2 for q in P]); j = [dist(q["cuisse" + c], q["tibia" + c]) + dist(q["tibia" + c], q["pied" + c]) for q in P for c in "LR"]
    return {"ecart": moy([abs(q["pied" + app(q)][0] - cx) for q in P]), "hanche": max(abs(q["cuisseL"][1] - q["cuisseR"][1]) for q in P), "coudes": moy([q["avantR"][0] - q["avantL"][0] for q in P]),
            "tete": max(q["tete"][0] for q in P) - min(q["tete"][0] for q in P), "bas": min(min(q["piedL"][1], q["piedR"][1]) for q in P), "jambe": max(j) - min(j), "saut": max(dist(P[0][k], P[-1][k]) for k in P[0]), "pas": max(q["piedL"][2] for q in P) - min(q["piedL"][2] for q in P)}


async def mesurer(v):
    print("--- 1. mesures"); b = lambda d: base64.b64encode(d).decode(); f = (DIST / "avatars" / "woman.glb").read_bytes(); r = {k: await v.ev(MES, [b(f), k]) for k in ("file", "fem", "cat")}; W = {k: mesures(r[k]["p"]["walk"]) for k in r}
    rapport(all(x["peut"] for x in r.values()) and (await v.ev(MES, [b(f), ""]))["allure"] == "fem", "demarche feminine notee dans le fichier de la femme"); o, fe, c = W["file"], W["fem"], W["cat"]; vu = lambda k: {n: round(x[k], 3) for n, x in W.items()}
    rapport(o["ecart"] > fe["ecart"] * 1.5 and fe["ecart"] > c["ecart"] and c["ecart"] < 0.03, "marche : pieds plus proches, puis sur une ligne", vu("ecart"))
    rapport(fe["hanche"] > 0.012 and c["hanche"] > fe["hanche"] * 1.2, "marche : hanches qui basculent, plus en catwalk", vu("hanche"))
    rapport(fe["coudes"] < o["coudes"] and c["coudes"] < o["coudes"], "marche : coudes plus pres du corps", vu("coudes"))
    rapport(all(x["tete"] < 0.05 and abs(x["bas"] - o["bas"]) < 0.03 and x["jambe"] < 0.005 and x["saut"] < 0.04 for x in (fe, c)) and abs(fe["pas"] - o["pas"]) < 0.1, "marche : tete stable, pieds au sol, os a leur longueur, boucle sans saut", W)
    R = {k: mesures(r[k]["p"]["run"]) for k in r}; rapport(R["cat"]["ecart"] < R["file"]["ecart"] and R["cat"]["jambe"] < 0.005, "course : plus serree aussi", R)
    q, q0 = r["fem"]["p"]["idle"][0], r["file"]["p"]["idle"][0]; rapport(q["cuisseL"][1] - q["cuisseR"][1] > 0.01 and q["piedR"][2] < q["piedL"][2] - 0.04 and max(abs(q[k][1] - q0[k][1]) for k in ("piedL", "piedR")) < 0.02, "repos : poids sur une jambe, l'autre en avant, pieds a plat", (q, q0))
    x = await v.ev(MES, [b(bonhomme("mixamo")), "cat"]); rapport(not x["peut"], "squelette sans colonne : la demarche ne change pas, sans erreur", x["peut"])


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site_dem"; site.mkdir(); region(site / "reg.glb"); pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("
    html(site / "reg.glb", "--shared-shell", site / "index.html", "-o", site / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "avd"); t = (site / "index.html").read_text(encoding="utf-8"); (site / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    shutil.copytree(DIST / "avatars", site / "avatars"); srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{srv.server_address[1]}/index.html?region=reg"
    VU = "(() => { for (const g of window.__v.scene.children) { const b = g.userData.bodyG; if (b && b !== window.__v.monCorps) return b.userData.glb ? b.userData.glb.A.allure : ''; } return null; })()"
    MET = "([id, k]) => { const s = document.getElementById(id); s.value = k; s.dispatchEvent(new Event('change')); }"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            v, q = Page(), Page(); await v.ouvrir(br, url, False); await mesurer(v); print("--- 2. page"); await q.ouvrir(br, url, False); await v.devant("Chaise", 3); await q.devant("Chaise", 5)
            visible = "getComputedStyle(document.getElementById('visGait').parentNode).display !== 'none'"; rapport(not await v.ev(visible), "forme simple : pas de choix de demarche")
            await v.pg.wait_for_function("document.getElementById('visAvR_woman')", timeout=10000); await v.ev("document.getElementById('visAvR_woman').click()"); await v.pg.wait_for_function("window.__v.monAvatar", timeout=20000); await v.pg.wait_for_timeout(300); rapport(await v.ev(visible), "avatar en place : choix visible")
            for k in ("cat", "file", "fem"):
                await v.ev(MET, ["visGait", k])
                try:
                    await q.pg.wait_for_function("k => (%s) === k" % VU, arg=k, timeout=15000); ok = True
                except Exception:
                    ok = False
                rapport(ok and await v.ev("window.__v.monAvatar.allure") == k, "« %s » : en place, vue par l'autre visiteur" % k, (await v.ev("window.__v.monAvatar.allure"), await q.ev(VU)))
            await v.ev(MET, ["visGait", "cat"]); await v.pg.reload(); await v.pg.wait_for_function("window.__v && window.__v.monAvatar", timeout=60000); await v.pg.wait_for_timeout(300)
            rapport(await v.ev("[window.__v.monAvatar.allure, document.getElementById('visGait').value, document.getElementById('visAvSex').value]") == ["cat", "cat", "1"], "retenue apres rechargement, liste masculin / feminin accordee a l'avatar")
            await v.ev("document.getElementById('visAvFile').click()"); await v.pg.set_input_files("#avInput", str(DIST / "avatars" / "man.glb")); await v.pg.wait_for_function("!document.getElementById('avUse').disabled", timeout=30000)
            await v.ev(MET, ["avGait", "fem"]); await v.ev("document.getElementById('avUse').click()"); await v.pg.wait_for_timeout(800); await v.pg.reload(); await v.pg.wait_for_function("window.__v && window.__v.monAvatar", timeout=60000)
            rapport(await v.ev("[window.__v.monAvatar.allure, !!window.__v.monAvatar.fichier.id]") == ["fem", False], "avatar personnel : demarche choisie dans l'apercu, retenue"); rapport(not v.o.errs and not q.o.errs, "aucune erreur de page", (v.o.errs[:2], q.o.errs[:2]))
        finally:
            await br.close(); pres.kill(); srv.shutdown()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
