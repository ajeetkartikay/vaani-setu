"""Build the public demo: static files only, with the Python engine running in the visitor's browser (Pyodide).

    python scripts/build_demo.py --pyodide path/to/pyodide/package --out site

The package is the npm module `pyodide` (npm pack pyodide@<version>). Nothing in the output needs a server or a login.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNTIME = ["pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"]
SERVER_ONLY = {"main.py", "speech.py"}


def build(pyodide: str, out: str) -> None:
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(os.path.join(ROOT, "static"), out, ignore=shutil.ignore_patterns("Poppins-*", "sw-live.js"))
    os.makedirs(os.path.join(out, "pyodide"))
    for f in RUNTIME:
        shutil.copy(os.path.join(pyodide, f), os.path.join(out, "pyodide", f))
    page = os.path.join(out, "index.html")
    with open(page, encoding="utf-8") as fh:
        html = fh.read()
    marked = html.replace('<meta name="engine" content="server">', '<meta name="engine" content="browser">')
    assert marked != html, "engine marker not found in index.html"
    with open(page, "w", encoding="utf-8") as fh:
        fh.write(marked)
    with zipfile.ZipFile(os.path.join(out, "engine.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for folder, _, files in os.walk(os.path.join(ROOT, "app")):
            for f in sorted(files):
                if f.endswith((".py", ".json")) and f not in SERVER_ONLY:
                    p = os.path.join(folder, f)
                    z.write(p, os.path.relpath(p, ROOT))
    stamp(out)
    open(os.path.join(out, ".nojekyll"), "w").close()


# Where one of our files names another. Each name gets the build's stamp, so a browser can never pair a new page with an old
# script or stylesheet it still has saved (GitHub Pages lets browsers keep files for ten minutes).
LINKS = {"index.html": ['href="app.css"', 'src="app.js"', 'href="manifest.webmanifest"'], "app.js": ['"./art.js"', '"./ear.js"', '"./engine-server.js"', '"./form.js"', '"./form-voice.js"', '"engine-worker.js"'],
         "form.js": ['"./pins-find.js"', '"./form-checks.js"', '"./form-voice.js"', '"./form-talk.js"'], "form-talk.js": ['"./form-voice.js"'], "pins-find.js": ['"./pins.js"'], "form-voice.js": ['"./form-checks.js"'], "engine-worker.js": ['"engine.zip"']}


def stamp(out: str) -> str:
    """Give this build one name, taken from its content, and put it on every link between our own files."""
    seen = hashlib.sha256()
    for folder, dirs, files in os.walk(out):
        dirs.sort()
        for f in sorted(files):
            if f != "engine.zip":   # its bytes carry file times; the files inside it are hashed below instead
                with open(os.path.join(folder, f), "rb") as fh:
                    seen.update(f.encode() + fh.read())
    with zipfile.ZipFile(os.path.join(out, "engine.zip")) as z:
        for name in sorted(z.namelist()):
            seen.update(name.encode() + z.read(name))
    build_id = seen.hexdigest()[:12]
    for f, links in {**LINKS, "sw.js": ["__BUILD__"]}.items():
        path = os.path.join(out, f)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        for link in links:
            assert text.count(link) >= 1, f"{link} not found in {f}"
            text = text.replace(link, build_id if link == "__BUILD__" else f'{link[:-1]}?v={build_id}"')
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    return build_id


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--pyodide", required=True)
    a.add_argument("--out", default="site")
    x = a.parse_args()
    build(x.pyodide, x.out)
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(x.out) for f in fs)
    print(f"built {x.out}: {size / 1e6:.1f} MB")
