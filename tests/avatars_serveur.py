#!/usr/bin/env python3
"""Tests 1.14.34 (serveur de presence) : type d'avatar « av » (entier 0 a 7 : type * 2 + variante).

Verifie, avec le vrai presence_server.py : le champ de « hello » (valide, invalide, absent), le message {t:'av'} diffuse aux autres,
les valeurs invalides ignorees sans bruit, la cadence (au plus un changement toutes les 0,2 s), un spectateur qui ne diffuse rien,
« welcome » et « join » (le champ n'apparait que s'il n'est pas 0), compatibilite avec un client sans le champ.

Prerequis : pip install websockets ; python build.py avant.   Lancer : python tests/avatars_serveur.py
"""
import asyncio, json, os, pathlib, socket, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from vider_tube import vider

DIST = ROOT / "dist"
bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)), flush=True)


def port_libre():
    with socket.socket() as so:
        so.bind(("127.0.0.1", 0))
        return so.getsockname()[1]


async def main():
    import websockets
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_av_"))
    port = port_libre()
    proc = subprocess.Popen([sys.executable, str(DIST / "presence_server.py"), "--host", "127.0.0.1", "--port", str(port), "--identities", ""],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=tmp)
    vider(proc)
    for _ in range(80):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
            break
        except OSError:
            time.sleep(0.1)
    url = f"ws://127.0.0.1:{port}"

    async def raw(name, uid, **extra):
        ws = await websockets.connect(url)
        h = {"t": "hello", "room": "tav", "name": name, "uid": uid * 20}
        h.update(extra)
        await ws.send(json.dumps(h))
        return ws, json.loads(await ws.recv())

    async def lire(ws, t=0.5):
        out = []
        try:
            while True:
                out.append(json.loads(await asyncio.wait_for(ws.recv(), t)))
        except Exception:
            return out

    try:
        a, ma = await raw("Ann", "a")
        rapport("av" not in ma and all("av" not in q for q in ma["peers"]), "un client sans le champ : aucun « av » dans « welcome »")
        b, mb = await raw("Ben", "b", av=5)
        rapport(any(q["name"] == "Ann" and "av" not in q for q in mb["peers"]), "welcome : Ann (quille) sans champ « av »", mb["peers"])
        evs = await lire(a)
        join = [m for m in evs if m.get("t") == "join" and m.get("name") == "Ben"]
        rapport(join and join[0].get("av") == 5, "join : le champ « av » de hello est relaye", join)
        for faux in ("robot", -1, 8, 99, True, 1.5, None, [2], {"a": 2}):
            c, mc = await raw("Cam", "c", av=faux)
            rapport(all(q.get("av", 0) == 0 for q in mc["peers"] if q["name"] == "Cam") and not [m for m in await lire(a, 0.2) if m.get("t") == "join" and m.get("av")],
                    "hello avec av = %r : ignore (quille)" % (faux,))
            await c.close()
            await lire(a, 0.1)
            await lire(b, 0.1)
        await lire(a)
        await lire(b)
        await a.send(json.dumps({"t": "av", "av": 3}))
        recu = [m for m in await lire(b) if m.get("t") == "av"]
        rapport(recu and recu[0]["av"] == 3 and recu[0]["id"] == ma["id"], "{t:'av'} valide diffuse aux autres avec l'identifiant de l'auteur", recu)
        d, md = await raw("Dan", "d")
        rapport(any(q["name"] == "Ann" and q.get("av") == 3 for q in md["peers"]), "le nouveau venu recoit le type courant dans « welcome »", md["peers"])
        await lire(a); await lire(b); await lire(d)
        for faux in ("robot", -1, 8, True, 1.5, None, [1], {"a": 1}):
            await a.send(json.dumps({"t": "av", "av": faux}))
            await asyncio.sleep(0.25)
        rapport(not [m for m in await lire(b) if m.get("t") == "av"], "valeurs invalides (texte, negatif, > 7, booleen, flottant, null, liste, objet) ignorees sans bruit")
        await a.send(json.dumps({"t": "av", "av": 6}))
        await a.send(json.dumps({"t": "av", "av": 7}))   # trop rapproche (< 0,2 s) : ignore
        recu = [m["av"] for m in await lire(b) if m.get("t") == "av"]
        rapport(recu == [6], "au plus un changement toutes les 0,2 s", recu)
        await asyncio.sleep(0.3)
        await a.send(json.dumps({"t": "av", "av": 6}))   # inchange : rien a diffuser
        rapport(not [m for m in await lire(b, 0.4) if m.get("t") == "av"], "un changement vers la meme valeur ne diffuse rien")
        await a.send(json.dumps({"t": "av", "av": 0}))
        recu = [m["av"] for m in await lire(b) if m.get("t") == "av"]
        rapport(recu == [0], "retour a la quille : diffuse (0)", recu)
        e, me = await raw("Eve", "e")
        rapport(all("av" not in q for q in me["peers"] if q["name"] == "Ann"), "quille : le champ n'apparait plus dans « welcome »", me["peers"])
        w = await websockets.connect(url)
        await w.send(json.dumps({"t": "hello", "room": "tav", "name": "Spec", "uid": "s" * 20, "spectator": True}))
        await w.recv()
        await w.send(json.dumps({"t": "av", "av": 4}))
        rapport(not [m for m in await lire(b, 0.4) if m.get("t") == "av"], "un spectateur qui change de type ne diffuse rien")
        for x in (a, b, d, e, w):
            await x.close()
    finally:
        proc.terminate()
    print("\nRESULTAT : " + ("tout est bon" if not bad else "%d echec(s)" % bad))
    sys.exit(1 if bad else 0)


asyncio.run(main())
