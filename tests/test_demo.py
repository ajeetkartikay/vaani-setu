"""The public demo: same engine, five scenario buttons, English captions, and a build that needs no server."""
import re
import json
import os
import subprocess
import sys
import zipfile

import pytest
from fastapi.testclient import TestClient

from app import webapi
from app.main import app

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def play(d):
    r = webapi.start("hi")
    out = [r]
    for t in d["turns"]:
        r = webapi.turn(r["session"]["id"], t["say"])
        out.append(r)
    return out


def test_buttons_use_the_evaluated_scripts():
    with open(os.path.join(ROOT, "eval/scenarios.json"), encoding="utf-8") as fh:
        scripts = {s["id"]: s["turns"] for s in json.load(fh)["scenarios"]}
    assert len(webapi.demos()) == 5
    for d in webapi.demos():
        assert [t["say"] for t in d["turns"]] == scripts[d["id"]] and all(t["en"] for t in d["turns"])


def test_every_button_ends_where_its_label_says_with_captions_all_the_way():
    for d in webapi.demos():
        rs = play(d)
        assert rs[-1]["session"]["decision"]["status"] == d["ends"]
        for r in rs:
            assert r["session"]["lang"] == "hi" and r["say_by"]["en"]
            assert not any("\u0900" <= c <= "\u097f" for c in r["say_by"]["en"]), r["say_by"]["en"]


def test_the_flip_shows_before_and_after():
    hit = [r["session"]["impact"] for r in play(webapi.demos()[0]) if r["session"]["impact"]][0]
    assert hit["changes"] == [{"name": "Sales this year", "from": "₹34 lakh", "to": "₹43 lakh"}]
    assert (hit["status_from"], hit["status_to"]) == ("NOT_REQUIRED", "REQUIRED")


def test_captions_do_not_touch_the_real_conversation():
    r = webapi.start("hi")
    sid = r["session"]["id"]
    r = webapi.turn(sid, "Lucknow mein kirana hai")
    assert len([t for t in r["session"]["transcript"] if t["who"] == "user"]) == 1
    assert f"{sid}-en" not in webapi.dialog.SESSIONS


def test_server_build_uses_the_same_calls():
    c = TestClient(app)
    assert "Vaani Setu" in c.get("/").text and c.get("/app.js").status_code == 200
    sid = c.post("/api/call/start", json={"lang": "hi"}).json()["session"]["id"]
    assert c.post("/api/call/turn", json={"sid": sid, "text": "Lucknow mein kirana hai"}).json()["session"]["pending"]
    assert c.post("/api/call/set_doc", json={"sid": sid, "doc": "nonsense", "status": "have"}).status_code == 422
    assert c.post("/api/call/dossier", json={"sid": "nope"}).status_code == 404
    assert c.post("/api/call/_finish", json={}).status_code == 404


def test_browser_bundle_runs_without_server_packages(tmp_path):
    fake = tmp_path / "py"
    fake.mkdir()
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import build_demo
    for f in build_demo.RUNTIME:
        (fake / f).write_bytes(b"x")
    build_demo.build(str(fake), str(tmp_path / "site"))
    with zipfile.ZipFile(tmp_path / "site/engine.zip") as z:
        z.extractall(tmp_path / "engine")
    code = ("import sys\nfor m in ('httpx','fastapi','fpdf','pydantic'): sys.modules[m]=None\n"
            "from app import webapi; r=webapi.start('hi'); webapi.turn(r['session']['id'],'Lucknow mein kirana hai'); print(len(webapi.about()['demos']))")
    out = subprocess.run([sys.executable, "-c", code], cwd=tmp_path / "engine", capture_output=True, text=True)
    assert out.stdout.strip() == "5", out.stderr


def test_every_situation_and_shop_type_has_a_credited_photo():
    photos = os.path.join(ROOT, "static", "photos")
    js = open(os.path.join(ROOT, "static", "app.js"), encoding="utf-8").read()
    case = re.search(r"const CASE = \{(.*?)\};", js, re.S).group(1)
    for d in webapi.demos():
        assert re.search(rf"\b{d['id']}:", case), d["id"]
    credits = set(re.findall(r"^\| ([a-z]+) \|", open(os.path.join(photos, "CREDITS.md"), encoding="utf-8").read(), re.M))
    named = set(re.findall(r':\s*"([a-z]+)"', case))
    kinds = re.search(r"const KINDS = \[(.*?)\];\n", js, re.S).group(1)
    renamed = dict(re.findall(r'(\w+): "(\w+)"', re.search(r"const PICTURE = \{(.*?)\}", js).group(1)))
    named |= {renamed.get(k, k) for k in re.findall(r'\["([a-z]+)", "[A-Z]', kinds)}
    for f in ("app.js", "app.css", "index.html"):
        named |= set(re.findall(r"photos/([a-z]+)(?:-s|-wide)?\.webp", open(os.path.join(ROOT, "static", f), encoding="utf-8").read()))
    assert len(named) >= 13 and named <= credits
    files = {f for f in os.listdir(photos) if f.endswith(".webp")}
    assert {re.sub(r"(-s|-wide)?\.webp$", "", f) for f in files} == credits
    for name in credits:
        assert {f"{name}.webp", f"{name}-s.webp"} <= files


def test_the_offline_list_is_complete(tmp_path):
    fake = tmp_path / "py"
    fake.mkdir()
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import build_demo
    for f in build_demo.RUNTIME:
        (fake / f).write_bytes(b"x")
    build_demo.build(str(fake), str(tmp_path / "site"))
    worker = (tmp_path / "site/sw.js").read_text(encoding="utf-8")
    assert "__BUILD__" not in worker
    shell = re.search(r"const SHELL = \[(.*?)\];", worker, re.S).group(1)
    for f in re.findall(r'"([^"]+)"', shell):
        assert (tmp_path / "site" / f).exists(), f
    for icon in json.loads((tmp_path / "site/manifest.webmanifest").read_text(encoding="utf-8"))["icons"]:
        assert (tmp_path / "site" / icon["src"]).exists()


def test_composition_is_worded_as_a_possibility_in_every_language():
    said = play(webapi.demos()[0])
    en, hi = " ".join(r["say_by"]["en"] or "" for r in said), " ".join(r["say"] for r in said)
    assert "You may be eligible for composition" in en and "looks right" not in en
    assert "कंपोजीशन के योग्य हो सकते हैं" in hi and "ठीक लगता है" not in hi


def test_an_unresolved_case_can_change_an_answer():
    unclear = next(d for d in webapi.demos() if d["ends"] == "AMBIGUOUS")
    s = play(unclear)[-1]["session"]
    assert s["phase"] == "done" and not s["rechecking"]
    assert "ecom_intra_only" in [r["fact"] for r in s["fact_rows"] if r["can_change"]]
    r = webapi.ask_again(s["id"], "ecommerce")
    assert r["session"]["rechecking"] and r["say_by"]["en"].startswith("Do you sell through")
    r = webapi.turn(s["id"], "nahi")
    assert r["session"]["pending"] == {"ecommerce": False}
    r = webapi.turn(s["id"], "haan")
    assert r["session"]["decision"]["status"] == "NOT_REQUIRED" and not r["session"]["rechecking"]


def test_the_same_answer_again_repeats_the_unresolved_result():
    unclear = next(d for d in webapi.demos() if d["ends"] == "AMBIGUOUS")
    for fact, lines, first in (("ecommerce", ["haan"], "That's what I already had"), ("ecom_intra_only", ["pata nahi"], "That's what I already had"),
                               ("turnover_current", ["34 lakh"], "That's what I already had"), ("turnover_current", ["36 lakh", "haan"], "Updated. My answer stays the same")):
        sid = play(unclear)[-1]["session"]["id"]
        webapi.ask_again(sid, fact)
        for x in lines:
            r = webapi.turn(sid, x)
        assert r["say_by"]["en"].startswith(first) and "I can't decide this yet" in r["say_by"]["en"], (fact, r["say_by"]["en"])
        assert r["session"]["decision"]["status"] == "AMBIGUOUS" and r["session"]["phase"] == "done" and not r["session"]["rechecking"]


def test_ask_again_rejects_what_was_never_answered():
    sid = webapi.start("hi")["session"]["id"]
    for fact in ("turnover_current", "escalate_flags", "id"):
        with pytest.raises(ValueError):
            webapi.ask_again(sid, fact)


def test_a_new_build_never_pairs_with_files_saved_from_an_old_one(tmp_path, monkeypatch):
    fake = tmp_path / "py"
    fake.mkdir()
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import build_demo
    for f in build_demo.RUNTIME:
        (fake / f).write_bytes(b"x")

    def links(out):
        build_demo.build(str(fake), str(out))
        pages = {f: (out / f).read_text(encoding="utf-8") for f in ("index.html", "app.js", "engine-worker.js")}
        found = {k: re.search(rf"{re.escape(k)}\?v=(\w+)", pages[f]).group(1) for f, k in
                 (("index.html", "app.css"), ("index.html", "app.js"), ("app.js", "engine-worker.js"), ("engine-worker.js", "engine.zip"))}
        assert len(set(found.values())) == 1
        return found["app.js"]

    first = links(tmp_path / "a")
    assert links(tmp_path / "b") == first                    # the same files give the same name
    (fake / "pyodide.mjs").write_bytes(b"changed")
    assert links(tmp_path / "c") != first
    assert TestClient(app).get("/app.js").headers["cache-control"] == "no-cache"
