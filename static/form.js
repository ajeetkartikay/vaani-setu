// The draft GST form: one small question at a time, a check on every answer, a review, and then the filled form.
// What is typed here stays in this tab's memory. It is not sent to the engine, a server or a language model, and it is not saved.
import * as C from "./form-checks.js";

const PINS = Object.keys(C.PIN).sort();
const F = {   // key: label, check, cleaning, and what the keyboard should show
  first: { l: ["First name", "पहला नाम"], clean: "text", check: C.name, auto: "given-name" }, middle: { l: ["Middle name", "बीच का नाम"], opt: true, clean: "text", check: C.name },
  last: { l: ["Last name", "उपनाम"], opt: true, clean: "text", check: C.name, auto: "family-name" },
  pan: { l: ["PAN", "PAN"], clean: "code", check: C.pan, max: 14, caps: true },
  mobile: { l: ["Mobile number", "मोबाइल नंबर"], clean: "mobile", check: C.mobile, mode: "tel", auto: "tel-national" }, email: { l: ["Email", "ईमेल"], clean: "email", check: C.email, mode: "email", auto: "email" },
  trade: { l: ["Shop name", "दुकान का नाम"], opt: true, clean: "text", check: C.english },
  father: { l: ["Father's full name", "पिता का पूरा नाम"], clean: "text", check: C.name }, born: { l: ["Date of birth", "जन्म तारीख़"], date: true, check: C.born },
  gender: { l: ["Gender", "लिंग"], pick: [["Male", "पुरुष"], ["Female", "महिला"], ["Others", "अन्य"]] },
  building: { l: ["Shop or building number", "दुकान या मकान नंबर"], clean: "text", check: C.english }, road: { l: ["Road or street", "सड़क या गली"], clean: "text", check: C.english },
  town: { l: ["Town, village or area", "शहर, गाँव या मोहल्ला"], clean: "text", check: C.english }, district: { l: ["District", "ज़िला"], clean: "text", check: C.english }, pin: { l: ["PIN code", "PIN कोड"], clean: "digits", check: (v, d) => C.pin(v, d.state), mode: "numeric", max: 8 },
  homeSame: { l: ["Is your home at the same address?", "क्या घर भी इसी पते पर है?"], pick: [["Yes", "हाँ"], ["No", "नहीं"]] },
  hState: { l: ["State", "राज्य"], list: PINS },
  began: { l: ["Business started on", "कारोबार शुरू हुआ"], date: true, check: C.began }, liable: { l: ["Registration became necessary on", "रजिस्ट्रेशन ज़रूरी हुआ"], date: true, check: C.liable },
  goods1: { l: ["Main item you sell", "सबसे ज़्यादा बिकने वाला सामान"], clean: "text", check: C.english }, hsn1: { l: ["HSN code", "HSN कोड"], opt: true, clean: "digits", check: C.hsn, mode: "numeric" },
  bankType: { l: ["Type of account", "खाते का प्रकार"], pick: [["Current", "चालू"], ["Savings", "बचत"]] },
  account: { l: ["Account number", "खाता नंबर"], clean: "digits", check: C.account, mode: "numeric" }, account2: { l: ["Account number again", "खाता नंबर फिर से"], clean: "digits", check: C.same, mode: "numeric" }, ifsc: { l: ["IFSC", "IFSC"], clean: "code", check: C.ifsc, caps: true },
};
for (const k of ["building", "road", "town", "district", "pin"]) F[`h_${k}`] = { ...F[k], l: k === "building" ? ["House number", "मकान नंबर"] : F[k].l };
F.h_pin.check = (v, d) => C.pin(v, d.hState);
for (const n of [2, 3, 4, 5]) { F[`goods${n}`] = { ...F.goods1, opt: true, l: [`Item ${n}`, `सामान ${n}`] }; F[`hsn${n}`] = F.hsn1; }

const STEPS = [
  { id: "name", q: ["What is your name on the PAN card?", "PAN कार्ड पर आपका नाम क्या है?"], h: ["Write it in English, exactly as it is printed.", "अंग्रेज़ी में, ठीक वैसे लिखिए जैसे छपा है।"], f: ["first", "middle", "last"] },
  { id: "pan", q: ["What is your PAN?", "आपका PAN नंबर क्या है?"], h: ["Type it. Don't say it aloud. It stays on this device.", "इसे लिखिए, बोलिए मत। यह इसी डिवाइस पर रहता है।"], f: ["pan"] },
  { id: "contact", q: ["Which mobile number and email will you use?", "कौन सा मोबाइल नंबर और ईमेल देंगे?"], h: ["The GST portal sends its OTPs to these. Type those OTPs only on gst.gov.in, never here.", "GST पोर्टल इन्हीं पर OTP भेजेगा। वे OTP सिर्फ़ gst.gov.in पर डालिए, यहाँ कभी नहीं।"], f: ["mobile", "email"] },
  { id: "trade", q: ["What is the name of your shop?", "आपकी दुकान का नाम क्या है?"], h: ["Leave it empty if the shop has no name.", "दुकान का कोई नाम न हो तो खाली छोड़िए।"], f: ["trade"] },
  { id: "person", q: ["A few details about you", "आपके बारे में कुछ जानकारी"], h: ["The form asks every owner for these.", "फ़ॉर्म हर मालिक से यह पूछता है।"], f: ["father", "born", "gender"] },
  { id: "shop", q: ["Where is the shop?", "दुकान कहाँ है?"], h: ["Write it as it is on the paper you will upload as proof.", "वैसे ही लिखिए जैसे सबूत वाले कागज़ पर है।"], f: ["building", "road", "town", "district", "pin"], state: true },
  { id: "home", q: ["Where do you live?", "आप कहाँ रहते हैं?"], h: ["", ""], f: ["homeSame"], more: (d) => (d.homeSame === "No" ? ["h_building", "h_road", "h_town", "h_district", "hState", "h_pin"] : []) },
  { id: "dates", q: ["Two dates about the business", "कारोबार की दो तारीख़ें"], h: ["The second is the day your sales crossed the limit, or the day you began the sale that needs registration.", "दूसरी वह तारीख़ है जब बिक्री सीमा से ऊपर गई, या जब वह बिक्री शुरू हुई जिसके लिए रजिस्ट्रेशन चाहिए।"], f: ["began", "liable"] },
  { id: "goods", q: ["What do you sell the most?", "सबसे ज़्यादा क्या बिकता है?"], h: ["Up to five items. The HSN code can wait: the portal lets you search for it.", "पाँच तक सामान। HSN कोड बाद में भी चलेगा, पोर्टल पर खोज सकते हैं।"], f: ["goods1", "hsn1", "goods2", "hsn2", "goods3", "hsn3", "goods4", "hsn4", "goods5", "hsn5"], pairs: true },
  { id: "bank", q: ["Bank account for the business", "कारोबार का बैंक खाता"], h: ["You can skip this and add it within 30 days after registration.", "इसे छोड़ सकते हैं। रजिस्ट्रेशन के बाद 30 दिन के अंदर जोड़ना होता है।"], f: ["bankType", "account", "account2", "ifsc"], skip: true },
];
const W = {
  title: ["Fill my form", "मेरा फ़ॉर्म भरें"], intro: ["Answer ten small questions and get the form filled in, ready to copy into gst.gov.in.", "दस छोटे सवालों के जवाब दीजिए। फ़ॉर्म भरकर तैयार मिलेगा, जिसे gst.gov.in पर उतार सकते हैं।"],
  stays: ["Your details stay in this tab. They are not sent to our server or to an AI model, and closing the page erases them.", "आपकी जानकारी इसी टैब में रहती है। यह हमारे सर्वर या किसी AI मॉडल को नहीं जाती, और पेज बंद करते ही मिट जाती है।"],
  start: ["Fill my form", "मेरा फ़ॉर्म भरें"], resume: ["Continue my form", "फ़ॉर्म आगे भरें"], sample: ["Try with made-up details", "बनावटी जानकारी से देखें"], next: ["Next", "आगे"], keep: ["It's right, continue", "सही है, आगे बढ़ें"], back: ["Back", "पीछे"], skip: ["Skip for now", "अभी छोड़ें"], close: ["Close", "बंद करें"],
  need: ["Please fill this in.", "यह भरना ज़रूरी है।"], choose: ["Please choose one.", "एक चुनिए।"], opt: ["optional", "ज़रूरी नहीं"], step: ["Question", "सवाल"], of: ["of", "/"],
  review: ["Check everything once", "एक बार सब जाँच लीजिए"], reviewH: ["I checked how each detail is written and whether they agree. I can't check them against government records. Compare them with your papers.", "मैंने देखा कि हर जानकारी सही ढंग से लिखी है और आपस में मेल खाती है। सरकारी रिकॉर्ड से मैं नहीं मिला सकता। अपने कागज़ों से मिलाइए।"],
  sure: ["I compared these with my papers and they are right.", "मैंने इन्हें अपने कागज़ों से मिलाया है और ये सही हैं।"], make: ["Fill the form", "फ़ॉर्म भरें"], edit: ["Change", "बदलें"], empty: ["left empty", "खाली छोड़ा"], look: ["Look at this again", "इसे फिर देखिए"],
  ready: ["Your draft form is filled. Nothing has been sent.", "आपका नमूना फ़ॉर्म भर गया है। कहीं कुछ भेजा नहीं गया।"], readyH: ["Open gst.gov.in and copy each line. You type the OTPs, do the Aadhaar step and submit it there yourself.", "gst.gov.in खोलिए और हर लाइन उतारिए। OTP डालना, आधार वाला कदम और जमा करना आप वहाँ खुद करेंगे।"],
  change: ["Change details", "जानकारी बदलें"], erase: ["Erase details", "जानकारी मिटाएँ"], madeUp: ["These are made-up details, for looking only.", "यह बनावटी जानकारी है, सिर्फ़ देखने के लिए।"], copy: ["Copy", "कॉपी"], copied: ["Copied", "हो गया"],
};
const pad = (iso) => iso.split("-").reverse().join("/");
const isoDay = (t) => new Date(t.getTime() - t.getTimezoneOffset() * 6e4).toISOString().slice(0, 10);

/** `see` is what the rest of the app lends us: el, icon, lang(), say(text), hushed(), changed(). */
export function draftForm(see) {
  const { el, icon } = see, box = document.querySelector("#fill"), body = document.querySelector("#fillBody"), w = (pair) => pair[see.lang() === "hi" ? 1 : 0], t = (k) => w(W[k]);
  let d = {}, at = 0, done = false, back = false, kept = {}, sid = null;
  const now = () => ({ today: isoDay(new Date()) }), fields = (s) => [...s.f, ...(s.more ? s.more(d) : [])];
  const hasBank = () => ["account", "account2", "ifsc"].some((k) => d[k]);

  function problem(k, s) {
    const f = F[k], v = d[k];
    if (!v) { if (k.startsWith("hsn")) return null; return f.opt || (s.skip && !hasBank()) ? null : { bad: f.pick || f.list ? W.choose : W.need }; }
    if (k.startsWith("hsn") && !d[k.replace("hsn", "goods")]) return { bad: ["Write the item for this code.", "इस कोड का सामान भी लिखिए।"] };
    return f.check ? f.check(v, d, now()) : null;
  }
  const field = (k) => {
    const f = F[k], id = `f-${k}`, note = el("p", { class: "note", id: `${id}-n`, role: "alert", hidden: true }), label = el(f.pick ? "span" : "label", { for: f.pick ? null : id, id: `${id}-l` }, w(f.l), f.opt && !k.startsWith("hsn") ? el("i", {}, ` (${t("opt")})`) : null);
    let input;
    if (f.pick) input = el("div", { class: "choose", role: "radiogroup", "aria-labelledby": `${id}-l`, id }, f.pick.map((p) => el("button", { type: "button", role: "radio", "aria-checked": String(d[k] === p[0]), onclick: () => { d[k] = p[0]; if (k === "homeSame") return draw(false); input.querySelectorAll("button").forEach((b, i) => b.setAttribute("aria-checked", String(f.pick[i][0] === d[k]))); tell(k, null); } }, w(p))));
    else if (f.list) { input = el("select", { id }, el("option", { value: "" }, "…"), f.list.map((x) => el("option", { value: x, selected: d[k] === x }, x))); input.onchange = () => { d[k] = input.value; check(k); }; }
    else {
      input = el("input", { id, type: f.date ? "date" : "text", value: d[k] || "", inputmode: f.mode || null, autocomplete: f.auto || "off", autocapitalize: f.caps ? "characters" : f.mode ? "none" : "words", spellcheck: "false", maxlength: f.max || 100, max: f.date && k !== "began" ? now().today : null, "aria-describedby": `${id}-n`, class: f.caps ? "caps" : null });
      input.onchange = () => { const v = f.clean ? C.clean[f.clean](input.value) : input.value; input.value = v; d[k] = v; if (v) check(k); else tell(k, null); };
      input.oninput = () => { if (!note.hidden) tell(k, null); };
    }
    return el("div", { class: `field${k.startsWith("hsn") || k === "pin" || k === "h_pin" ? " small" : ""}`, id: `${id}-box` }, label, input, note);
  };
  function tell(k, p) { const n = document.querySelector(`#f-${k}-n`), b = document.querySelector(`#f-${k}-box`); if (!n) return; n.hidden = !p; n.textContent = p ? w(p.bad || p.warn) : ""; b.dataset.p = p ? (p.bad ? "bad" : "warn") : ""; document.querySelector(`#f-${k}`).setAttribute("aria-invalid", String(!!(p && p.bad))); }
  function check(k) { const p = problem(k, STEPS[at]); tell(k, p); return p; }
  /** Take what is in the boxes, check it, and move on. A warning stops once; a second press keeps the value. */
  function next(e) {
    e.preventDefault(); const s = STEPS[at], ks = fields(s); for (const k of ks) { const n = document.querySelector(`#f-${k}`); if (n && n.onchange && n.tagName !== "SELECT") { d[k] = F[k].clean ? C.clean[F[k].clean](n.value) : n.value; n.value = d[k]; } }
    const found = ks.map((k) => [k, check(k)]).filter(([, p]) => p), first = found.find(([, p]) => p.bad), sig = JSON.stringify(found.map(([k]) => [k, d[k]]));
    if (first || (found.length && kept[s.id] !== sig)) { if (!first) { kept[s.id] = sig; body.querySelector(".btn").textContent = t("keep"); } const n = document.querySelector(`#f-${(first || found[0])[0]}`); n.scrollIntoView({ block: "center" }); (n.querySelector ? n.querySelector("button") || n : n).focus({ preventScroll: true }); see.say(w((first || found[0])[1].bad || found[0][1].warn)); return; }
    at = back ? STEPS.length : at + 1; back = false; draw();
  }
  function head(text) {
    return el("header", {}, at > 0 ? el("button", { type: "button", class: "round", "aria-label": t("back"), onclick: () => { at = back ? STEPS.length : at - 1; back = false; draw(); } }, icon("back")) : null, el("p", {}, text), el("button", { type: "button", class: "round", "aria-label": t("close"), onclick: () => box.close() }, icon("close")), el("i", { class: "track" }, el("b", { style: `width:${100 * at / STEPS.length}%` })));
  }
  function draw(aloud = true) {
    if (at >= STEPS.length) return review(aloud);
    const s = STEPS[at], ks = fields(s), hint = w(s.h);
    body.replaceChildren(el("form", { novalidate: true, onsubmit: next }, head(`${t("step")} ${at + 1} ${t("of")} ${STEPS.length}`), el("div", { class: "qbox" }, d.sample ? el("p", { class: "made-up" }, t("madeUp")) : null, el("h3", {}, w(s.q)), hint ? el("p", { class: "muted" }, hint) : null,
      el("div", { class: `fields${s.pairs ? " pairs" : ""}` }, ks.map(field), s.state ? el("p", { class: "muted fixed" }, `${w(F.hState.l)}: ${see.stateName()}`) : null)),
    el("footer", {}, s.skip ? el("button", { type: "button", class: "btn alt", onclick: () => { for (const k of s.f) delete d[k]; at = STEPS.length; back = false; draw(); } }, t("skip")) : null, el("button", { class: "btn" }, t("next")))));
    body.querySelector(".qbox").scrollTop = 0; if (aloud) { see.say(w(s.q)); if (matchMedia("(pointer: fine)").matches) { const n = body.querySelector("input"); if (n) n.focus(); } }
  }
  const shown = (k) => { const v = d[k]; if (!v) return null; if (F[k].date) return pad(v); const p = F[k].pick && F[k].pick.find((x) => x[0] === v); return p ? w(p) : v; };
  function review(aloud) {
    let ok = false; const go = el("button", { type: "button", class: "btn", disabled: true, onclick: () => { if (!ok) return; done = true; box.close(); see.changed(true); see.say(t("ready")); } }, t("make"));
    const flags = [], part = (s, i) => {
      const rows = fields(s).filter((k) => k !== "account2").map((k) => { const p = problem(k, s), v = shown(k); if (p) flags.push(p); return v || p || !F[k].opt ? el("div", { class: p ? (p.bad ? "bad" : "warn") : null }, el("dt", {}, w(F[k].l)), el("dd", {}, v || t("empty")), p ? el("p", { class: "note" }, w(p.bad || p.warn)) : null) : null; }).filter(Boolean);
      return el("section", {}, el("div", { class: "row" }, el("h4", {}, w(s.q)), el("button", { type: "button", class: "small-btn", "aria-label": `${t("edit")}: ${w(s.q)}`, onclick: () => { at = i; back = true; draw(); } }, t("edit"))), el("dl", {}, rows.length ? rows : el("div", {}, el("dd", {}, t("empty")))));
    };
    const parts = STEPS.map(part), tick = el("input", { type: "checkbox", id: "sure", onchange: (e) => { ok = e.target.checked && !flags.some((p) => p.bad); go.disabled = !ok; } });
    body.replaceChildren(el("div", { class: "whole" }, head(t("review")), el("div", { class: "qbox review" }, d.sample ? el("p", { class: "made-up" }, t("madeUp")) : null, el("h3", {}, t("review")), el("p", { class: "muted" }, t("reviewH")), parts, el("label", { class: "sure", for: "sure" }, tick, el("span", {}, t("sure")))), el("footer", {}, go)));
    if (aloud) see.say(t("review"));
  }
  function open(where) { see.hushed(); if (where != null) { at = where; back = false; } if (!box.open) box.showModal(); draw(); }
  function sample() {
    const state = see.stateName("en"), two = (C.PIN[state] || "22").split(" ")[0], up = state === "Uttar Pradesh", ago = (n) => isoDay(new Date(Date.now() - n * 864e5));
    d = { sample: true, state, first: "Ramesh", middle: "Kumar", last: "Sharma", pan: "ABCPS0000K", mobile: "9876543210", email: "ramesh@example.com", trade: "Sharma General Store", father: "Suresh Sharma", born: "1984-06-12", gender: "Male", building: "Shop 12", road: "Station Road", town: up ? "Aminabad" : "Main Market",
      district: up ? "Lucknow" : "Example District", pin: up ? "226018" : `${two}0001`, homeSame: "Yes", began: "2019-04-01", liable: ago(10), goods1: "Biscuits", goods2: "Soap", goods3: "Tea" };
    kept = {}; done = false; open(STEPS.length);
  }
  const erase = () => { d = {}; at = 0; done = false; kept = {}; };
  box.addEventListener("close", () => { see.hushed(); see.changed(); });

  return {
    /** A new conversation starts with an empty form. */
    keep(id, state) { if (id !== sid) { sid = id; erase(); } if (d.state !== state) { d.state = state; if (Object.keys(d).length > 1 && !d.sample) done = done && !fields(STEPS[5]).some((k) => (problem(k, STEPS[5]) || {}).bad); } },
    open: () => open(), erase, filled: () => done, sample: () => !!d.sample, language: () => { if (box.open) draw(false); }, close: () => { if (box.open) box.close(); },
    /** What stands above the form on the Form screen. */
    card() {
      const started = Object.keys(d).length > 1;
      return done ? el("div", { class: "fill-card done" }, el("b", {}, t("ready")), el("p", {}, t(d.sample ? "madeUp" : "readyH")), el("div", { class: "row" }, el("button", { class: "small-btn", onclick: () => open(STEPS.length) }, t("change")), el("button", { class: "small-btn", onclick: () => { erase(); see.changed(); } }, t("erase"))))
        : el("div", { class: "fill-card" }, el("b", {}, t("title")), el("p", {}, t("intro")), el("p", { class: "lock" }, icon("lock"), t("stays")), el("div", { class: "row" }, el("button", { class: "btn", id: "fillStart", onclick: () => open() }, t(started ? "resume" : "start")), el("button", { class: "small-btn", id: "fillSample", onclick: sample }, t("sample"))));
    },
    /** The engine's mock form with the person's own lines put in, under the item numbers of the real form. */
    merge(m) {
      const A = {}, B = {}, home = d.homeSame === "Yes", items = [1, 2, 3, 4, 5].filter((n) => d[`goods${n}`]), full = [d.first, d.middle, d.last].filter(Boolean).join(" "), mine = new Set();
      const put = (to, k, v) => { if (v) { to[k] = v; mine.add(k); } };
      put(A, "Legal name (as per PAN)", full); put(A, "PAN", d.pan); put(A, "Email address", d.email); put(A, "Mobile number", d.mobile); A.State = m["Part A"].State;
      put(B, "1 Trade name", d.trade); put(B, "3 District", d.district);
      for (const [k, v] of Object.entries(m["Part B"])) {
        if (k.startsWith("7 ")) put(B, k, pad(d.began)); else if (k.startsWith("8 ")) put(B, k, pad(d.liable));
        else if (k.startsWith("17(a)")) { for (const [x, y] of [["Building or flat no.", d.building], ["Road or street", d.road], ["City, town or village", d.town], ["District", d.district], ["PIN code", d.pin]]) put(B, `17(a) Shop: ${x}`, y); B["17(a) Shop: State"] = m["Part A"].State; put(B, "17(b) Contact: email", d.email); put(B, "17(b) Contact: mobile", d.mobile); }
        else if (k.startsWith("18 ")) { if (d.account) { put(B, "18 Bank: account number", d.account); put(B, "18 Bank: type of account", d.bankType); put(B, "18 Bank: IFSC", d.ifsc); } else B[k] = v; }
        else if (k.startsWith("19 ")) for (const n of items) { put(B, `19 Goods ${n}`, d[`goods${n}`]); if (d[`hsn${n}`]) put(B, `19 Goods ${n}: HSN`, d[`hsn${n}`]); else B[`19 Goods ${n}: HSN`] = "[search for it on the portal]"; }
        else if (k.startsWith("22 ")) {
          for (const [x, y] of [["name", full], ["father's name", d.father], ["date of birth", pad(d.born)], ["gender", d.gender], ["mobile", d.mobile], ["email", d.email], ["PAN", d.pan]]) put(B, `22 Proprietor: ${x}`, y);
          B["22 Proprietor: Aadhaar"] = "[enter it only on the portal]";
          for (const [x, y] of [["building or flat no.", home ? d.building : d.h_building], ["road or street", home ? d.road : d.h_road], ["city, town or village", home ? d.town : d.h_town], ["district", home ? d.district : d.h_district], ["State", home ? m["Part A"].State : d.hState], ["PIN code", home ? d.pin : d.h_pin]]) put(B, `22 Home: ${x}`, y);
        } else B[k] = v;
      }
      return { ...m, "Part A": A, "Part B": B, mine };
    },
    copyButton(v) { const b = el("button", { class: "copy", type: "button", "aria-label": `${t("copy")}: ${v}`, onclick: async () => { try { await navigator.clipboard.writeText(v); b.textContent = t("copied"); setTimeout(() => { b.textContent = t("copy"); }, 1600); } catch { /* the browser refused */ } } }, t("copy")); return b; },
  };
}
