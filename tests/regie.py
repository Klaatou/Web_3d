#!/usr/bin/env python3
"""Tests 1.14.18 : tools/regie.py (enchainement de morceaux d'un dossier local comme live d'une zone), avec le vrai presence_server.py.

Verifie :
1.  --dry-run : la liste dans l'ordre naturel (2 avant 10), durees lues, adresses dj-a / dj-b en alternance, rien copie, pas de connexion ;
2.  trois morceaux de 2 s : le spectateur du salon recoit trois lancements (live) avec url dj-a, dj-b, dj-a, len = duree du fichier, espaces d'environ duree - recouvrement ;
    les fichiers sont copies dans --publish (sans .tmp restant), le premier morceau est celui de la liste ; apres le dernier, le live s'eteint seul (get : off) ;
3.  mauvaise cle : sortie 1, message « cle du salon refusee », rien n'est copie en trop ni ne reste lance ; la cle n'est jamais ecrite dans la sortie ;
4.  --from 2 : commence au deuxieme morceau ; dossier vide, durees illisibles, recouvrement hors limites : erreur claire (code 2) ;
5.  Ctrl+C (SIGINT) pendant un morceau : le live est arrete (off recu par le salon).
Prerequis : pip install websockets ; python build.py avant. Lancer : python tests/regie.py
"""
import asyncio, hashlib, json, math, os, signal, struct, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import websockets

SALON, CLE, MAUVAISE, SEL = "regie", "ABCD-EFGH-JKMN", "AAAA-AAAA-AAAA", "sel-regie"
OUTIL = ROOT / "tools" / "regie.py"


def wav(path, secondes, hz=440):
    n = 8000 * secondes
    data = bytes(int(128 + 100 * math.sin(2 * math.pi * hz * i / 8000)) for i in range(n))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 8000, 8000, 1, 8) + b"data" + struct.pack("<I", n) + data)


def regie(args, **kw):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.Popen([sys.executable, str(OUTIL), *[str(a) for a in args]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", env=env, **kw)


async def ecoute(port, duree, sortie):
    ws = await websockets.connect(f"ws://127.0.0.1:{port}")
    await ws.send(json.dumps({"t": "hello", "room": SALON, "name": "Spec", "uid": "s" * 24, "spectator": True}))
    fin = time.monotonic() + duree
    while time.monotonic() < fin:
        try:
            m = json.loads(await asyncio.wait_for(ws.recv(), max(0.05, fin - time.monotonic())))
        except asyncio.TimeoutError:
            break
        if m.get("t") == "sync" and m.get("list") == "live":
            sortie.append((time.monotonic(), m))
    await ws.close()


async def get_live(port):
    ws = await websockets.connect(f"ws://127.0.0.1:{port}")
    await ws.send(json.dumps({"t": "hello", "room": SALON, "name": "G", "uid": "g" * 24, "spectator": True}))
    w = json.loads(await asyncio.wait_for(ws.recv(), 5))
    while w.get("t") != "welcome":
        w = json.loads(await asyncio.wait_for(ws.recv(), 5))
    await ws.close()
    return [e for e in w.get("sync", []) if e.get("list") == "live"]


d = tmp / "morceaux"
for nom, s in (("2-b.wav", 2), ("10-c.wav", 2), ("1-a.wav", 2)):
    wav(d / nom, s, 300 + 50 * len(nom))
pub = tmp / "site" / "live"
base = "https://exemple.test/region/live"
cles = tmp / "cles_regie.json"
cles.write_text(json.dumps({"rooms": {SALON: {"salt": SEL, "hash": hashlib.sha256((SEL + CLE.replace("-", "")).encode()).hexdigest(), "added": 0}}}), encoding="utf-8")

# 1. dry-run
p = regie(["--server", "ws://127.0.0.1:1", "--room", SALON, "--zone", "scene", "--dir", d, "--publish", pub, "--url-base", base, "--dry-run"])
out = p.communicate()[0]
l = [x for x in out.splitlines() if x.strip().startswith(("1.", "2.", "3."))]
rapport(p.returncode == 0 and len(l) == 3 and "1-a.wav" in l[0] and "2-b.wav" in l[1] and "10-c.wav" in l[2] and l[0].endswith("/dj-a.wav") and l[1].endswith("/dj-b.wav") and l[2].endswith("/dj-a.wav") and "2.0 s" in l[0] and not pub.exists(),
        "--dry-run : ordre naturel, durees, adresses dj-a / dj-b, rien copie", out)

proc, port = lancer_presence("--visits-keys", str(cles), "--lang", "fr", "--max-per-ip", "50")
try:
    # 2. trois morceaux
    recu = []
    async def scenario():
        tache = asyncio.ensure_future(ecoute(port, 9.0, recu))
        await asyncio.sleep(0.3)
        pr = regie(["--server", f"ws://127.0.0.1:{port}", "--room", SALON, "--zone", "scene", "--dir", d, "--publish", pub, "--url-base", base, "--key", CLE, "--overlap", "0.3"])
        sortie = await asyncio.get_event_loop().run_in_executor(None, lambda: pr.communicate(timeout=30)[0])
        await tache
        return pr.returncode, sortie
    code, sortie = asyncio.run(scenario())
    starts = [(t, m) for t, m in recu if m.get("url")]
    urls = [m["url"] for t, m in starts]
    rapport(code == 0 and urls == [base + "/dj-a.wav", base + "/dj-b.wav", base + "/dj-a.wav"], "trois lancements : dj-a, dj-b, dj-a", (code, urls, sortie))
    rapport(all(abs(m.get("len", 0) - 2.0) < 0.01 for t, m in starts), "len = duree du fichier", [m.get("len") for t, m in starts])
    esp = [starts[i + 1][0] - starts[i][0] for i in range(len(starts) - 1)]
    rapport(len(esp) == 2 and all(1.4 < e < 2.2 for e in esp), "espaces d'environ duree - recouvrement (1,7 s)", esp)
    rapport(sorted(f.name for f in pub.iterdir()) == ["dj-a.wav", "dj-b.wav"], "fichiers publies, aucun .tmp", sorted(f.name for f in pub.iterdir()))
    rapport((pub / "dj-a.wav").read_bytes() == (d / "10-c.wav").read_bytes() and (pub / "dj-b.wav").read_bytes() == (d / "2-b.wav").read_bytes(), "dj-a = dernier morceau joue (10-c), dj-b = 2-b")
    rapport(CLE not in sortie and CLE.replace("-", "") not in sortie, "la cle n'est pas ecrite")
    time.sleep(1.0)
    rapport(asyncio.run(get_live(port)) == [], "apres le dernier morceau, le live est eteint")
    # 3. mauvaise cle
    shutil_pub = tmp / "site2" / "live"
    p = regie(["--server", f"ws://127.0.0.1:{port}", "--room", SALON, "--zone", "scene", "--dir", d, "--publish", shutil_pub, "--url-base", base, "--key", MAUVAISE])
    out = p.communicate(timeout=30)[0]
    rapport(p.returncode == 1 and "cle du salon refusee" in out and MAUVAISE not in out and asyncio.run(get_live(port)) == [], "mauvaise cle : sortie 1, message, rien de lance, cle non ecrite", (p.returncode, out))
    time.sleep(0.3)
    # 4. --from, erreurs
    recu2 = []
    async def depuis():
        tache = asyncio.ensure_future(ecoute(port, 6.0, recu2))
        await asyncio.sleep(0.3)
        pr = regie(["--server", f"ws://127.0.0.1:{port}", "--room", SALON, "--zone", "scene", "--dir", d, "--publish", tmp / "site3", "--url-base", base, "--key", CLE, "--from", "3", "--overlap", "0.3"])
        s = await asyncio.get_event_loop().run_in_executor(None, lambda: pr.communicate(timeout=30)[0])
        await tache
        return s
    asyncio.run(depuis())
    u2 = [m["url"] for t, m in recu2 if m.get("url")]
    rapport(u2 == [base + "/dj-a.wav"], "--from 3 : seulement le troisieme morceau", u2)
    # 1.17.10 : en boucle, un nombre impair de morceaux : jamais le nom du fichier qui joue
    recu4 = []
    async def en_boucle():
        tache = asyncio.ensure_future(ecoute(port, 7.0, recu4))
        await asyncio.sleep(0.3)
        pr = regie(["--server", f"ws://127.0.0.1:{port}", "--room", SALON, "--zone", "scene", "--dir", d, "--publish", tmp / "site6", "--url-base", base, "--key", CLE, "--from", "3", "--loop", "--overlap", "0.3"])
        await tache
        pr.kill()
        pr.communicate()
    asyncio.run(en_boucle())
    u4 = [m["url"] for t, m in recu4 if m.get("url")]
    rapport(len(u4) >= 3 and all(a != b for a, b in zip(u4, u4[1:])), "--loop, trois morceaux : le nom change a chaque lancement", u4)
    vide = tmp / "vide"; vide.mkdir()
    (tmp / "casse").mkdir(); (tmp / "casse" / "x.mp3").write_bytes(b"pas du son")
    for nom, args, mot in (("dossier vide", ["--dir", vide], "aucun fichier son"), ("duree illisible", ["--dir", tmp / "casse"], "duree illisible"), ("overlap hors limites", ["--dir", d, "--overlap", "99"], "overlap"), ("dossier absent", ["--dir", tmp / "absent"], "introuvable")):
        a = ["--server", f"ws://127.0.0.1:{port}", "--room", SALON, "--zone", "scene", "--publish", tmp / "s4", "--url-base", base, "--key", CLE, "--dry-run"]
        p = regie([*a, *args])
        o = p.communicate(timeout=30)[0]
        rapport(p.returncode == 2 and mot in o, f"{nom} : erreur claire, code 2", (p.returncode, o))
    # 5. Ctrl+C (POSIX : sous Windows, un processus fils sans console ne recoit pas SIGINT, non teste)
    if os.name == 'nt':
        print('[INFO]  Ctrl+C : non teste sous Windows')
    else:
        recu3 = []
        async def interrompu():
            tache = asyncio.ensure_future(ecoute(port, 5.0, recu3))
            await asyncio.sleep(0.3)
            pr = regie(["--server", f"ws://127.0.0.1:{port}", "--room", SALON, "--zone", "scene", "--dir", d, "--publish", tmp / "site5", "--url-base", base, "--key", CLE, "--loop"])
            await asyncio.sleep(1.5)
            pr.send_signal(signal.SIGINT)
            s = await asyncio.get_event_loop().run_in_executor(None, lambda: pr.communicate(timeout=30)[0])
            await tache
            return pr.returncode, s
        code5, s5 = asyncio.run(interrompu())
        rapport(any(m.get("off") for t, m in recu3) and any(m.get("url") for t, m in recu3), "Ctrl+C : le live est arrete (off recu par le salon)", (code5, [m for t, m in recu3], s5))
    # 6. le DJ met en pause puis reprend : la regie attend et decale la suite ; le DJ arrete : la regie s'arrete
    async def dj(port, ops):
        ws = await websockets.connect(f"ws://127.0.0.1:{port}")
        await ws.send(json.dumps({"t": "hello", "room": SALON, "name": "DJ", "uid": "j" * 24, "spectator": True}))
        for delai, op in ops:
            await asyncio.sleep(delai)
            await ws.send(json.dumps({"t": "sync", "zone": "scene", "list": "live", "op": op, "key": CLE}))
        await asyncio.sleep(0.3)
        await ws.close()
    recu4, quand = [], {}
    async def avec_pause():
        tache = asyncio.ensure_future(ecoute(port, 11.0, recu4))
        await asyncio.sleep(0.3)
        pr = regie(["--server", f"ws://127.0.0.1:{port}", "--room", SALON, "--zone", "scene", "--dir", d, "--publish", tmp / "site6", "--url-base", base, "--key", CLE, "--overlap", "0.3"])
        await asyncio.sleep(0.9)
        t_pause = time.monotonic()
        await dj(port, [(0.0, "pause"), (2.5, "resume")])
        quand["resume"] = time.monotonic() - 0.3
        s = await asyncio.get_event_loop().run_in_executor(None, lambda: pr.communicate(timeout=30)[0])
        await tache
        return pr.returncode, s
    code6, s6 = asyncio.run(avec_pause())
    vus, st6 = set(), []
    for tt, m in recu4:      # un lancement = une version (v) nouvelle ; la pause et la reprise gardent la meme
        if m.get("url") and m.get("v") not in vus:
            vus.add(m.get("v")); st6.append(tt)
    pause_t = [tt for tt, m in recu4 if m.get("pause") is not None]
    reprise_t = [tt for tt, m in recu4 if m.get("url") and m.get("pause") is None and tt > (pause_t[0] if pause_t else 1e18) and m.get("v") == recu4[0][1].get("v")]
    rapport(code6 == 0 and len(st6) == 3 and pause_t and reprise_t, "pause du DJ : trois lancements quand meme, pause et reprise vues", (code6, len(st6), s6))
    if len(st6) == 3 and pause_t and reprise_t:
        rapport(not any(pause_t[0] < tt < reprise_t[-1] - 0.05 for tt in st6[1:]), "aucun lancement pendant la pause", (st6, pause_t, reprise_t))
        rapport(0.4 < st6[1] - reprise_t[-1] < 1.7 and 1.4 < st6[2] - st6[1] < 2.2, "apres la reprise : le suivant part au bout du temps restant, puis rythme normal", (st6[1] - reprise_t[-1], st6[2] - st6[1]))
    time.sleep(0.5)
    recu5 = []
    async def avec_arret():
        tache = asyncio.ensure_future(ecoute(port, 6.0, recu5))
        await asyncio.sleep(0.3)
        pr = regie(["--server", f"ws://127.0.0.1:{port}", "--room", SALON, "--zone", "scene", "--dir", d, "--publish", tmp / "site7", "--url-base", base, "--key", CLE, "--overlap", "0.3"])
        await asyncio.sleep(0.9)
        await dj(port, [(0.0, "stop")])
        s = await asyncio.get_event_loop().run_in_executor(None, lambda: pr.communicate(timeout=30)[0])
        await tache
        return pr.returncode, s
    code7, s7 = asyncio.run(avec_arret())
    rapport(code7 == 0 and "le DJ a arrete" in s7 and len([1 for tt, m in recu5 if m.get("url")]) == 1, "le DJ arrete : la regie s'arrete sans lancer la suite", (code7, s7, len(recu5)))
    # 7. le live du DJ est mis de cote pendant la regie et revient en pause a sa position ; --remplacer : il ne revient pas
    for remplacer in (False, True):
        recu6 = []
        async def avec_dj_dessous():
            tache = asyncio.ensure_future(ecoute(port, 7.0, recu6))
            await asyncio.sleep(0.3)
            await dj(port, [(0.0, "start")])      # le live du DJ (dossier) : sans len ici, 12 h
            await asyncio.sleep(1.0)
            pr = regie(["--server", f"ws://127.0.0.1:{port}", "--room", SALON, "--zone", "scene", "--dir", d, "--publish", tmp / "site8", "--url-base", base, "--key", CLE, "--from", "3", "--overlap", "0.3"] + (["--remplacer"] if remplacer else []))
            s = await asyncio.get_event_loop().run_in_executor(None, lambda: pr.communicate(timeout=30)[0])
            await asyncio.sleep(0.5)
            await tache
            return pr.returncode, s
        code8, s8 = asyncio.run(avec_dj_dessous())
        msgs = [m for tt, m in recu6]
        dj_msg = msgs[0] if msgs else {}
        fin = msgs[-1] if msgs else {}
        if remplacer:
            rapport(code8 == 0 and fin.get("off") is True, "--remplacer : a la fin de la regie, le live est eteint (le live du DJ ne revient pas)", (code8, fin, s8))
        else:
            rapport(code8 == 0 and "url" not in fin and fin.get("t0") == dj_msg.get("t0") and fin.get("pause") is not None and fin["pause"] > 0.8, "a la fin de la regie, le live du DJ revient en pause a sa position", (code8, dj_msg, fin, s8))
        asyncio.run(dj(port, [(0.0, "stop")]))
        time.sleep(0.5)
finally:
    time.sleep(0.3)
    proc.kill()
    proc.communicate()
sys.exit(1 if resultat() else 0)
