#!/usr/bin/env python3
"""Test 1.15.280 : la fenetre Réglages se deplace par sa barre de titre, comme les autres.

Titre et croix ; glisser ; place gardee apres un rechargement ; toujours atteignable dans un petit ecran ; les reglages fins du rendu leger la suivent sans la couvrir ;
double-clic : retour sous son bouton ; « Disposition d'origine » aussi ; les cases marchent apres un deplacement. Non teste : Windows, Edge, vrai ecran tactile.
Prerequis : python build.py ; pip install playwright. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/reglages_fenetre.py
"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import html, rapport, resultat, serveur, sol_glb, tmp

R = "id => { const r = document.getElementById(id).getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map(Math.round); }"


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); sol_glb(site / "P.glb"); html(site / "P.glb", "-o", site / "p.html", "--modular", "--no-sea")
    http, port = serveur(site)
    async with async_playwright() as p:
        kw = dict(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        if os.environ.get("CHROMIUM"):
            kw["executable_path"] = os.environ["CHROMIUM"]
        br = await p.chromium.launch(**kw); ctx = await br.new_context(locale="fr-FR", viewport={"width": 1100, "height": 760}); pg = await ctx.new_page()
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))

        async def ouvrir():
            await pg.goto(f"http://127.0.0.1:{port}/p.html"); await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
            await pg.click("#optsBtn"); await pg.wait_for_timeout(200)

        async def glisser(dx, dy):
            a = await pg.evaluate(R, "optsHead"); x, y = a[0] + 40, a[1] + 10
            await pg.mouse.move(x, y); await pg.mouse.down(); await pg.mouse.move(x + dx, y + dy, steps=6); await pg.mouse.up(); await pg.wait_for_timeout(200)

        await ouvrir()
        d0 = await pg.evaluate(R, "optsPanel"); b0 = await pg.evaluate(R, "optsBtn")
        rapport("Réglages" in await pg.inner_text("#optsHead") and d0[1] >= b0[3], "titre « Réglages », sous son bouton au depart", (d0, b0))
        await glisser(-500, 120); d1 = await pg.evaluate(R, "optsPanel")
        rapport(abs(d1[0] - d0[0] + 500) <= 2 and abs(d1[1] - d0[1] - 120) <= 2 and d1[3] <= 760, "glisser le titre : la fenetre suit et tient dans l'ecran", (d0, d1))
        await pg.click("#lightFineBtn"); await pg.wait_for_timeout(200); l = await pg.evaluate(R, "lightPanel"); c = await pg.evaluate(R, "optsPanel")
        rapport((l[2] <= c[0] or l[0] >= c[2]) and l[0] >= 0 and l[2] <= 1100, "reglages fins : a cote de la fenetre, sans la couvrir", (l, c))
        await glisser(-60, -40); l2 = await pg.evaluate(R, "lightPanel"); c2 = await pg.evaluate(R, "optsPanel")
        rapport((l2[2] <= c2[0] or l2[0] >= c2[2]) and l2 != l, "reglages fins : suivent la fenetre", (l2, c2))
        await pg.evaluate("document.getElementById('lightClose').click()")
        await pg.click("#optQual"); await pg.wait_for_timeout(100)
        rapport(await pg.evaluate("document.getElementById('qual').hidden") is True, "une case marche apres le deplacement")
        await pg.click("#optsClose"); rapport(await pg.evaluate("document.getElementById('optsPanel').hidden") is True, "croix : ferme")
        await ouvrir(); d3 = await pg.evaluate(R, "optsPanel")
        rapport(abs(d3[0] - c2[0]) <= 2 and abs(d3[1] - c2[1]) <= 2, "place gardee apres un rechargement", (c2, d3))
        await pg.set_viewport_size({"width": 420, "height": 300}); await pg.wait_for_timeout(300); d4 = await pg.evaluate(R, "optsHead")
        rapport(d4[0] >= 0 and d4[2] <= 421 and d4[1] >= 0 and d4[3] <= 300, "petit ecran : titre atteignable", d4)
        await pg.set_viewport_size({"width": 1100, "height": 760}); await pg.wait_for_timeout(300); d5 = await pg.evaluate(R, "optsPanel")
        rapport(abs(d5[0] - c2[0]) <= 2, "grand ecran : revient a sa place", d5)
        await pg.dblclick("#optsHead", position={"x": 40, "y": 10}); await pg.wait_for_timeout(200); d6 = await pg.evaluate(R, "optsPanel")
        rapport(abs(d6[2] - d0[2]) <= 2 and d6[1] >= b0[3] and await pg.evaluate("localStorage.getItem('glb2html_optsPos')") is None, "double-clic : retour sous son bouton", (d6, d0))
        await glisser(-300, 60); await pg.evaluate("document.getElementById('layReset').click()"); await pg.wait_for_timeout(200); d7 = await pg.evaluate(R, "optsPanel")
        rapport(abs(d7[2] - d0[2]) <= 2 and await pg.evaluate("localStorage.getItem('glb2html_optsPos')") is None, "disposition d'origine : retour sous son bouton", d7)
        if os.environ.get("PHOTO"):
            await glisser(-400, 80); await pg.screenshot(path=os.environ["PHOTO"])
        rapport(not errs, "aucune erreur JavaScript", errs)
        await br.close()


asyncio.run(main())
sys.exit(1 if resultat() else 0)
