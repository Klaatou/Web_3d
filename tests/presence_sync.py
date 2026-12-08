#!/usr/bin/env python3
"""Tests 1.14.13 : playlist commune, partie serveur (vrai presence_server.py).

Message {t:'sync', zone, list:'perm'|'live', op:'get'|'start'|'stop', key?, len?, c?} ; reponse a get : {t:'sync', zone, list, t0, now, c} a l'appelant seul
(off:true si la liste live n'existe pas) ; start / stop avec la cle du salon : tout le salon, spectateurs compris, recoit {t:'sync', ...} (off:true a l'arret) ;
erreurs {t:'syncerr', zone, why} avec why = key, rate ou full ; le message welcome porte now (heure du serveur) et sync (listes en cours).
Verifie :
1.  welcome : now proche de l'heure, sync vide ;
2.  get perm : la liste se cree au premier appel, un second visiteur (spectateur compris) trouve le meme t0, c est renvoye, un autre salon a son propre t0 ;
    get live sans live : off ; la liste permanente continue quand tous les visiteurs sont partis ; deux get a moins de 0,2 s : le second est ignore ;
3.  start live : sans cle ou mauvaise cle : syncerr key (1.15.39) ; avec la cle : tout le salon (spectateur compris, pas l'autre salon) recoit t0, un arrivant le
    trouve dans welcome, la liste permanente n'est pas touchee ; len : le live s'efface seul une fois la duree ecoulee (welcome et get) ;
4.  stop : mauvaise cle refusee ; avec la cle, off pour tout le salon ; start de la liste permanente : nouveau t0 ;
5.  entrees invalides (zone vide, list ou op inconnus, key non texte) : ignorees ; 5 cles refusees par minute : la sixieme repond rate ;
6.  65 listes permanentes dans un salon : la 65e repond full, mais les listes existantes restent lisibles ;
7.  la console montre l'evenement et ne contient aucune cle.
Prerequis : pip install websockets ; python build.py avant. Lancer : python tests/presence_sync.py
"""
import asyncio, hashlib, json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import websockets

SALON = "direct"
CLE = "ABCD-EFGH-JKMN"
MAUVAISE = "AAAA-AAAA-AAAA"
SEL = "sel-de-test"


async def recv_t(ws, t, delai=1.0):
    fin = time.monotonic() + delai
    while True:
        reste = fin - time.monotonic()
        if reste <= 0:
            return None
        try:
            m = json.loads(await asyncio.wait_for(ws.recv(), reste))
        except asyncio.TimeoutError:
            return None
        if m.get("t") == t:
            return m


async def recv_ts(ws, types, delai=1.0):
    """attend un message dont le type est dans types ; None si rien dans le delai"""
    fin = time.monotonic() + delai
    while True:
        reste = fin - time.monotonic()
        if reste <= 0:
            return None
        try:
            m = json.loads(await asyncio.wait_for(ws.recv(), reste))
        except asyncio.TimeoutError:
            return None
        if m.get("t") in types:
            return m


async def vider(*ws):
    """jette ce qui attend deja sur les connexions"""
    for w in ws:
        while await recv_ts(w, ("sync", "syncerr"), 0.15):
            pass


async def entrer(port, nom, uid, salon=SALON, spectateur=False):
    ws = await websockets.connect(f"ws://127.0.0.1:{port}").__aenter__()
    await ws.send(json.dumps({"t": "hello", "room": salon, "name": nom, "uid": uid * 20, "spectator": spectateur}))
    return ws, await recv_t(ws, "welcome")


async def envoyer(ws, **m):
    await ws.send(json.dumps(m))


async def demander(ws, **m):
    await envoyer(ws, t="sync", **m)
    return await recv_t(ws, "sync", 1.0)


def fichier_cles():
    h = hashlib.sha256((SEL + CLE.replace("-", "")).encode()).hexdigest()
    p = tmp / "cles_sync.json"
    p.write_text(json.dumps({"rooms": {SALON: {"salt": SEL, "hash": h, "added": 0}}}), encoding="utf-8")
    return str(p)


async def fermer(*ws):
    for w in ws:
        await w.close()


async def essai(port):
    res = []
    a, wa = await entrer(port, "Alice", "a")
    res.append((abs(wa.get("now", 0) - time.time()) < 5 and wa.get("sync") == [], "welcome : now proche de l'heure, sync vide", (wa.get("now"), wa.get("sync"))))
    ra = await demander(a, zone="orchestre", list="perm", op="get", c=12345)
    res.append((ra and ra.get("t0") and ra["c"] == 12345 and abs(ra["now"] - time.time()) < 5 and "off" not in ra and ra["list"] == "perm" and ra["zone"] == "orchestre",
                "get perm : la liste se cree, c est renvoye", ra))
    await asyncio.sleep(0.3)
    b, wb = await entrer(port, "Bob", "b")
    s, ws_ = await entrer(port, "Spec", "s", spectateur=True)
    res.append((wb["sync"] == [{"zone": "orchestre", "list": "perm", "t0": ra["t0"]}], "un arrivant trouve la liste permanente dans welcome", wb["sync"]))
    rb = await demander(b, zone="orchestre", list="perm", op="get")
    rs = await demander(s, zone="orchestre", list="perm", op="get")
    res.append((rb and rs and rb["t0"] == ra["t0"] == rs["t0"] and "c" not in rb, "get perm : meme t0 pour le second visiteur et le spectateur", (rb, rs)))
    o, wo = await entrer(port, "Olga", "o", salon="autre")
    ro = await demander(o, zone="orchestre", list="perm", op="get")
    res.append((ro and ro["t0"] > ra["t0"], "un autre salon a son propre t0", ro))
    await asyncio.sleep(0.25)
    rl = await demander(b, zone="orchestre", list="live", op="get")
    res.append((rl and rl.get("off") is True and "t0" not in rl, "get live sans live : off", rl))
    await asyncio.sleep(0.25)
    await envoyer(b, t="sync", zone="orchestre", list="perm", op="get")
    await envoyer(b, t="sync", zone="orchestre", list="perm", op="get")
    n = 0
    while await recv_t(b, "sync", 0.4):
        n += 1
    res.append((n == 1, "deux get a moins de 0,2 s : le second est ignore", n))
    # 3. start live
    await asyncio.sleep(0.25)
    await envoyer(b, t="sync", zone="scene", list="live", op="start", len=2)
    sans = await recv_t(b, "syncerr", 0.4)
    await asyncio.sleep(0.25)      # 1.15.40 : la reponse arrive tout de suite ; sans pause, le message suivant tomberait dans la cadence (0,2 s)
    await envoyer(b, t="sync", zone="scene", list="live", op="start", key=MAUVAISE, len=2)
    mauv = await recv_t(b, "syncerr", 0.5)
    res.append((sans == {"t": "syncerr", "zone": "scene", "why": "key"} and mauv == {"t": "syncerr", "zone": "scene", "why": "key"}, "start sans cle : syncerr key (1.15.39 : la page sait que la cle manque) ; mauvaise cle : syncerr key", (sans, mauv)))
    await asyncio.sleep(0.25)
    await envoyer(b, t="sync", zone="scene", list="live", op="start", key=CLE, len=2)
    msgs = [await recv_t(x, "sync", 1.0) for x in (a, b, s)]
    ext = await recv_t(o, "sync", 0.3)
    t0 = msgs[0] and msgs[0].get("t0")
    res.append((all(m and m.get("t0") == t0 and m["list"] == "live" and m["zone"] == "scene" and "off" not in m for m in msgs) and ext is None,
                "start live avec la cle : tout le salon (spectateur compris) recoit t0, pas l'autre salon", (msgs, ext)))
    c, wc = await entrer(port, "Carl", "c")
    res.append(({"zone": "scene", "list": "live", "t0": t0} in wc["sync"] and {"zone": "orchestre", "list": "perm", "t0": ra["t0"]} in wc["sync"],
                "un arrivant trouve le live et la liste permanente dans welcome", wc["sync"]))
    await asyncio.sleep(2.4)
    await fermer(c)
    c, wc = await entrer(port, "Carl", "c")
    rl = await demander(c, zone="scene", list="live", op="get")
    res.append((wc["sync"] == [{"zone": "orchestre", "list": "perm", "t0": ra["t0"]}] and rl and rl.get("off") is True,
                "len ecoule : le live a disparu (welcome et get), la liste permanente reste", (wc["sync"], rl)))
    # 4. stop, restart perm
    await asyncio.sleep(0.25)
    await envoyer(b, t="sync", zone="scene", list="live", op="start", key=CLE, len=60)
    await recv_t(a, "sync")
    await asyncio.sleep(0.25)
    await vider(a, s)
    await envoyer(b, t="sync", zone="scene", list="live", op="stop", key=MAUVAISE)
    e = await recv_t(b, "syncerr", 0.5)
    await asyncio.sleep(0.25)
    await envoyer(b, t="sync", zone="scene", list="live", op="stop", key=CLE)
    offs = [await recv_t(x, "sync", 1.0) for x in (a, s)]
    res.append((e and e["why"] == "key" and all(m and m.get("off") is True and m["zone"] == "scene" for m in offs), "stop : mauvaise cle refusee ; avec la cle, off pour tout le salon", (e, offs)))
    rl = await demander(a, zone="scene", list="live", op="get")
    res.append((rl and rl.get("off") is True, "apres stop : get live repond off", rl))
    await asyncio.sleep(0.25)
    await envoyer(b, t="sync", zone="orchestre", list="perm", op="start", key=CLE)
    nv = await recv_t(a, "sync", 1.0)
    res.append((nv and nv["t0"] > ra["t0"] and nv["list"] == "perm", "start de la liste permanente : nouveau t0 pour tout le salon", nv))
    # 5. invalides
    await asyncio.sleep(0.25)
    await vider(a, b, s)
    rien = []
    for m in ({"zone": "", "list": "perm", "op": "get"}, {"zone": "z", "list": "x", "op": "get"}, {"zone": "z", "list": "perm", "op": "x"},
              {"zone": "z", "list": "perm", "op": "start", "key": 5}, {"list": "perm", "op": "get"}, {"zone": "z", "list": "perm"}):
        await envoyer(b, t="sync", **m)
        await asyncio.sleep(0.22)
        rien.append((await recv_t(b, "sync", 0.1), await recv_t(b, "syncerr", 0.1)))
    res.append((rien == [(None, None)] * 6, "entrees invalides : ignorees sans reponse", rien))
    await fermer(a, b, s, o, c)
    # la liste permanente continue sans visiteur
    await asyncio.sleep(0.3)
    d, wd = await entrer(port, "Dora", "d")
    res.append((any(x["zone"] == "orchestre" and x["list"] == "perm" and x["t0"] == nv["t0"] for x in wd["sync"]), "la liste permanente continue quand tous les visiteurs sont partis", wd["sync"]))
    await fermer(d)
    return res


async def cadence_cles(port):
    a, wa = await entrer(port, "Alice", "a")
    r = []
    for i in range(6):
        await asyncio.sleep(0.22)
        await envoyer(a, t="sync", zone="z", list="live", op="start", key=MAUVAISE)
        e = await recv_t(a, "syncerr", 1.0)
        r.append(e and e["why"])
    await asyncio.sleep(0.22)
    await envoyer(a, t="sync", zone="z", list="live", op="start", key=CLE)
    e = await recv_t(a, "syncerr", 1.0)
    ok = await recv_t(a, "sync", 0.3)
    await fermer(a)
    return [(r == ["key"] * 5 + ["rate"] and e and e["why"] == "rate" and ok is None, "5 cles refusees par minute : la sixieme repond rate meme avec la bonne cle", (r, e))]


async def plafond(port):
    pairs = [await entrer(port, f"P{i}", chr(97 + i)) for i in range(8)]
    ws = [p[0] for p in pairs]
    reps = []
    n = 0
    for cycle in range(9):
        for w in ws:
            n += 1
            if n > 65:
                break
            await envoyer(w, t="sync", zone=f"z{n}", list="perm", op="get")
            reps.append(await recv_ts(w, ("sync", "syncerr"), 1.0))
        await asyncio.sleep(0.25)
    derniere = reps[-1]
    await asyncio.sleep(0.25)
    await envoyer(ws[0], t="sync", zone="z1", list="perm", op="get")
    relu = await recv_t(ws[0], "sync", 1.0)
    await fermer(*ws)
    return [(len(reps) == 65 and all(r and r.get("t") == "sync" for r in reps[:64]) and derniere == {"t": "syncerr", "zone": "z65", "why": "full"} and relu and "t0" in relu,
             "65 listes permanentes : la 65e repond full, les existantes restent lisibles", (len(reps), derniere, relu))]


def verifier(res):
    for ok, nom, det in res:
        rapport(bool(ok), nom, "" if ok else det)


def serveur_et_essai(essai, *extra, sortie=False):
    proc, port = lancer_presence("--lang", "fr", "--max-per-ip", "50", "--chat-gap", "0.05", *extra)
    try:
        verifier(asyncio.run(essai(port)))
    finally:
        time.sleep(0.3)
        proc.kill()
        out = proc.communicate()[0]
    return out if sortie else None


cles = fichier_cles()
out = serveur_et_essai(essai, "--visits-keys", cles, sortie=True)
fuite = [k for k in (CLE, CLE.replace("-", ""), MAUVAISE) if k.lower() in out.lower()]
rapport(not fuite, "la console ne contient aucune cle (ni bonne, ni refusee)", fuite)
rapport(bool(re.search(r"playlist.*liste .{1,3}live.{1,3} de la zone .{1,3}scene", out)), "la console montre l'evenement playlist", out[-400:])
serveur_et_essai(cadence_cles, "--visits-keys", cles)
serveur_et_essai(plafond, "--visits-keys", cles)
sys.exit(1 if resultat() else 0)
