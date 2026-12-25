// Vaani Setu screens. All wording about the law comes from the engine; this file only draws it.
const $ = (s) => document.querySelector(s);
const browserEngine = $("meta[name=engine]").content === "browser";

// ------------------------------------------------------------------ words on the screen
const T = {
  h1: ["Does my shop need GST? Just ask.", "मेरी दुकान को GST चाहिए क्या? बोलकर पूछिए।"],
  lead: ["A few short questions in Hindi, Hinglish or English. You get a clear answer and the official clause behind it.", "हिंदी, हिंग्लिश या अंग्रेज़ी में कुछ छोटे सवाल। फिर साफ़ जवाब, और उसके पीछे का सरकारी नियम।"],
  speak: ["Tap and speak", "दबाइए और बोलिए"], orType: ["or type instead", "या लिखकर पूछिए"],
  casesHead: ["Try one of five real situations", "पाँच हालात आज़माकर देखिए"],
  casesSub: ["No Hindi needed. The shopkeeper's lines are scripted; the answers are worked out live.", "दुकानदार की बातें पहले से लिखी हैं; जवाब उसी समय निकाले जाते हैं।"],
  p1: ["Fixed rules decide, never a chatbot", "फ़ैसला तय नियम करते हैं, चैटबॉट नहीं"], p2: ["Nothing is filed for you", "आपकी तरफ़ से कुछ फाइल नहीं होता"], p3: ["Never asks for an OTP or password", "OTP या पासवर्ड कभी नहीं माँगता"],
  tTalk: ["Talk", "बातचीत"], tRules: ["Rules", "नियम"], tPapers: ["Papers", "कागज़"], tForm: ["Mock form", "नमूना फ़ॉर्म"], tNote: ["Note for a CA", "CA के लिए नोट"],
  q: ["GST registration", "GST रजिस्ट्रेशन"], working: ["Working it out", "जानकारी ले रहा हूँ"], left: ["more questions", "सवाल और"], left1: ["more question", "सवाल और"],
  yes: ["Yes", "हाँ"], no: ["No", "नहीं"], dunno: ["I don't know", "पता नहीं"],
  type: ["Type in Hindi, Hinglish or English", "यहाँ लिखिए"], listening: ["Listening. Speak now.", "सुन रहा हूँ। बोलिए।"],
  noMic: ["This browser can't turn speech into text. Please type, or open the page in Chrome.", "यह ब्राउज़र आवाज़ नहीं समझ सकता। लिखकर पूछिए, या Chrome में खोलिए।"],
  micBlocked: ["The microphone is blocked. Allow it in the browser's settings, or type.", "माइक बंद है। ब्राउज़र की सेटिंग में अनुमति दीजिए, या लिखिए।"], heardNothing: ["I didn't hear anything. Tap and try again.", "कुछ सुनाई नहीं दिया। फिर से दबाकर बोलिए।"], netMic: ["Speech needs an internet connection. Please type.", "आवाज़ के लिए इंटरनेट चाहिए। लिखकर पूछिए।"],
  again: ["Listen", "सुनिए"], rulesSub: ["Every rule was checked against what you confirmed.", "आपकी बताई बातों पर हर नियम जाँचा गया।"], needs: ["Still needed:", "अभी चाहिए:"], ruledOut: ["checked and ruled out", "जाँचे गए, लागू नहीं"],
  papersEmpty: ["The list appears once registration is needed and you've said whether the shop is owned or rented.", "रजिस्ट्रेशन ज़रूरी निकलने और दुकान अपनी है या किराये की, यह बताने पर सूची यहाँ दिखेगी।"],
  papersSub: ["Tap to mark what you have. The mock form follows.", "जो कागज़ है उस पर निशान लगाइए। नमूना फ़ॉर्म उसी से बदलता है।"], have: ["Have it", "है"], missing: ["Missing", "नहीं है"], unconfirmed: ["Not sure", "पता नहीं"], later: ["Can be added after registration.", "रजिस्ट्रेशन के बाद भी जोड़ सकते हैं।"], roundTwo: ["Checking a photo of each paper is planned for Round 2.", "कागज़ की फ़ोटो जाँचना Round 2 में आएगा।"],
  formEmpty: ["This fills in as you talk.", "बातचीत के साथ यह भरता जाएगा।"], print: ["Print or save as PDF", "प्रिंट या PDF"], share: ["Share with a CA", "CA को भेजिए"], copied: ["Copied. Paste it into any message.", "कॉपी हो गया। किसी भी मैसेज में पेस्ट कीजिए।"],
  open: ["Open the source page", "मूल पन्ना खोलिए"], ok: ["Continue", "आगे बढ़ें"], useType: ["Type instead", "लिखकर पूछें"], micHead: ["Before you speak", "बोलने से पहले"],
  micNote: ["Your browser turns speech into text, and Chrome sends the sound to Google to do it. Never say an OTP, password or ID number. If you'd rather not send sound, type.", "आवाज़ को शब्दों में आपका ब्राउज़र बदलता है, और Chrome इसके लिए आवाज़ Google को भेजता है। OTP, पासवर्ड या कोई ID नंबर मत बोलिए। आवाज़ नहीं भेजनी तो लिखकर पूछिए।"],
  loading: ["Getting the rules ready on your device…", "नियम आपके फ़ोन पर तैयार हो रहे हैं…"], failed: ["The rules engine could not start in this browser. Please update it, or try Chrome.", "इस ब्राउज़र में नियम नहीं चल पाए। Chrome में खोलिए।"],
};
const V = {   // the large word, in both languages
  REQUIRED: ["Required", "ज़रूरी है"], NOT_REQUIRED: ["Not required", "अभी ज़रूरी नहीं"], AMBIGUOUS: ["Unresolved", "अभी तय नहीं"], ESCALATE: ["Needs a person", "इंसान की मदद चाहिए"],
  INCOMPLETE: ["More facts needed", "और जानकारी चाहिए"],
};
const FLIP = { REQUIRED: "Mandatory", NOT_REQUIRED: "Not required", AMBIGUOUS: "Unresolved", ESCALATE: "Needs a person", INCOMPLETE: "More facts needed" };
const LABEL = { APPLICABLE: "APPLICABLE", CONDITIONAL: "CONDITIONAL", NOT_APPLICABLE: "NOT APPLICABLE", UNRESOLVED: "UNRESOLVED" };

const store = { get: (k) => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* private mode */ } } };
let ui = store.get("ui") || (navigator.language.startsWith("hi") ? "hi" : "en");
let last = null, sound = false, tab = "talk", play = null, about = null, shownFlip = 0, askTotal = 0;
const t = (k) => T[k][ui === "hi" ? 1 : 0];

/** Build an element. Text always goes in as text, never as markup. */
function el(tag, attrs = {}, ...kids) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k.startsWith("on")) n.addEventListener(k.slice(2), v); else if (v === true) n.setAttribute(k, ""); else if (v !== false && v != null) n.setAttribute(k, v);
  }
  n.append(...kids.flat().filter((x) => x != null && x !== false));
  return n;
}
function icon(name) {
  const s = document.createElementNS("http://www.w3.org/2000/svg", "svg"), u = document.createElementNS("http://www.w3.org/2000/svg", "use");
  u.setAttribute("href", `#i-${name}`); s.append(u); s.setAttribute("aria-hidden", "true"); return s;
}

// ------------------------------------------------------------------ engine: this tab (public demo) or the FastAPI server
const engine = browserEngine ? (() => {
  const w = new Worker("engine-worker.js", { type: "module" }), waiting = new Map();
  let n = 0, up, down; const ready = new Promise((a, b) => { up = a; down = b; });
  w.onmessage = ({ data }) => {
    if (data.ready) return up(); if (data.failed) return down(new Error(data.failed));
    const p = waiting.get(data.id); waiting.delete(data.id); data.error ? p.no(new Error(data.error)) : p.yes(data.value);
  };
  w.onerror = (e) => down(new Error(e.message || "worker"));
  return { ready, call: (name, args = {}) => new Promise((yes, no) => { waiting.set(++n, { yes, no }); w.postMessage({ id: n, name, args }); }) };
})() : { ready: Promise.resolve(), call: async (name, args = {}) => {
  const r = await fetch(`api/call/${name}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(args) });
  if (!r.ok) throw new Error((await r.json().catch(() => ({}))).detail || r.statusText);
  return r.json();
} };

// ------------------------------------------------------------------ drawing
function words() {
  document.documentElement.lang = ui;
  document.querySelectorAll("[data-t]").forEach((n) => { n.textContent = t(n.dataset.t); });
  document.querySelectorAll("[data-ui]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.ui === ui)));
  $("#text").placeholder = t("type"); $("#text").setAttribute("aria-label", t("type")); $("#keys").setAttribute("aria-label", t("useType")); $("#heroMic").setAttribute("aria-label", t("speak")); $("#mic").setAttribute("aria-label", t("speak"));
  $("#sound").setAttribute("aria-label", sound ? "Turn spoken replies off" : "Turn spoken replies on"); $("#sheetClose").setAttribute("aria-label", "Close");
  if (about) drawDemos(); if (last) draw(last);
}

function drawDemos() {
  $("#demoList").replaceChildren(...about.demos.map((d) => el("li", {}, el("button", { class: "demo", onclick: () => playDemo(d) },
    el("b", {}, d.title), el("span", {}, d.about), el("em", { class: `tag ${d.ends}` }, V[d.ends][0])))));
  $("#engineLine").textContent = `${about.rules} rules, version ${about.ruleset}, in force from ${date(about.effective_from)}. Sources last checked on ${date(about.sources_as_of)}.`;
}
const date = (iso) => new Date(`${iso}T00:00`).toLocaleDateString("en-IN", { day: "numeric", month: "long", year: "numeric" });

function clauses(list) {
  return list.length ? el("div", { class: "clauses" }, list.map((c) => el("button", { class: "clause", onclick: () => openClause(c.id) }, short(c.cite)))) : null;
}
const short = (c) => c.replace("CGST Act 2017, ", "").replace("CGST Rules 2017, ", "").replace(/^FORM GST REG-01 as substituted.*/, "New REG-01, list of documents").replace(/^Notification No\. ([\d/]+)-Central Tax.*/, "Notification $1")
  .replace(/^Circular No\. ([\d/]+)-GST, 26 October 2026, /, "Circular $1, ").replace(/;.*$/, "").replace(/, inserted by.*/, "");

async function openClause(id) {
  const p = await engine.call("source", { pid: id });
  const copy = p.url.includes("uncomplycate");
  openSheet(el("h3", {}, p.title), el("p", { class: "cite" }, p.cite),
    el("blockquote", {}, p.text_hi ? el("p", { lang: "hi" }, p.text_hi) : null, el("p", { lang: "en" }, p.text)),
    el("p", { class: "muted" }, "This is a short summary, not the full legal text. ", p.verification.state === "confirmed" ? `Checked on ${date(p.verification.on)}. ` : "Not yet compared line by line with the official text. ", p.verification.note),
    el("a", { href: p.url, target: "_blank", rel: "noopener noreferrer" }, copy ? "Open the copy we read" : t("open")));
}
function openSheet(...kids) { $("#sheetBody").replaceChildren(...kids.filter(Boolean)); if (!$("#sheet").open) $("#sheet").showModal(); }

function drawVerdict(s) {
  const d = s.decision, st = d ? d.status : "INCOMPLETE", box = $("#verdict"), out = [];
  box.dataset.s = st;
  if (st === "INCOMPLETE") {
    const left = s.progress.questions_left; askTotal = Math.max(askTotal, left, 1);
    const done = Math.max(4, Math.round(100 * (1 - left / askTotal)));
    out.push(el("h2", {}, t("working")), el("p", { class: "q" }, d ? `${left} ${t(left === 1 ? "left1" : "left")}` : t("q")), el("div", { class: "bar" }, el("i", { style: `width:${d ? done : 4}%` })));
  } else {
    out.push(el("p", { class: "q" }, t("q")), el("div", { class: "word" }, el("h2", {}, V[st][0]), el("span", { class: "hi", lang: "hi" }, V[st][1])));
    const m = s.impact, flipped = m && (m.status_from !== m.status_to || m.moved.length) && m.status_from !== "INCOMPLETE";
    if (flipped) {
      const c = m.changes[0], statusMoved = m.status_from !== m.status_to;
      const pair = (a, b) => el("div", { class: "v" }, el("span", { class: "old" }, a), icon("arrow"), el("span", { class: "new" }, b));
      out.push(el("div", { class: "flip" }, el("span", { class: "k" }, c.name), pair(c.from, c.to),
        statusMoved ? pair(FLIP[m.status_from], FLIP[m.status_to]) : m.moved.slice(0, 2).map((x) => [el("span", { class: "k" }, x.title), pair(LABEL[x.from], LABEL[x.to])])));
      if (m.t !== shownFlip) { shownFlip = m.t; box.classList.remove("flipped"); void box.offsetWidth; box.classList.add("flipped"); }
    } else out.push(el("p", { class: "why" }, why(s)));
  }
  box.replaceChildren(...out);
}
function why(s) {
  const d = s.decision, by = Object.fromEntries(s.requirements.map((r) => [r.id, r]));
  if (d.status === "ESCALATE") return "The note for a CA is ready, with the exact question to ask.";
  if (d.status === "AMBIGUOUS") return (["R6", "R1", "R2"].map((k) => by[k]).find((r) => r.label === "UNRESOLVED") || {}).explanation || "";
  const hit = ["R5", "R4", "R6", "R1", "R2"].map((k) => by[k]).find((r) => r.label === "APPLICABLE") || ["R1", "R2"].map((k) => by[k]).find((r) => r.explanation.startsWith("Turnover"));
  return hit ? hit.explanation : "";
}

function drawTabs(s) {
  const note = s.decision && ["ESCALATE", "AMBIGUOUS"].includes(s.decision.status), gaps = s.documents.filter((x) => x.status === "missing" && !x.optional_now).length;
  const items = [["talk", t("tTalk")], ["rules", t("tRules")], ["papers", t("tPapers"), gaps], ["form", note ? t("tNote") : t("tForm")]];
  if (tab === "talk" && matchMedia("(min-width: 980px)").matches) tab = "rules";
  $("#tabs").replaceChildren(...items.map(([k, name, n]) => el("button", { role: "tab", "data-tab": k, "aria-selected": String(tab === k), onclick: () => { tab = k; drawTabs(last.session); scrollTo({ top: 0 }); } }, name, n ? el("sup", {}, n) : null)));
  for (const [k] of items) $(`#p-${k}`).hidden = tab !== k;
  $("#dock").hidden = tab !== "talk" && !matchMedia("(min-width: 980px)").matches;
}

const ORDER = ["APPLICABLE", "UNRESOLVED", "CONDITIONAL"];
function drawRules(s) {
  const row = (r) => el("article", { class: "rule" }, el("header", {}, el("b", {}, r.title), el("span", { class: `tag ${r.label}` }, LABEL[r.label])),
    el("p", {}, r.explanation), r.needs.length ? el("p", { class: "muted" }, `${t("needs")} ${r.needs.join(", ")}`) : null, clauses(r.sources));
  const live = s.requirements.filter((r) => r.label !== "NOT_APPLICABLE").sort((a, b) => ORDER.indexOf(a.label) - ORDER.indexOf(b.label)), out = s.requirements.filter((r) => r.label === "NOT_APPLICABLE");
  $("#p-rules").replaceChildren(el("h3", {}, t("tRules")), el("p", { class: "muted" }, t("rulesSub")), ...live.map(row),
    ...(out.length ? [el("details", {}, el("summary", {}, `${out.length} ${t("ruledOut")}`), out.map(row))] : []));
}

function drawPapers(s) {
  const docs = s.premises ? s.documents : [];
  $("#p-papers").replaceChildren(el("h3", {}, t("tPapers")), el("p", { class: "muted" }, t(docs.length ? "papersSub" : "papersEmpty")),
    ...docs.map((d) => el("div", { class: "paper" }, el("b", {}, cap(ui === "hi" ? d.label_hi : d.label_en)),
      el("div", { class: "pick", role: "group" }, ["have", "missing", "unconfirmed"].map((k) => el("button", { class: k, "aria-pressed": String(d.status === k), onclick: () => act("set_doc", { doc: d.doc, status: k }) }, t(k)))),
      d.optional_now ? el("p", {}, t("later")) : null, d.note_en ? el("p", {}, d.note_en) : null, d.status === "missing" && d.fix_en ? el("p", {}, d.fix_en) : null)),
    el("p", { class: "muted", style: "margin-top:16px" }, t("roundTwo")));
}
const cap = (x) => x[0].toUpperCase() + x.slice(1);

async function drawForm(s) {
  const p = await engine.call("dossier", { sid: s.id }); if (!last || last.session.id !== s.id) return;
  const box = $("#p-form"), actions = el("div", { class: "actions" }, el("button", { class: "btn", onclick: () => print() }, t("print")), el("button", { class: "btn alt", onclick: (e) => share(e.target, s.id) }, t("share")));
  const dl = (rows) => el("dl", {}, Object.entries(rows).map(([k, v]) => el("div", {}, el("dt", {}, k), el("dd", { class: /^\[/.test(v) ? "you" : /MISSING|NOT READY|UNCONFIRMED/.test(v) ? "gap" : null }, v.replace(/^\[|\]$/g, "")))));
  if (p.mock_reg01) {
    const m = p.mock_reg01;
    box.replaceChildren(el("h3", {}, t("tForm")), actions, el("div", { class: "form" }, el("span", { class: "stamp" }, "MOCK · NOT FILED"), el("p", { class: "muted" }, m.form), el("h4", {}, "Part A"), dl(m["Part A"]), el("h4", {}, "Part B"), dl(m["Part B"]),
      el("h4", {}, "Next steps, which you do yourself"), el("ul", {}, p.next_steps.map((x) => el("li", {}, x))), el("p", { class: "muted" }, p.disclaimer)));
  } else if (p.escalation) {
    const e = p.escalation;
    box.replaceChildren(el("h3", {}, t("tNote")), actions, el("div", { class: "form note" }, el("p", { class: "muted" }, `For: ${e.for}`), el("h4", {}, "Question to ask"), el("p", { class: "big-q" }, e.question_for_the_expert),
      el("h4", {}, "Why this needs a person"), el("ul", {}, e.why_escalated.map((x) => el("li", {}, cap(x)))), el("h4", {}, "What the shopkeeper confirmed"), el("ul", {}, Object.values(e.what_we_know).map((x) => el("li", {}, cap(x)))),
      el("p", { class: "muted", style: "margin-top:14px" }, e.do_not)));
  } else if (p.next_steps) box.replaceChildren(el("h3", {}, t("tForm")), el("div", { class: "form note" }, el("p", {}, "No form is needed now."), el("ul", {}, p.next_steps.map((x) => el("li", {}, x)))));
  else box.replaceChildren(el("h3", {}, t("tForm")), el("p", { class: "muted" }, t("formEmpty")));
}
async function share(btn, sid) {
  const text = await engine.call("dossier_text", { sid });
  if (navigator.share) { try { await navigator.share({ title: "Vaani Setu", text }); } catch { /* closed by the person */ } return; }
  await navigator.clipboard.writeText(text); btn.textContent = t("copied");
}

function drawQuick(s) {
  const yn = !play && (Object.keys(s.pending).length || ["inter_state", "ecommerce", "ecom_intra_only", "notified_goods", "previous_gstin", "other_reg_same_state", "aadhaar_ok", "agreement", "papers"].includes(s.asked));
  const hi = s.lang === "hi";
  $("#quick").replaceChildren(...(yn ? [["haan", "yes"], ["nahi", "no"], ...(Object.keys(s.pending).length ? [] : [["pata nahi", "dunno"]])].map(([h, k]) =>
    el("button", { onclick: () => send(hi ? h : T[k][0], "typed", null, T[k][hi ? 1 : 0]) }, T[k][hi ? 1 : 0])) : []));
}
function draw(r) {
  last = r; const s = r.session;
  drawVerdict(s); drawTabs(s); drawRules(s); drawPapers(s); drawForm(s); drawQuick(s);
}
function bubble(who, text, en, cites) {
  const hi = /[\u0900-\u097f]/.test(text);
  const b = el("div", { class: `msg ${who}` }, el("p", { lang: hi ? "hi" : null }, text), en && en !== text ? el("p", { class: "en", lang: "en" }, en) : null, cites ? clauses(cites) : null,
    who === "bot" && "speechSynthesis" in window ? el("button", { class: "say-again", onclick: () => speak(text) }, icon("sound"), t("again")) : null);
  $("#chat").append(b); follow(b);
}
/** Bring the newest line into view, but never push its first words under the pinned verdict. */
function follow(b) {
  requestAnimationFrame(() => {
    const wide = matchMedia("(min-width: 980px)").matches, box = wide ? $("#p-talk") : document.scrollingElement; if (!wide && tab !== "talk") return;
    const top = b.getBoundingClientRect().top + box.scrollTop - (wide ? box.getBoundingClientRect().top + 14 : $("#pin").offsetHeight + 76);
    box.scrollTo({ top: Math.min(top, box.scrollHeight), behavior: "smooth" });
  });
}

// ------------------------------------------------------------------ talking
async function begin(lang) {
  stopAll(); $("#engineLine").textContent = about ? $("#engineLine").textContent : t("loading");
  try { await engine.ready; } catch { $("#engineLine").textContent = t("failed"); return false; }
  document.body.dataset.view = "case"; $("#case").hidden = false; tab = "talk"; askTotal = 0; $("#chat").replaceChildren(); scrollTo({ top: 0 });
  const r = await engine.call("start", { lang }); draw(r); bubble("bot", r.say, r.say_en);
  history.replaceState(null, "", play ? `#${play.id}` : location.pathname); return true;
}
async function send(text, source = "typed", confidence = null, shown = null, en = null) {
  if (!text.trim() || !last) return; quiet(); bubble("me", shown || text, en);
  try {
    const r = await engine.call("turn", { sid: last.session.id, text, source, confidence });
    draw(r); bubble("bot", r.say, r.say_en, r.citations); if (sound) speak(r.say);
  } catch (e) { bubble("bot", ui === "hi" ? "कुछ गड़बड़ हो गई। फिर से कोशिश कीजिए।" : "Something went wrong. Please try again."); console.error(e); }
}
async function act(name, args) { const r = await engine.call(name, { sid: last.session.id, ...args }); draw({ ...last, session: r.session }); }

function speak(text) {
  if (!("speechSynthesis" in window)) return; speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text.replace(/₹([\d.,]+)/g, "$1 रुपये").replace("लाख रुपये", "लाख")), hi = /[\u0900-\u097f]/.test(text); if (!hi) u.text = text;
  u.lang = hi ? "hi-IN" : "en-IN"; const v = speechSynthesis.getVoices().find((x) => x.lang.replace("_", "-") === u.lang); if (v) u.voice = v; u.rate = .95; speechSynthesis.speak(u);
}
function quiet() { if ("speechSynthesis" in window) speechSynthesis.cancel(); }

// ------------------------------------------------------------------ microphone (the browser's own speech recognition)
const SR = window.SpeechRecognition || window.webkitSpeechRecognition; let rec = null;
function live(text) { const n = $("#live"); n.hidden = !text; n.textContent = text || ""; }
function micOff() { rec = null; $("#mic").classList.remove("on"); $("#mic").firstElementChild.firstElementChild.setAttribute("href", "#i-mic"); }
function listen() {
  if (rec) { rec.stop(); return; }
  if (!SR) { live(t("noMic")); showType(); return; }
  if (!store.get("mic-ok")) {
    openSheet(el("h3", {}, t("micHead")), el("blockquote", {}, el("p", {}, t("micNote"))), el("div", { class: "actions" }, el("button", { class: "btn", onclick: () => { store.set("mic-ok", "1"); $("#sheet").close(); listen(); } }, t("ok")), el("button", { class: "btn alt", onclick: () => { $("#sheet").close(); showType(); } }, t("useType"))));
    return;
  }
  quiet(); let final = "", conf = null, problem = null;
  rec = new SR(); rec.lang = last && last.session.lang === "en" ? "en-IN" : "hi-IN"; rec.interimResults = true; rec.maxAlternatives = 1;
  rec.onresult = (e) => { let now = ""; for (const x of e.results) { if (x.isFinal) { final = x[0].transcript; conf = x[0].confidence || null; } else now += x[0].transcript; } live(final || now); };
  rec.onerror = (e) => { problem = { "not-allowed": "micBlocked", "service-not-allowed": "micBlocked", network: "netMic", "no-speech": "heardNothing" }[e.error] || "heardNothing"; };
  rec.onend = () => { micOff(); if (final) { live(""); send(final, "voice", conf); } else live(t(problem || "heardNothing")); };
  try { rec.start(); } catch { micOff(); return; }
  $("#mic").classList.add("on"); $("#mic").firstElementChild.firstElementChild.setAttribute("href", "#i-stop"); live(t("listening"));
}
function showType() { $("#typebar").hidden = false; $("#text").focus(); }

// ------------------------------------------------------------------ the five scenario buttons
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
async function playDemo(d) {
  const me = play = { id: d.id, paused: false, fast: false }; stopSpeechOnly();
  if (!await begin("hi")) { play = null; return; } if (play !== me) return;
  $("#talkControls").hidden = true; $("#typebar").hidden = true; $("#playControls").hidden = false; drawQuick(last.session);
  const pace = async (ms) => { let n = 0; while (play === me && (me.paused || (!me.fast && n < ms))) { await wait(60); if (!me.paused) n += 60; } };
  await pace(1300);
  for (const [i, x] of d.turns.entries()) {
    if (play !== me) return;
    $("#playTitle").textContent = `${d.title} · ${i + 1} / ${d.turns.length}`; const before = last.session.decision && last.session.decision.status;
    await send(x.say, "typed", null, null, x.en); const after = last.session.decision && last.session.decision.status;
    await pace(before !== after && after !== "INCOMPLETE" ? 5200 : x.say.length > 24 ? 2100 : 1150);
  }
  if (play === me) endDemo();
}
function endDemo() { play = null; $("#playControls").hidden = true; $("#talkControls").hidden = false; if (last) drawQuick(last.session); }
function stopSpeechOnly() { quiet(); if (rec) { rec.onend = null; rec.abort(); micOff(); } live(""); }
function stopAll() { stopSpeechOnly(); if (!play) endDemo(); }

// ------------------------------------------------------------------ wiring
document.querySelectorAll("[data-ui]").forEach((b) => { b.onclick = () => { ui = b.dataset.ui; store.set("ui", ui); if (last) engine.call("set_lang", { sid: last.session.id, lang: last.session.lang }).catch(() => {}); words(); }; });
$("#heroMic").onclick = async () => { play = null; if (await begin(ui)) listen(); };
$("#heroType").onclick = async () => { play = null; if (await begin(ui)) showType(); };
$("#mic").onclick = listen;
$("#keys").onclick = () => { if ($("#typebar").hidden) showType(); else $("#typebar").hidden = true; };
$("#sound").onclick = () => { sound = !sound; $("#sound use").setAttribute("href", sound ? "#i-sound" : "#i-mute"); if (!sound) quiet(); words(); };
$("#typebar").onsubmit = (e) => { e.preventDefault(); const v = $("#text").value; $("#text").value = ""; live(""); send(v); };
$("#playPause").onclick = () => { if (!play) return; play.paused = !play.paused; $("#playPause use").setAttribute("href", play.paused ? "#i-play" : "#i-pause"); };
$("#playSkip").onclick = () => { if (play) { play.fast = true; play.paused = false; } };
$("#playPause").setAttribute("aria-label", "Pause or continue"); $("#playSkip").setAttribute("aria-label", "Skip to the end");
$("#back").onclick = $("#brand").onclick = (e) => { e.preventDefault(); play = null; stopAll(); last = null; document.body.dataset.view = "home"; $("#case").hidden = true; history.replaceState(null, "", location.pathname); scrollTo({ top: 0 }); };
$("#sheetClose").onclick = () => $("#sheet").close(); $("#sheet").onclick = (e) => { if (e.target === $("#sheet")) $("#sheet").close(); };
matchMedia("(min-width: 980px)").onchange = () => last && drawTabs(last.session);

words(); $("#engineLine").textContent = t("loading");
engine.ready.then(() => engine.call("about")).then((a) => {
  about = a; drawDemos(); const d = a.demos.find((x) => x.id === location.hash.slice(1)); if (d) playDemo(d);
}).catch((e) => { console.error(e); $("#engineLine").textContent = t("failed"); });
