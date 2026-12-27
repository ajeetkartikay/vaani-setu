"""The draft form: its checks run in the browser, and nothing typed into it may reach the engine or a language model."""
import os
import re
import shutil
import subprocess

import pytest

from app import webapi
from app.dialog import _redact
from app.rules import STATES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(*path):
    with open(os.path.join(ROOT, *path), encoding="utf-8") as fh:
        return fh.read()


@pytest.mark.skipif(not shutil.which("node"), reason="node is not installed")
@pytest.mark.parametrize("name", ["form-checks", "form-voice", "form-talk", "ear", "form-everything"])
def test_each_detail_typed_or_spoken(name):
    r = subprocess.run(["node", "--test", f"tests/{name}.test.mjs"], cwd=ROOT, capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-1000:]


def test_every_state_has_its_pin_codes():
    table = read("static", "form-checks.js").split("export const PIN = {")[1].split("};")[0]
    assert {x.lower() for x in re.findall(r'"([A-Z][A-Za-z ]+)":', table)} == set(STATES)


def test_details_never_leave_the_page():
    for f in ("form.js", "form-checks.js", "form-voice.js", "form-talk.js", "pins.js", "pins-find.js"):
        code = read("static", f)
        assert not re.search(r"fetch\(|engine\.|localStorage|sessionStorage|XMLHttpRequest|sendBeacon|store\.", code), f


def test_the_form_never_asks_for_a_pan_aadhaar_otp_or_bank_account():
    code = read("static", "form.js")
    fields = set(re.findall(r"\b(\w+): \{ l: \[", code))
    assert {"first", "mobile", "pin", "began"} <= fields and not fields & {"pan", "aadhaar", "otp", "account", "account2", "ifsc", "bankType"}
    sid = webapi.start("en")["session"]["id"]
    for x in webapi.demos()[0]["turns"]:
        webapi.turn(sid, x["say"])
    m = webapi.dossier(sid)["mock_reg01"]
    assert "yourself on the GST portal" in m["Part A"]["PAN"] and "yourself on the GST portal" in m["Part B"]["18 Bank accounts"]


def test_identity_details_are_removed_from_the_chat():
    text = _redact("mera PAN ABCPS1234K hai, phone +91 98765 43210, mail ramesh@example.com, sales 4300000")
    assert not re.search(r"ABCPS|98765|ramesh", text) and "4300000" in text
    for harmless in ("34 lakh", "sales are 4300000 rupees", "pin code 226018 mein", "GST 2017 mein aaya"):
        assert "removed" not in _redact(harmless)


def test_fill_the_form_is_offered_only_when_a_form_is_needed():
    sid = webapi.start("en")["session"]["id"]
    assert "Fill my form" not in webapi.turn(sid, "please fill it and submit it for me")["say"]
    sid = webapi.start("en")["session"]["id"]
    for x in webapi.demos()[0]["turns"]:
        r = webapi.turn(sid, x["say"])
    assert r["session"]["phase"] == "done" and r["session"]["decision"]["status"] == "REQUIRED", r["say"]
    say = webapi.turn(sid, "submit it for me")["say"]
    assert "can't file" in say and "Fill my form" in say


def test_the_person_is_told_where_spoken_answers_go():
    app, form = read("static", "app.js"), read("static", "form.js")
    assert "formMicNote" in app and re.search(r'formMicNote: \["[^"]*Google', app) and re.search(r'formMicSarvam: \["[^"]*Sarvam AI[^"]*Google', app) and re.search(r'micSarvam: \["[^"]*Sarvam AI[^"]*Google', app)
    assert "a speech service hears what you say" in form
    assert "legal advice" not in app + form
