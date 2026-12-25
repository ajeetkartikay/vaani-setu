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
    shutil.copytree(os.path.join(ROOT, "static"), out, ignore=shutil.ignore_patterns("Poppins-*"))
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
    stamp_worker(out)
    open(os.path.join(out, ".nojekyll"), "w").close()


def stamp_worker(out: str) -> None:
    """Name the offline cache after the content, so a new build replaces the old copy on every phone."""
    seen = hashlib.sha256()
    for folder, dirs, files in os.walk(out):
        dirs.sort()
        for f in sorted(files):
            if f != "engine.zip":   # its bytes carry file times; the app folder is hashed below instead
                with open(os.path.join(folder, f), "rb") as fh:
                    seen.update(f.encode() + fh.read())
    with zipfile.ZipFile(os.path.join(out, "engine.zip")) as z:
        for name in sorted(z.namelist()):
            seen.update(name.encode() + z.read(name))
    path = os.path.join(out, "sw.js")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    assert "__BUILD__" in text, "build marker not found in sw.js"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text.replace("__BUILD__", seen.hexdigest()[:12]))


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--pyodide", required=True)
    a.add_argument("--out", default="site")
    x = a.parse_args()
    build(x.pyodide, x.out)
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(x.out) for f in fs)
    print(f"built {x.out}: {size / 1e6:.1f} MB")
