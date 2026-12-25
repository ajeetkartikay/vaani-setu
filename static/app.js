// Vaani Setu screens. All wording about the law comes from the engine; this file only draws it.
import { munim, shop, VERDICT, CASE, DOC, papersArt, bridge } from "./art.js";

const $ = (s) => document.querySelector(s);
const browserEngine = $("meta[name=engine]").content === "browser";

// ------------------------------------------------------------------ words on the screen
const T = {
  h1: ["Does my shop need GST? Just ask.", "मेरी दुकान को GST चाहिए क्या? बोलकर पूछिए।"],
  lead: ["A few short questions in Hindi, Hinglish or English. You get a clear answer and the official clause behind it.", "हिंदी, हिंग्लिश या अंग्रेज़ी में कुछ छोटे सवाल। फिर साफ़ जवाब, और उसके पीछे का सरकारी नियम।"],
  speak: ["Tap and speak", "दबाइए और बोलिए"], orType: ["or type instead", "या लिखकर पूछिए"],
  casesHead: ["Watch a shopkeeper ask", "देखिए, दुकानदार कैसे पूछते हैं"],
  casesSub: ["Five situations, with English captions. The shopkeeper's lines are scripted; the answers are worked out live.", "दुकानदार की बातें पहले से लिखी हैं; जवाब उसी समय निकाले जाते हैं।"],
  p1: ["Fixed rules decide, never a chatbot", "फ़ैसला तय नियम करते हैं, चैटबॉट नहीं"], p2: ["Nothing is filed for you", "आपकी तरफ़ से कुछ फाइल नहीं होता"], p3: ["Never asks for an OTP or password", "OTP या पासवर्ड कभी नहीं माँगता"],
  tTalk: ["Talk", "बातचीत"], tRules: ["Rules", "नियम"], tPapers: ["Papers", "कागज़"], tForm: ["Mock form", "नमूना फ़ॉर्म"], tNote: ["Note for a CA", "CA के लिए नोट"], tFormS: ["Form", "फ़ॉर्म"], tNoteS: ["CA note", "CA नोट"],
  seeNote: ["See the CA note", "CA का नोट देखें"], change: ["Change an answer", "जवाब बदलें"], changeSub: ["Tap the answer you want to change. I'll ask that question again.", "जो जवाब बदलना है उस पर दबाइए। मैं वही सवाल फिर पूछूँगा।"], watch: ["Watch a 1-minute example", "1 मिनट का उदाहरण देखिए"],
  skip: ["Skip to the end", "आख़िर तक जाएँ"], install: ["Add to home screen", "होम स्क्रीन पर जोड़ें"], ready: ["ready", "तैयार"], of: ["of", "में से"], limit: ["Limit", "सीमा"], seeWhy: ["Continue", "आगे बढ़ें"], hello: ["Let's find out", "चलिए पता करते हैं"],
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
let last = null, sound = false, tab = "talk", play = null, about = null, askTotal = 0, crossed = 0, before = {}, typing = false;
const SAY = [["“Sales are ₹34 lakh. Do I need GST?”", "“34 लाख की बिक्री है, GST लगेगा?”"], ["“I sell a little on Meesho too”", "“थोड़ा Meesho पर भी बेचता हूँ”"], ["“The shop is rented. Which papers?”", "“दुकान किराये की है, कौन से कागज़?”"]];
const calm = matchMedia("(prefers-reduced-motion: reduce)"), wide = matchMedia("(min-width: 980px)");
const t = (k) => T[k][ui === "hi" ? 1 : 0];

/** A drawing from art.js. Only those fixed strings may be passed here. */
function art(markup) { const n = document.createElement("template"); n.innerHTML = markup; return n.content.firstElementChild; }
const buzz = (p) => { if (navigator.vibrate && !calm.matches) navigator.vibrate(p); };
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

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
  $("#text").placeholder = t("type"); $("#text").setAttribute("aria-label", t("type")); $("#heroMic").setAttribute("aria-label", t("speak")); $("#mic").setAttribute("aria-label", t("speak"));
  $("#sound").setAttribute("aria-label", sound ? "Turn spoken replies off" : "Turn spoken replies on"); $("#sheetClose").setAttribute("aria-label", "Close");
  $("#playPause").setAttribute("aria-label", "Pause or continue"); example();
  if (about) drawDemos(); if (last) draw(last);
}
let sayAt = 0;
function example() { $("#say").replaceChildren(el("span", {}, SAY[sayAt % SAY.length][ui === "hi" ? 1 : 0])); }

function drawDemos() {
  $("#demoList").replaceChildren(...about.demos.map((d, i) => el("li", { style: `--i:${i}` }, el("button", { class: "demo", onclick: () => playDemo(d) },
    el("span", { class: "pic" }, art(CASE[d.id]()), el("i", { class: "go" }, icon("play"))), el("b", {}, d.title), el("span", { class: "about" }, d.about), el("em", { class: `tag ${d.ends}` }, V[d.ends][0])))));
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
function openSheet(...kids) { $("#sheetBody").replaceChildren(...kids.filter(Boolean)); if (!$("#sheet").open) $("#sheet").showModal(); $("#sheet").scrollTop = 0; }
/** Let a dialog play its closing movement first. */
function shut(d) {
  if (!d.open || d.classList.contains("bye")) return; if (calm.matches) { d.close(); return; }
  d.classList.add("bye"); setTimeout(() => { d.classList.remove("bye"); if (d.open) d.close(); }, 200);
}

const mood = (m) => { $("#stage").dataset.mood = m; };
/** Move the shopkeeper along the bridge; the far end is the answer. */
let stepping = 0;
function cross(to) {
  const from = crossed, t0 = performance.now(), me = ++stepping, walker = $("#walker"), done = $("#bridgeDone"); crossed = to;
  const put = (u) => { const x = 34 + 292 * u, y = 46 - 60 * u * (1 - u); walker.setAttribute("transform", `translate(${x.toFixed(1)} ${(y - 15).toFixed(1)})`); done.setAttribute("stroke-dasharray", `${(u * 100).toFixed(1)} 200`); };
  if (calm.matches) return put(to);
  const step = (now) => { if (me !== stepping) return; const k = Math.min(1, (now - t0) / 700), e = 1 - (1 - k) ** 3; put(from + (to - from) * e); if (k < 1) requestAnimationFrame(step); };
  requestAnimationFrame(step);
}

const flipped = (s) => { const m = s.impact; return m && (m.status_from !== m.status_to || m.moved.length) && m.status_from !== "INCOMPLETE" ? m : null; };
function flipBox(m) {
  const c = m.changes[0], pair = (a, b) => el("div", { class: "v" }, el("span", { class: "old" }, a), icon("arrow"), el("span", { class: "new" }, b));
  return el("div", { class: "flip" }, el("span", { class: "k" }, c.name), pair(c.from, c.to),
    m.status_from !== m.status_to ? pair(FLIP[m.status_from], FLIP[m.status_to]) : m.moved.slice(0, 2).map((x) => [el("span", { class: "k" }, x.title), pair(LABEL[x.from], LABEL[x.to])]));
}
function drawVerdict(s) {
  const d = s.decision, st = d ? d.status : "INCOMPLETE", box = $("#verdict"); $("#stage").dataset.s = box.dataset.s = st;
  if (st === "INCOMPLETE") {
    const left = s.progress.questions_left; askTotal = Math.max(askTotal, left, 1);
    cross(d ? Math.max(.06, Math.min(.94, 1 - left / (askTotal + 1))) : 0);
    box.replaceChildren(el("p", { class: "left" }, d ? `${left} ${t(left === 1 ? "left1" : "left")}` : t("hello")));
  } else {
    const m = flipped(s);
    box.replaceChildren(el("p", { class: "q" }, t("q")), el("div", { class: "word" }, el("h2", {}, V[st][0]), el("span", { class: "hi", lang: "hi" }, V[st][1])), m ? flipBox(m) : el("p", { class: "why" }, why(s)));
  }
}
function why(s) {
  const d = s.decision, by = Object.fromEntries(s.requirements.map((r) => [r.id, r]));
  if (d.status === "ESCALATE") return "The note for a CA is ready, with the exact question to ask.";
  if (d.status === "AMBIGUOUS") return (["R6", "R1", "R2"].map((k) => by[k]).find((r) => r.label === "UNRESOLVED") || {}).explanation || "";
  const hit = ["R5", "R4", "R6", "R1", "R2"].map((k) => by[k]).find((r) => r.label === "APPLICABLE") || ["R1", "R2"].map((k) => by[k]).find((r) => r.explanation.startsWith("Turnover"));
  return hit ? hit.explanation : "";
}


/** The answer, once, as a full screen: the picture, the word, and what moved it. */
function showReveal(s) {
  const st = s.decision.status, m = flipped(s), box = $("#reveal"); box.dataset.s = st;
  $("#revealBody").replaceChildren(...[art(VERDICT[st]()), el("p", { class: "q" }, t("q")), el("h2", {}, V[st][0]), el("p", { class: "hi", lang: "hi" }, V[st][1]),
    m ? meter(m, s.decision.threshold) || flipBox(m) : el("p", { class: "why" }, why(s)), el("button", { class: "btn", onclick: () => shut(box) }, t("seeWhy"))].filter(Boolean));
  if (!box.open) box.showModal(); buzz([18, 60, 30]);
}
/** Sales against the limit, drawn to scale. Only when the changed fact is this year's sales and both amounts are exact. */
function meter(m, limit) {
  const lakh = (x) => { const hit = /^₹([\d.]+) lakh$/.exec(x); return hit ? Number(hit[1]) : null; }, f = m.facts && m.facts[0], c = m.changes[0];
  if (!f || f.fact !== "turnover_current" || !limit || m.status_from === m.status_to) return null;
  const a = lakh(c.from), b = lakh(c.to), top = limit / 1e5; if (a === null || b === null) return null;
  const full = Math.max(a, b, top) * 1.18, pc = (x) => `${(100 * x / full).toFixed(1)}%`, n = el("b", {}, c.to);
  const box = el("div", { class: "meter" }, el("p", {}, el("span", {}, c.name), n), el("div", { class: "rail" }, el("i", { class: "fill", style: `--a:${pc(a)};--b:${pc(b)}` }), el("i", { class: "mark", style: `left:${pc(top)}` }, el("span", {}, `${t("limit")} ₹${top} lakh`))),
    el("div", { class: "v" }, el("span", { class: "old" }, FLIP[m.status_from]), icon("arrow"), el("span", { class: "new" }, FLIP[m.status_to])));
  if (!calm.matches) {
    const t0 = performance.now() + 700, step = (now) => { const k = Math.max(0, Math.min(1, (now - t0) / 1100)), e = 1 - (1 - k) ** 3; n.textContent = k < 1 ? `₹${Math.round(a + (b - a) * e)} lakh` : c.to; if (k < 1 && n.isConnected) requestAnimationFrame(step); };
    n.textContent = c.from; requestAnimationFrame(step);
  }
  return box;
}

const ICON = { talk: "talk", rules: "rules", papers: "papers", form: "form" };
function drawTabs(s) {
  const note = s.decision && ["ESCALATE", "AMBIGUOUS"].includes(s.decision.status), gaps = s.documents.filter((x) => x.status === "missing" && !x.optional_now).length;
  const items = [["talk", t("tTalk")], ["rules", t("tRules")], ["papers", t("tPapers"), gaps], ["form", t(note ? "tNoteS" : "tFormS")]];
  if (tab === "talk" && wide.matches) tab = "rules";
  $("#tabs").replaceChildren(...items.map(([k, name, n]) => el("button", { role: "tab", "data-tab": k, "aria-selected": String(tab === k), onclick: () => openTab(k) }, el("span", { class: "ic" }, icon(ICON[k])), name, n ? el("sup", {}, n) : null)));
  for (const [k] of items) $(`#p-${k}`).hidden = tab !== k && !(k === "talk" && wide.matches);
  $("#case").dataset.tab = tab;
}
function openTab(k) {
  if (!last || tab === k) return; tab = k; drawTabs(last.session); const p = $(`#p-${k}`);
  p.classList.remove("enter"); void p.offsetWidth; p.classList.add("enter"); if (k === "talk") follow(true); else p.scrollTop = 0;
}

const ORDER = ["APPLICABLE", "UNRESOLVED", "CONDITIONAL"];
function drawRules(s) {
  const row = (r) => el("article", { class: `rule ${r.label}` }, el("header", {}, el("b", {}, r.title), el("span", { class: `tag ${r.label}` }, LABEL[r.label])),
    el("p", {}, r.explanation), r.needs.length ? el("p", { class: "muted" }, `${t("needs")} ${r.needs.join(", ")}`) : null, clauses(r.sources));
  const live = s.requirements.filter((r) => r.label !== "NOT_APPLICABLE").sort((a, b) => ORDER.indexOf(a.label) - ORDER.indexOf(b.label)), out = s.requirements.filter((r) => r.label === "NOT_APPLICABLE");
  $("#p-rules").replaceChildren(el("h3", {}, t("tRules")), el("p", { class: "muted" }, t("rulesSub")), ...live.map(row),
    ...(out.length ? [el("details", {}, el("summary", {}, `${out.length} ${t("ruledOut")}`), out.map(row))] : []));
}


function drawPapers(s) {
  const docs = s.premises ? s.documents : [], have = docs.filter((d) => d.status === "have").length, p = $("#p-papers");
  const head = el("div", { class: "panel-head" }, el("div", {}, el("h3", {}, t("tPapers")), el("p", { class: "muted" }, t(docs.length ? "papersSub" : "papersEmpty"))));
  if (!docs.length) { p.replaceChildren(head, art(papersArt())); before = {}; return; }
  head.append(el("div", { class: "ring", style: `--p:${have / docs.length}` }, el("b", {}, `${have}/${docs.length}`), el("span", {}, t("ready"))));
  p.replaceChildren(head, ...docs.map((d) => el("article", { class: `paper ${d.status}${before[d.doc] && before[d.doc] !== d.status ? " just" : ""}` },
    el("span", { class: "pic" }, art((DOC[d.doc] || DOC.other)()), el("i", {}, icon(d.status === "missing" ? "close" : "check"))), el("div", {}, el("b", {}, cap(ui === "hi" ? d.label_hi : d.label_en)),
      d.optional_now ? el("p", {}, t("later")) : null, d.note_en ? el("p", {}, d.note_en) : null, d.status === "missing" && d.fix_en ? el("p", {}, d.fix_en) : null),
    el("div", { class: "pick", role: "group", "aria-label": d.label_en }, ["have", "missing", "unconfirmed"].map((k) => el("button", { class: k, "aria-pressed": String(d.status === k), onclick: () => { buzz(10); act("set_doc", { doc: d.doc, status: k }); } }, t(k)))))),
    el("p", { class: "muted foot" }, t("roundTwo")));
  before = Object.fromEntries(docs.map((d) => [d.doc, d.status]));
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
  else box.replaceChildren(el("h3", {}, t("tForm")), el("p", { class: "muted" }, t("formEmpty")), art(papersArt()));
}
async function share(btn, sid) {
  const text = await engine.call("dossier_text", { sid });
  if (navigator.share) { try { await navigator.share({ title: "Vaani Setu", text }); } catch { /* closed by the person */ } return; }
  await navigator.clipboard.writeText(text); btn.textContent = t("copied");
}


const YESNO = ["inter_state", "ecommerce", "ecom_intra_only", "notified_goods", "previous_gstin", "other_reg_same_state", "aadhaar_ok", "agreement", "papers"];
/** Yes/no questions get big buttons; open questions get the text box. The keyboard button switches. */
function drawQuick(s) {
  const pending = Object.keys(s.pending).length, settled = !play && !pending && !s.rechecking && s.phase === "done" && s.decision && s.decision.status === "AMBIGUOUS";
  if (settled && !typing) {   // nothing was asked, so there is nothing to say yes or no to
    $("#typebar").hidden = true;
    $("#quick").replaceChildren(el("button", { class: "note", onclick: () => openTab("form") }, t("seeNote")), el("button", { class: "change", onclick: pickAnswer }, t("change")));
    return;
  }
  const yn = !play && !settled && (pending || YESNO.includes(s.asked)), hi = s.lang === "hi";
  $("#quick").replaceChildren(...(yn ? [...[["haan", "yes"], ["nahi", "no"], ...(pending ? [] : [["pata nahi", "dunno"]])].map(([h, k]) =>
    el("button", { class: k, onclick: () => send(hi ? h : T[k][0], "typed", null, t(k)) }, t(k))), el("button", { class: "keys", id: "keys", "aria-label": t("useType"), "aria-expanded": String(typing), onclick: () => { if (typing) { typing = false; drawQuick(last.session); } else showType(); } }, icon("keys"))] : []));
  $("#typebar").hidden = !!play || !(typing || !yn);
}
/** "Change an answer": the confirmed answers, the undecided one first. The engine then asks that question again. */
function pickAnswer() {
  const s = last.session, rows = s.fact_rows.filter((r) => r.can_change).sort((a, b) => (b.fact === s.asked) - (a.fact === s.asked));
  openSheet(el("h3", {}, t("change")), el("p", { class: "muted" }, t("changeSub")), el("div", { class: "answers" }, rows.map((r) => el("button", { onclick: () => reask(r.fact) }, el("span", {}, r.name), el("b", {}, cap(ui === "hi" ? r.value_hi : r.value)), icon("arrow")))));
}
async function reask(fact) {
  shut($("#sheet")); const me = run; if (tab !== "talk" && !wide.matches) openTab("talk");
  const r = await engine.call("ask_again", { sid: last.session.id, fact }); if (me !== run) return;
  $("#chat").append(el("div", { class: "turn" })); draw(r); bubble("bot", r.say, r.say_en); talkFor(r.say); if (sound) speak(r.say);
}
function draw(r) {
  last = r; const s = r.session;
  drawVerdict(s); drawTabs(s); drawRules(s); drawPapers(s); drawForm(s); drawQuick(s);
}

/** Words arrive one after another, like speech. The sentence itself is one text for screen readers and copying. */
function spoken(text, attrs) {
  if (calm.matches || (play && play.fast)) return el("p", attrs, text);
  return el("p", attrs, text.split(/(\s+)/).map((w, i) => (/\S/.test(w) ? el("span", { class: "w", style: `--i:${Math.min(i / 2, 44)}` }, w) : w)));
}
function dots(label) { return el("div", { class: "msg bot dots", role: "status", "aria-label": label || "Working it out" }, label ? el("p", {}, label) : null, el("i"), el("i"), el("i")); }
const undot = () => document.querySelectorAll(".dots").forEach((n) => n.remove());
function bubble(who, text, en, cites) {
  const chat = $("#chat"), lang = /[\u0900-\u097f]/.test(text) ? "hi" : null; if (who === "me" || !chat.lastElementChild) chat.append(el("div", { class: "turn" }));
  undot();
  chat.lastElementChild.append(el("div", { class: `msg ${who}${Math.max(text.length, (en || "").length) > 220 ? " long" : ""}` }, who === "bot" ? spoken(text, { lang, class: "orig" }) : el("p", { lang }, text), en && en !== text ? (who === "bot" ? spoken(en, { class: "en", lang: "en" }) : el("p", { class: "en", lang: "en" }, en)) : null,
    who === "bot" ? el("div", { class: "after" }, cites ? clauses(cites) : null, "speechSynthesis" in window ? el("button", { class: "say-again", onclick: () => speak(text) }, icon("sound"), t("again")) : null) : null));
  follow();
}
/** Keep the newest exchange at the top of the talk area; older ones are a scroll away. */
function follow(jump) {
  requestAnimationFrame(() => { const p = $("#p-talk"), n = $("#chat").lastElementChild; if (!n || p.hidden) return;
    const reply = n.querySelector(".bot:not(.dots)"), skip = reply && reply.offsetTop - n.offsetTop > p.clientHeight * .3 ? reply.offsetTop - n.offsetTop : 0;   // a long question must not hide its answer
    n.style.minHeight = `${p.clientHeight + skip}px`; p.scrollTo({ top: n.offsetTop + skip - (skip ? 9 : 20), behavior: jump || calm.matches ? "auto" : "smooth" }); });
}

// ------------------------------------------------------------------ talking
/** Change screens with a cross-fade where the browser has one. */
async function go(view, change) {
  const swap = () => { document.body.dataset.view = view; $("#case").hidden = view !== "case"; if (change) change(); scrollTo({ top: 0 }); };
  $("meta[name=theme-color]").content = view === "case" ? "#0b6e64" : "#a9dfe0";
  if (!document.startViewTransition || calm.matches) return swap();
  const v = document.startViewTransition(swap); v.finished.catch(() => {}); v.ready.catch(() => {}); await v.updateCallbackDone;
}
let run = 0;
async function begin(lang) {
  stopAll(); const me = ++run; last = null; tab = "talk"; askTotal = 0; before = {}; typing = false; crossed = 0;
  await go("case", () => {
    $("#stage").dataset.s = $("#verdict").dataset.s = "INCOMPLETE"; $("#case").dataset.tab = "talk"; $("#verdict").replaceChildren(el("p", { class: "left" }, t("hello"))); $("#tabs").replaceChildren(); $("#quick").replaceChildren(); $("#typebar").hidden = true;
    for (const k of ["rules", "papers", "form"]) $(`#p-${k}`).hidden = true; $("#p-talk").hidden = false; cross(0); mood("thinking"); $("#chat").replaceChildren(el("div", { class: "turn" }, dots(about ? null : t("loading"))));
  });
  history.replaceState(null, "", play ? `#${play.id}` : location.pathname);
  try { await engine.ready; } catch { undot(); bubble("bot", t("failed")); mood("idle"); return false; }
  const r = await engine.call("start", { lang }); if (me !== run) return false;
  draw(r); bubble("bot", r.say, r.say_en); talkFor(r.say); return true;
}
let hush = 0;
function talkFor(text) { mood("speaking"); clearTimeout(hush); hush = setTimeout(() => { if ($("#stage").dataset.mood === "speaking" && !(window.speechSynthesis && speechSynthesis.speaking)) mood("idle"); }, Math.min(3600, 700 + text.length * 14)); }
async function send(text, source = "typed", confidence = null, shown = null, en = null) {
  if (!text.trim() || !last) return; const me = run, was = last.session, status = was.decision && was.decision.status, seen = was.impact && was.impact.t;
  quiet(); typing = false; if (tab !== "talk" && !wide.matches && !play) openTab("talk"); $("#quick").replaceChildren(); bubble("me", shown || text, en); mood("thinking");
  $("#chat").lastElementChild.append(dots());
  try {
    const [r] = await Promise.all([engine.call("turn", { sid: was.id, text, source, confidence }), wait(play && play.fast ? 0 : 520)]); if (me !== run) return;
    const s = r.session, now = s.decision && s.decision.status, moved = flipped(s);
    draw(r); bubble("bot", r.say, r.say_en, r.citations); talkFor(r.say); if (sound) speak(r.say);
    if (now && now !== "INCOMPLETE" && (now !== status || (moved && moved.t !== seen && moved.status_from !== moved.status_to)) && !(play && play.fast)) { await wait(350); if (me === run) showReveal(s); }
  } catch (e) { if (me !== run) return; undot(); mood("idle"); bubble("bot", ui === "hi" ? "कुछ गड़बड़ हो गई। फिर से कोशिश कीजिए।" : "Something went wrong. Please try again."); drawQuick(last.session); console.error(e); }
}
async function act(name, args) { const me = run, r = await engine.call(name, { sid: last.session.id, ...args }); if (me === run) draw({ ...last, session: r.session }); }

function speak(text) {
  if (!("speechSynthesis" in window)) return; speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text.replace(/₹([\d.,]+)/g, "$1 रुपये").replace("लाख रुपये", "लाख")), hi = /[\u0900-\u097f]/.test(text); if (!hi) u.text = text;
  u.lang = hi ? "hi-IN" : "en-IN"; const v = speechSynthesis.getVoices().find((x) => x.lang.replace("_", "-") === u.lang); if (v) u.voice = v; u.rate = .95; u.onstart = () => mood("speaking"); u.onend = () => { if ($("#stage").dataset.mood === "speaking") mood("idle"); }; speechSynthesis.speak(u);
}
function quiet() { if ("speechSynthesis" in window) speechSynthesis.cancel(); }

// ------------------------------------------------------------------ microphone (the browser's own speech recognition)
const SR = window.SpeechRecognition || window.webkitSpeechRecognition; let rec = null, toast = 0;
function live(text) { const n = $("#live"); clearTimeout(toast); n.hidden = !text; n.textContent = text || ""; if (text) toast = setTimeout(() => { n.hidden = true; }, 6000); }
function hearing(on, text) { $("#hearing").hidden = !on; $("#heard").textContent = text || t("listening"); $("#heard").classList.toggle("words", !!text); }
function micOff() { rec = null; hearing(false); $("#mic").classList.remove("on"); $("#mic use").setAttribute("href", "#i-mic"); $("#mic").setAttribute("aria-label", t("speak")); if ($("#stage").dataset.mood === "listening") mood("idle"); }
function listen() {
  if (rec) { rec.stop(); return; }
  if (!last) return; if (tab !== "talk" && !wide.matches) openTab("talk");
  if (!SR) { live(t("noMic")); showType(); return; }
  if (!store.get("mic-ok")) {
    openSheet(el("h3", {}, t("micHead")), el("blockquote", {}, el("p", {}, t("micNote"))), el("div", { class: "actions" }, el("button", { class: "btn", onclick: () => { store.set("mic-ok", "1"); $("#sheet").close(); listen(); } }, t("ok")), el("button", { class: "btn alt", onclick: () => { $("#sheet").close(); showType(); } }, t("useType"))));
    return;
  }
  quiet(); live(""); let final = "", conf = null, problem = null;
  rec = new SR(); rec.lang = last.session.lang === "en" ? "en-IN" : "hi-IN"; rec.interimResults = true; rec.maxAlternatives = 1;
  rec.onresult = (e) => { let now = ""; for (const x of e.results) { if (x.isFinal) { final = x[0].transcript; conf = x[0].confidence || null; } else now += x[0].transcript; } hearing(true, final || now); };
  rec.onerror = (e) => { problem = { "not-allowed": "micBlocked", "service-not-allowed": "micBlocked", network: "netMic", "no-speech": "heardNothing" }[e.error] || "heardNothing"; };
  rec.onend = () => { micOff(); if (final) send(final, "voice", conf); else live(t(problem || "heardNothing")); };
  try { rec.start(); } catch { micOff(); return; }
  buzz(15); mood("listening"); hearing(true); $("#mic").classList.add("on"); $("#mic use").setAttribute("href", "#i-stop"); $("#mic").setAttribute("aria-label", "Stop listening");
}
function showType() { typing = true; if (last) drawQuick(last.session); $("#text").focus(); }

// ------------------------------------------------------------------ the five situations
async function playDemo(d) {
  const me = play = { id: d.id, paused: false, fast: false }; stopSpeechOnly();
  $("#talkControls").hidden = true; $("#playControls").hidden = false; $("#playPause use").setAttribute("href", "#i-pause"); $("#playTitle").textContent = d.title; $("#playBar").style.width = "0";
  if (!await begin("hi")) { if (play === me) endDemo(); return; } if (play !== me) return;
  const pace = async (ms) => { let n = 0; while (play === me && (me.paused || (!me.fast && n < ms))) { await wait(60); if (!me.paused) n += 60; } };
  await pace(1900);
  for (const [i, x] of d.turns.entries()) {
    if (play !== me) return;
    $("#playBar").style.width = `${100 * (i + 1) / d.turns.length}%`;
    await send(x.say, "typed", null, null, x.en);
    if ($("#reveal").open) { await pace(4600); if (play === me) shut($("#reveal")); await pace(900); }
    else await pace(x.say.length > 24 ? 2300 : 1300);
  }
  if (play === me) endDemo();
}
function endDemo() { play = null; $("#playControls").hidden = true; $("#talkControls").hidden = false; if (last) drawQuick(last.session); }
function stopSpeechOnly() { quiet(); if (rec) { rec.onend = null; rec.abort(); micOff(); } live(""); }
function stopAll() { stopSpeechOnly(); if (!play) endDemo(); }

// ------------------------------------------------------------------ wiring
$("#picture").append(art(shop())); $("#guide").append(art(munim())); $("#crossing").append(art(bridge()));
document.querySelectorAll("[data-ui]").forEach((b) => { b.onclick = () => { ui = b.dataset.ui; store.set("ui", ui); words(); }; });
$("#heroMic").onclick = async () => { play = null; buzz(12); if (await begin(ui)) listen(); };
$("#heroType").onclick = async () => { play = null; if (await begin(ui)) showType(); };
$("#watch").onclick = async () => { try { await engine.ready; if (!about) about = await engine.call("about"); playDemo(about.demos[0]); } catch { $("#engineLine").textContent = t("failed"); } };
$("#mic").onclick = listen;
$("#sound").onclick = () => { sound = !sound; $("#sound use").setAttribute("href", sound ? "#i-sound" : "#i-mute"); if (!sound) quiet(); $("#sound").setAttribute("aria-label", sound ? "Turn spoken replies off" : "Turn spoken replies on"); };
$("#typebar").onsubmit = (e) => { e.preventDefault(); const v = $("#text").value; $("#text").value = ""; live(""); send(v); };
$("#playPause").onclick = () => { if (!play) return; play.paused = !play.paused; $("#playPause use").setAttribute("href", play.paused ? "#i-play" : "#i-pause"); };
$("#playSkip").onclick = () => { if (play) { play.fast = true; play.paused = false; } };
$("#back").onclick = $("#brand").onclick = (e) => { e.preventDefault(); play = null; run += 1; stopAll(); last = null; for (const d of ["#reveal", "#sheet"]) if ($(d).open) $(d).close(); go("home"); history.replaceState(null, "", location.pathname); };
$("#sheetClose").onclick = () => shut($("#sheet")); $("#sheet").onclick = (e) => { if (e.target === $("#sheet")) shut($("#sheet")); };
wide.onchange = () => { if (last) { if (!wide.matches) tab = "talk"; drawTabs(last.session); } };
setInterval(() => { if (document.body.dataset.view === "home" && !document.hidden) { sayAt += 1; example(); } }, 3800);

let offer = null; addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); offer = e; $("#install").hidden = false; });
$("#install").onclick = async () => { if (!offer) return; offer.prompt(); await offer.userChoice; offer = null; $("#install").hidden = true; };
if (browserEngine && "serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => { /* the app still works online */ });

words(); $("#engineLine").textContent = t("loading");
engine.ready.then(() => engine.call("about")).then((a) => {
  about = a; drawDemos(); const d = a.demos.find((x) => x.id === location.hash.slice(1)); if (d) playDemo(d);
}).catch((e) => { console.error(e); $("#engineLine").textContent = t("failed"); });
