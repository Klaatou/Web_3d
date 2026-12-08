#!/usr/bin/env python3
"""Tests 1.15.52 : fenetre Voix sans voix (page pas en promenade) : champ de cle pour le createur.
1. zone projecteur, pas de cle : la fenetre Voix dit que la voix manque ET offre le champ de cle ; le bouton DJ est cache ;
2. cle saisie (evenement change) : le bouton DJ apparait, la cle est memorisee pour le salon ;
3. cle deja memorisee (page rechargee) : le champ n'est plus offert d'office dans la fenetre Voix ;
4. sens inverse : aucune zone live, projecteur ni radio : le bouton Voix reste cache, donc aucun champ.
Non teste : Windows, Edge. Lancer : python tests/voix_cle_http.py (apres python build.py)"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *

SALON, CLE = "vx", "ABCD-EFGH-JKMN"
WIN = "[...document.querySelectorAll('.vcWin')].find(x => !x.hidden)"
CHAMPS = "(() => { const w = %s; return w ? w.querySelectorAll('input.vcKey').length : -1; })()" % WIN
TXT = "(() => { const w = %s; return w ? w.querySelector('.vcBody').innerText : ''; })()" % WIN
DJB = "(() => { const b = document.getElementById('djBtn'); return !!b && !b.hidden; })()"
VOIXB = "(() => { const b = document.getElementById('voiceBtn'); return !!b && !b.hidden; })()"


def page(site, nom, zones):
    (tmp / (nom + ".json")).write_text(json.dumps(zones), encoding="utf-8")
    html(site / "sol.glb", "-o", site / (nom + ".html"), "--zones", tmp / (nom + ".json"), "--no-sea", "--presence-url", "ws://127.0.0.1:9", "--room", SALON)


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); sol_glb(site / "sol.glb")
    spawn = {"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 40, "yaw": 0.0}
    page(site, "p", [{"id": "projo1", "label": "projo1", "light": True, "x": 0, "y": 20, "z": 0, "aim": [0, 15, 5]}, spawn])
    page(site, "q", [spawn])
    proc, web = serveur(site)
    try:
        async with async_playwright() as p:
            kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
            try:
                print("--- sans cle : le champ est offert")
                o = await Onglet(br).ouvrir(f"http://127.0.0.1:{web}/p.html", init=None, viewer=False)
                await o.pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
                await o.pg.wait_for_function(VOIXB, timeout=20000)
                rapport(not await o.ev(DJB), "bouton DJ cache sans cle")
                await o.ev("document.getElementById('voiceBtn').click()"); await o.pg.wait_for_timeout(600)
                txt = await o.ev(TXT)
                rapport("pas disponible" in txt, "la fenetre Voix dit que la voix manque", txt[:100])
                rapport(await o.ev(CHAMPS) == 1, "un champ de cle dans la fenetre Voix", await o.ev(CHAMPS))
                print("--- cle saisie : bouton DJ")
                await o.ev("(() => { const k = document.querySelector('.vcWin:not([hidden]) input.vcKey'); k.value = %s; k.dispatchEvent(new Event('change', { bubbles: true })); })()" % json.dumps(CLE))
                await o.pg.wait_for_timeout(1500)
                rapport(await o.ev(DJB), "bouton DJ visible apres la saisie de la cle")
                rapport(await o.ev("localStorage.getItem('glb2html_visits_%s')" % SALON) == CLE, "cle memorisee pour le salon")
                print("--- page rechargee, cle memorisee : plus de champ d'office")
                await o.pg.reload()
                await o.pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
                await o.pg.wait_for_function(VOIXB, timeout=20000)
                await o.ev("document.getElementById('voiceBtn').click()"); await o.pg.wait_for_timeout(600)
                rapport(await o.ev(CHAMPS) == 0, "champ non offert d'office quand la cle est memorisee", await o.ev(CHAMPS))
                rapport(await o.ev(DJB), "bouton DJ visible des le rechargement")
                rapport(not o.errs, "aucune erreur de page", o.errs[:3])
                await o.ctx.close()
                print("--- sens inverse : aucune zone DJ, projecteur ni radio")
                o2 = await Onglet(br).ouvrir(f"http://127.0.0.1:{web}/q.html", init=None, viewer=False)
                await o2.pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
                await o2.pg.wait_for_timeout(2500)
                rapport(not await o2.ev(VOIXB), "bouton Voix cache sans zone DJ : donc aucun champ")
                rapport(not o2.errs, "aucune erreur de page", o2.errs[:3])
            finally:
                await br.close()
    finally:
        proc.kill()
    print("RESULTAT :", "tout est OK" if not resultat() else f"{resultat()} ECHEC(S)")
    sys.exit(1 if resultat() else 0)


asyncio.run(main())
