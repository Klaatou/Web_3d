#!/usr/bin/env python3
"""Test 1.15.207 : les boutons de la page suivent l'entree et la sortie de la promenade.

Regression de la 1.15.195 : le bloc de la liste « Effaces (n) » reprenait `viewer.onWalk` pour l'envelopper, mais `onWalk` n'avait pas de lecteur :
le gestionnaire principal de la page (boutons Recentrer, Voler, Capturer la souris, Importer GLB, Exporter, aide) etait ecrase et plus jamais appele.

Verifie, sur une region dont NOM.config.json a Creator: true, puis sur une region sans Creator : en promenade, « Recentrer la vue » est cache,
« Capturer la souris » est affiche, « Importer GLB » est affiche (1.15.280 : pour tous ; avec noImport: true ou noEdit: true, pour le createur seulement) ; de retour en vue globale, « Recentrer la vue » est affiche (sauf si le pave de fleches est affiche, son centre le remplace) et
les deux autres sont caches ; « Recentrer la vue » ramene la camera au cadrage d'ouverture ; aucune erreur JavaScript.

Prerequis : pip install playwright ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM.
Lancer : python tests/boutons_promenade.py
"""
import asyncio, json, os, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import DIST, html, rapport, resultat, serveur, sol_glb, tmp

errs = []
src = tmp / "src"; src.mkdir()
sol_glb(src / "Pulse.glb")


def fabriquer(nom, creator, **plus):
    site = tmp / nom; (site / "Pulse").mkdir(parents=True)
    html(src / "Pulse.glb", "-o", site / "Pulse" / "Pulse.html", "--shared-shell", site / "index.html", "--no-sea")
    if creator or plus:
        p = site / "Pulse" / "Pulse.config.json"
        c = json.loads(p.read_text(encoding="utf-8")); c.update(plus)
        if creator:
            c["Creator"] = True
        p.write_text(json.dumps(c, indent=1), encoding="utf-8")
    return site


ETAT = "(() => { const h = id => document.getElementById(id).hidden; return { centre: h('centerBtn'), capture: h('grabBtn'), importer: h('importGLBBtn'), promenade: h('walkBtn'), pave: document.getElementById('padBtn').getAttribute('aria-pressed') === 'true' }; })()"


async def essai(br, site, creator, importer=True):
    http, port = serveur(site)
    try:
        ctx = await br.new_context(locale="fr-FR", viewport={"width": 900, "height": 650}); pg = await ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{port}/index.html?region=Pulse/Pulse")
        await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
        et = ("avec Creator" if creator else "sans Creator") + ("" if importer else ", noImport")
        if creator:   # « Recentrer la vue » : revient au cadrage d'ouverture apres un deplacement de la camera
            cam0 = await pg.evaluate("window.__viewer.camPos")
            await pg.mouse.move(450, 300); await pg.mouse.down(); await pg.mouse.move(600, 380, steps=8); await pg.mouse.up(); await pg.wait_for_timeout(500)
            cam1 = await pg.evaluate("window.__viewer.camPos")
            await pg.evaluate("document.getElementById('centerBtn').click()"); await pg.wait_for_timeout(2500)
            cam2 = await pg.evaluate("window.__viewer.camPos")
            d = lambda a, b: max(abs(x - y) for x, y in zip(a, b))
            rapport(d(cam0, cam1) > 0.5 and d(cam0, cam2) < 3, "Recentrer la vue : la camera deplacee a la souris revient au cadrage d'ouverture", (cam0, cam1, cam2))
        if creator:   # 1.15.210 : point rouge « Creator » : bulle de la page au survol (invisible auparavant)
            vis = "(() => { const t = document.getElementById('creatorTip'); const r = t.getBoundingClientRect(); return { aff: getComputedStyle(t).display, w: r.width, texte: t.textContent }; })()"
            av = await pg.evaluate(vis)
            rapport(av["aff"] == "none", et + " : la bulle du point rouge est cachee sans survol", av)
            await pg.mouse.move(16, 16); await pg.wait_for_timeout(800)
            ap = await pg.evaluate(vis)
            rapport(ap["aff"] == "block" and ap["w"] > 100 and "Mode créateur actif" in ap["texte"] and "export des modifications" in ap["texte"], et + " : au survol du point rouge, la bulle explique le parametre", ap)
            await pg.mouse.move(450, 300)
        await pg.keyboard.press("p")
        await pg.wait_for_function("window.__viewer && window.__viewer.walking", timeout=30000)
        await pg.wait_for_timeout(500)
        e = await pg.evaluate(ETAT)
        rapport(e["centre"] is True and e["capture"] is False and e["promenade"] is True, et + " : en promenade, Recentrer cache, Capturer la souris affiche", e)
        rapport(e["importer"] is (not importer), et + " : en promenade, « Importer GLB » " + ("affiche" if importer else "cache"), e)
        await pg.keyboard.press("p")
        await pg.wait_for_function("window.__viewer && !window.__viewer.walking", timeout=30000)
        await pg.wait_for_timeout(500)
        e = await pg.evaluate(ETAT)
        rapport(e["centre"] is e["pave"] and e["capture"] is True and e["importer"] is True and e["promenade"] is False, et + " : retour en vue globale, Recentrer affiche (cache seulement si le pave de fleches l'est deja), boutons de promenade caches", e)
        await ctx.close()
    finally:
        http.kill()


async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        kw = dict(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        if os.environ.get("CHROMIUM"):
            kw["executable_path"] = os.environ["CHROMIUM"]
        br = await p.chromium.launch(**kw)
        await essai(br, fabriquer("avec", True), True)
        await essai(br, fabriquer("sans", False), False)
        await essai(br, fabriquer("interdit", False, noImport=True), False, False)
        await essai(br, fabriquer("ferme", False, noEdit=True), False, False)
        await essai(br, fabriquer("interdit_cr", True, noImport=True), True)
        await br.close()


asyncio.run(main())
rapport(not errs, "aucune erreur JavaScript", errs)
sys.exit(1 if resultat() else 0)
