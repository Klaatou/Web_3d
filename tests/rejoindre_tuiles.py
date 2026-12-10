#!/usr/bin/env python3
"""Test 1.15.95 : fenetre « Visiteurs » dans une region en tuiles (vrai presence_server.py, vraie page, Chromium).

Region synthetique (sol plat, 8 x 8 patches de 64 m, comme tuile_ici.py) decoupee par glb2tiles.py. Verifie : un visiteur a 500 m, sur une tuile
non chargee, est dans la liste ; Rejoindre attend sa tuile puis pose l'arrivant au sol, devant lui, tourne vers lui ; le repere s'efface a l'arrivee ;
en vue globale, Reperer marche et la distance se mesure depuis le centre de la vue (pas depuis la camera) ; aucune erreur JavaScript.

Prerequis : pip install playwright websockets ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM.
Lancer : python tests/rejoindre_tuiles.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, json, math, os, pathlib, shutil, socket, struct, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_tuile_ici_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)))


FMT = {5123: "H", 5125: "I", 5126: "f"}


class B:
    def __init__(self):
        self.bin = bytearray()
        self.j = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "accessors": [], "bufferViews": []}

    def vue(self, data, target=None):
        while len(self.bin) % 4:
            self.bin.append(0)
        v = {"buffer": 0, "byteOffset": len(self.bin), "byteLength": len(data)}
        if target:
            v["target"] = target
        self.bin += data
        self.j["bufferViews"].append(v)
        return len(self.j["bufferViews"]) - 1

    def acc(self, v, comp, count, typ, mn=None, mx=None):
        a = {"bufferView": v, "componentType": comp, "count": count, "type": typ}
        if mn is not None:
            a["min"], a["max"] = mn, mx
        self.j["accessors"].append(a)
        return len(self.j["accessors"]) - 1

    def mesh(self, verts, idx, mat=None, uv=False):
        d = b"".join(struct.pack("<3f", *v) for v in verts)
        pos = self.acc(self.vue(d, 34962), 5126, len(verts), "VEC3", [min(v[k] for v in verts) for k in range(3)], [max(v[k] for v in verts) for k in range(3)])
        nor = self.acc(self.vue(struct.pack("<3f", 0, 1, 0) * len(verts), 34962), 5126, len(verts), "VEC3")
        ix = self.acc(self.vue(struct.pack("<%dH" % len(idx), *idx), 34963), 5123, len(idx), "SCALAR")
        at = {"POSITION": pos, "NORMAL": nor}
        if uv:
            at["TEXCOORD_0"] = self.acc(self.vue(b"".join(struct.pack("<2f", (i % 2), (i // 2) % 2) for i in range(len(verts))), 34962), 5126, len(verts), "VEC2")
        pr = {"attributes": at, "indices": ix}
        if mat is not None:
            pr["material"] = mat
        self.j["meshes"].append({"primitives": [pr]})
        return len(self.j["meshes"]) - 1

    def noeud(self, nom, mesh, extras=None):
        n = {"name": nom, "mesh": mesh}
        if extras:
            n["extras"] = extras
        self.j["nodes"].append(n)
        self.j["scenes"][0]["nodes"].append(len(self.j["nodes"]) - 1)

    def ecrire(self, chemin):
        j = dict(self.j)
        j["buffers"] = [{"byteLength": len(self.bin) + (-len(self.bin) % 4)}]
        jb = json.dumps(j).encode()
        jb += b" " * (-len(jb) % 4)
        bn = bytes(self.bin) + bytes(-len(self.bin) % 4)
        with open(chemin, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(jb) + 8 + len(bn)))
            f.write(struct.pack("<II", len(jb), 0x4E4F534A) + jb + struct.pack("<II", len(bn), 0x004E4942) + bn)


def png():
    import zlib

    def ch(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(b"\x00\xff\x00\x00")) + ch(b"IEND", b"")



X0, Z0, P, NP, NQ = 100.0, -300.0, 64.0, 8, 8


def fabriquer_glb(chemin):
    b = B()
    for i in range(NP):
        for j in range(NP):
            v, idx = [], []
            for q in range(NQ + 1):
                for p in range(NQ + 1):
                    v.append((X0 + P * i + P * p / NQ, 12.0, Z0 + P * j + P * q / NQ))
            for q in range(NQ):
                for p in range(NQ):
                    a = q * (NQ + 1) + p
                    idx += [a, a + 1, a + NQ + 1, a + 1, a + NQ + 2, a + NQ + 1]
            b.noeud(f"Terrain {i},{j}", b.mesh(v, idx), {"terrain": True})
    b.ecrire(chemin)


def run(script, *a):
    r = subprocess.run([sys.executable, str(script), *map(str, a)], capture_output=True, text=True, cwd=tmp)
    if r.returncode:
        sys.exit(f"[ECHEC] {script.name} {' '.join(map(str, a))}\n{r.stdout}{r.stderr}")
    return r


def serveur(dossier):
    with socket.socket() as so:
        so.bind(("127.0.0.1", 0))
        port = so.getsockname()[1]
    proc = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], cwd=dossier, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
            return proc, port
        except OSError:
            time.sleep(0.1)
    proc.kill()
    sys.exit("[ECHEC] http.server ne demarre pas")


sys.path.insert(0, str(ROOT / "tests"))
import h37
h37.tmp = tmp
PPROC, PPORT = h37.lancer_presence()
src = tmp / "source"
src.mkdir()
fabriquer_glb(src / "Tuilee.glb")
run(DIST / "glb2tiles.py", src / "Tuilee.glb", "--forcer", "--budget-tri", "700", "--min", "64", "--nopause", "--sans-references")
TILES = json.loads((src / "Tuilee.tiles.json").read_text(encoding="utf-8"))["tiles"]
rapport(len(TILES) >= 4, f"glb2tiles : {len(TILES)} tuiles (au moins 4)", len(TILES))
site = tmp / "site"
site.mkdir()
(site / "Tuilee.zones.json").write_text(json.dumps([{"id": "default", "type": "spawn", "x": 130, "y": 12, "z": -100, "yaw": -math.pi / 2}]), encoding="utf-8")
run(DIST / "glb2html.py", "-o", site / "Tuilee.html", "--shared-shell", "--tiles", src / "Tuilee.tiles.json", "--rotate", "0", "--tile-radius", "100", "--tile-margin", "30",
    "--zones", site / "Tuilee.zones.json", "--presence-url", "ws://127.0.0.1:%d" % PPORT, "--room", "rt", *vend)


def attendu(x, z):
    """tuiles dont la boite (x, z) contient le point, a 0,5 m pres : meme definition que le test, calculee ici sans le code de la page"""
    m = 0.5
    return sorted(t["file"].split("/")[-1] for t in TILES if t["min"][0] - m <= x <= t["max"][0] + m and t["min"][2] - m <= z <= t["max"][2] + m)



async def client(nom):
    import websockets.asyncio.client
    ws = await websockets.asyncio.client.connect("ws://127.0.0.1:%d" % PPORT)
    await ws.send(json.dumps({"t": "hello", "room": "rt", "name": nom, "uid": (nom * 8)[:24].encode().hex()[:24], "spectator": False}))
    await ws.recv()
    async def vider():
        try:
            while True: await ws.recv()
        except Exception: pass
    return ws, asyncio.create_task(vider())


async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        kw = dict(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        if os.environ.get("CHROMIUM"):
            kw["executable_path"] = os.environ["CHROMIUM"]
        br = await p.chromium.launch(**kw)
        proc, port = serveur(site)
        errs = []
        try:
            ctx = await br.new_context(locale="fr-FR", viewport={"width": 900, "height": 600})
            pg = await ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(f"http://127.0.0.1:{port}/index.html?region=Tuilee#spawn=default&name=Dana")
            await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
            await pg.wait_for_function("window.__viewer.walking && window.__viewer.getPresence().state === 'online'", timeout=30000)
            T = [560.0, 12.0, 150.0]
            tom, tt = await client("Tom")
            await tom.send(json.dumps({"t": "pos", "p": T, "yaw": 1.0}))
            await pg.wait_for_timeout(1000)
            st = await pg.evaluate("window.__viewer.tilesState()")
            rapport(st["loaded"] < st["total"], "toutes les tuiles ne sont pas chargees au depart (Tom a 500 m)", (st["loaded"], st["total"]))
            await pg.evaluate("document.getElementById('presenceStatus').click()"); await pg.wait_for_timeout(400)
            info = await pg.evaluate("[...document.querySelectorAll('#whoWin .whoRow')].map(r => r.textContent)")
            rapport(len(info) == 1 and "Tom" in info[0], "liste : Tom", info)
            await pg.evaluate("[...document.querySelectorAll('#whoWin .whoRow')][0].querySelectorAll('button')[0].click()")
            await pg.evaluate("[...document.querySelectorAll('#whoWin .whoRow')][0].querySelectorAll('button')[1].click()")
            await pg.wait_for_function("(() => { const w = window.__viewer.getWalk().pos; return Math.hypot(w[0] - %f, w[2] - %f) < 4; })()" % (T[0], T[2]), timeout=60000)
            await pg.wait_for_timeout(1500)
            g = await pg.evaluate("window.__viewer.getWalk()")
            d = math.hypot(g["pos"][0] - T[0], g["pos"][2] - T[2])
            ux, uz = (g["pos"][0] - T[0]) / d, (g["pos"][2] - T[2]) / d
            rapport(1.4 <= d <= 3.1 and abs(g["pos"][1] - 12) < 0.5, "Rejoindre en tuiles : arrivee a cote de Tom, au sol", (round(d, 2), g["pos"]))
            rapport(ux * -math.sin(1.0) + uz * -math.cos(1.0) > 0.9, "devant Tom", (round(ux, 2), round(uz, 2)))
            vx, vz = -ux, -uz
            rapport(-math.sin(g["yaw"]) * vx - math.cos(g["yaw"]) * vz > 0.95, "tournee vers Tom", g["yaw"])
            rapport(await pg.evaluate("window.__viewer.marked") is None, "repere efface a l'arrivee")
            print("--- vue globale")
            await pg.evaluate("window.__viewer.walkStop()"); await pg.wait_for_timeout(800)
            await tom.send(json.dumps({"t": "pos", "p": [150.0, 12.0, -250.0], "yaw": 0})); await pg.wait_for_timeout(800)
            await pg.evaluate("[...document.querySelectorAll('#whoWin .whoRow')][0].querySelectorAll('button')[0].click()"); await pg.wait_for_timeout(800)
            await pg.evaluate("window.__viewer.goTo([170, 12, -240])"); await pg.wait_for_timeout(2500)
            it = await pg.evaluate("[...document.querySelectorAll('#whoWin .whoRow')].map(r => r.querySelector('.whoInfo').textContent)")
            rapport(len(it) == 1 and it[0].endswith(" 22 m"), "vue globale : distance depuis le centre de la vue (22 m), pas depuis la camera (environ 1 km)", it)
            rapport(await pg.evaluate("window.__viewer.marked") is not None, "vue globale : Tom repere")
            rapport(not errs, "aucune erreur de page", errs)
        finally:
            await br.close(); proc.terminate(); PPROC.terminate()


asyncio.run(main())
print("\nRÉSULTAT : " + ("tout est passé" if not bad else f"{bad} échec(s)"))
sys.exit(1 if bad else 0)
