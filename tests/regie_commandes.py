#!/usr/bin/env python3
"""Tests 1.15.45 : tools/regie.py en mode commandes (memes ordres que la fenetre DJ), avec le vrai presence_server.py.

Verifie :
1.  analyse : --dry-run comprend les commandes (et leurs synonymes) ; une ligne fausse est refusee (code 2, numero de ligne) avant toute connexion ; --cmd avec --dir refuse ;
2.  --cmd : projecteur eteint puis allume, radio coupee puis remise, attente (perm) lancee puis arretee, vus par un spectateur du salon ;
3.  scenario : fichier avec commentaires et wait, execute dans l'ordre ; ligne en erreur : arret et code 1 ;
4.  mauvaise cle : code 1, " cle du salon refusee " ; la cle n'est jamais ecrite dans la sortie ;
5.  mute : sans orateur ni DJ, erreur claire ; avec un DJ designe, les micros sont coupes puis rendus ;
6.  --interactif : commandes tapees, une erreur n'arrete pas, quit.
7.  1.15.70 : light @GROUPE (groupes lus dans --zones, cle group) et light Z1,Z2 : un seul ordre, chaque projecteur vu eteint puis allume par le salon ;
    --dry-run montre les projecteurs du groupe ; groupe inconnu, @GROUPE sans --zones, groupe pour une radio : code 2 avant toute connexion ; --zones sans commande refuse.
Prerequis : pip install websockets ; python build.py avant. Lancer : python tests/regie_commandes.py
"""
import asyncio, hashlib, json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import websockets

SALON, CLE, MAUVAISE, SEL = "regcmd", "ABCD-EFGH-JKMN", "AAAA-AAAA-AAAA", "sel-regcmd"
OUTIL = ROOT / "tools" / "regie.py"
cles = tmp / "cles_regcmd.json"
cles.write_text(json.dumps({"rooms": {SALON: {"salt": SEL, "hash": hashlib.sha256((SEL + CLE.replace("-", "")).encode()).hexdigest(), "added": 0}}}), encoding="utf-8")


def regie(args, entree=None, cle=CLE):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", WEB3D_KEY=cle)
    return subprocess.run([sys.executable, str(OUTIL), *[str(a) for a in args]], input=entree, capture_output=True, text=True, encoding="utf-8", env=env, timeout=90)


async def spectateur(port, nom, uid, designe=False):
    ws = await websockets.connect(f"ws://127.0.0.1:{port}")
    await ws.send(json.dumps({"t": "hello", "room": SALON, "name": nom, "uid": uid * 24, "spectator": not designe}))
    while json.loads(await asyncio.wait_for(ws.recv(), 5)).get("t") != "welcome":
        pass
    return ws


async def collecte(ws, duree, sortie):
    fin = time.monotonic() + duree
    while time.monotonic() < fin:
        try:
            sortie.append(json.loads(await asyncio.wait_for(ws.recv(), max(0.05, fin - time.monotonic()))))
        except asyncio.TimeoutError:
            break


async def main():
    ps, port = lancer_presence("--visits-keys", str(cles), "--lang", "fr", "--max-per-ip", "50")
    S = ["--server", f"ws://127.0.0.1:{port}", "--room", SALON]
    # 1. analyse
    r = regie(S + ["--dry-run", "--cmd", "light projo1 eteindre", "--cmd", "radio console couper", "--cmd", "video ecran lancer", "--cmd", "attente scene arreter", "--cmd", "live scene reprendre", "--cmd", "mute couper", "--cmd", "wait 2"])
    rapport(r.returncode == 0 and "7 ligne(s)" in r.stdout, "analyse : 7 commandes et synonymes compris, aucune connexion", r.stdout + r.stderr)
    r = regie(S + ["--dry-run", "--cmd", "light projo1 on", "--cmd", "danse X"])
    rapport(r.returncode == 2 and "ligne 2" in r.stdout, "commande inconnue : code 2, ligne 2", r.stdout)
    r = regie(S + ["--cmd", "light projo1 on", "--dir", str(tmp)])
    rapport(r.returncode == 2, "--cmd avec --dir refuse", r.stdout)
    # 2. --cmd vu par un spectateur
    spec = await spectateur(port, "Spec", "s"); vus = []
    t = asyncio.create_task(collecte(spec, 6, vus))
    r = await asyncio.to_thread(regie, S + ["--cmd", "light projo1 off", "--cmd", "light projo1 on", "--cmd", "radio console off", "--cmd", "radio console on", "--cmd", "perm ecran start", "--cmd", "perm ecran stop"])
    await t
    rapport(r.returncode == 0 and r.stdout.count("[ok]") == 6, "--cmd : 6 commandes executees", r.stdout + r.stderr)
    lt = [m.get("off") for m in vus if m.get("t") == "light"]
    rc = [m.get("off") for m in vus if m.get("t") == "radiocut"]
    pm = [bool(m.get("off")) for m in vus if m.get("t") == "sync" and m.get("zone") == "ecran" and m.get("list") == "perm"]
    rapport(lt == [True, False], "le salon voit le projecteur eteint puis allume", lt)
    rapport(rc == [True, False], "le salon voit la radio coupee puis remise", rc)
    rapport(pm == [False, True], "le salon voit la liste de l'ecran lancee puis arretee", pm)
    # 3. scenario
    sc = tmp / "scenario.txt"
    sc.write_text("# debut\nlight projo2 off   # coupe\nwait 0.5\n\nlight projo2 on\n", encoding="utf-8")
    vus = []; t = asyncio.create_task(collecte(spec, 5, vus))
    r = await asyncio.to_thread(regie, S + ["--scenario", sc]); await t
    rapport(r.returncode == 0 and [m.get("off") for m in vus if m.get("t") == "light" and m.get("zone") == "projo2"] == [True, False], "scenario : commentaires, wait, ordre respecte", r.stdout + r.stderr)
    sc.write_text("light projo2 off\nmute on\nlight projo2 on\n", encoding="utf-8")
    r = regie(S + ["--scenario", sc])
    rapport(r.returncode == 1 and "ligne 2" in r.stdout and r.stdout.count("[ok]") == 1, "scenario : la ligne 2 (mute sans orateur ni DJ) arrete tout, code 1", r.stdout)
    # 4. mauvaise cle
    r = regie(S + ["--cmd", "light projo1 off"], cle=MAUVAISE)
    rapport(r.returncode == 1 and "cle du salon refusee" in r.stdout and MAUVAISE not in r.stdout + r.stderr, "mauvaise cle : refusee, jamais ecrite", r.stdout)
    # 5. mute
    r = regie(S + ["--cmd", "mute on"])
    rapport(r.returncode == 1 and "ni orateur ni DJ" in r.stdout, "mute sans orateur ni DJ : erreur claire", r.stdout)
    dj = await spectateur(port, "DJ", "d", designe=True); mv = []
    await dj.send(json.dumps({"t": "dj", "key": CLE}))
    await asyncio.sleep(0.5)
    t = asyncio.create_task(collecte(dj, 4, mv))
    r = await asyncio.to_thread(regie, S + ["--cmd", "mute on", "--cmd", "mute off"]); await t
    rapport(r.returncode == 0 and [bool(m.get("mute")) for m in mv if m.get("t") == "speaker"][-2:] == [True, False], "mute avec un DJ : micros coupes puis rendus", (r.stdout, mv[-4:]))
    # 6. interactif
    vus = []; t = asyncio.create_task(collecte(spec, 5, vus))
    r = await asyncio.to_thread(regie, S + ["--interactif"], "help\nn'importe quoi\nlight projo3 off\nlight projo3 on\nquit\n"); await t
    rapport(r.returncode == 0 and "[ERREUR]" in r.stdout and r.stdout.count("[ok]") == 2 and [m.get("off") for m in vus if m.get("t") == "light" and m.get("zone") == "projo3"] == [True, False], "interactif : une erreur n'arrete pas, deux commandes passent, quit", r.stdout)
    # 7. groupes de projecteurs (1.15.70)
    zf = tmp / "region.zones.json"
    zf.write_text(json.dumps([{"id": "face", "light": True, "x": 0, "y": 9, "z": 0, "group": "scene"}, {"id": "solo", "light": True, "x": 0, "y": 9, "z": 0},
                              {"id": "jardin", "light": True, "x": 0, "y": 9, "z": 0, "group": "Scene"}, {"id": "cour", "light": True, "x": 0, "y": 9, "z": 0, "group": "scene"},
                              {"id": "lien", "link": "https://exemple.org", "x": 0, "y": 0, "z": 0, "group": "scene"}]), encoding="utf-8")
    r = regie(S + ["--zones", zf, "--dry-run", "--cmd", "light @scene off", "--cmd", "light a,b,a on"])
    rapport(r.returncode == 0 and "face, jardin, cour" in r.stdout and "a, b" in r.stdout, "dry-run : le groupe donne face, jardin, cour (pas le lien) ; a,b,a donne a, b", r.stdout)
    r = regie(S + ["--zones", zf, "--dry-run", "--cmd", "light @salle off"])
    rapport(r.returncode == 2 and "groupe inconnu" in r.stdout and "scene" in r.stdout, "groupe inconnu : code 2, les groupes connus sont cites", r.stdout)
    r = regie(S + ["--dry-run", "--cmd", "light @scene off"])
    rapport(r.returncode == 2 and "--zones" in r.stdout, "@GROUPE sans --zones : code 2", r.stdout)
    r = regie(S + ["--zones", zf, "--dry-run", "--cmd", "radio @scene off"])
    rapport(r.returncode == 2 and "une seule zone" in r.stdout, "groupe pour une radio : code 2", r.stdout)
    r = regie(S + ["--zones", zf, "--zone", "scene", "--dir", tmp, "--publish", tmp, "--url-base", "https://exemple.org/x"])
    rapport(r.returncode == 2 and "--zones" in r.stdout, "--zones sans commande : refuse", r.stdout)
    vus = []; t = asyncio.create_task(collecte(spec, 6, vus))
    r = await asyncio.to_thread(regie, S + ["--zones", zf, "--cmd", "light @scene off", "--cmd", "light @scene on", "--cmd", "light solo,face off", "--cmd", "light solo,face on"]); await t
    par = {z: [m.get("off") for m in vus if m.get("t") == "light" and m.get("zone") == z] for z in ("face", "jardin", "cour", "solo")}
    rapport(r.returncode == 0 and r.stdout.count("[ok]") == 4, "groupe et liste : 4 ordres executes", r.stdout + r.stderr)
    rapport(par == {"face": [True, False, True, False], "jardin": [True, False], "cour": [True, False], "solo": [True, False]}, "le salon voit chaque projecteur du groupe et de la liste eteint puis allume", par)
    await spec.close(); await dj.close()
    ps.kill()


asyncio.run(main())
sys.exit(1 if h37.bad else 0)
