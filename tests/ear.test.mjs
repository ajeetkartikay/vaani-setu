import test from "node:test"; import assert from "node:assert/strict"; import { detector, wav } from "../static/ear.js"; import * as C from "../static/form-checks.js"; import * as V from "../static/form-voice.js"; import { lookup, districts } from "../static/pins-find.js";
const tone = (a, n = 960) => Float32Array.from({ length: n }, (_, i) => a * Math.sin(i / 5));
test("speech is told from the room", () => { const hears = detector(); for (let i = 0; i < 60; i++) assert.equal(hears(tone(0.004)).loud, false); hears(tone(0.12)); hears(tone(0.12)); assert.equal(hears(tone(0.12)).loud, true); assert.equal(hears(tone(0.004)).loud, false); });
test("the recording is a 16 kHz WAV", async () => { const b = wav([tone(0.5, 48000)], 48000), v = new DataView(await b.arrayBuffer()); assert.equal(b.size, 44 + 32000); assert.equal(v.getUint32(24, true), 16000); });
test("an email as speech engines write it", () => { for (const [x, want] of [["ravi96 at the red gmail.com can please", "ravi96@gmail.com"], ["ravi 96 at the rate gmail dot com", "ravi96@gmail.com"], ["ravi at gmail", "ravi@gmail.com"], ["my email is ravi_k at the rate of yahoo dot co dot in", "ravi_k@yahoo.co.in"], ["ravi@gmail.com", "ravi@gmail.com"]]) { assert.equal(V.email(x), want, x); assert.equal(C.email(want), null); } });
test("an email that cannot be right is refused", () => { for (const x of ["ravi96@theredgmail.comcanplease", "ravi@gmail", "ravi@gmaill.com", "ravi@shop.comcan"]) assert.ok(C.email(x).bad, x); });
test("places and names", () => { for (const x of ["Now", "3", "2023 They Start", "ok please"]) assert.ok(C.words(x).bad, x); for (const x of ["Kankarbagh", "Sharma Store", "Gali 23", "Start Mobile"]) assert.equal(C.words(x), null, x); assert.ok(C.town("bihar").warn); assert.equal(C.town("Delhi"), null); });
test("PIN codes", () => { assert.deepEqual(lookup("800020"), [{ state: "Bihar", district: "Patna" }]); assert.equal(lookup("280000").length, 0); assert.ok(C.pin("280000", "Uttar Pradesh").bad); for (const s of Object.keys(C.PIN)) assert.ok(districts(s).length, s); });
test("a district by its sound", () => { const b = districts("Bihar"); for (const [x, want] of [["patna", "Patna"], ["पटना", "Patna"], ["nalanda district", "Nalanda"], ["mujaffarpur", "Muzaffarpur"], ["bhabua", "Kaimur (Bhabua)"], ["now", null], ["bihar", null]]) assert.equal(V.district(x, b), want, x); });
test("an HSN code says what it is for", () => { assert.equal(C.chapter("45"), "cork"); assert.equal(C.chapter("1902"), "biscuits, noodles, bakery"); assert.equal(C.chapter("8517"), "electrical goods and phones"); assert.equal(C.chapter("9405"), "furniture and lamps"); assert.equal(C.chapter("6403"), "shoes"); assert.ok(C.hsn("77").bad); assert.equal(C.hsn("1905"), null); });
test("digits said in Hindi, written in English letters", () => assert.equal(V.digits("nau aath chaar zero nau paanch"), "984095"));
test("a short yes that came back as a sigh", () => { for (const x of ["Ah.", "H.", "हाँ।", "हान।", "Hahn."]) assert.equal(V.yesNo(V.plainYes(x)), "yes", x); for (const x of ["Hmm", "No.", "नहीं।", "a shop", "Patna"]) assert.equal(V.plainYes(x), x); });
test("areas by sound", async () => {
  const { default: post, NEARBY } = await import("../static/areas/80.js"), own = (p) => post[p].split("|"), around = NEARBY.split("|");
  for (const [x, pin, want] of [["Kakarba.", "800020", "Kankarbagh"], ["Kankaborg.", "800020", "Kankarbagh"], ["Kakkarbagh.", "800020", "Kankarbagh"], ["Danapur Can.", "801503", "Danapur Cantt"], ["Danapur", "801503", "Danapur"], ["Behar Sharif.", "803101", "Biharsharif"], ["Station Road", "800020", null], ["Sharma", "800020", null], ["yes", "800020", null]]) assert.equal(V.area(x, own(pin), around), want, x);
});
test("other spellings of a name", () => { assert.deepEqual(V.spellings("Ajit"), ["Ajeet"]); assert.deepEqual(V.spellings("Patna"), []); });
test("an email follows the person's own name only when it sounds the same", () => { const n = ["Ajeet", "", "Kumar"]; assert.equal(V.likeName("ajitkumar96@gmail.com", n), "ajeetkumar96@gmail.com"); assert.equal(V.likeName("sharmastore@yahoo.com", n), "sharmastore@yahoo.com"); assert.equal(V.likeName("amit@gmail.com", n), "amit@gmail.com"); });
test("numbers at the end of a shop number, and an eight heard as H", () => { assert.equal(V.house("Shop number twelve."), "Shop Number 12"); assert.equal(V.house("Dukan number baarah."), "Dukan Number 12"); assert.equal(V.house("12"), "12"); assert.equal(V.digits("H03116"), "803116"); });
test("today, however it was written", () => { for (const [x, want] of [["आज।", "2026-12-27"], ["Aaj.", "2026-12-27"], ["Today.", "2026-12-27"], ["आज से 10 दिन पहले।", "2026-12-17"], ["10 दिन पहले।", "2026-12-17"], ["15 अगस्त 1985।", "1985-08-15"]]) assert.equal(V.date(x, "2026-12-27"), want, x); });
test("a gender heard short", () => { assert.equal(V.gender("पर"), "Male"); assert.equal(V.gender("MAIL"), "Male"); assert.equal(V.gender("महिला।"), "Female"); });
// The person near the phone and somebody else in the shop, as loudness per 20 ms: words are bumps, pauses are near zero.
import { nearest } from "../static/ear.js";
const speech = (loud, seconds, start = 0) => Array.from({ length: seconds * 50 }, (_, i) => ((i + start) % 20 < 15 ? loud * (0.7 + 0.3 * Math.sin((i + start) / 3)) : loud * 0.05));
function room(parts, known = 0) {          // each part is [whose, how loud, seconds]
  const who = nearest(known), whose = [], near = []; for (const [name, loud, s] of parts) for (const e of speech(loud, s)) { whose.push(name); near.push(who.add(Math.max(e, 0.002), e > 0.01)); }
  const g = who.gains(), share = (name) => { const l = g.filter((_, i) => whose[i] === name); return l.reduce((a, b) => a + b, 0) / l.length; }; return { share, near, whose, who };
}
for (const other of [0.02, 0.03, 0.04, 0.05]) for (const known of [0, 0.15]) test(`somebody else at ${Math.round(other / 0.0015)}% of the person's loudness is turned down (${known ? "later answer" : "first answer"})`, () => {
  const r = room([["other", other, 1.5], ["own", 0.15, 2], ["other", other, 3]], known); assert.ok(r.share("own") > 0.97, `own ${r.share("own")}`); assert.ok(r.share("other") < 0.3, `other ${r.share("other")}`);
  assert.ok(!r.near.slice(-100).includes(true), "their talk must not keep the answer open");
});
for (const own of [0.02, 0.05, 0.1, 0.3]) test(`in a quiet room nothing is changed, however softly the person speaks (${own})`, () => { const r = room([["silence", 0, 1], ["own", own, 2], ["own", own * 0.3, 1], ["silence", 0, 1]]); assert.equal(r.share("own"), 1); });
test("a knock on the counter does not turn the person down", () => { const who = nearest(); for (const e of speech(0.1, 1)) who.add(e, e > 0.01); for (let i = 0; i < 3; i++) who.add(0.9, true); let n = 0; for (const e of speech(0.1, 1)) n += who.add(e, e > 0.01); assert.ok(n > 20, String(n)); });
for (const [known, e, waited, want] of [[0, 0.02, 0, true], [0.15, 0.03, 1, false], [0.15, 0.07, 1, true], [0.15, 0.03, 5, true], [0.15, 0.01, 5, false]]) test(`who starts an answer: ${e} when the person is usually ${known}, after ${waited} s`, () => assert.equal(nearest(known).starts(e, waited), want));
// The whole of hear(), with a made-up microphone and a made-up server.
import { ear } from "../static/ear.js";
async function listen(parts, { kind = "chat", reply = () => ({ ok: true, json: async () => ({ transcript: "Patna" }) }), patience = () => 300 } = {}) {
  const port = {}, posts = [], real = { now: performance.now.bind(performance), url: URL.createObjectURL, off: URL.revokeObjectURL, fetch: globalThis.fetch }; let clock = 0;
  globalThis.AudioContext = class { state = "running"; sampleRate = 16000; audioWorklet = { addModule: async () => {} }; createMediaStreamSource() { return { connect() {} }; } close() {} };
  globalThis.AudioWorkletNode = class { port = port; };
  Object.defineProperty(globalThis, "navigator", { configurable: true, value: { mediaDevices: { getUserMedia: async () => ({ active: true, getTracks: () => [] }) } } });
  URL.createObjectURL = () => "blob:x"; URL.revokeObjectURL = () => {}; performance.now = () => clock; globalThis.fetch = async (u, o) => { posts.push(o.body); return reply(posts.length); };
  try {
    let done = null; const e = ear(), got = e.hear({ kind, terms: ["Patna"], lang: "hi", patience, ready() {}, level() {}, thinking() {} }).then((v) => { done = v; }); await new Promise((f) => setTimeout(f, 5));
    for (const [loud, s] of parts) for (let i = 0; i < s * 50 && !done; i++) { clock += 20; port.onmessage({ data: Float32Array.from({ length: 320 }, (_, k) => loud * Math.sin(k / 3)) }); if (i % 10 === 0) await new Promise((f) => setTimeout(f, 0)); }
    await Promise.race([got, new Promise((f) => setTimeout(f, 30))]); return { done, posts, at: clock / 1000 };
  } finally { performance.now = real.now; URL.createObjectURL = real.url; URL.revokeObjectURL = real.off; globalThis.fetch = real.fetch; }
}
test("an answer is recorded, sent once and returned", async () => { const r = await listen([[0, 0.6], [0.2, 1], [0, 2]]); assert.deepEqual(r.done, { text: "Patna" }); assert.equal(r.posts.length, 1); assert.equal(r.posts[0].get("kind"), "chat"); assert.equal(r.posts[0].get("terms"), '["Patna"]'); assert.ok(r.posts[0].get("audio").size > 32000); });
test("silence ends by itself and nothing is sent", async () => { const r = await listen([[0, 9]]); assert.deepEqual(r.done, {}); assert.equal(r.posts.length, 0); });
test("going on after a short pause gives one answer from the whole recording", async () => { const r = await listen([[0, 0.5], [0.2, 0.8], [0, 0.6], [0.2, 0.8], [0, 3]], { patience: () => 1200 }); assert.deepEqual(r.done, { text: "Patna" }); assert.equal(r.posts.length, 2); assert.ok(r.posts[1].get("audio").size > r.posts[0].get("audio").size); });
test("someone who goes on talking does not keep the answer open", async () => { const r = await listen([[0.003, 0.5], [0.2, 1], [0.04, 9]]); assert.deepEqual(r.done, { text: "Patna" }); assert.ok(r.at < 4, `ended after ${r.at} s`); });
test("a yes is never waited for longer than a few seconds", async () => { const r = await listen([[0, 0.5], [0.2, 20]], { kind: "yesno" }); assert.ok(r.done && r.at < 10, `ended after ${r.at} s`); });
for (const status of [402, 429, 500, 503]) test(`the server says ${status}: the caller is told, so the browser can listen`, async () => { const r = await listen([[0, 0.5], [0.2, 1], [0, 3]], { reply: () => ({ ok: false, status }) }); assert.deepEqual(r.done, { failed: true }); });
