#!/usr/bin/env python3
"""Test 1.15.286 : fenetre Réglages en zones encadrees, avec bulles, taille reglable et remise des fenetres comme au premier lancement (Chromium sans tete).

Zones dans l'ordre, chaque ligne de reglage a sa bulle « ? » avec un texte dans les cinq langues ; bulle au survol, dans l'ecran, sans toucher a la case ; au doigt aussi ;
une zone sans rien a montrer est cachee ; case de la ligne d'etat, gardee ; coin tire : taille et place gardees, une colonne et ascenseur ; double-clic sur le titre ou
« Tout comme au premier lancement » : tout revient, fenetres fermees rouvertes. Non teste : Windows, Edge, vrai ecran tactile.
Prerequis : python build.py ; pip install playwright websockets. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/reglages_zones.py
"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

R = "(id => { const r = document.getElementById(id).getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map(Math.round); })"
ZONES = "[...document.querySelectorAll('#optsZones > .oz')].filter(z => !z.hidden).map(z => z.id)"


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); sol_glb(site / "P.glb"); proc, pp = lancer_presence()
    html(site / "P.glb", "-o", site / "p.html", "--modular", "--presence-url", f"ws://127.0.0.1:{pp}"); http, port = serveur(site)
    async with async_playwright() as p:
        kw = dict(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        if os.environ.get("CHROMIUM"): kw["executable_path"] = os.environ["CHROMIUM"]
        br = await p.chromium.launch(**kw); errs = []

        async def ouvrir(ctx=None, pg=None, **k):
            if not pg:
                ctx = ctx or await br.new_context(**{"locale": "fr-FR", "viewport": {"width": 1500, "height": 900}, **k}); pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(f"http://127.0.0.1:{port}/p.html"); await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000); await pg.wait_for_timeout(500)
            await pg.evaluate("document.getElementById('aboutClose') && document.getElementById('aboutClose').click(); document.getElementById('optsPanel').hidden && document.getElementById('optsBtn').click()"); await pg.wait_for_timeout(400); return pg
        try:
            pg = await ouvrir(); ev = pg.evaluate
            z = await ev(ZONES)
            rapport(z == ["oz_qual", "oz_view", "oz_sea", "oz_snd", "oz_av", "oz_chat", "oz_cmd", "laySec"], "zones dans l'ordre ; « Scripts et objets OpenSim » cachee, la region n'en a pas", z)
            l = await ev("[...document.querySelectorAll('#oz_view > label')].map(l => l.querySelector('input').id)")
            rapport(l[:3] == ["visCompass", "visPad", "visState"], "affichages : boussole, fleches et ligne d'etat ensemble", l)
            for loc in ("fr-FR", "en-US", "de-DE", "es-ES", "it-IT"):
                q = pg if loc == "fr-FR" else await ouvrir(locale=loc)
                m = await q.evaluate("[...document.querySelectorAll('#optsZones label, #optsZones .lrow')].filter(l => !l.closest('.lrow') || l.className === 'lrow').filter(l => { const b = l.querySelector('.tipq'); return !b || !b.dataset.t || /^page\\./.test(b.dataset.t); }).map(l => l.textContent)")
                t = await q.evaluate("[...document.querySelectorAll('#optsZones .ozT, #optsZones .ozS')].map(x => x.textContent).filter(x => !x || /^page\\./.test(x))")
                rapport(not m and not t, f"{loc} : une bulle a chaque ligne, titres traduits", (m, t))
                if q is not pg: await q.context.close()
            a = await ev("document.getElementById('visNight').checked"); b = pg.locator("#visNight ~ .tipq"); await b.hover(); await pg.wait_for_timeout(150)
            r = await ev(R + "('optTip')"); t = await ev("[document.getElementById('optTip').hidden, document.getElementById('optTip').textContent]")
            rapport(t[0] is False and "nuit" in t[1] and r[0] >= 0 and r[1] >= 0 and r[2] <= 1500 and r[3] <= 900, "bulle au survol, dans l'ecran", (t, r))
            await b.click(); rapport(await ev("document.getElementById('visNight').checked") == a, "cliquer la bulle ne change pas la case")
            await pg.mouse.move(300, 300); await pg.wait_for_timeout(150); rapport(await ev("document.getElementById('optTip').hidden"), "la bulle se ferme en partant")
            vu = "getComputedStyle(document.getElementById('statusLine')).display !== 'none'"
            v = [await ev(vu)]; await pg.click("#visState"); v.append(await ev(vu)); await ouvrir(pg=pg); v.append(await ev(vu)); await pg.click("#visState"); v.append(await ev(vu))
            rapport(v == [True, False, False, True], "ligne d'etat : cachee, toujours apres un rechargement, remise", v)

            d0 = await ev(R + "('optsPanel')"); x, y = d0[2] - 5, d0[3] - 5
            await pg.mouse.move(x, y); await pg.mouse.down(); await pg.mouse.move(x - 200, y - 200, steps=4); await pg.mouse.move(x - 480, y - 350, steps=4); await pg.mouse.up(); await pg.wait_for_timeout(300)
            d1 = await ev(R + "('optsPanel')"); c = await ev("[getComputedStyle(document.getElementById('optsZones')).columnCount, new Set([...document.querySelectorAll('#optsZones > .oz')].filter(z => !z.hidden).map(z => Math.round(z.getBoundingClientRect().left))).size, document.getElementById('optsPanel').scrollHeight > document.getElementById('optsPanel').clientHeight]")
            rapport(abs(d1[0] - d0[0]) <= 1 and abs(d1[1] - d0[1]) <= 1 and abs(d1[2] - d0[2] + 480) <= 4 and abs(d1[3] - d0[3] + 350) <= 4, "coin tire : la fenetre retrecit, son coin en haut a gauche ne bouge pas", (d0, d1))
            rapport(c[1] == 1 and c[2], "fenetre etroite : une colonne, ascenseur", c)
            x, y = d1[2] - 5, d1[3] - 5; await pg.mouse.move(x, y); await pg.mouse.down(); await pg.mouse.move(x + 60, y - 60, steps=5); await pg.mouse.up(); await pg.wait_for_timeout(300); d2 = await ev(R + "('optsPanel')")
            rapport(abs(d2[2] - d1[2] - 60) <= 4 and abs(d2[3] - d1[3] + 60) <= 4, "deuxieme tirage : suit aussi", (d1, d2))
            await ouvrir(pg=pg); d3 = await ev(R + "('optsPanel')"); rapport(d3 == d2, "taille et place gardees apres un rechargement", (d2, d3))
            await pg.dblclick("#optsHead", position={"x": 40, "y": 10}); await pg.wait_for_timeout(300); d4 = await ev(R + "('optsPanel')"); rapport(d4 == d0, "double-clic sur le titre : place et taille d'origine", (d0, d4))

            E = "({ aide: !document.getElementById('walkHint').hidden, info: !document.getElementById('stateInfo').hidden, qual: !document.getElementById('qual').hidden && !document.getElementById('qualPanel').hidden, bous: document.getElementById('visCompass').checked, etat: document.getElementById('visState').checked, fl: document.getElementById('visPad').checked })"
            e0 = await ev(E)
            await ev("['visCompass', 'visState', 'visPad', 'optQual', 'aboutOpt'].forEach(i => { const c = document.getElementById(i); if (c && c.checked) c.click(); })"); 
            for k, i in (("h", "walkHint"), ("i", "stateInfo")):
                for _ in range(4):
                    if not await ev(f"document.getElementById('{i}').hidden"): await pg.keyboard.press(k); await pg.wait_for_timeout(100)
            e1 = await ev(E); await pg.click("#layReset"); await pg.wait_for_timeout(500); e2 = await ev(E)
            rapport(all(e0.values()) and not any(e1.values()) and e2 == e0, "« Tout comme au premier lancement » : fenetres et cartouches fermes rouverts", (e0, e1, e2))
            await ouvrir(pg=pg); rapport(await ev(E) == e0, "toujours ouverts apres un rechargement", await ev(E))

            t = await ouvrir(viewport={"width": 390, "height": 760}, has_touch=True, is_mobile=True)
            b = t.locator("#visCompass ~ .tipq"); await b.scroll_into_view_if_needed(); await b.tap(); await t.wait_for_timeout(200)
            r = await t.evaluate(R + "('optTip')"); o = await t.evaluate(R + "('optsPanel')"); s = await t.evaluate("[document.getElementById('optTip').hidden, document.getElementById('visCompass').checked]")
            rapport(s == [False, True] and r[0] >= 0 and r[2] <= 390 and r[3] <= 760 and o[0] >= 0 and o[2] <= 390, "telephone : fenetre et bulle dans l'ecran, au doigt", (s, r, o))
            rapport(not errs, "aucune erreur de page", errs[:3])
        finally:
            await br.close(); http.kill(); proc.kill()


asyncio.run(main())
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})"))
sys.exit(1 if h37.bad else 0)
