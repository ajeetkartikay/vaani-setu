import test from "node:test"; import assert from "node:assert/strict"; import { interview } from "../static/form-talk.js"; import * as C from "../static/form-checks.js";
const IDS = ["name", "contact", "trade", "person", "shop", "home", "dates", "goods"], CHECK = { first: C.name, mobile: C.mobile, email: C.email, born: C.born, pin: (v, d) => C.pin(v, d.state) };
/** Runs the interview against a list of [question, spoken answer]. Nothing is touched, so every step has to come from the voice. */
async function talk(answers, d = {}) {
  let at = 0, asked = "", filled = false, problem = null; const today = "2026-12-26", said = [];
  const f = { ids: IDS, at: () => at, d: () => d, today: () => today, label: (k) => k, shown: (k) => d[k], problem: (k) => !!(d[k] && CHECK[k] && (CHECK[k](d[k], d, { today }) || {}).bad), trial: (k, v) => (CHECK[k] ? CHECK[k](v[k], { ...d, ...v }, { today }) : null), put(v, part) { if (!part) Object.assign(d, v); }, mark() {}, jump(i) { at = i; }, finish() { filled = true; }, status(s, x) { if (s === "off" && x) problem = x; } };
  const see = { lang: () => "en", stop() {}, tell: async (x) => { said.push(x); asked = x; return true; }, listen: async () => { const i = answers.findIndex(([q]) => asked.includes(q)); return i < 0 ? {} : typeof answers[i][1] === "string" ? { text: answers.splice(i, 1)[0][1], others: [] } : answers.splice(i, 1)[0][1]; } };
  await interview(f, see).go(); return { d, filled, said: said.join(" | "), left: answers.length, problem };
}
const REST = [["shop called", "skip"], ["father", "Suresh Verma"], ["birth", "9 June 1999"], ["gender", "male"], ["building number", "12"], ["road or street", "Station Road"], ["town, village", "Kankarbagh"], ["Which district", "Patna"], ["PIN", "800020"], ["same address", "yes"], ["business start", "1 April 2019"], ["sales limit", "today"], ["sell the most", "soap and tea"]];
test("the whole form is filled without touching anything", async () => {
  const r = await talk([["full name", "Ramesh"], ["mobile", "no, Ramesh Verma"], ["mobile", "98765"], ["remaining", "43210"], ["email", "ramesh at gmail dot com"], ...REST, ["match your papers", "mobile number"], ["mobile number?", "99887 76655"], ["match your papers", "yes"]], { state: "Bihar" });
  assert.ok(r.filled, r.said); assert.equal(r.left, 0); assert.deepEqual([r.d.first, r.d.last, r.d.mobile, r.d.email, r.d.born, r.d.pin, r.d.goods2], ["Ramesh", "Verma", "9988776655", "ramesh@gmail.com", "1999-06-09", "800020", "Tea"]);
  assert.ok(!r.said.includes("Which State is your shop in"), "a State already known is not asked again");
});
test("nothing is filled in as done without a spoken yes", async () => { const r = await talk([["full name", "Ramesh"], ["mobile", "9876543210"], ["email", "r at gmail dot com"], ...REST], { state: "Bihar" }); assert.equal(r.filled, false); });
test("a wrong answer is explained and asked again", async () => { const r = await talk([["full name", "Ramesh"], ["mobile", "1234567890"], ["10 digits", "9876543210"]]); assert.equal(r.d.mobile, "9876543210"); });
test("a blocked microphone stops the interview and says why", async () => { const r = await talk([["full name", { problem: "blocked" }]]); assert.equal(r.problem, "blocked"); });
