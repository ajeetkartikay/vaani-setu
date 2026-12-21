"""Vaani Setu API. Run: uvicorn app.main:app --reload"""
from __future__ import annotations

import os
import time

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import dialog, llm, pack, retrieval
from .voice import speech

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app = FastAPI(title="Vaani Setu", version="0.1.0")
app.mount("/static", StaticFiles(directory=os.path.join(ROOT, "static")), name="static")


class NewSession(BaseModel):
    lang: str = "hi"


class Turn(BaseModel):
    session: str
    text: str


class TTS(BaseModel):
    text: str
    lang: str = "hi"


@app.get("/")
def index():
    return FileResponse(os.path.join(ROOT, "static", "index.html"))


@app.get("/api/health")
def health():
    return {"ok": True, "llm": llm.enabled(), "sarvam_stt": speech.stt_available(), "sarvam_tts": speech.tts_enabled(),
            "sources_as_of": retrieval.corpus().get("_as_of")}


@app.post("/api/session")
def session(body: NewSession):
    _, r = dialog.new_session(body.lang)
    return r


def _get(sid: str) -> dialog.Session:
    s = dialog.SESSIONS.get(sid)
    if not s:
        raise HTTPException(404, "session not found")
    return s


@app.post("/api/turn")
def turn(body: Turn):
    _get(body.session)
    if len(body.text) > 1000:
        raise HTTPException(413, "too long")
    return dialog.turn(body.session, body.text)


@app.get("/api/pack/{sid}.md", response_class=PlainTextResponse)
def pack_md(sid: str):
    return pack.to_markdown(pack.build(_get(sid)))


@app.get("/api/pack/{sid}.pdf")
def pack_pdf(sid: str):
    p = pack.build(_get(sid))
    return Response(pack.to_pdf(p), media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="{p["id"]}.pdf"'})


@app.get("/api/pack/{sid}")
def pack_json(sid: str):
    return pack.build(_get(sid))


@app.get("/api/sources")
def sources():
    return retrieval.corpus()


@app.get("/api/search")
def search(q: str):
    return retrieval.search(q, k=3)


@app.post("/api/stt")
async def stt(audio: UploadFile = File(...), lang: str = Form("hi")):
    if not speech.stt_available():
        raise HTTPException(503, "server speech not configured; the browser microphone is used instead")
    data = await audio.read()
    t0 = time.perf_counter()
    try:
        r = speech.transcribe(data, audio.filename or "a.webm", audio.content_type or "audio/webm", lang)
    except Exception as e:  # noqa: BLE001
        return JSONResponse({"error": str(e)[:200]}, status_code=502)
    r["ms"] = round((time.perf_counter() - t0) * 1000)
    return r


@app.post("/api/tts")
def tts(body: TTS):
    if not speech.tts_enabled():
        return Response(status_code=204)
    try:
        return Response(speech.synthesize(body.text, body.lang), media_type="audio/wav")
    except Exception:  # noqa: BLE001
        return Response(status_code=204)
