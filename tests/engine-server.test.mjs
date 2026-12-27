import test from "node:test"; import assert from "node:assert/strict"; import { serverEngine } from "../static/engine-server.js";
const json = (v, status = 200) => new Response(JSON.stringify(v), { status, headers: { "content-type": "application/json" } }), down = () => new Response("<h1>502</h1>", { status: 502, headers: { "content-type": "text/html" } });
test("a call waits while the server starts", async () => {
  let n = 0; const told = [], e = serverEngine((x) => told.push(x), { get: async () => { n += 1; if (n === 1) return down(); if (n === 2) throw new TypeError("network"); if (n === 3) return new Response("<p>loading", { status: 200, headers: { "content-type": "text/html" } }); return json({ rules: 14 }); }, pause: async () => {} });
  assert.deepEqual(await e.call("about"), { rules: 14 }); assert.deepEqual(told, [true, false]);
});
test("a restart in the middle of a conversation loses nothing", async () => {
  let live = {}, id = 0; const get = async (url, o) => { const name = url.split("/").pop(), a = JSON.parse(o.body); if (name === "start") { live[`s${++id}`] = []; return json({ session: { id: `s${id}` } }); } if (!live[a.sid]) return json({ detail: "not found" }, 404); live[a.sid].push(a.text); return json({ session: { id: a.sid }, all: [...live[a.sid]] }); };
  const e = serverEngine(() => {}, { get, pause: async () => {} }), sid = (await e.call("start", { lang: "hi" })).session.id; await e.call("turn", { sid, text: "one" }); await e.call("turn", { sid, text: "two" });
  live = {}; const r = await e.call("turn", { sid, text: "three" }); assert.deepEqual(r.all, ["one", "two", "three"]); assert.equal(r.session.id, sid); assert.deepEqual((await e.call("turn", { sid, text: "four" })).all.length, 4);
});
test("the server's own errors are not waited on", async () => { let n = 0; const e = serverEngine(() => {}, { get: async () => { n += 1; return json({ detail: "wrong input" }, 422); }, pause: async () => {} }); await assert.rejects(e.call("about"), /wrong input/); assert.equal(n, 1); });
