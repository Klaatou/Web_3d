#!/usr/bin/env python3
"""Tests 1.16.72 : avatars proposes par le site (dossier avatars a cote de index.html).

 1. fichiers livres : avatars.json valide, empreintes justes, poids ; copies par build.py ;
 2. page : une vignette par avatar, dans la langue de la page ; clic, taille, animations, retour a une forme simple ; garde apres rechargement ; l'autre visiteur prend le fichier sur le site, pas au serveur de presence ;
    empreinte fausse : il passe par le serveur ; fichier absent : message, forme simple ; site sans dossier avatars : quatre formes, comme avant.
Non teste : Windows, Edge, telephone.   Lancer : python tests/avatars_proposes.py (apres python build.py)"""
import asyncio, functools, hashlib, http.server, json, os, shutil, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from portes_createur import Handler
from asseoir import Page, region
from avatars_partages import CORPS

ETAT = """(() => { const v = window.__v, A = v.monAvatar; return { v: [...document.querySelectorAll('#visAvRow button')].filter(b => b.style.display !== 'none').map(b => b.id), choix: [...document.querySelectorAll('#visAvRow button')].filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.id),
  noms: [...document.querySelectorAll('#visAvRow button[id^=visAvR_] span')].map(s => s.textContent), A: A && { id: A.fichier.id, humain: A.info.humain, fait: A.fait, haut: A.info.haut, tris: A.info.tris, h: A.boite.max.y - A.boite.min.y } }; })()"""
COMPTE = "const J0 = JSON.parse; window.__av = 0; JSON.parse = (t, f) => { const o = J0(t, f); if (o && o.t === 'avdata') window.__av++; return o; };"


async def main():
    from playwright.async_api import async_playwright
    print("--- 1. fichiers"); d = DIST / "avatars"; J = json.loads((d / "avatars.json").read_text(encoding="utf-8"))["avatars"]
    rapport([e["id"] for e in J] == ["woman", "man", "fox"] and all(hashlib.sha1((d / e["file"]).read_bytes()).hexdigest()[:16] == e["hash"] and (d / e["image"]).is_file() and len(e["names"]) == 5 for e in J), "avatars.json : fichiers presents, empreintes justes", J)
    rapport(all((d / e["file"]).stat().st_size < 1000000 for e in J), "moins de 1 Mo chacun")
    print("--- 2. page"); site = tmp / "site_pr"; site.mkdir(); region(site / "reg.glb"); pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("
    html(site / "reg.glb", "--shared-shell", site / "index.html", "-o", site / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "avr"); t = (site / "index.html").read_text(encoding="utf-8"); (site / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{srv.server_address[1]}/index.html?region=reg"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def ouvre():
            v = Page(); await v.ouvrir(br, url, False); await v.pg.add_init_script(COMPTE); await v.pg.reload(); await v.pg.wait_for_function("window.__v && window.__v.getPresence().state === 'online' && window.__v.scene.getObjectByName('Chaise')", timeout=60000); await v.devant("Chaise", 3); return v
        async def attend(v, f, s=20):
            for _ in range(int(s * 5)):
                r = await v.ev(CORPS)
                if f(r):
                    break
                await v.pg.wait_for_timeout(200)
            return r
        try:
            v = await ouvre(); e = await v.ev(ETAT); rapport(e["v"] == ["visAvT0", "visAvT1", "visAvT2", "visAvT3"], "site sans dossier avatars : quatre formes", e["v"]); await v.pg.close()
            shutil.copytree(d, site / "avatars"); v, b = await ouvre(), await ouvre(); await v.pg.wait_for_function("document.getElementById('visAvR_man')", timeout=10000); e = await v.ev(ETAT)
            rapport(e["v"] == ["visAvT0", "visAvT1", "visAvT2", "visAvT3", "visAvR_man"] and e["noms"] == ["femme", "homme", "renard"] and e["choix"] == ["visAvT0"], "variante masculine : l'homme seul, nomme dans la langue de la page", e)
            SEXE = "k => { const s = document.getElementById('visAvSex'); s.value = k; s.dispatchEvent(new Event('change')); }"
            await v.ev(SEXE, "1"); e = await v.ev(ETAT); rapport(e["v"][4:] == ["visAvR_woman"], "1.16.73 : variante feminine : la femme seule", e["v"])
            for i in ("woman", "man"):
                await v.ev("i => document.getElementById('visAvR_' + i).click()", i); await v.pg.wait_for_function("i => window.__v.monAvatar && window.__v.monAvatar.fichier.id === i", arg=i, timeout=20000); e = await v.ev(ETAT); A = e["A"]
                rapport(e["choix"] == ["visAvR_" + i] and A["humain"] and A["fait"]["walk"] and A["fait"]["run"] and abs(A["h"] - 1.75) < 0.02 and A["tris"] < 40000, i + " : en place, 1,75 m, marche et course du fichier", e)
            await v.ev(SEXE, "1"); await v.pg.wait_for_function("window.__v.monAvatar.fichier.id === 'woman'", timeout=20000); rapport((await v.ev(ETAT))["choix"] == ["visAvR_woman"], "changer de variante passe de l'homme a la femme")
            await v.ev(SEXE, "2"); await v.pg.wait_for_function("window.__v.monAvatar.fichier.id === 'fox'", timeout=20000); e = await v.ev(ETAT); rapport(e["v"][4:] == ["visAvR_fox"] and e["choix"] == ["visAvR_fox"] and not e["A"]["humain"] and e["A"]["fait"]["walk"] and e["A"]["fait"]["idle"] and await v.ev("window.__v.myCm") == 70, "1.16.74 : variante « autre » : le renard, anime, a 70 cm", e)
            await v.ev(SEXE, "0"); await v.pg.wait_for_function("window.__v.monAvatar.fichier.id === 'man'", timeout=20000); rapport((await v.ev(ETAT))["choix"] == ["visAvR_man"], "et inversement")
            if os.environ.get("AVATAR_PNG"):
                await v.ev("window.__v.setView('tps'); document.getElementById('visAvRow').scrollIntoView()"); await v.pg.wait_for_timeout(500); await v.pg.screenshot(path=os.environ["AVATAR_PNG"])
            r = await attend(b, lambda r: r and r[0]["glb"]); rapport(r and r[0]["glb"] and await b.ev("window.__av") == 0, "l'autre visiteur le voit, fichier pris sur le site", (r, await b.ev("window.__av")))
            await v.pg.reload(); await v.pg.wait_for_function("window.__v && window.__v.monAvatar && window.__v.monAvatar.fichier.id === 'man'", timeout=60000); rapport(True, "garde apres rechargement")
            await v.ev("document.getElementById('visAvT1').click()"); await v.pg.wait_for_timeout(500); e = await v.ev(ETAT); rapport(e["A"] is None and e["choix"] == ["visAvT1"], "retour a une forme simple", e); await b.pg.close()
            j = json.loads((site / "avatars" / "avatars.json").read_text(encoding="utf-8")); j["avatars"][0]["hash"] = "0" * 16; j["avatars"].append({"id": "perdu", "file": "perdu.glb", "names": {"en": "lost"}}); j["avatars"].append({"id": "../x", "file": "../x.glb"}); (site / "avatars" / "avatars.json").write_text(json.dumps(j), encoding="utf-8")
            await v.pg.close(); v, b = await ouvre(), await ouvre(); await v.pg.wait_for_function("document.getElementById('visAvR_perdu')", timeout=10000); e = await v.ev(ETAT); rapport(e["noms"] == ["femme", "homme", "renard", "lost"], "avatar ajoute par le createur du site ; nom de fichier interdit ignore", e["noms"])
            await v.ev("document.getElementById('visAvR_woman').click()"); r = await attend(b, lambda r: r and r[0]["glb"]); rapport(r and r[0]["glb"] and await b.ev("window.__av") > 0, "empreinte fausse : l'autre visiteur passe par le serveur", (r, await b.ev("window.__av")))
            await v.ev("document.getElementById('visAvR_perdu').click()"); await v.pg.wait_for_timeout(1500); e = await v.ev(ETAT); rapport(e["choix"] == ["visAvT0"] and e["A"] is None, "fichier absent : retour a la forme simple", e)
            faux = [x for x in v.o.errs + b.o.errs if "404" not in x]; rapport(not faux, "aucune erreur de page", faux[:3])
        finally:
            await br.close(); pres.kill(); srv.shutdown()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
