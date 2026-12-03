#!/usr/bin/env python3
"""Tests 1.14.15 : playlist live du DJ, partie serveur (pause, reprise, fichier distant).

Verifie : pause/resume avec la cle (mauvaise cle : syncerr key ; liste permanente ou absente : syncerr none) ; pause : champ pause = position gelee, diffusee a tout
le salon, visible dans welcome et get ; reprise : t0 decale de la duree de pause, plus de champ pause ; pas d'expiration pendant la pause ;
start avec url : len obligatoire, adresse http(s) seulement, champ v ; url refusee sur la liste permanente.
Lancer : python tests/presence_sync_dj.py
"""
import asyncio, hashlib, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import websockets

SALON, CLE, MAUVAISE, SEL = "direct", "ABCD-EFGH-JKMN", "AAAA-AAAA-AAAA", "sel-de-test"


async def recv_ts(ws, types, delai=1.0):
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


async def entrer(port, nom, uid, spectateur=False):
    ws = await websockets.connect(f"ws://127.0.0.1:{port}").__aenter__()
    await ws.send(json.dumps({"t": "hello", "room": SALON, "name": nom, "uid": uid * 20, "spectator": spectateur}))
    return ws, await recv_ts(ws, ("welcome",))


async def cmd(ws, delai=1.0, **m):
    await asyncio.sleep(0.25)
    while await recv_ts(ws, ("sync", "syncerr"), 0.02):
        pass
    await ws.send(json.dumps(dict(t="sync", **m)))
    return await recv_ts(ws, ("sync", "syncerr"), delai)


async def essai(port):
    res = []
    a, _ = await entrer(port, "Alice", "a")
    s, _ = await entrer(port, "Spec", "s", spectateur=True)
    r = await cmd(a, zone="z", list="perm", op="pause", key=CLE)
    res.append((r == {"t": "syncerr", "zone": "z", "why": "none"}, "pause sur une liste absente : none", r))
    await cmd(a, zone="z", list="perm", op="get")
    r = await cmd(a, zone="z", list="perm", op="pause", key=CLE)
    res.append((r and r.get("why") == "none", "pause de la liste permanente : none", r))
    r = await cmd(a, zone="z", list="perm", op="start", key=CLE, url="http://x.test/a.mp3", len=10)
    res.append((r and r.get("t0") and "url" not in r, "url ignoree sur la liste permanente", r))
    for url, len_, why in (("ftp://x/a.mp3", 10, "url"), ("javascript:1", 10, "url"), ("http://x.test/a b.mp3", 10, "url"), ("http://x.test/a.mp3", None, "len"), ("http://x.test/" + "a" * 600, 10, "url")):
        m = dict(zone="z", list="live", op="start", key=CLE, url=url)
        if len_ is not None:
            m["len"] = len_
        r = await cmd(a, **m)
        res.append((r and r.get("why") == why, f"start url {url[:22]!r} len={len_} : {why}", r))
    await asyncio.sleep(0.25)
    while await recv_ts(s, ("sync", "syncerr"), 0.02):
        pass
    r = await cmd(a, zone="z", list="live", op="start", key=CLE, url="http://x.test/a.mp3", len=30)
    r2 = await recv_ts(s, ("sync",), 1.0)
    res.append((r and r.get("url") == "http://x.test/a.mp3" and r.get("len") == 30 and r.get("v") and "pause" not in r and r2 and r2.get("url") == r["url"],
                "start url + len : url, len, v diffuses au salon (spectateur compris)", (r, r2)))
    t0 = r["t0"]
    r = await cmd(a, zone="z", list="live", op="pause", key=MAUVAISE)
    res.append((r and r.get("why") == "key", "pause avec mauvaise cle : key", r))
    await asyncio.sleep(1.0)
    r = await cmd(a, zone="z", list="live", op="pause", key=CLE)
    r2 = await recv_ts(s, ("sync",), 1.0)
    r2 = r2 if r2 and r2.get("pause") is not None else await recv_ts(s, ("sync",), 1.0)
    p = r and r.get("pause")
    res.append((p is not None and 1.0 <= p <= 3.0 and r2 and r2.get("pause") == p and r["t0"] == t0, "pause : position gelee diffusee a tout le salon", (r, r2)))
    await asyncio.sleep(1.0)
    g = await cmd(s, zone="z", list="live", op="get")
    c, wc = await entrer(port, "Carl", "c")
    w = [x for x in wc["sync"] if x["list"] == "live"]
    res.append((g and g.get("pause") == p and w and w[0].get("pause") == p and w[0].get("url") == "http://x.test/a.mp3", "get et welcome pendant la pause : position gelee, url", (g, w)))
    await asyncio.sleep(0.5)
    r = await cmd(a, zone="z", list="live", op="resume", key=CLE)
    r2 = await recv_ts(s, ("sync",), 1.0)
    res.append((r and "pause" not in r and r["t0"] > t0 + 1.4 and r2 and r2["t0"] == r["t0"], "reprise : t0 decale de la duree de pause, plus de champ pause", (t0, r)))
    r = await cmd(a, zone="z", list="live", op="resume", key=CLE)
    # (reprise d'un live non en pause : tolerée ou none, mais jamais d'erreur serveur)
    res.append((r is None or r.get("why") in ("none",) or r.get("t0"), "reprise sans pause : sans effet de bord", r))
    # expiration ignoree en pause
    r = await cmd(a, zone="e", list="live", op="start", key=CLE, len=1)
    r = await cmd(a, zone="e", list="live", op="pause", key=CLE)
    await asyncio.sleep(1.6)
    g = await cmd(s, zone="e", list="live", op="get")
    res.append((g and g.get("off") is not True and g.get("pause") is not None, "pas d'expiration pendant la pause", g))
    r = await cmd(a, zone="e", list="live", op="resume", key=CLE)
    await asyncio.sleep(1.4)
    g = await cmd(s, zone="e", list="live", op="get")
    res.append((g and g.get("off") is True, "apres reprise : le live expire normalement", g))
    for w in (a, s, c):
        await w.close()
    return res


async def essai_over(port):
    """1.14.19 : insertion (over) et restore"""
    res = []
    a, _ = await entrer(port, "Alice", "a")
    s, _ = await entrer(port, "Spec", "s", spectateur=True)
    async def vider_s():
        await asyncio.sleep(0.25)
        while await recv_ts(s, ("sync", "syncerr"), 0.02):
            pass
    L = await cmd(a, zone="o", list="live", op="start", key=CLE, len=60)
    await asyncio.sleep(1.0)
    await vider_s()
    r = await cmd(a, zone="o", list="live", op="start", key=CLE, len=30, url="http://x.test/r1.wav", over=True)
    r2 = await recv_ts(s, ("sync",), 1.0)
    res.append((r and r.get("url") == "http://x.test/r1.wav" and "pause" not in r and r2 and r2.get("url") == r["url"], "start over : l'insertion joue, tout le salon la recoit", (r, r2)))
    await vider_s()
    r = await cmd(a, zone="o", list="live", op="start", key=CLE, len=30, url="http://x.test/r2.wav", over=True)
    res.append((r and r.get("url") == "http://x.test/r2.wav", "une seconde insertion remplace la premiere", r))
    await vider_s()
    r = await cmd(a, zone="o", list="live", op="restore", key=CLE)
    r2 = await recv_ts(s, ("sync",), 1.0)
    res.append((r and "url" not in r and r.get("t0") == L["t0"] and r.get("pause") is not None and 0.8 < r["pause"] < 3.0 and r2 and r2.get("pause") == r["pause"], "restore : le live du DJ revient en pause a sa position (t0 inchange)", (L, r, r2)))
    g = await cmd(s, zone="o", list="live", op="get")
    res.append((g and g.get("t0") == L["t0"] and g.get("pause") == r["pause"], "get apres restore : meme etat", g))
    r = await cmd(a, zone="o", list="live", op="resume", key=CLE)
    res.append((r and "pause" not in r and r["t0"] > L["t0"], "Reprendre : repart de la position gardee", r))
    # insertion qui finit seule
    await cmd(a, zone="p", list="live", op="start", key=CLE, len=60)
    await cmd(a, zone="p", list="live", op="start", key=CLE, len=1, url="http://x.test/c.wav", over=True)
    await asyncio.sleep(1.5)
    g = await cmd(s, zone="p", list="live", op="get")
    res.append((g and "url" not in g and g.get("pause") is not None, "une insertion finie seule : le live du DJ revient en pause", g))
    # stop efface tout
    await cmd(a, zone="q", list="live", op="start", key=CLE, len=60)
    await cmd(a, zone="q", list="live", op="start", key=CLE, len=30, url="http://x.test/d.wav", over=True)
    r = await cmd(a, zone="q", list="live", op="stop", key=CLE)
    g = await cmd(s, zone="q", list="live", op="get")
    r3 = await cmd(a, zone="q", list="live", op="restore", key=CLE)
    res.append((r and r.get("off") and g and g.get("off") is True and r3 and r3.get("why") == "none", "stop efface aussi ce qui etait mis de cote ; restore ensuite : none", (r, g, r3)))
    # insertion sans live dessous : restore = off
    await cmd(a, zone="r", list="live", op="start", key=CLE, len=30, url="http://x.test/e.wav", over=True)
    r = await cmd(a, zone="r", list="live", op="restore", key=CLE)
    res.append((r and r.get("off") is True, "insertion sans live dessous : restore eteint", r))
    # restore sur un live ordinaire : rediffuse l'etat, ne change rien
    L2 = await cmd(a, zone="u", list="live", op="start", key=CLE, len=60)
    r = await cmd(a, zone="u", list="live", op="restore", key=CLE)
    res.append((r and r.get("t0") == L2["t0"] and "pause" not in r, "restore sur un live ordinaire : etat rediffuse, inchange", r))
    r = await cmd(a, zone="u", list="perm", op="restore", key=CLE)
    res.append((r and r.get("why") == "none", "restore sur la liste permanente : none", r))
    r = await cmd(a, zone="u", list="live", op="restore", key=MAUVAISE)
    res.append((r and r.get("why") == "key", "restore avec une mauvaise cle : key", r))
    for w in (a, s):
        await w.close()
    return res



cles = tmp / "cles_dj.json"
h = hashlib.sha256((SEL + CLE.replace("-", "")).encode()).hexdigest()
cles.write_text(json.dumps({"rooms": {SALON: {"salt": SEL, "hash": h, "added": 0}}}), encoding="utf-8")
proc, port = lancer_presence("--lang", "fr", "--max-per-ip", "50", "--chat-gap", "0.05", "--visits-keys", str(cles))
try:
    for ok, nom, det in asyncio.run(essai(port)):
        rapport(bool(ok), nom, "" if ok else det)
    time.sleep(1.0)      # limite de cles refusees : on laisse passer la fenetre avant la suite
    for ok, nom, det in asyncio.run(essai_over(port)):
        rapport(bool(ok), nom, "" if ok else det)
finally:
    time.sleep(0.3)
    proc.kill()
    proc.communicate()
sys.exit(1 if resultat() else 0)
