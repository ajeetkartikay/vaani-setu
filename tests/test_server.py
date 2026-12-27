"""Every address the server answers: what it gives, and what it does with bad input."""
import pytest
from fastapi.testclient import TestClient

from app import main, webapi


@pytest.fixture
def web(monkeypatch):
    monkeypatch.setattr(main, "_seen", {})
    return TestClient(main.app)


def call(web, name, **args):
    return web.post(f"/api/call/{name}", json=args)


@pytest.fixture
def sid(web):
    return call(web, "start", lang="en").json()["session"]["id"]


@pytest.mark.parametrize("path", ["/", "/app.js", "/app.css", "/form.js", "/form-voice.js", "/form-talk.js", "/form-checks.js", "/pins.js", "/pins-find.js", "/ear.js", "/engine-server.js", "/areas/80.js"])
def test_the_page_and_its_parts_are_served(web, path):
    r = web.get(path)
    assert r.status_code == 200 and len(r.content) > 200 and r.headers.get("x-vaani-setu")


@pytest.mark.parametrize("path", ["/api/health", "/api/sources", "/api/search?q=limit"])
def test_open_information(web, path):
    assert web.get(path).status_code == 200


@pytest.mark.parametrize("path", ["/.env", "/../app/main.py", "/app/main.py", "/%2e%2e/requirements.txt", "/api/nothing", "/.git/config"])
def test_nothing_else_can_be_read(web, path):
    r = web.get(path)
    assert r.status_code == 404, r.text[:80]


@pytest.mark.parametrize("name,args", [("start", {"lang": "hi"}), ("about", {}), ("source", {"pid": "CGST-S22-1"})])
def test_calls_without_a_conversation(web, name, args):
    assert call(web, name, **args).status_code == 200


@pytest.mark.parametrize("name,args", [("turn", {"text": "Bihar"}), ("set_lang", {"lang": "hi"}), ("set_consent", {"cloud_llm": False}), ("set_doc", {"doc": "pan", "status": "have"}), ("dossier", {}), ("dossier_text", {})])
def test_calls_inside_a_conversation(web, sid, name, args):
    assert call(web, name, sid=sid, **args).status_code == 200


@pytest.mark.parametrize("name", ["turn", "set_lang", "set_consent", "set_doc", "ask_again", "dossier", "dossier_text"])
def test_a_conversation_that_is_gone_is_a_404_so_the_page_can_rebuild_it(web, name):
    assert call(web, name, sid="nothere").status_code == 404


@pytest.mark.parametrize("name,args,status", [
    ("call", {}, 404), ("_finish", {}, 404), ("hear", {"text": "x"}, 404), ("__class__", {}, 404), ("os", {}, 404), ("start", {"nope": 1}, 422), ("source", {}, 422), ("source", {"pid": "nope"}, 404), ("source", {"pid": "_as_of"}, 404),
])
def test_unknown_calls_and_wrong_input(web, name, args, status):
    assert call(web, name, **args).status_code == status


@pytest.mark.parametrize("name,args", [("set_doc", {"doc": "x", "status": "have"}), ("set_doc", {"doc": "pan", "status": "x"}), ("ask_again", {"fact": "nope"}), ("ask_again", {"fact": "state"}), ("ask_again", {"fact": "__dict__"}), ("turn", {}), ("turn", {"text": 5}), ("turn", {"text": None}), ("turn", {"text": ["a"]})])
def test_wrong_input_inside_a_conversation_never_crashes_it(web, sid, name, args):
    assert call(web, name, sid=sid, **args).status_code == 422
    assert call(web, "turn", sid=sid, text="Bihar").json()["session"]["pending"] == {"state": "bihar"}


@pytest.mark.parametrize("kind", ["md", "pdf", "json"])
def test_the_report_can_be_downloaded(web, sid, kind):
    r = web.get(f"/api/pack/{sid}" + ("" if kind == "json" else f".{kind}"))
    assert r.status_code == 200 and len(r.content) > 500
    assert web.get("/api/pack/nothere" + ("" if kind == "json" else f".{kind}")).status_code == 404


def test_one_visitor_cannot_use_up_the_server(web):
    codes = {web.get("/api/search?q=x").status_code for _ in range(main.PER_MINUTE + 3)}
    assert codes == {200, 429} and web.get("/api/health").status_code == 200


def test_two_people_never_see_each_others_answers(web):
    a, b = (call(web, "start", lang="en").json()["session"]["id"] for _ in range(2))
    call(web, "turn", sid=a, text="Bihar")
    call(web, "turn", sid=a, text="yes")
    assert call(web, "turn", sid=b, text="hello").json()["session"]["facts"].get("state") is None


@pytest.mark.parametrize("lang", ["en", "hi", "xx", "", "HI"])
def test_any_language_code_gives_a_working_start(web, lang):
    r = call(web, "start", lang=lang)
    assert r.status_code == 200 and r.json()["say"] and r.json()["session"]["lang"] in webapi.dialog.LANGS


@pytest.mark.parametrize("header", ["x-content-type-options", "referrer-policy"])
def test_the_page_carries_the_usual_protections(web, header):
    assert web.get("/").headers.get(header)


def test_two_quick_taps_do_not_lose_the_conversation(web, sid, monkeypatch):
    """A second answer can arrive while the first is still being worked out. The throw-away copies must not share a name."""
    real, inside = webapi.dialog.turn, []

    def turn(x, text, **k):
        if x != sid and not inside:                # the first copy is at work: the second tap comes in now
            inside.append(0)
            inside[0] = call(web, "turn", sid=sid, text="sweets").status_code
        return real(x, text, **k)

    monkeypatch.setattr(webapi.dialog, "turn", turn)
    assert call(web, "turn", sid=sid, text="Bihar").status_code == 200
    assert inside == [200]
