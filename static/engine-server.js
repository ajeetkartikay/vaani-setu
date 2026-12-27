// Talks to the FastAPI server. The host may stop the server and start it again, so a call waits while it starts, and a
// conversation that the restart lost is rebuilt from the answers this page still has.
const KEEP = new Set(["turn", "set_lang", "set_consent", "set_doc", "ask_again"]), WAIT = 90_000;

export function serverEngine(waking, { get = (...x) => fetch(...x), pause = (ms) => new Promise((r) => { setTimeout(r, ms); }) } = {}) {
  const now = {}, said = {};          // the page's name for a conversation -> the server's name, and what was done in it
  async function send(name, args) {
    const from = Date.now(); let told = false;
    for (;;) {
      let r = null; try { r = await get(`api/call/${name}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(args) }); } catch { /* no answer at all */ }
      const ours = r && /json/.test(r.headers.get("content-type") || "");          // an error page from the host is not our answer
      if (ours) { if (told) waking(false); if (r.ok) return r.json(); const e = new Error((await r.json().catch(() => ({}))).detail || r.statusText); e.status = r.status; throw e; }
      if (Date.now() - from > WAIT) { if (told) waking(false); throw new Error("the server did not start"); }
      if (!told) { told = true; waking(true); } await pause(2500);
    }
  }
  async function rebuild(sid) {
    const { start, steps } = said[sid], r = await send("start", start); now[sid] = r.session.id;
    for (const [name, args] of steps) await send(name, { ...args, sid: now[sid] });
  }
  const named = (r, sid) => { if (r && r.session) r.session.id = sid; return r; };
  async function call(name, args = {}) {
    if (name === "start") { const r = await send(name, args); said[r.session.id] = { start: args, steps: [] }; now[r.session.id] = r.session.id; return r; }
    const sid = args.sid; if (!sid || !said[sid]) return send(name, args);
    let r; try { r = await send(name, { ...args, sid: now[sid] }); } catch (e) { if (e.status !== 404) throw e; await rebuild(sid); r = await send(name, { ...args, sid: now[sid] }); }
    if (KEEP.has(name)) said[sid].steps.push([name, args]); return named(r, sid);
  }
  return { ready: Promise.resolve(), call };
}
