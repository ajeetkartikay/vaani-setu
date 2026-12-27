import test from "node:test"; import assert from "node:assert/strict"; import { interview } from "../static/form-talk.js"; import * as V from "../static/form-voice.js"; import { districts, lookup } from "../static/pins-find.js"; import * as C from "../static/form-checks.js";
const IDS = ["name", "contact", "trade", "person", "shop", "home", "dates", "goods"], CHECK = { first: C.name, mobile: C.mobile, email: C.email, road: C.words, town: C.town, born: C.born, pin: (v, d) => C.pin(v, d.state) };
/** Runs the interview against a list of [question, spoken answer]. Nothing is touched, so every step has to come from the voice. */
async function talk(answers, d = {}) {
  let at = 0, asked = "", filled = false, problem = null; const today = "2026-12-26", said = [];
  const f = { ids: IDS, at: () => at, d: () => d, today: () => today, label: (k) => k, shown: (k) => d[k], problem: (k) => !!(d[k] && CHECK[k] && (CHECK[k](d[k], d, { today }) || {}).bad), trial: (k, v) => (CHECK[k] ? CHECK[k](v[k], { ...d, ...v }, { today }) : null), put(v, part) { if (part) return; Object.assign(d, v); for (const [p, a, b] of [["pin", "state", "district"], ["h_pin", "hState", "h_district"]]) if (v[p] && lookup(v[p])[0]) { d[a] = d[a] || lookup(v[p])[0].state; d[b] = d[b] || lookup(v[p])[0].district; } }, mark() {}, areas: () => ({ own: ["Ashok Nagar", "Lohia Nagar"], around: ["Kankarbagh", "Danapur"] }), states: Object.keys(C.PIN), districts: (k) => districts(d[k === "district" ? "state" : "hState"] || ""), jump(i) { at = i; }, finish() { filled = true; }, status(s, x) { if (s === "off" && x) problem = x; } };
  const see = { lang: () => "en", stop() {}, tell: async (x) => { said.push(x); asked = x; return true; }, listen: async () => { const i = answers.findIndex(([q]) => asked.includes(q)); return i < 0 ? {} : typeof answers[i][1] === "string" ? { text: answers.splice(i, 1)[0][1], others: [] } : answers.splice(i, 1)[0][1]; } };
  await interview(f, see).go(); return { d, filled, said: said.join(" | "), left: answers.length, problem };
}
const REST = [["shop called", "skip"], ["father", "Suresh Verma"], ["birth", "9 June 1999"], ["gender", "male"], ["PIN code", "800020"], ["town, village", "Kankarbagh"], ["road or street", "Station Road"], ["building number", "12"], ["same address", "yes"], ["business start", "1 April 2019"], ["sales limit", "today"], ["sell the most", "soap and tea"]];
test("the whole form is filled without touching anything", async () => {
  const r = await talk([["full name", "Ramesh"], ["Is that the full name", "Ramesh Varma"], ["mobile", "no, Ramesh Verma"], ["mobile", "98765"], ["remaining", "43210"], ["email", "ramesh at gmail dot com"], ["Is that right", "yes"], ...REST, ["match your papers", "mobile number"], ["mobile number?", "99887 76655"], ["match your papers", "yes"]], { state: "Bihar" });
  assert.ok(r.filled, r.said); assert.equal(r.left, 0); assert.deepEqual([r.d.first, r.d.last, r.d.mobile, r.d.email, r.d.born, r.d.pin, r.d.goods2], ["Ramesh", "Verma", "9988776655", "ramesh@gmail.com", "1999-06-09", "800020", "Tea"]);
  assert.ok(!r.said.includes("Which State is your shop in"), "a State already known is not asked again");
});
test("nothing is filled in as done without a spoken yes", async () => { const r = await talk([["full name", "Ramesh Verma"], ["mobile", "9876543210"], ["email", "r at gmail dot com"], ["Is that right", "yes"], ...REST], { state: "Bihar" }); assert.equal(r.filled, false); });
test("a wrong answer is explained and asked again", async () => { const r = await talk([["full name", "Ramesh Verma"], ["mobile", "1234567890"], ["10 digits", "9876543210"]]); assert.equal(r.d.mobile, "9876543210"); });
test("a blocked microphone stops the interview and says why", async () => { const r = await talk([["full name", { problem: "blocked" }]]); assert.equal(r.problem, "blocked"); });
const START = [["full name", "Ajeet Kumar"], ["mobile", "9876543210"], ["email", "a at gmail dot com"], ["Is that right", "yes"], ["shop called", "skip"]];
test("a stray word is not taken as father's name", async () => { const r = await talk([...START, ["father", "And"], ["father", "My father's name is Naveen Kumar Singh"]]); assert.equal(r.d.father, "Naveen Kumar Singh"); assert.ok(r.said.includes("Naveen Kumar Singh. What is your date of birth")); });
test("one word of a name is checked before moving on", async () => { const r = await talk([...START, ["father", "Navin"], ["Is that the full name", "Navin Kumar Singh"]]); assert.equal(r.d.father, "Navin Kumar Singh"); });
test("a late or corrected answer goes to its own field", async () => {
  const r = await talk([...START, ["father", "Anand Lal"], ["date of birth", "my father's name is Navin Kumar Singh"], ["date of birth", "9 June 1999"], ["gender", "change my father's name"], ["father", "Naveen Kumar Singh"], ["gender", "male"], ["PIN code", "my father's name is N A V I N"]]);
  assert.equal(r.d.father, "Navin Kumar Singh", r.said); assert.equal(r.d.born, "1999-06-09"); assert.equal(r.d.gender, "Male"); assert.equal(r.d.pin, undefined);
});
test("two answers in one sentence", async () => { const r = await talk([["full name", "my name is Ajeet Kumar and my father's name is Navin Kumar Singh"], ["mobile", "my mobile number is 98765 43210 and my email is a at gmail dot com"]]); assert.deepEqual([r.d.first, r.d.last, r.d.father, r.d.mobile, r.d.email], ["Ajeet", "Kumar", "Navin Kumar Singh", "9876543210", "a@gmail.com"]); assert.ok(r.said.includes("shop called") && !r.said.includes("email address")); });
test("a date said in two parts", async () => { const r = await talk([...START, ["father", "Navin Kumar"], ["birth", "9 June"], ["with the year", "1999"]]); assert.equal(r.d.born, "1999-06-09"); });
test("an answer the microphone was unsure of is checked", async () => { const r = await talk([...START, ["father", { text: "Naveen Kumar", others: [], sure: 0.4 }], ["Is that right", "no"], ["father", "Navin Kumar"]]); assert.equal(r.d.father, "Navin Kumar"); });
test("what was heard is said when it does not fit", async () => { const r = await talk([...START, ["father", "Navin Kumar"], ["birth", "blue"]]); assert.ok(r.said.includes("I heard: blue")); });
test("the PIN code gives the State and the district, and they are not asked", async () => {
  const r = await talk([...START.slice(0, 4), ...REST, ["match your papers", "my mobile number is 99887 76655"], ["match your papers", "yes"]].filter((x, i, l) => l.findIndex((y) => y[0] === x[0] && y[1] === x[1]) === i));
  assert.deepEqual([r.d.district, r.d.state, r.d.pin, r.d.mobile, r.filled], ["Patna", "Bihar", "800020", "9988776655", true], r.said); assert.ok(!/Which district|Which State/.test(r.said)); assert.match(r.said, /8 0 0 0 2 0: Patna, Bihar/);
});
test("everyday talk and numbers do not become a town, a road or a shop name", async () => {
  const r = await talk([...START.slice(0, 4), ["shop called", "2023 they start"], ["shop called", "skip"], ...REST.slice(1, 5), ["town, village", "Now"], ["town, village", "Kankarbagh"], ["road or street", "23"], ["road or street", "Station Road"]]);
  assert.deepEqual([r.d.trade || "", r.d.town, r.d.road], ["", "Kankarbagh", "Station Road"], r.said);
});
test("an area and an email that came back a little wrong are put right, and asked about", async () => {
  const r = await talk([["full name", "Ramesh Verma"], ["mobile", "9876543210"], ["email", "ramish.verma@gmail.com"], ["ramesh dot verma", "yes"], ["shop called", "skip"], ...REST.slice(1, 5), ["town, village", "Kakarba."], ["Kankarbagh. Is that right", "haan"], ["road or street", "Station Road"], ["building number", "Dukan number baarah."]]);
  assert.deepEqual([r.d.email, r.d.town, r.d.building], ["ramesh.verma@gmail.com", "Kankarbagh", "Dukan Number 12"], r.said);
});
test("a suggestion that was refused is not made again", async () => {
  const r = await talk([["full name", "Ramesh Verma"], ["mobile", "9876543210"], ["email", "ramish@gmail.com"], ["ramesh at gmail", "no"], ["email", "ramish@gmail.com"], ["r a m i s h at gmail", "yes"], ["shop called", "skip"]]);
  assert.equal(r.d.email, "ramish@gmail.com", r.said);
});
