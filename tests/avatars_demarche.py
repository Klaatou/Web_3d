#!/usr/bin/env python3
"""Tests 1.16.74 : marche et repos captes sur de vraies personnes, dans la femme proposee.

 Mesures sur le fichier livre : les animations viennent du fichier, pieds sur une ligne, epaules et tete calmes, pieds au sol, os a leur longueur, boucles sans saut ; repos : pieds immobiles, mains basses.
Non teste : Windows, Edge.   Lancer : python tests/avatars_demarche.py (apres python build.py)"""
import asyncio, base64, functools, http.server, os, sys, threading
from math import dist
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from portes_createur import Handler
from asseoir import Page, region

MES = """async b64 => { const v = window.__v, u = Uint8Array.from(atob(b64), c => c.charCodeAt(0)), A = await v.avatarLire(u.buffer, 0); if (A.erreur) return A;
  const cv = document.createElement('canvas'); cv.width = cv.height = 32; const S = v.avatarScene(cv, A), V = v.scene.position.constructor, out = { fait: A.fait, d: {}, p: {} };
  for (const m of ['walk', 'idle']) { S.pose(m); const I = S.corps.userData.glb, a = I.ac[m]; for (const q in I.ac) I.ac[q].setEffectiveWeight(q === m ? 1 : 0); out.p[m] = []; out.d[m] = a.getClip().duration;
    for (let i = 0; i <= 48; i++) { a.time = Math.min(a.getClip().duration * i / 48, a.getClip().duration - 1e-4); I.mx.update(0); S.corps.rotation.x = 0; S.corps.position.set(0, 0, 0); S.corps.updateMatrixWorld(true); const r = {}; for (const [k, n] of [['tete', 'Head'], ['piedL', 'LeftFoot'], ['piedR', 'RightFoot'], ['cuisseL', 'LeftUpLeg'], ['cuisseR', 'RightUpLeg'], ['tibiaL', 'LeftLeg'], ['tibiaR', 'RightLeg'], ['mainL', 'LeftHand'], ['mainR', 'RightHand'], ['epL', 'LeftArm'], ['epR', 'RightArm']]) r[k] = S.corps.getObjectByName(n).getWorldPosition(new V()).toArray(); out.p[m].push(r); } }
  S.ferme(); v.avatarLibere(A); return out; }"""


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site_dem"; site.mkdir(); region(site / "reg.glb"); a = "const viewer = createViewer("
    html(site / "reg.glb", "--shared-shell", site / "index.html", "-o", site / "reg.html", "--no-sea"); t = (site / "index.html").read_text(encoding="utf-8"); (site / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            pg = await br.new_page(); await pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html?region=reg"); await pg.wait_for_function("window.__v && window.__v.avatarLire", timeout=60000)
            r = {n: await pg.evaluate(MES, base64.b64encode((DIST / "avatars" / (n + ".glb")).read_bytes()).decode()) for n in ("woman", "man")}; F, H = r["woman"], r["man"]
            rapport(all(F["fait"].values()) or (F["fait"]["idle"] and F["fait"]["walk"] and F["fait"]["run"]), "femme : repos, marche et course du fichier", F["fait"])
            def m(P):
                amp = lambda k, i: max(q[k][i] for q in P) - min(q[k][i] for q in P); app = lambda q: "L" if q["piedL"][1] < q["piedR"][1] else "R"; cx = sum((q["cuisseL"][0] + q["cuisseR"][0]) / 2 for q in P) / len(P)
                j = [dist(q["cuisse" + c], q["tibia" + c]) + dist(q["tibia" + c], q["pied" + c]) for q in P for c in "LR"]
                return {"ecart": sum(abs(q["pied" + app(q)][0] - cx) for q in P) / len(P), "tete": amp("tete", 0), "ep": max(abs(q["epL"][1] - q["epR"][1]) for q in P), "bas": min(min(q["piedL"][1], q["piedR"][1]) for q in P), "jambe": max(j) - min(j), "saut": max(dist(P[0][k], P[-1][k]) for k in P[0]), "pieds": max(amp(k, i) for k in ("piedL", "piedR") for i in (0, 1, 2)), "mains": max(q[k][1] for q in P for k in ("mainL", "mainR"))}
            w, h, i = m(F["p"]["walk"]), m(H["p"]["walk"]), m(F["p"]["idle"])
            rapport(w["ecart"] < 0.05 and w["ecart"] < h["ecart"] * 0.7, "marche : pieds sur une ligne, bien plus que ceux de l'homme", (w["ecart"], h["ecart"])); rapport(w["tete"] < 0.08 and w["ep"] < 0.08, "marche : tete et epaules calmes", w)
            rapport(w["jambe"] < 0.005 and w["saut"] < 0.03 and abs(w["bas"] - h["bas"]) < 0.04, "marche : os a leur longueur, boucle sans saut, pieds au sol", (w, h["bas"])); rapport(1.4 < F["d"]["walk"] < 2.1, "marche : un cycle de duree naturelle", F["d"])
            rapport(i["pieds"] < 0.05 and i["saut"] < 0.03 and i["mains"] < 1.0 and i["tete"] < 0.12, "repos : pieds immobiles, mains basses, boucle sans saut", i)
        finally:
            await br.close(); srv.shutdown()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
