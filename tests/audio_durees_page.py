#!/usr/bin/env python3
"""Durees des pistes, cote page (1.14.12) : audioTracks lit "durations" de playlist.json et renvoie { name, dur, url } ; dur vaut null quand la duree manque
ou n'est pas valide (texte, negative, nulle, trop grande, liste plus courte), l'ancien format (simple tableau) et une liste ecrite dans la zone n'ont pas de duree,
les noms retires (vides, non texte) ne decalent pas les durees des autres. Viewer : le bouton « Mettre a jour la liste » garde les durees des fichiers restants.
Chromium sans tete ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM."""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, functools, http.server, json, os, pathlib, struct, subprocess, sys, tempfile, threading

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_durees_page_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {detail}"))
    echecs += not ok


def sol_glb(path):
    pos = struct.pack("<12f", -60, 0, -60, 60, 0, -60, 60, 0, 60, -60, 0, 60)
    blob = pos + struct.pack("<6H", 0, 2, 1, 0, 3, 2) + b"\0\0"
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 48}, {"buffer": 0, "byteOffset": 48, "byteLength": 12}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-60, 0, -60], "max": [60, 0, 60]},
                       {"bufferView": 1, "componentType": 5123, "count": 6, "type": "SCALAR"}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
         "nodes": [{"mesh": 0, "name": "sol"}], "scenes": [{"nodes": [0]}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * ((4 - len(js) % 4) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob))
                     + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serveur(dossier):
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(dossier)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def liste(dossier, contenu):
    (tmp / dossier).mkdir(parents=True, exist_ok=True)
    (tmp / dossier / "playlist.json").write_text(json.dumps(contenu), encoding="utf-8")


FAKE = """
class FakeFile { constructor(n, t) { this.kind = 'file'; this.name = n; this.t = t; } async createWritable() { const s = this; return { write: async x => { s.t = x; }, close: async () => {} }; } async getFile() { const s = this; return { text: async () => s.t, name: s.name }; } }
class FakeDir {
  constructor(n) { this.kind = 'directory'; this.name = n; this.m = new Map(); }
  async *entries() { for (const [k, v] of this.m) yield [k, v]; }
  async getDirectoryHandle(n) { const v = this.m.get(n); if (!v || v.kind !== 'directory') { const e = new Error('absent'); e.name = 'NotFoundError'; throw e; } return v; }
  async getFileHandle(n, o) { let v = this.m.get(n); if (!v) { if (!(o && o.create)) { const e = new Error('absent'); e.name = 'NotFoundError'; throw e; } v = new FakeFile(n, ''); this.m.set(n, v); } return v; }
  async queryPermission() { return 'granted'; }
}
window.__fake = (spec) => { const root = new FakeDir('region'); for (const [p, t] of Object.entries(spec)) { const parts = p.split('/'); let d = root; for (const s of parts.slice(0, -1)) { if (!d.m.has(s)) d.m.set(s, new FakeDir(s)); d = d.m.get(s); } d.m.set(parts[parts.length - 1], new FakeFile(parts[parts.length - 1], t)); } return root; };
"""


async def main():
    from playwright.async_api import async_playwright
    sol_glb(tmp / "sol.glb")
    liste("bon", {"tracks": ["a.wav", "b.wav", "c.wav"], "durations": [61.5, 120, 3.25]})
    liste("ancien", ["a.wav", "b.wav"])
    liste("mauvais", {"tracks": ["a.wav", "b.wav", "c.wav", "d.wav", "e.wav", "f.wav"], "durations": ["12", -5, 0, 90000, None]})
    liste("trous", {"tracks": ["a.wav", "", 5, "b.wav", "c.wav"], "durations": [10, 20, 30, 40, 50]})
    liste("nulls", {"tracks": ["a.wav", "b.wav"], "durations": [None, 7.5]})
    zones = [{"id": z, "type": "audio", "label": "Zone " + z, "x": 0, "y": 15, "z": 0, "radius": 10, "folder": z} for z in ("bon", "ancien", "mauvais", "trous", "nulls")]
    zones.append({"id": "ecrite", "type": "audio", "label": "Zone ecrite", "x": 0, "y": 15, "z": 5, "radius": 10, "tracks": ["https://exemple.invalid/a.mp3", "https://exemple.invalid/b.mp3"]})
    (tmp / "z.json").write_text(json.dumps(zones), encoding="utf-8")
    out = tmp / "p.html"
    r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "sol.glb"), "-o", str(out), "--zones", str(tmp / "z.json"), "--no-sea", *vend], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    if r.returncode:
        sys.exit(f"[ECHEC] generation\n{r.stdout}{r.stderr}")
    t = out.read_text(encoding="utf-8")
    a, b = "const viewer = createViewer(", "const viewer = window.__v = createViewer("
    if a not in t:
        sys.exit(f"[ECHEC] marqueur absent de la page : {a}")
    out.write_text(t.replace(a, b, 1), encoding="utf-8")
    srv = serveur(tmp)
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        pg = await br.new_page(locale="fr-FR"); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/p.html")
        await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
        await pg.evaluate("document.getElementById('lightAskNo') && document.getElementById('lightAskNo').click()")

        async def pistes(zid):
            return await pg.evaluate("async (id) => { const z = window.__v.getZones().find(q => q.id === id); const l = await window.__v.audioTracks(z); return l.map(q => [q.name, q.dur]); }", zid)
        rapport(await pistes("bon") == [["a.wav", 61.5], ["b.wav", 120], ["c.wav", 3.25]], "durees valides : lues dans l'ordre des pistes", await pistes("bon"))
        rapport(await pistes("ancien") == [["a.wav", None], ["b.wav", None]], "ancien format (simple tableau) : pas de duree, la lecture marche", await pistes("ancien"))
        rapport([d for _, d in await pistes("mauvais")] == [None] * 6, "durees invalides (texte, negative, nulle, trop grande, liste trop courte) : null, aucune erreur", await pistes("mauvais"))
        rapport(await pistes("trous") == [["a.wav", 10], ["b.wav", 40], ["c.wav", 50]], "noms retires (vide, non texte) : les durees des autres ne sont pas decalees", await pistes("trous"))
        rapport(await pistes("nulls") == [["a.wav", None], ["b.wav", 7.5]], "une duree null n'empeche pas les autres", await pistes("nulls"))
        rapport(await pistes("ecrite") == [["a.mp3", None], ["b.mp3", None]], "liste ecrite dans la zone (tracks) : pas de duree", await pistes("ecrite"))
        rapport(not errs, "aucune erreur JavaScript dans la page", errs)

        # viewer : le bouton garde les durees des fichiers qui restent
        vw = tmp / "vw"; vw.mkdir()
        vt = (DIST / "glb-viewer.html").read_text(encoding="utf-8").replace("async function audioTry(z) {", "window.__au = { updateAudioList, setDir: h => { zonesDirHandle = h; } };\nasync function audioTry(z) {", 1)
        assert "window.__au" in vt
        (vw / "glb-viewer.html").write_text(vt, encoding="utf-8")
        srv2 = serveur(vw)
        pv = await br.new_page(locale="fr-FR", viewport={"width": 1000, "height": 800}); ev = []
        pv.on("pageerror", lambda e: ev.append(str(e)))
        await pv.goto(f"http://127.0.0.1:{srv2.server_address[1]}/glb-viewer.html")
        await pv.wait_for_function("window.__viewer", timeout=60000)
        await pv.set_input_files("#fGlb", str(tmp / "sol.glb"))
        await pv.wait_for_function("window.__viewer.model", timeout=60000)
        await pv.add_script_tag(content=FAKE)
        has = await pv.evaluate("typeof window.__au === 'object' && typeof window.__au.updateAudioList === 'function'")
        if not has:
            rapport(False, "viewer : le crochet de test window.__au existe (voir tests/zone_audio.py)")
        else:
            res = await pv.evaluate("""async () => {
                const spec = { 'sol.glb': 'x', 'audio/b.wav': 'x', 'audio/a.wav': 'x', 'audio/c.wav': 'x', 'audio/playlist.json': JSON.stringify({ tracks: ['a.wav', 'b.wav', 'gone.wav'], durations: [1.5, 2.5, 9] }) };
                const d = window.__fake(spec); window.__au.setDir(d);
                await window.__au.updateAudioList({ folder: 'audio' });
                const f = await (await d.getDirectoryHandle('audio')).getFileHandle('playlist.json');
                const avec = JSON.parse(await (await f.getFile()).text());
                const d2 = window.__fake({ 'sol.glb': 'x', 'audio/b.wav': 'x', 'audio/a.wav': 'x' }); window.__au.setDir(d2);
                await window.__au.updateAudioList({ folder: 'audio' });
                const f2 = await (await d2.getDirectoryHandle('audio')).getFileHandle('playlist.json');
                const sans = JSON.parse(await (await f2.getFile()).text());
                return { avec, sans };
            }""")
            rapport(res["avec"] == {"tracks": ["a.wav", "b.wav", "c.wav"], "durations": [1.5, 2.5, None]}, "viewer : durees gardees pour a et b, null pour c (nouveau), gone.wav retire", res["avec"])
            rapport(res["sans"] == {"tracks": ["a.wav", "b.wav"]}, "viewer : sans durees deja ecrites, la liste reste celle d'avant (pas de cle durations)", res["sans"])
            res2 = await pv.evaluate("""async () => {
                const wav = s => { const n = 8000 * s, b = new Uint8Array(44 + n), v = new DataView(b.buffer); const w = (o, t) => { for (let i = 0; i < t.length; i++) b[o + i] = t.charCodeAt(i); }; w(0, 'RIFF'); v.setUint32(4, 36 + n, true); w(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, 8000, true); v.setUint32(28, 8000, true); v.setUint16(32, 1, true); v.setUint16(34, 8, true); w(36, 'data'); v.setUint32(40, n, true); b.fill(128, 44); return new Blob([b], { type: 'audio/wav' }); };
                const real = (n, s) => ({ kind: 'file', name: n, getFile: async () => wav(s) });
                const d = window.__fake({ 'sol.glb': 'x', 'videos/a.mp4': 'x', 'videos/b.mp4': 'x', 'videos/playlist.json': JSON.stringify({ tracks: ['a.mp4', 'b.mp4'], durations: [10, 20] }) }); window.__au.setDir(d);
                const vd = await d.getDirectoryHandle('videos'); vd.m.set('c.mp4', real('c.mp4', 2));
                await window.__au.updateAudioList({ folder: 'videos' }, 'video');
                const vl = JSON.parse(await (await vd.getFileHandle('playlist.json')).getFile().then(f => f.text()));
                const d2 = window.__fake({ 'sol.glb': 'x', 'audio/a.wav': 'x' }); window.__au.setDir(d2);
                const ad = await d2.getDirectoryHandle('audio'); ad.m.set('b.wav', real('b.wav', 3));
                await window.__au.updateAudioList({ folder: 'audio' });
                const al = JSON.parse(await (await ad.getFileHandle('playlist.json')).getFile().then(f => f.text()));
                return { vl, al, st: document.getElementById('stat').textContent };
            }""")
            rapport(res2["vl"] == {"tracks": ["a.mp4", "b.mp4", "c.mp4"], "durations": [10, 20, 2]}, "viewer (1.15.48) : liste de videos : durees gardees pour a et b, c mesure par le navigateur", res2["vl"])
            rapport(res2["al"] == {"tracks": ["a.wav", "b.wav"], "durations": [None, 3]}, "viewer (1.15.48) : liste de sons sans fichier deja liste : b mesure (3 s), a illisible : null", res2["al"])
            rapport("1 fichier(s) : a.wav" in res2["st"] and "Dur" in res2["st"], "viewer (1.15.49) : le fichier dont la duree n'a pas pu etre mesuree est signale dans l'etat", res2["st"])
        rapport(not ev, "viewer : aucune erreur JavaScript", ev)
        await br.close()
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


asyncio.run(main())
