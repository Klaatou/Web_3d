# Development: deliveries and versions

*03/11/2026. For whoever maintains the repository (Klaatou). The state of the work is in `REPRISE.md`. In the commands, `NOM` is the name of the patch or test, `MESSAGE` the commit message, `X.Y.Z` the version number.*

## 1. Apply a delivery

The delivered files go at the root of the repository; a new file (test, document) is put in place by the line given with the delivery (`Move-Item`). Dry run first:

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d"; git pull; python .\patch_NOM.py --dry-run; if ($LASTEXITCODE -eq 0) { python .\patch_NOM.py }
```

Every patch keeps a copy of the files it modifies in `_bak\` and refuses to be applied twice.

## 2. Build and check

Without this step, `dist\` stays at the old version. `python build.py` shows the number of every file: only a file whose content changed takes the batch number.

```powershell
python build.py; python .\tests\dist_a_jour.py
```

`python build.py` also regenerates `docs/REFERENCE_OPTIONS.md` (only when the output is `dist/`, and only if its content changes apart from the date): `git add -A` takes it with the batch.

`dist/convoar/` (convoar, supplied, a copy without debug files) is not built by `build.py`: `tests/dist_a_jour.py` ignores it, `.gitattributes` sets `-text` there (git does not touch line endings, otherwise the hashes of `SHA256SUMS.txt` no longer match), `.gitignore` leaves out `convoar_inv.*` (the launcher that `oar2glb.py` builds at the first conversion) and `tests/convoar_dist.py` checks the hashes.

## 3. Publish on GitHub

The list of files is shown, then everything goes:

```powershell
git status --short; git add -A; git commit -m "MESSAGE"; git push
```

## 4. Run a test

One test at a time, never several at once:

```powershell
python .\tests\NOM.py
```

The full suite has more than 170 files and takes long. Already failing in the sandbox and in cloud sessions: `doc_options`, `image_dossier`, `marque`.

To run it in one go: `python .\tests\tout.py`. It runs each test one after the other, flags those that fail (return code, `[ECHEC]` line, timeout, suspicious error trace) and summarises everything; the full outputs are in `tests_logs\` (folder ignored by git). Options: `--liste`, `--seulement REGEX`, `--sauf REGEX`, `--reprendre` (skips the tests that passed last time), `--arreter`, `--delai N`. It sets `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8`: the suite assumes a UTF-8 environment (nine more tests fail without it, run of 12/11/2026). For one test on Windows: `$env:PYTHONUTF8="1"; python .\tests\NOM.py`.

Tests added with 1.8.x: `bouton_promenade.py`, `demarrage_lien.py`, `build_reference.py` and `convoar_dist.py`.

**ffmpeg for the video tests** (1.12.43): `zone_video.py` and `zone_video_liste.py` build their test videos with ffmpeg. They look for it in the PATH, otherwise in the file `tests\ffmpeg.chemin.txt` (one line: the full path of `ffmpeg.exe`, a personal file that git ignores). Helper: `tests/ffmpeg_chemin.py`, which `tout.py` does not run as a test. Without ffmpeg, the test stops on "ffmpeg introuvable" and says where to put the path.

Under Windows, a test that reads the output of a child program must start it with `PYTHONIOENCODING=utf-8` (otherwise its output is in cp1252), close its input (`stdin=subprocess.DEVNULL`, otherwise a tool waits for Enter) and, if that program writes a lot to its console, read it during the test (a Windows pipe only keeps 4 KB): `tests/build_reference.py`, `tests/console.py` and `tests/correctifs_v52.py` are examples. The presence servers started with a pipe go through `vider` of `tests/vider_tube.py`.

## 5. Publish a version

Klaatou's decision. A delivery sets `VERSION` to the version number (minor + 1 if features were added since the previous one). When everything is pushed:

```powershell
python .\fabriquer_paquets.py; git tag vX.Y.Z; git push origin vX.Y.Z
```

Then, on GitHub, create the release of the tag `vX.Y.Z` with the three zips of the `paquets-zip\` folder attached.

## 6. README images

The diagrams in `README.md` and `README.fr.md` are **hand-drawn SVGs** kept in `docs/images/`: `fonctionnement.fr.svg` and `fonctionnement.en.svg` (the tool chain, "How it works" section), `site.fr.svg` and `site.en.svg` (the tree of a site, as an explorer window). No script in the repository produces them: an SVG is text, so it is edited by hand (texts, positions, legend) and then looked at in a browser. The two languages are kept up to date together. Nothing in them is carried by colour alone (outlines, dotted lines, numbers, legend). The folder also holds the demonstration GIF (`PalmIsland_demo.gif`) and `carte.jpg`.

Check: `python .\tests\readme_liens.py` verifies that every image and every relative link in the two READMEs and in the documents of `docs/` points to a file that exists (it was written after the demonstration GIF vanished, swept away by a `git add -A`). It does not judge the drawing: the rendering was only looked at in Chromium, not on GitHub.

## 7. Continuous integration (GitHub Actions, since 1.13.28)

The file `.github/workflows/ci.yml` runs on every push to `main`, on every pull request and on demand (Actions tab, "Run workflow"). Python 3.11; the `.cache` folder (three.js) is cached.

- **`rapide` job** (blocking, 30 min at most, about 6 min in practice): `python build.py`, `tests/dist_a_jour.py` (fails if `dist\` is not up to date: the batch forgot the build or its commit), then every test that does not use `playwright`.
- **`navigateur` job** (blocking since 1.13.55; four parts run together since 1.17.38, 90 min at most each): headless Chromium, ffmpeg, `tests/tout.py --sauf "^gui$" --delai 600 --part K/4`. The logs of `tests_logs\` are kept as the `tests_logs_K` attachment of the run: `resume.txt` lists the failures, then one log per test.
- **Reading a run**: Actions tab, the run of the last push, then each job. A push every 40 minutes piles up runs; a new push cancels the run in progress (`concurrency` block of `ci.yml`, batch 1.13.44): the "Cancelled" status therefore comes from a later push or a manual cancellation. The "Node.js 20 is deprecated" warnings are harmless.
- **A failure of the fast job**: run the same test at home (`python .\tests\NOM.py`); the most frequent cause is `dist\` not up to date (`python build.py`, then `git add -A`).
- **What CI does not replace**: the tests of the family concerned, run before the commit (§ 4).
- **Blocking browser job** (1.13.55, Klaatou's decision after the green runs no. 22, 23 and 25): a failure turns the whole run red; then read `resume.txt` and the log of the failed test. To make it non-blocking again: put `continue-on-error: true` back under `timeout-minutes: 90` in `ci.yml`.
- **A push cancels the running run** (1.13.44): `ci.yml` has a `concurrency` block (group `ci-${{ github.ref }}`, `cancel-in-progress: true`): a new push to the same branch, or a run started by hand (`workflow_dispatch`) on it, cancels the running run of that branch. The runs of a pull request form a separate group. To keep a whole run while pushing something else, start it on another branch. A cancelled run has no result: read the next one.
