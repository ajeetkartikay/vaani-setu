// The draft form by voice: ask one question, listen, write the answer into its field, read it back with the next question.
// Saying "no" corrects the last answer, so nothing has to be touched. This file sends nothing itself. What the browser does
// with the sound is explained to the person before the first use (see formMicNote in app.js).
import * as V from "./form-voice.js";

const spaced = (x) => x.split("").join(" "), spell = (x) => x.replace(/@/g, " at ").replace(/\./g, " dot ").replace(/_/g, " underscore ").replace(/-/g, " dash ");
/** An email read back so that a wrong letter is heard: "r a m i s h at gmail dot com". The person's own name, already checked, is said as a word. */
const mail = (x, d) => { const [local, host] = x.split("@"), own = ["first", "middle", "last"].map((k) => (d[k] || "").toLowerCase()).filter((w) => w.length > 2); return spell(`${local.replace(/[a-z]+/g, (w) => (w.length < 3 || w.length > 14 || own.includes(w) || own.join("") === w ? w : spaced(w)))}@${host || ""}`); };
const one = (k, ask, what, more = {}) => ({ ks: [k], ask, what, take: (x) => { const v = (more.as || V.text)(x); return v ? { [k]: v } : null; }, english: true, ...more });
const num = (k, ask, what, len, more = {}) => one(k, ask, what, { len, as: V.digits, read: (v) => spaced(v[k]), ...more });
const when = (k, ask, what) => ({ ks: [k], date: true, ask, what, take: (x, today) => { const v = V.date(x, today); return v ? { [k]: v } : null; }, read: (v, lang) => V.dateWords(v[k], lang), hint: ["Say the day, the month and the year, like 9 June 1999.", "दिन, महीना और साल बोलिए, जैसे 9 जून 1999।"] });
// `english`: the real form is in English letters, so these answers are listened to in Indian English, which also writes Hindi names well.
const Q = {
  name: { ks: ["first", "middle", "last"], english: true, ask: ["What is your full name, as printed on your PAN card?", "PAN कार्ड पर छपा आपका पूरा नाम क्या है?"], what: /\b(my |full )?name\b|नाम/i, person: true, take: V.fullName, read: (v) => [v.first, v.middle, v.last].filter(Boolean).join(" ") },
  mobile: num("mobile", ["What is your mobile number?", "आपका मोबाइल नंबर क्या है?"], /mobile|phone|मोबाइल|फ़ोन|फोन/i, 10), email: one("email", ["What is your email address?", "आपका ईमेल पता क्या है?"], /e-?mail|ईमेल/i, { as: V.email, read: (v, lang, d) => mail(v.email, d), hint: ["Say it like ramesh at gmail dot com.", "ऐसे बोलिए: ramesh at gmail dot com।"] }),
  trade: one("trade", ["What is your shop called? If it has no name, say skip.", "आपकी दुकान का नाम क्या है? नाम न हो तो छोड़ो बोलिए।"], /shop('s)? name|trade|दुकान का नाम/i, { free: true }),
  father: one("father", ["What is your father's full name?", "आपके पिता का पूरा नाम क्या है?"], /father|papa|pita|पिता/i, { as: V.name, person: true }), born: when("born", ["What is your date of birth?", "आपकी जन्म तारीख़ क्या है?"], /birth|janm|जन्म/i),
  gender: one("gender", ["What is your gender: male, female or other?", "आपका लिंग क्या है: पुरुष, महिला या अन्य?"], /gender|लिंग/i, { as: V.gender, english: false }),
  building: one("building", ["What is the shop or building number?", "दुकान या मकान नंबर क्या है?"], /building|shop number|दुकान नंबर|मकान/i, { as: V.house }), road: one("road", ["Which road or street is it on?", "किस सड़क या गली में है?"], /road|street|सड़क|गली/i),
  town: one("town", ["Which town, village or area?", "कौन सा शहर, गाँव या मोहल्ला?"], /town|village|area|city|शहर|गाँव|मोहल्ला/i), district: one("district", ["Which district?", "कौन सा ज़िला?"], /district|zila|ज़िला|जिला/i),
  state: one("state", ["Which State is your shop in?", "आपकी दुकान किस राज्य में है?"], /state|राज्य/i, { as: V.state, english: false }), pin: num("pin", ["What is the shop's PIN code?", "दुकान का PIN कोड क्या है?"], /pin|पिन/i, 6),
  homeSame: { ks: ["homeSame"], yn: true, ask: ["Is your home at the same address as the shop? Say yes or no.", "क्या आपका घर भी दुकान के पते पर है? हाँ या नहीं बोलिए।"], what: /home|house|घर/i, take: (x) => { const a = V.yesNo(x) || (/\bsame\b|वही|इसी/.test(x) ? "yes" : /different|other|अलग|दूसर/.test(x) ? "no" : null); return a ? { homeSame: a === "yes" ? "Yes" : "No" } : null; } },
  h_building: one("h_building", ["What is the house number?", "मकान नंबर क्या है?"], null, { as: V.house }), h_road: one("h_road", ["Which road or street is your home on?", "घर किस सड़क या गली में है?"]), h_town: one("h_town", ["Which town, village or area is your home in?", "घर किस शहर, गाँव या मोहल्ले में है?"]),
  h_district: one("h_district", ["Which district is your home in?", "घर किस ज़िले में है?"]), hState: one("hState", ["Which State is your home in?", "घर किस राज्य में है?"], null, { as: V.state, english: false }), h_pin: num("h_pin", ["What is your home's PIN code?", "घर का PIN कोड क्या है?"], null, 6),
  began: when("began", ["On which date did the business start?", "कारोबार किस तारीख़ को शुरू हुआ?"], /start|began|शुरू/i), liable: when("liable", ["On which date did you cross the sales limit, or begin the sale that needs registration?", "किस तारीख़ को बिक्री सीमा से ऊपर गई, या वह बिक्री शुरू हुई जिसके लिए रजिस्ट्रेशन चाहिए?"], /necessary|limit|registration|सीमा|रजिस्ट्रेशन/i),
  goods: { ks: ["goods1", "goods2", "goods3", "goods4", "goods5"], english: true, ask: ["What do you sell the most? Say up to five items, like biscuits, soap and tea.", "सबसे ज़्यादा क्या बिकता है? पाँच तक सामान बोलिए, जैसे बिस्कुट, साबुन और चाय।"], what: /goods|item|sell|सामान|बिक/i, take: (x) => { const v = V.items(x); return v.length ? Object.fromEntries([1, 2, 3, 4, 5].map((n) => [`goods${n}`, v[n - 1] || ""])) : null; }, read: (v) => Object.values(v).filter(Boolean).join(", ") },
};
for (const k of ["building", "road", "town", "district", "h_building", "h_road", "h_town", "h_district"]) Q[k].place = k.startsWith("h_") ? ["hState", "h_pin"] : ["state", "pin"];
const STEP = { name: ["name"], contact: ["mobile", "email"], trade: ["trade"], person: ["father", "born", "gender"], shop: ["pin", "state", "district", "town", "road", "building"], home: ["homeSame"], dates: ["began", "liable"], goods: ["goods"] };
const HOME = ["h_pin", "hState", "h_district", "h_town", "h_road", "h_building"];
const W = {
  hello: ["If I write something wrong, say no.", "कुछ ग़लत लिखूँ तो नहीं बोलिए।"], sorry: ["Let's fix that.", "इसे ठीक करते हैं।"], miss: ["I didn't get that.", "यह समझ नहीं आया।"], need: ["The form needs this one.", "फ़ॉर्म में यह ज़रूरी है।"],
  rest: ["Say the remaining digits.", "बाकी अंक बोलिए।"], keep: ["Say yes to keep it, or say it again.", "ऐसे ही रखना है तो हाँ बोलिए, या फिर से बताइए।"], check: ["Let me read it back.", "एक बार पढ़कर सुनाता हूँ।"], known: ["as you told me", "जैसा आपने बताया"],
  heard: [(x) => `I heard: ${x}.`, (x) => `मैंने सुना: ${x}।`], whole: ["Is that the full name? Say yes, or say the full name again.", "क्या यही पूरा नाम है? हाँ बोलिए, या पूरा नाम फिर बोलिए।"], right: ["Is that right? Say yes, or say it again.", "क्या यह सही है? हाँ बोलिए, या फिर से बोलिए।"], restDate: ["Say the whole date, with the year.", "पूरी तारीख़ बोलिए, साल के साथ।"],
  spell: ["Names can be spelled in more than one way, so check them on the screen. To correct one, say father's name and then its letters.", "नाम की स्पेलिंग कई तरह से लिखी जाती है, इसलिए स्क्रीन पर देख लीजिए। ठीक करनी हो तो पिता का नाम बोलकर उसके अक्षर बोलिए।"],
  sure: ["Does all of this match your papers? Say yes, or say what to change, like mobile number.", "क्या यह सब आपके कागज़ों से मिलता है? हाँ बोलिए, या बताइए क्या बदलना है, जैसे मोबाइल नंबर।"], which: ["Which one should I change? Say its name, like date of birth. Say yes if all is right.", "क्या बदलना है? नाम बोलिए, जैसे जन्म तारीख़। सब सही हो तो हाँ बोलिए।"], typeIt: ["You can also type this one.", "इसे लिख भी सकते हैं।"],
};

/** `f` is the form: at(), ids, d(), put(values), problem(k), label(k), mark(k), jump(step), finish(), today(). `see` speaks and listens. */
export function interview(f, see) {
  let on = false, turn = 0, greeted = false, fixing = false, trail = [], skipped = new Set(), refused = new Set();
  const lang = () => see.lang(), w = (p) => p[lang() === "hi" ? 1 : 0], t = (k) => w(W[k]);
  const list = (i = f.at()) => { const id = f.ids[i]; return id ? [...STEP[id], ...(id === "home" && f.d().homeSame === "No" ? HOME : [])] : []; };
  const open = (n) => (Q[n].ks.every((k) => !f.d()[k]) && !skipped.has(n)) || f.problem(Q[n].ks[0], true), stepOf = (n) => f.ids.findIndex((id, i) => STEP[id].includes(n) || (id === "home" && HOME.includes(n)));
  const read = (n) => { const v = Object.fromEntries(Q[n].ks.map((k) => [k, f.d()[k] || ""])); return Q[n].read ? Q[n].read(v, lang(), f.d()) : f.shown(Q[n].ks[0]) || ""; };
  /** What is read back: a PIN code comes with the State and district it stands for, so a wrong digit is noticed. */
  const back = (n) => { const p = Q[n].len === 6 && f.d()[Q[n].ks[0]] ? (n === "pin" ? ["district", "state"] : ["h_district", "hState"]).map((k) => f.d()[k]).filter(Boolean).join(", ") : ""; return p ? `${read(n)}: ${p}` : read(n); };
  const join = (...x) => x.filter(Boolean).map((v) => (/[.?!।:]$/.test(v) ? v : `${v}${lang() === "hi" ? "।" : "."}`)).join(" ");
  function pause() { on = false; turn += 1; see.stop(); f.status("off"); }

  /** The question after `n`: the rest of this step, then the next step, then the review. */
  function after(n) {
    const l = list(), from = n ? l.indexOf(n) + 1 : 0, next = l.slice(from).find((x) => open(x) && !(fixing && Q[x].free)); if (next) return next;
    if (fixing) { fixing = false; f.jump(f.ids.length); return "again"; }
    for (let i = f.at() + 1; i < f.ids.length; i++) { const x = list(i).find(open); if (x) { f.jump(i); return x; } }
    f.jump(f.ids.length); return "review";
  }
  const everything = () => f.ids.flatMap((_, i) => list(i)).filter((n) => read(n)).map((n) => `${f.label(n === "name" ? "name" : n === "goods" ? "goods" : Q[n].ks[0])}: ${read(n)}`);
  const question = (n) => (n === "review" ? join(t("check"), ...everything(), t("spell"), t("sure")) : n === "again" ? t("sure") : w(Q[n].ask));

  /** How long to stay quiet before an answer counts as finished. A half-said answer gets more time, a complete one less. */
  const patience = (q, part) => (x) => {
    if (V.command(x) || V.yesNo(x)) return 450; if (V.unfinished(x) || V.noise(x)) return 3000; if (!q) return 900;
    if (q.len) return (part + V.digits(x)).length >= q.len ? 450 : 1900; if (q.date) return V.date(x, f.today()) && /\d{4}|[a-z\u0900-\u097f]$/i.test(x) ? 600 : 2000;
    if (q.ks[0] === "email") return /\.(com|in|org|net)$/.test(V.email(x)) ? 700 : 2200; if (q.person) return V.name(x).includes(" ") ? 900 : 2000; return q.english ? 1000 : 600;
  };
  /** What one sentence means for question `n`: { v, p } or null. */
  function reading(n, x) {
    const q = Q[n], k = q.ks[0]; let extra = {}, said = x;
    if (q.person) { const s = V.spelled(x, read(n)); if (s) said = s; }
    if (q.place) { const a = V.address(x), [st, pin] = q.place; if (a.rest && (a.state || a.pin)) { said = a.rest; if (a.state) extra[st] = a.state; if (a.pin) extra[pin] = a.pin; } }
    if (/district$/.test(k)) {          // one of the real districts of that State, or nothing
      const names = f.districts(k); if (names.length) { const hit = V.district(said, names); if (!hit) return null; return { v: { ...extra, [k]: hit }, p: null }; }
    }
    const v = q.take(said, f.today()); if (!v) return null; let unsure = false;
    // A better spelling of what was heard: an area on the list of this PIN code, or the person's own name inside the email. Refused once, it is not offered again.
    const { own, around } = /town$/.test(k) ? f.areas(k) : {}, likely = own ? V.area(v[k], own, around) : k === "email" ? V.likeName(v[k], ["first", "middle", "last"].map((n) => f.d()[n] || "")) : null;
    if (likely && likely !== v[k] && !refused.has(likely)) { unsure = likely.toLowerCase().replace(/[^a-z]/g, "") !== v[k].toLowerCase().replace(/[^a-z]/g, ""); v[k] = likely; } if (q.len === 10) v[k] = v[k].replace(/^(?:91|0)(?=\d{10}$)/, "");
    return { unsure, v: { ...extra, ...v }, p: q.ks.map((key) => (v[key] ? f.trial(key, { ...extra, ...v }) : null)).find(Boolean) || null };
  }
  /** The microphone sometimes hears the app's own question. */
  const echo = (x, line) => { const w = (y) => ` ${y.toLowerCase().replace(/[^\p{L}\p{M}\p{N}]+/gu, " ").trim()} `, h = w(x); return h.trim().split(" ").length > 3 && w(line).includes(h) && !/biscuit|\d/.test(h); };

  async function go(start) {
    const me = turn += 1; on = true; see.stop(); const alive = () => on && me === turn;
    fixing = !!(start && start.fixing) || (fixing && f.at() < f.ids.length);
    let doubt = null, name = f.at() >= f.ids.length ? "review" : start && start.fixing ? list()[0] : after(null), lead = greeted ? "" : t("hello"), line = question(name), part = "", keep = false, silent = 0, misses = 0, redo = null; greeted = true;
    const move = (to) => { doubt = null; name = to; part = ""; keep = false; misses = 0; line = question(name); };
    while (alive()) {
      const q = Q[name]; f.mark(q ? q.ks[0] : null); f.status("speaking");
      if (!redo) {
        if ((lead || line) && !await see.tell(join(lead, line))) return; if (!alive()) return; lead = "";
        f.status("listening"); const got = await see.listen(q && q.english ? "en" : q && q.ks[0].toLowerCase().endsWith("state") && misses % 2 ? (lang() === "hi" ? "en" : "hi") : lang(), (x) => { if (alive()) f.status("listening", x); }, patience(q, part), { kind: !q || q.yn || keep ? "yesno" : q.len ? "number" : q.date ? "date" : /road$/.test(q.ks[0]) ? "road" : name === "email" ? "email" : q.person ? "name" : q.english ? "text" : q.ks[0] === "gender" ? "choice" : "chat", terms: q && q.ks[0] === "gender" ? ["पुरुष", "महिला", "अन्य", "male", "female", "other"] : q && /district$/.test(q.ks[0]) ? f.districts(q.ks[0]) : q && /tate$/.test(q.ks[0]) ? f.states : /town$/.test((q || { ks: [""] }).ks[0]) ? f.areas(q.ks[0]).own.slice(0, 45) : [] }); if (!alive()) return;
        if (got.problem) { pause(); f.status("off", got.problem); return; }
        if (!got.text || V.noise(got.text) && !V.yesNo(got.text) || echo(got.text, line)) { silent += 1; if (silent >= 5) return pause(); line = silent % 2 ? "" : name === "review" ? t("sure") : question(name); continue; }      // wait once in silence, then ask again
        silent = 0; redo = [got.text, ...(got.others || [])]; doubt = got.sure != null && got.sure < 0.6;
      }
      const said = redo, text = said[0], cmd = V.command(text), yn = V.yesNo(text); redo = null; f.status("thinking", text);
      if (cmd === "stop") return pause();
      if (cmd === "repeat") { line = question(name); continue; }
      // An answer may name its own field: a late one, a correction, or two at once.
      const mine = name.replace(/^h_|^h(?=State)/, "").toLowerCase(), told = V.labelled(text).filter((x) => x.n !== mine || !q);
      if (told.length && !(q && !told.some((x) => x.value) && !V.change(text))) {
        const named = V.labelled(text), notes = []; let own = false;
        for (const x of named) { const to = x.n === mine && q ? name : x.n; if (!x.value) continue; const got = reading(to, x.value); if (!got || (got.p && got.p.bad) || (Q[to].len && got.v[Q[to].ks[0]].length !== Q[to].len)) { notes.push(`${t("heard")(x.value)} ${got && got.p && got.p.bad ? w(got.p.bad) : ""}`); continue; } f.put(got.v); trail.push(to); if (to === name) own = true; notes.push(`${f.label(to === "name" ? "name" : Q[to].ks[0])}: ${read(to)}`, got.p ? w(got.p.warn) : ""); }
        if (notes.length) { lead = join(...notes); if (!q) { name = "again"; line = t("sure"); } else if (own) move(after(name)); else { keep = false; line = question(name); } continue; }
        const to = named[0].n; if (!q) fixing = true; if (stepOf(to) !== f.at()) f.jump(stepOf(to)); move(to); continue;
      }
      const wrong = q && !keep && (q.yn ? /^(wrong|galat|गलत|ग़लत)/i.test(text) : yn === "no") && !V.command(V.afterNo(text));
      if (cmd === "back" || wrong) {                      // "no" right after an answer was read back means that answer
        const last = trail.pop(); if (!last) { line = q ? question(name) : t("which"); continue; }
        if (stepOf(last) !== f.at()) f.jump(stepOf(last)); const fix = cmd ? "" : V.afterNo(text); move(last); lead = t("sorry"); if (fix) redo = [fix]; continue;
      }
      if (!q) {                                           // the review
        if (yn === "yes") { on = false; turn += 1; f.finish(); return; }
        const at = Object.keys(Q).filter((n) => Q[n].what && n !== "name").find((n) => Q[n].what.test(text)) || (Q.name.what.test(text) ? "name" : null);
        if (at) { fixing = true; f.jump(stepOf(at)); trail = []; move(at); } else line = t("which"); continue;
      }
      if (keep && yn) { if (yn === "yes") { trail.push(name); move(after(name)); } else { keep = false; q.ks.forEach((k) => refused.add(f.d()[k])); const fix = V.afterNo(text); if (fix) redo = [fix]; else line = question(name); } continue; }
      if (cmd === "skip") { if (q.free) { skipped.add(name); f.put({ [q.ks[0]]: "" }); trail.push(name); move(after(name)); } else { lead = t("need"); line = question(name); } continue; }
      if (yn === "yes" && !q.yn) { line = ""; continue; }  // a "yes" to what was read back: go on listening

      let best = null;
      for (const x of said) {
        let g = reading(name, x); if (!g && q.date && part) g = reading(name, `${part} ${x}`); if (!g) continue; const k = q.ks[0];
        if (q.len) { let n = g.v[k]; if (part && n.length !== q.len) n = part + n; g = { v: { [k]: n }, p: f.trial(k, { [k]: n }), short: n.length < q.len ? n : "" }; }
        if (!best || (best.short && !g.short) || (best.p && best.p.bad && !(g.p && g.p.bad) && !g.short)) best = g; if (!g.p && !g.short) break;
      }
      if (!best) {
        misses += 1; lead = t("heard")(text); if (q.date && /\d|[a-z]{3}|[\u0900-\u097f]/i.test(text) && V.date(`${text} 2000`, f.today())) { part = text; line = t("restDate"); continue; }
        line = join(t("miss"), q.hint ? w(q.hint) : question(name), misses > 1 ? t("typeIt") : ""); part = ""; continue;
      }
      if (best.short) { part = best.short; f.put({ [q.ks[0]]: part }, true); lead = spaced(part); line = t("rest"); continue; }
      part = ""; f.put(best.v);
      if (best.p && best.p.bad) { misses += 1; lead = join(t("heard")(q.len ? spaced(best.v[q.ks[0]]) : text), w(best.p.bad)); line = join(q.hint ? w(q.hint) : question(name), misses > 1 ? t("typeIt") : ""); keep = false; continue; }
      if (best.p) { lead = join(read(name), w(best.p.warn)); line = t("keep"); keep = true; continue; }
      if (q.person && !read(name).includes(" ") && !keep) { lead = read(name); line = t("whole"); keep = true; continue; }          // one word is rarely a whole name, so it is not taken on trust
      if (doubt || best.unsure || name === "email" || (/tate$/.test(q.ks[0]) && V.shaky(text))) { lead = read(name); line = t("right"); keep = true; doubt = false; continue; }
      const done = name; trail.push(done); lead = back(done); move(after(done));
    }
  }
  return { go, pause, on: () => on, fresh() { greeted = false; fixing = false; trail = []; skipped = new Set(); refused = new Set(); }, leave() { on = false; turn += 1; see.stop(); }, hold() { turn += 1; see.stop(); f.status("held"); } };
}
