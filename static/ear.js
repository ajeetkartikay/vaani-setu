// The better ear: records one answer, sends it to our server, which passes it to Sarvam's speech recognition (built for Indian
// languages). The microphone stays open between questions, and the last half second is kept, so the first word is not lost.
// The caller switches to the browser's own recognition when this fails. Nothing is stored here or on our server.
const RATE = 16000, FRAME = 0.02;
const WORKLET = `registerProcessor("tap", class extends AudioWorkletProcessor { process([i]) { if (i[0]) this.port.postMessage(i[0].slice(0)); return true; } });`;

/** 16 kHz mono WAV from pieces of sound recorded at another rate. */
export function wav(pieces, from) {
  const n = pieces.reduce((a, p) => a + p.length, 0), all = new Float32Array(n); let at = 0; for (const p of pieces) { all.set(p, at); at += p.length; }
  const step = from / RATE, out = new Int16Array(Math.floor(n / step));
  for (let i = 0; i < out.length; i++) { let sum = 0, c = 0; for (let j = Math.floor(i * step); j < Math.min(n, Math.floor((i + 1) * step) || 1); j++) { sum += all[j]; c++; } out[i] = Math.max(-1, Math.min(1, c ? sum / c : 0)) * 32767; }
  const head = new DataView(new ArrayBuffer(44)), put = (o, s) => [...s].forEach((c, i) => head.setUint8(o + i, c.charCodeAt(0)));
  put(0, "RIFF"); head.setUint32(4, 36 + out.length * 2, true); put(8, "WAVEfmt "); head.setUint32(16, 16, true); head.setUint16(20, 1, true); head.setUint16(22, 1, true); head.setUint32(24, RATE, true); head.setUint32(28, RATE * 2, true); head.setUint16(32, 2, true); head.setUint16(34, 16, true); put(36, "data"); head.setUint32(40, out.length * 2, true);
  return new Blob([head, out], { type: "audio/wav" });
}

/** Tells speech from the room's own noise, frame by frame. */
export function detector() {
  let floor = 0.004, run = 0;
  return (x) => { let e = 0; for (const v of x) e += v * v; e = Math.sqrt(e / x.length); const loud = e > Math.max(0.009, floor * 3.2); if (!loud) floor = Math.min(0.05, floor * 0.96 + e * 0.04); else floor = Math.min(0.05, floor * 1.0006); run = loud ? run + 1 : 0; return { loud: run >= 3, level: Math.min(1, e / 0.12) }; };
}

export function ear() {
  let ctx = null, stream = null, node = null, sink = null, opening = null, cancel = null;
  async function open() {
    if (stream && stream.active && ctx.state !== "closed") { if (ctx.state === "suspended") await ctx.resume(); return; }
    if (!opening) opening = (async () => {
      stream = await navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true, autoGainControl: true } });
      ctx = new AudioContext(); if (ctx.state === "suspended") await ctx.resume();
      const url = URL.createObjectURL(new Blob([WORKLET], { type: "text/javascript" })); await ctx.audioWorklet.addModule(url); URL.revokeObjectURL(url);
      node = new AudioWorkletNode(ctx, "tap"); node.port.onmessage = (e) => { if (sink) sink(e.data); }; ctx.createMediaStreamSource(stream).connect(node);
    })().finally(() => { opening = null; });
    await opening;
  }
  function stop() { if (cancel) cancel(); }
  function close() { stop(); if (stream) stream.getTracks().forEach((t) => t.stop()); if (ctx && ctx.state !== "closed") ctx.close(); stream = ctx = node = null; }

  /** One answer. `patience(words)` is how much quiet ends it. Resolves with { text }, {} for silence, or { failed } or { blocked }. */
  async function hear({ kind, terms, lang, patience, ready, level, thinking }) {
    stop(); let gone = false; const early = () => { gone = true; }; cancel = early;
    try { await open(); } catch (e) { return e.name === "NotAllowedError" ? { blocked: true } : { failed: true }; }
    if (gone) return new Promise(() => {}); ready();
    return new Promise((done) => {
      const rate = ctx.sampleRate, size = Math.round(rate * FRAME), loudNow = detector(), before = [], kept = [], begun = performance.now(), abort = new AbortController();
      let rest = new Float32Array(0), speaking = false, quiet = 0, asked = 0, answer = null, need = 0, spoke = 0, over = false;
      const end = (v) => { if (over) return; over = true; sink = null; cancel = null; abort.abort(); done(v); };
      cancel = () => { if (over) return; over = true; sink = null; cancel = null; abort.abort(); };          // cut off: the caller has moved on
      async function ask() {
        const mine = asked += 1, form = new FormData(); form.append("audio", wav(kept, rate), "a.wav"); form.append("kind", kind); form.append("lang", lang || ""); form.append("terms", JSON.stringify(terms || [])); thinking();
        const slow = setTimeout(() => { if (mine === asked) end({ failed: true }); }, 8000);
        try {
          const r = await fetch("/api/stt", { method: "POST", body: form, signal: abort.signal }); clearTimeout(slow); if (!r.ok) throw new Error(r.status);
          const j = await r.json(); if (over || mine !== asked) return; answer = (j.transcript || "").trim(); need = answer ? patience(answer) : 0; settle();
        } catch { clearTimeout(slow); if (!over && mine === asked) end({ failed: true }); }
      }
      /** The words are back. Take them if enough quiet has passed for this kind of answer, or go on listening for the rest. */
      function settle() { if (answer === null || speaking) return; if (!answer) { if (quiet > 1.2) end({}); return; } if (quiet * 1000 >= need) end({ text: answer }); }
      sink = (x) => {
        const all = new Float32Array(rest.length + x.length); all.set(rest); all.set(x, rest.length); let i = 0;
        for (; i + size <= all.length; i += size) {
          const f = all.slice(i, i + size), { loud, level: l } = loudNow(f); level(l);
          if (!spoke) { before.push(f); if (before.length > 0.5 / FRAME) before.shift(); if (loud) { spoke = performance.now(); speaking = true; quiet = 0; kept.push(...before); } else if (performance.now() - begun > 8000) return end({}); continue; }
          kept.push(f); if (loud) { if (!speaking) { speaking = true; answer = null; asked += 1; } quiet = 0; } else quiet += FRAME;
          if (speaking && quiet >= 0.45) { speaking = false; ask(); }          // a short pause: get the words now, and keep listening meanwhile
          if (kept.length * FRAME > 26) { const talking = speaking; speaking = false; quiet = 9; sink = () => {}; if (talking) ask(); else settle(); return; }          // the service takes at most 30 seconds
        }
        rest = all.slice(i); settle();
      };
    });
  }
  return { hear, stop, close, open };
}
