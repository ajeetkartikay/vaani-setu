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

/** The person holding the phone is nearer than anyone else in the shop, so their voice is the loudest one. This follows how loud
 * that voice is. Other people's talk does not keep an answer open, and is turned down before the recording is sent.
 * `known` is how loud the person was in earlier answers. When two people talk at the same moment, nothing here can part them. */
export function nearest(known = 0) {
  const levels = [], loudest = []; let smooth = 0, top = 0;
  // `top` is the loudest sixth of a second, so a single knock on the counter does not count.
  const share = 0.35, reach = 8;          // under about a third of the person's own level is somebody else; keep a little around each word
  return {
    /** Is this frame the person? `loud` is what the detector said about it. */
    add(e, loud) { smooth = smooth * 0.75 + e * 0.25; levels.push(smooth); if (loud && (loudest.length < 8 || smooth > loudest[0])) { loudest.push(smooth); loudest.sort((a, b) => a - b); if (loudest.length > 8) loudest.shift(); if (loudest.length === 8) top = loudest[0]; } return loud && smooth >= share * top; },
    /** Loud enough to be the person starting to answer. Someone who now speaks more softly is let in after `waited` seconds. */
    starts: (e, waited) => e >= known * (waited < 4 ? 0.4 : 0.15),
    level: () => top,
    /** How much of each frame to keep: all of the person's own words, almost nothing of the talk between and after them. In a room where nobody else talks, everything. */
    gains() {
      const runs = []; levels.forEach((v, i) => { if (v < share * top) return; const last = runs.at(-1); if (last && i - last.to <= 8) { last.to = i; last.top = Math.max(last.top, v); } else runs.push({ from: i, to: i, top: v }); });
      const rest = levels.filter((v, i) => !runs.some((r) => i >= r.from && i <= r.to)).sort((a, b) => a - b), room = rest.length ? rest[Math.floor(rest.length * 0.6)] : 0;
      if (room < Math.max(0.006, 0.08 * top)) return levels.map(() => 1);
      const mine = runs.filter((r) => r.top >= 0.42 * top), g = levels.map((_, i) => (mine.some((r) => i >= r.from - reach && i <= r.to + reach) ? 1 : 0.03));
      return g.map((v, i) => (v + (g[i - 1] ?? v) + (g[i + 1] ?? v)) / 3);
    },
  };
}
const power = (x) => { let e = 0; for (const v of x) e += v * v; return Math.sqrt(e / x.length); };

export function ear() {
  let voice = 0;          // how loud this person usually is
  let ctx = null, stream = null, node = null, sink = null, opening = null, cancel = null;
  async function open() {
    if (stream && stream.active && ctx.state !== "closed") { if (ctx.state === "suspended") await ctx.resume(); return; }
    if (!opening) opening = (async () => {
      stream = await navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true, autoGainControl: true, voiceIsolation: true } });
      ctx = new AudioContext(); if (ctx.state === "suspended") await ctx.resume();
      const url = URL.createObjectURL(new Blob([WORKLET], { type: "text/javascript" })); await ctx.audioWorklet.addModule(url); URL.revokeObjectURL(url);
      node = new AudioWorkletNode(ctx, "tap"); node.port.onmessage = (e) => { if (sink) sink(e.data); }; ctx.createMediaStreamSource(stream).connect(node);
    })().finally(() => { opening = null; });
    await opening;
  }
  function stop() { if (cancel) cancel(); }
  function close() { stop(); if (stream) stream.getTracks().forEach((t) => t.stop()); if (ctx && ctx.state !== "closed") ctx.close(); stream = ctx = node = null; }

  /** One answer. `patience(words)` is how much quiet ends it. Resolves with { text }, {} for silence, or { failed } or { blocked }. */
  // How long one answer may take, in seconds. A yes needs no more than a few; the service takes at most 30.
  const LONGEST = { yesno: 8, choice: 8, number: 16, date: 16, name: 16, email: 22 };
  async function hear({ kind, terms, lang, patience, ready, level, thinking }) {
    stop(); let gone = false; const early = () => { gone = true; }; cancel = early;
    try { await open(); } catch (e) { return e.name === "NotAllowedError" ? { blocked: true } : { failed: true }; }
    if (gone) return new Promise(() => {}); ready();
    return new Promise((done) => {
      const rate = ctx.sampleRate, size = Math.round(rate * FRAME), loudNow = detector(), before = [], kept = [], who = nearest(voice), begun = performance.now(), longest = LONGEST[kind] || 26, abort = new AbortController();
      let rest = new Float32Array(0), speaking = false, quiet = 0, asked = 0, answer = null, need = 0, spoke = 0, over = false;
      const end = (v) => { if (over) return; over = true; sink = null; cancel = null; abort.abort(); done(v); };
      cancel = () => { if (over) return; over = true; sink = null; cancel = null; abort.abort(); };          // cut off: the caller has moved on
      async function ask() {
        const mine = asked += 1, g = who.gains(), form = new FormData(); form.append("audio", wav(kept.map((f, i) => (g[i] > 0.99 ? f : f.map((v) => v * g[i]))), rate), "a.wav"); form.append("kind", kind); form.append("lang", lang || ""); form.append("terms", JSON.stringify(terms || [])); thinking();
        const slow = setTimeout(() => { if (mine === asked) end({ failed: true }); }, 8000);
        try {
          const r = await fetch("/api/stt", { method: "POST", body: form, signal: abort.signal }); clearTimeout(slow); if (!r.ok) throw new Error(r.status);
          const j = await r.json(); if (over || mine !== asked) return; answer = (j.transcript || "").trim(); need = answer ? patience(answer) : 0; settle();
        } catch { clearTimeout(slow); if (!over && mine === asked) end({ failed: true }); }
      }
      /** The words are back. Take them if enough quiet has passed for this kind of answer, or go on listening for the rest. */
      function settle() { if (answer === null || speaking) return; if (!answer) { if (quiet > 1.2) end({}); return; } if (quiet * 1000 >= need) { voice = voice ? voice * 0.6 + who.level() * 0.4 : who.level(); end({ text: answer }); } }
      sink = (x) => {
        const all = new Float32Array(rest.length + x.length); all.set(rest); all.set(x, rest.length); let i = 0;
        for (; i + size <= all.length; i += size) {
          const f = all.slice(i, i + size), e = power(f), { loud: any, level: l } = loudNow(f); level(l);
          if (!spoke) { before.push(f); if (before.length > 0.5 / FRAME) before.shift(); if (any && who.starts(e, (performance.now() - begun) / 1000)) { spoke = performance.now(); speaking = true; quiet = 0; kept.push(...before); before.forEach((x) => who.add(power(x), false)); } else if (performance.now() - begun > 8000) return end({}); continue; }
          kept.push(f); const loud = who.add(e, any); if (loud) { if (!speaking) { speaking = true; answer = null; asked += 1; } quiet = 0; } else quiet += any ? FRAME / 2 : FRAME;          // a voice trailing off may still be the person's
          if (speaking && quiet >= 0.45) { speaking = false; ask(); }          // a short pause: get the words now, and keep listening meanwhile
          if (kept.length * FRAME > longest) { const talking = speaking; speaking = false; quiet = 9; sink = () => {}; if (talking) ask(); else settle(); return; }          // someone else may be talking on and on
        }
        rest = all.slice(i); settle();
      };
    });
  }
  return { hear, stop, close, open };
}
