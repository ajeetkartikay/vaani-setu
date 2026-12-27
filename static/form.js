// The draft GST form: one small question at a time, a check on every answer, a review, and then the filled form.
// What is entered here stays in this tab's memory. It is not sent to the engine, a server or a language model, and it is not saved.
// When the person answers by voice, the browser's own speech service hears it first. They are told so before the first use.
import * as C from "./form-checks.js";
import { lookup, districts } from "./pins-find.js";
import * as V from "./form-voice.js";
import { interview } from "./form-talk.js";
const { MONTHS, dateWords } = V;

const PINS = Object.keys(C.PIN).sort();
/** The PIN code is on the postal list; the list can be out of date, so this only asks for a second look. */
const known = (v) => (lookup(v).length ? null : { warn: ["This PIN code is not on the India Post list I have. Check it once more.", "यह PIN कोड India Post की मेरी सूची में नहीं है। एक बार फिर देखिए।"] });
const inState = (v, s) => C.words(v) || (s && !districts(s).some((n) => n.toLowerCase().includes(v.toLowerCase())) ? { warn: [`I don't know a district "${v}" in ${s}. Check the district.`, `${s} में "${v}" ज़िला मुझे नहीं मिला। ज़िला फिर देखिए।`] } : null);
const F = {   // key: label, check, cleaning, and what the keyboard should show
  first: { l: ["First name", "पहला नाम"], clean: "text", check: C.name, auto: "given-name" }, middle: { l: ["Middle name", "बीच का नाम"], opt: true, clean: "text", check: C.name },
  last: { l: ["Last name", "उपनाम"], opt: true, clean: "text", check: C.name, auto: "family-name" },
  mobile: { l: ["Mobile number", "मोबाइल नंबर"], clean: "mobile", check: C.mobile, mode: "tel", auto: "tel-national" }, email: { l: ["Email", "ईमेल"], clean: "email", check: C.email, mode: "email", auto: "email" },
  trade: { l: ["Shop name", "दुकान का नाम"], opt: true, clean: "text", check: C.words },
  father: { l: ["Father's full name", "पिता का पूरा नाम"], clean: "text", check: C.name }, born: { l: ["Date of birth", "जन्म तारीख़"], date: true, check: C.born },
  gender: { l: ["Gender", "लिंग"], pick: [["Male", "पुरुष"], ["Female", "महिला"], ["Others", "अन्य"]] },
  building: { l: ["Shop or building number", "दुकान या मकान नंबर"], clean: "text", check: C.english }, road: { l: ["Road or street", "सड़क या गली"], clean: "text", check: C.words },
  town: { l: ["Town, village or area", "शहर, गाँव या मोहल्ला"], clean: "text", check: C.town }, district: { l: ["District", "ज़िला"], clean: "text", check: (v, d) => inState(v, d.state) }, pin: { l: ["PIN code", "PIN कोड"], clean: "digits", check: (v, d) => C.pin(v, d.state) || known(v), mode: "numeric", max: 8 },
  state: { l: ["Shop's State", "दुकान का राज्य"], list: PINS, check: (v, d) => (d.told && v !== d.told ? { warn: [`The answer you got was worked out for ${d.told}. Limits can differ, so start a new conversation for ${v} before you apply.`, `आपको मिला जवाब ${d.told} के लिए था। सीमा अलग हो सकती है, इसलिए आवेदन से पहले ${v} के लिए नई बातचीत कीजिए।`] } : null) },
  homeSame: { l: ["Is your home at the same address?", "क्या घर भी इसी पते पर है?"], pick: [["Yes", "हाँ"], ["No", "नहीं"]] },
  hState: { l: ["State", "राज्य"], list: PINS },
  began: { l: ["Business started on", "कारोबार शुरू हुआ"], date: true, check: C.began }, liable: { l: ["Registration became necessary on", "रजिस्ट्रेशन ज़रूरी हुआ"], date: true, check: C.liable },
  goods1: { l: ["Main item you sell", "सबसे ज़्यादा बिकने वाला सामान"], clean: "text", check: C.words }, hsn1: { l: ["HSN code", "HSN कोड"], opt: true, clean: "digits", check: C.hsn, mode: "numeric" },
};
for (const k of ["building", "road", "town", "district", "pin"]) F[`h_${k}`] = { ...F[k], l: k === "building" ? ["House number", "मकान नंबर"] : F[k].l };
F.h_pin.check = (v, d) => C.pin(v, d.hState) || known(v); F.h_district.check = (v, d) => inState(v, d.hState);
for (const n of [2, 3, 4, 5]) { F[`goods${n}`] = { ...F.goods1, opt: true, l: [`Item ${n}`, `सामान ${n}`] }; F[`hsn${n}`] = F.hsn1; }

const STEPS = [
  { id: "name", q: ["What is your name on the PAN card?", "PAN कार्ड पर आपका नाम क्या है?"], h: ["Write it in English, exactly as it is printed.", "अंग्रेज़ी में, ठीक वैसे लिखिए जैसे छपा है।"], f: ["first", "middle", "last"] },
  { id: "contact", q: ["Which mobile number and email will you use?", "कौन सा मोबाइल नंबर और ईमेल देंगे?"], h: ["The GST portal sends its OTPs to these. Type those OTPs only on gst.gov.in, never here.", "GST पोर्टल इन्हीं पर OTP भेजेगा। वे OTP सिर्फ़ gst.gov.in पर डालिए, यहाँ कभी नहीं।"], f: ["mobile", "email"] },
  { id: "trade", q: ["What is the name of your shop?", "आपकी दुकान का नाम क्या है?"], h: ["Leave it empty if the shop has no name.", "दुकान का कोई नाम न हो तो खाली छोड़िए।"], f: ["trade"] },
  { id: "person", q: ["A few details about you", "आपके बारे में कुछ जानकारी"], h: ["The form asks every owner for these.", "फ़ॉर्म हर मालिक से यह पूछता है।"], f: ["father", "born", "gender"] },
  { id: "shop", q: ["Where is the shop?", "दुकान कहाँ है?"], h: ["Write it as it is on the paper you will upload as proof.", "वैसे ही लिखिए जैसे सबूत वाले कागज़ पर है।"], f: ["pin", "state", "district", "town", "road", "building"] },
  { id: "home", q: ["Where do you live?", "आप कहाँ रहते हैं?"], h: ["", ""], f: ["homeSame"], more: (d) => (d.homeSame === "No" ? ["h_pin", "hState", "h_district", "h_town", "h_road", "h_building"] : []) },
  { id: "dates", q: ["Two dates about the business", "कारोबार की दो तारीख़ें"], h: ["The second is the day your sales crossed the limit, or the day you began the sale that needs registration.", "दूसरी वह तारीख़ है जब बिक्री सीमा से ऊपर गई, या जब वह बिक्री शुरू हुई जिसके लिए रजिस्ट्रेशन चाहिए।"], f: ["began", "liable"] },
  { id: "goods", q: ["What do you sell the most?", "सबसे ज़्यादा क्या बिकता है?"], h: ["Up to five items. The HSN code can wait: the portal lets you search for it.", "पाँच तक सामान। HSN कोड बाद में भी चलेगा, पोर्टल पर खोज सकते हैं।"], f: ["goods1", "hsn1", "goods2", "hsn2", "goods3", "hsn3", "goods4", "hsn4", "goods5", "hsn5"], pairs: true },
];
const W = {
  title: ["Fill my form", "मेरा फ़ॉर्म भरें"], intro: ["Answer eight small questions and get the form filled in, ready to copy into gst.gov.in.", "आठ छोटे सवालों के जवाब दीजिए। फ़ॉर्म भरकर तैयार मिलेगा, जिसे gst.gov.in पर उतार सकते हैं।"],
  stays: ["I never ask for PAN, Aadhaar, OTP or a bank account.", "मैं PAN, आधार, OTP या बैंक खाता कभी नहीं पूछता।"], staysHead: ["What happens to my details?", "मेरी जानकारी का क्या होता है?"],
  staysMore: ["You type those only on gst.gov.in. What you type here stays only in this tab. It is not sent to our server or to an AI model, and closing the page erases it. If you answer by voice, a speech service hears what you say; I'll tell you which one before you start.", "वे सिर्फ़ gst.gov.in पर डालिए। जो आप यहाँ लिखते हैं वह सिर्फ़ इसी टैब में रहता है। वह हमारे सर्वर या किसी AI मॉडल को नहीं जाता, और पेज बंद करते ही मिट जाता है। बोलकर जवाब देंगे तो एक आवाज़ सेवा उसे सुनती है। कौन सी, यह शुरू करने से पहले बताऊँगा।"],
  talk: ["Fill it by voice", "बोलकर भरें"], start: ["Type it in", "लिखकर भरें"], resume: ["Continue my form", "फ़ॉर्म आगे भरें"], byVoice: ["Answer by voice", "बोलकर जवाब दें"], goOn: ["Continue by voice", "बोलकर आगे बढ़ें"], stop: ["Pause", "रोकें"],
  listening: ["Listening. Speak now.", "सुन रहा हूँ। बोलिए।"], speaking: ["Asking…", "पूछ रहा हूँ…"], thinking: ["Writing it in…", "लिख रहा हूँ…"], day: ["Day", "दिन"], month: ["Month", "महीना"], year: ["Year", "साल"], full: ["Name", "नाम"], items: ["Items you sell", "सामान"],
  example: ["These answers belong to an example shop. Check your own shop first, or the form will be wrong for you.", "ये जवाब एक उदाहरण दुकान के हैं। पहले अपनी दुकान की जाँच कीजिए, नहीं तो फ़ॉर्म आपके लिए ग़लत होगा।"], otherWay: ["Other spellings", "दूसरी स्पेलिंग"], own: ["Check my own shop", "मेरी दुकान की जाँच करें"], sample: ["Try with made-up details", "बनावटी जानकारी से देखें"], next: ["Next", "आगे"], keep: ["It's right, continue", "सही है, आगे बढ़ें"], back: ["Back", "पीछे"], close: ["Close", "बंद करें"],
  need: ["Please fill this in.", "यह भरना ज़रूरी है।"], choose: ["Please choose one.", "एक चुनिए।"], opt: ["optional", "ज़रूरी नहीं"], step: ["Question", "सवाल"], of: ["of", "/"],
  review: ["Check everything once", "एक बार सब जाँच लीजिए"], reviewH: ["I checked how each detail is written and whether they agree. I can't check them against government records. Compare them with your papers.", "मैंने देखा कि हर जानकारी सही ढंग से लिखी है और आपस में मेल खाती है। सरकारी रिकॉर्ड से मैं नहीं मिला सकता। अपने कागज़ों से मिलाइए।"],
  sure: ["I compared these with my papers and they are right.", "मैंने इन्हें अपने कागज़ों से मिलाया है और ये सही हैं।"], make: ["Fill the form", "फ़ॉर्म भरें"], edit: ["Change", "बदलें"], empty: ["left empty", "खाली छोड़ा"], look: ["Look at this again", "इसे फिर देखिए"],
  ready: ["Your draft form is filled. Nothing has been sent.", "आपका नमूना फ़ॉर्म भर गया है। कहीं कुछ भेजा नहीं गया।"], readyH: ["Open gst.gov.in and copy each line. You enter the PAN, OTPs, Aadhaar and bank account there yourself.", "gst.gov.in खोलिए और हर लाइन उतारिए। PAN, OTP, आधार और बैंक खाता आप वहीं खुद डालेंगे।"],
  change: ["Change details", "जानकारी बदलें"], erase: ["Erase details", "जानकारी मिटाएँ"], madeUp: ["These are made-up details, for looking only.", "यह बनावटी जानकारी है, सिर्फ़ देखने के लिए।"], copy: ["Copy", "कॉपी"], copied: ["Copied", "हो गया"],
};
const pad = (iso) => iso.split("-").reverse().join("/");
const isoDay = (t) => new Date(t.getTime() - t.getTimezoneOffset() * 6e4).toISOString().slice(0, 10);

/** `see` is what the rest of the app lends us: el, icon, lang(), say(text), hushed(), changed(). */
export function draftForm(see) {
  const { el, icon } = see, box = document.querySelector("#fill"), body = document.querySelector("#fillBody"), w = (pair) => pair[see.lang() === "hi" ? 1 : 0], t = (k) => w(W[k]);
  let d = {}, at = 0, done = false, back = false, kept = {}, sid = null, told = "";
  const now = () => ({ today: isoDay(new Date()) }), fields = (s) => [...s.f, ...(s.more ? s.more(d) : [])];

  function problem(k, s) {
    const f = F[k], v = d[k];
    if (!v) { if (k.startsWith("hsn")) return null; return f.opt ? null : { bad: f.pick || f.list ? W.choose : W.need }; }
    if (k.startsWith("hsn") && !d[k.replace("hsn", "goods")]) return { bad: ["Write the item for this code.", "इस कोड का सामान भी लिखिए।"] };
    return f.check ? f.check(v, d, now()) : null;
  }
  /** Day, month and year side by side. The browser's own calendar covered the buttons below it and made old dates slow to reach. */
  function dateBox(id, k) {
    const [y = "", m = "", n = ""] = (d[k] || "").split("-"), part = (name, max, v) => el("input", { id: `${id}-${name}`, type: "text", inputmode: "numeric", maxlength: max, value: v && String(Number(v)), placeholder: name === "y" ? "1990" : "9", autocomplete: "off", "aria-describedby": `${id}-n` });
    const D = part("d", 2, n), Y = part("y", 4, y), M = el("select", { id: `${id}-m`, "aria-describedby": `${id}-n` }, el("option", { value: "" }, "…"), MONTHS.map((x, i) => el("option", { value: String(i + 1), selected: Number(m) === i + 1 }, w(x))));
    const box = el("div", { class: "date", role: "group", "aria-labelledby": `${id}-l`, id }, [[D, "day"], [M, "month"], [Y, "year"]].map(([n, x]) => el("label", {}, el("span", {}, t(x)), n)));
    const two = (v) => (v ? v.padStart(2, "0") : "");
    box.read = () => (D.value || M.value || Y.value ? `${Y.value.trim()}-${two(M.value)}-${two(D.value.trim())}` : "");
    box.put = (v) => { const [a, b, c] = v.split("-").map(Number); D.value = c || ""; M.value = b || ""; Y.value = a || ""; };
    D.oninput = () => { D.value = D.value.replace(/\D/g, ""); if (D.value.length === 2 || Number(D.value) > 3) M.focus(); }; Y.oninput = () => { Y.value = Y.value.replace(/\D/g, ""); };
    box.onchange = () => { d[k] = box.read(); if (D.value && M.value && Y.value.length === 4) check(k); else tell(k, null); };
    return box;
  }
  const field = (k) => {
    const f = F[k], id = `f-${k}`, note = el("p", { class: "note", id: `${id}-n`, role: "alert", hidden: true }), label = el(f.pick || f.date ? "span" : "label", { for: f.pick || f.date ? null : id, id: `${id}-l` }, w(f.l), f.opt && !k.startsWith("hsn") ? el("i", {}, ` (${t("opt")})`) : null);
    let input;
    if (f.pick) input = el("div", { class: "choose", role: "radiogroup", "aria-labelledby": `${id}-l`, id }, f.pick.map((p) => el("button", { type: "button", role: "radio", "aria-checked": String(d[k] === p[0]), onclick: () => { d[k] = p[0]; if (k === "homeSame") draw(false); else { input.put(); tell(k, null); } if (talk.on()) talk.go(); } }, w(p))));
    else if (f.date) input = dateBox(id, k);
    else if (f.list) { input = el("select", { id }, el("option", { value: "" }, "…"), f.list.map((x) => el("option", { value: x, selected: d[k] === x }, x))); input.onchange = () => { d[k] = input.value; if (d[k]) check(k); if (k === "state" && d.pin) check("pin"); }; }
    else {
      input = el("input", { id, type: "text", value: d[k] || "", inputmode: f.mode || null, autocomplete: f.auto || "off", autocapitalize: f.mode ? "none" : "words", spellcheck: "false", maxlength: f.max || 100, "aria-describedby": `${id}-n`, list: /town$/.test(k) ? `${id}-list` : null });
      input.onchange = () => { const v = f.clean ? C.clean[f.clean](input.value) : input.value; input.value = v; d[k] = v; if (v) check(k); else tell(k, null); if (/^(h_)?pin$/.test(k)) place(k); spell(k); };
      input.oninput = () => { if (!note.hidden) tell(k, null); };
    }
    if (f.pick) input.put = () => input.querySelectorAll("button").forEach((b, i) => b.setAttribute("aria-checked", String(f.pick[i][0] === d[k])));
    else if (!f.date) { input.read = () => (f.clean ? C.clean[f.clean](input.value) : input.value); input.put = (v) => { input.value = v; }; }
    return el("div", { class: `field${k.startsWith("hsn") || k === "pin" || k === "h_pin" ? " small" : ""}`, id: `${id}-box` }, label, input, /town$/.test(k) ? el("datalist", { id: `${id}-list` }, ((near[k] || {}).own || []).map((x) => el("option", { value: x }))) : null, /^(first|middle|last|father)$/.test(k) ? el("div", { class: "alts", id: `${id}-alt`, hidden: true, "aria-label": t("otherWay") }) : null, note);
  };
  function tell(k, p) { const n = document.querySelector(`#f-${k}-n`), b = document.querySelector(`#f-${k}-box`); if (!n) return; n.hidden = !p; n.textContent = p ? w(p.bad || p.warn) : ""; b.dataset.p = p ? (p.bad ? "bad" : "warn") : ""; document.querySelector(`#f-${k}`).setAttribute("aria-invalid", String(!!(p && p.bad))); }
  /** The PIN code knows its State and district, so nobody has to say them. What the person chose is not overwritten without need. */
  function place(k) {
    const all = lookup(d[k] || ""), hit = all[0]; if (!hit) return; places(k, d[k]); const [sk, dk] = k === "pin" ? ["state", "district"] : ["hState", "h_district"];
    if (!d[sk]) d[sk] = hit.state; if (d[sk] === hit.state && (!d[dk] || inState(d[dk], d[sk]))) d[dk] = all.length > 1 ? "" : hit.district;          // a PIN code shared by two districts is asked about
    for (const x of [sk, dk]) { const n = document.querySelector(`#f-${x}`); if (n && n.put && d[x]) { n.put(d[x]); check(x); } } check(k);
  }
  /** The names of the places that share this PIN code, for the town question. Only the first two digits choose the file. */
  const near = {};
  async function places(k, pin) {
    const key = k === "pin" ? "town" : "h_town"; near[key] = { own: [], around: [] };
    try { const m = await import(`./areas/${pin.slice(0, 2)}.js`); if (d[k] === pin) near[key] = { own: (m.default[pin] || "").split("|").filter(Boolean), around: m.NEARBY.split("|").filter(Boolean) }; } catch { /* without the list the person's own words are kept */ }
    const list = document.querySelector(`#f-${key}-list`); if (list) list.replaceChildren(...near[key].own.map((x) => el("option", { value: x })));
  }
  /** Other spellings of a name, one tap each, because Ajit and Ajeet sound the same. */
  function spell(k) {
    const row = document.querySelector(`#f-${k}-alt`); if (!row) return; const w = (d[k] || "").split(" ");
    row.replaceChildren(...w.flatMap((x, i) => V.spellings(x).map((y) => el("button", { type: "button", class: "small-btn", onclick: () => { w[i] = y; d[k] = w.join(" "); document.querySelector(`#f-${k}`).put(d[k]); check(k); spell(k); } }, y)))); row.hidden = !row.children.length;
  }
  /** An HSN code that is well formed can still be for something else, so its chapter is named. */
  const meant = (k) => (k.startsWith("hsn") && d[k] && C.chapter(d[k]) ? { warn: [`Codes starting ${d[k].slice(0, 2)} are for: ${C.chapter(d[k])}. If that is not your item, change it or leave it empty.`, `${d[k].slice(0, 2)} से शुरू होने वाले कोड इनके हैं: ${C.chapter(d[k])}। यह आपका सामान न हो तो बदलिए या खाली छोड़िए।`] } : null);
  function check(k) { const p = problem(k, STEPS[at]); tell(k, p || meant(k)); return p; }
  const see_ = { lang: see.lang, tell: see.tell, listen: see.listen, stop: see.stop };
  /** What the spoken interview may do with the form. */
  const talk = interview({
    areas: (k) => near[k] || { own: [], around: [] }, states: PINS, ids: STEPS.map((s) => s.id), at: () => at, d: () => d, today: () => now().today, label: (k) => (k === "name" ? t("full") : k === "goods" ? t("items") : w(F[k].l)), shown: (k) => shown(k),
    problem: (k) => { const v = d[k]; return !!v && !!F[k].check && !!(F[k].check(v, d, now()) || {}).bad; }, trial: (k, v) => (F[k].check ? F[k].check(v[k], { ...d, ...v }, now()) : null),
    put(v, part) { Object.assign(d, v); if (part) { for (const k of Object.keys(v)) d[k] = ""; } if ("homeSame" in v) draw(false); for (const [k, x] of Object.entries(v)) { const n = document.querySelector(`#f-${k}`); if (n && n.put) n.put(x); if (part && n && n.put) n.put(x); if (x && !part) check(k); else tell(k, null); if (x && !part && /^(h_)?pin$/.test(k)) place(k); spell(k); } }, districts: (k) => districts(d[k === "district" ? "state" : "hState"] || ""),
    mark(k) { if (document.activeElement && document.activeElement.matches("#fill input")) document.activeElement.blur(); body.querySelectorAll(".field[data-now]").forEach((n) => { delete n.dataset.now; }); const n = k && document.querySelector(`#f-${k}-box`); if (n) { n.dataset.now = "1"; n.scrollIntoView({ block: "center", behavior: "smooth" }); } },
    jump(i) { at = i; back = false; draw(false); }, finish: () => finish(), status,
  }, see_);
  let bar = null, state = "off", words = "";
  function status(s, x) { state = s; words = x || ""; if (!bar) return; const on = s !== "off" && s !== "held"; bar.dataset.now = s; bar.firstChild.replaceChildren(icon(on ? "stop" : "mic")); bar.lastChild.textContent = words || (on ? t(s) : t(s === "held" || started() ? "goOn" : "byVoice")); bar.setAttribute("aria-label", on ? t("stop") : t("byVoice")); }
  const started = () => Object.keys(d).some((k) => F[k] && k !== "state" && d[k]);
  function voiceBar() { if (!see.canHear()) return null; bar = el("button", { type: "button", class: "voicebar", onclick: () => (state === "off" || state === "held" ? speakUp() : talk.pause()) }, el("i", {}), el("span", { "aria-live": "off" })); status(state, words); return bar; }
  async function speakUp() { if (await see.agreed()) { if (at < STEPS.length) take(fields(STEPS[at])); talk.go({ fixing: back }); } }
  function take(ks) { for (const k of ks) { const n = document.querySelector(`#f-${k}`); if (n && n.read) { d[k] = n.read(); n.put(d[k]); } } }
  function finish() { done = true; talk.leave(); box.close(); see.changed(true); see.say(t("ready")); }

  /** Take what is in the boxes, check it, and move on. A warning stops once; a second press keeps the value. */
  function next(e) {
    e.preventDefault(); const s = STEPS[at], ks = fields(s); take(ks);
    const found = ks.map((k) => [k, check(k)]).filter(([, p]) => p), first = found.find(([, p]) => p.bad), sig = JSON.stringify(found.map(([k]) => [k, d[k]]));
    if (first || (found.length && kept[s.id] !== sig)) { if (!first) { kept[s.id] = sig; body.querySelector("footer .btn").textContent = t("keep"); } const n = document.querySelector(`#f-${(first || found[0])[0]}`); n.scrollIntoView({ block: "center" }); (n.querySelector("button, input") || n).focus({ preventScroll: true }); see.say(w((first || found[0])[1].bad || found[0][1].warn)); return; }
    at = back ? STEPS.length : at + 1; back = false; draw();
  }
  function head(text) {
    return el("header", {}, at > 0 ? el("button", { type: "button", class: "round", "aria-label": t("back"), onclick: () => { at = back ? STEPS.length : at - 1; back = false; draw(); } }, icon("back")) : null, el("p", {}, text), el("button", { type: "button", class: "round", "aria-label": t("close"), onclick: () => box.close() }, icon("close")), el("i", { class: "track" }, el("b", { style: `width:${100 * at / STEPS.length}%` })));
  }
  function draw(aloud = true) {
    if (at >= STEPS.length) return review(aloud);
    const s = STEPS[at], ks = fields(s), hint = w(s.h);
    body.replaceChildren(el("form", { novalidate: true, onsubmit: next }, head(`${t("step")} ${at + 1} ${t("of")} ${STEPS.length}`), el("div", { class: "qbox" }, d.sample ? el("p", { class: "made-up" }, t("madeUp")) : null, el("h3", {}, w(s.q)), see.example() && !d.sample && !started() ? el("p", { class: "made-up" }, t("example")) : null, hint ? el("p", { class: "muted" }, hint) : null,
      el("div", { class: `fields${s.pairs ? " pairs" : ""}` }, ks.map(field))),
    el("footer", {}, voiceBar(), el("button", { class: "btn" }, t("next")))));
    ks.forEach(spell); body.querySelector(".qbox").scrollTop = 0; if (aloud && talk.on()) talk.go({ fixing: back }); else if (aloud) { see.say(w(s.q)); if (matchMedia("(pointer: fine)").matches) { const n = body.querySelector(".fields input"); if (n) n.focus(); } }
  }
  const shown = (k) => { const v = d[k]; if (!v) return null; if (F[k].date) return /^\d{4}-\d\d-\d\d$/.test(v) ? dateWords(v, see.lang()) : v; const p = F[k].pick && F[k].pick.find((x) => x[0] === v); return p ? w(p) : v; };
  function review(aloud) {
    let ok = false; const go = el("button", { type: "button", class: "btn", disabled: true, onclick: () => { if (ok) finish(); } }, t("make"));
    const flags = [], part = (s, i) => {
      const rows = fields(s).map((k) => { const real = problem(k, s), p = real || meant(k), v = shown(k); if (real) flags.push(real); return v || p || !F[k].opt ? el("div", { class: p ? (p.bad ? "bad" : "warn") : null }, el("dt", {}, w(F[k].l)), el("dd", {}, v || t("empty")), p ? el("p", { class: "note" }, w(p.bad || p.warn)) : null) : null; }).filter(Boolean);
      return el("section", {}, el("div", { class: "row" }, el("h4", {}, w(s.q)), el("button", { type: "button", class: "small-btn", "aria-label": `${t("edit")}: ${w(s.q)}`, onclick: () => { at = i; back = true; draw(); } }, t("edit"))), el("dl", {}, rows.length ? rows : el("div", {}, el("dd", {}, t("empty")))));
    };
    const parts = STEPS.map(part), tick = el("input", { type: "checkbox", id: "sure", onchange: (e) => { ok = e.target.checked && !flags.some((p) => p.bad); go.disabled = !ok; } });
    body.replaceChildren(el("div", { class: "whole" }, head(t("review")), el("div", { class: "qbox review" }, d.sample ? el("p", { class: "made-up" }, t("madeUp")) : null, el("h3", {}, t("review")), el("p", { class: "muted" }, t("reviewH")), parts, el("label", { class: "sure", for: "sure" }, tick, el("span", {}, t("sure")))), el("footer", {}, voiceBar(), go)));
    if (aloud && talk.on()) talk.go(); else if (aloud) see.say(t("review"));
  }
  /** `aloud` starts the spoken interview at once, for someone who was already talking to the app. */
  async function open(where, aloud) { see.hushed(); if (where != null) { at = where; back = false; } state = "off"; words = ""; if (!box.open) box.showModal(); draw(!aloud); if (aloud) await speakUp(); }
  function sample() {
    const state = see.stateName("en"), two = (C.PIN[state] || "22").split(" ")[0], up = state === "Uttar Pradesh", ago = (n) => isoDay(new Date(Date.now() - n * 864e5));
    d = { sample: true, told: state, state, first: "Ramesh", middle: "Kumar", last: "Sharma", mobile: "9876543210", email: "ramesh@example.com", trade: "Sharma General Store", father: "Suresh Sharma", born: "1984-06-12", gender: "Male", building: "Shop 12", road: "Station Road", town: up ? "Aminabad" : "Main Market",
      district: up ? "Lucknow" : "Example District", pin: up ? "226018" : `${two}0001`, homeSame: "Yes", began: "2019-04-01", liable: ago(10), goods1: "Biscuits", goods2: "Soap", goods3: "Tea" };
    kept = {}; done = false; open(STEPS.length);
  }
  const erase = () => { d = { told, state: see.example() ? "" : told }; at = 0; done = false; kept = {}; talk.fresh(); };
  box.addEventListener("close", () => { talk.leave(); state = "off"; see.hushed(); see.changed(); });
  body.addEventListener("input", () => { if (talk.on()) talk.hold(); });          // typing takes over; the voice goes on at the next question
  document.addEventListener("visibilitychange", () => { if (box.open && talk.on()) { if (document.hidden) talk.hold(); else talk.go(); } });

  return {
    /** A new conversation starts with an empty form. */
    keep(id, state) { if (id !== sid) { sid = id; told = state; erase(); } else if (told !== state) { told = state; if (!d.sample) { d.told = state; d.state = see.example() ? "" : state; done = false; } } },
    open: (aloud) => open(null, aloud), erase, filled: () => done, sample: () => !!d.sample, language: () => { if (box.open) draw(false); }, close: () => { if (box.open) box.close(); },
    /** What stands above the form on the Form screen. */
    card() {
            return done ? el("div", { class: "fill-card done" }, el("b", {}, t("ready")), el("p", {}, t(d.sample ? "madeUp" : "readyH")), el("div", { class: "row" }, el("button", { class: "small-btn", onclick: () => open(STEPS.length) }, t("change")), el("button", { class: "small-btn", onclick: () => { erase(); see.changed(); } }, t("erase"))))
        : el("div", { class: "fill-card" }, el("b", {}, t("title")), el("p", {}, t("intro")),
          see.example() ? el("div", { class: "made-up" }, el("p", {}, t("example")), el("button", { class: "btn", id: "ownShop", onclick: see.own }, t("own"))) : null,
          el("div", { class: "row" }, see.canHear() ? el("button", { class: see.example() ? "small-btn" : "btn", id: "fillTalk", onclick: () => open(null, true) }, icon("mic"), el("span", {}, t("talk"))) : null, el("button", { class: see.canHear() || see.example() ? "small-btn" : "btn", id: "fillStart", onclick: () => open() }, t(started() ? "resume" : "start"))),
          el("button", { class: "linkish", id: "fillSample", onclick: sample }, t("sample")),
          el("p", { class: "lock" }, icon("lock"), t("stays")), el("details", { class: "lock-more" }, el("summary", {}, t("staysHead")), el("p", {}, t("staysMore"))));
    },
    /** The engine's mock form with the person's own lines put in, under the item numbers of the real form. */
    merge(m) {
      const A = {}, B = {}, home = d.homeSame === "Yes", items = [1, 2, 3, 4, 5].filter((n) => d[`goods${n}`]), full = [d.first, d.middle, d.last].filter(Boolean).join(" "), mine = new Set();
      const put = (to, k, v) => { if (v) { to[k] = v; mine.add(k); } };
      put(A, "Legal name (as per PAN)", full); A.PAN = m["Part A"].PAN; put(A, "Email address", d.email); put(A, "Mobile number", d.mobile); put(A, "State", d.state);
      put(B, "1 Trade name", d.trade); put(B, "3 District", d.district);
      for (const [k, v] of Object.entries(m["Part B"])) {
        if (k.startsWith("7 ")) put(B, k, pad(d.began)); else if (k.startsWith("8 ")) put(B, k, pad(d.liable));
        else if (k.startsWith("17(a)")) { for (const [x, y] of [["Building or flat no.", d.building], ["Road or street", d.road], ["City, town or village", d.town], ["District", d.district], ["PIN code", d.pin]]) put(B, `17(a) Shop: ${x}`, y); put(B, "17(a) Shop: State", d.state); put(B, "17(b) Contact: email", d.email); put(B, "17(b) Contact: mobile", d.mobile); }
        else if (k.startsWith("19 ")) for (const n of items) { put(B, `19 Goods ${n}`, d[`goods${n}`]); if (d[`hsn${n}`]) put(B, `19 Goods ${n}: HSN`, d[`hsn${n}`]); else B[`19 Goods ${n}: HSN`] = "[search for it on the portal]"; }
        else if (k.startsWith("22 ")) {
          for (const [x, y] of [["name", full], ["father's name", d.father], ["date of birth", pad(d.born)], ["gender", d.gender], ["mobile", d.mobile], ["email", d.email]]) put(B, `22 Proprietor: ${x}`, y);
          B["22 Proprietor: PAN"] = B["22 Proprietor: Aadhaar"] = m["Part A"].PAN;
          for (const [x, y] of [["building or flat no.", home ? d.building : d.h_building], ["road or street", home ? d.road : d.h_road], ["city, town or village", home ? d.town : d.h_town], ["district", home ? d.district : d.h_district], ["State", home ? d.state : d.hState], ["PIN code", home ? d.pin : d.h_pin]]) put(B, `22 Home: ${x}`, y);
        } else B[k] = v;
      }
      const loose = STEPS.flatMap((s) => fields(s).filter((k) => problem(k, s))).length;          // "ready" is only for a form with nothing left to look at
      B.Status = d.sample ? "MADE-UP DETAILS, NOT FOR USE" : see.example() ? "NOT READY: the answers above came from an example shop. Check your own shop first." : loose ? `NOT READY: look again at ${loose} ${loose > 1 ? "details" : "detail"}` : /^READY/.test(B.Status) ? "FILLED. Compare every line with your papers before you use it" : B.Status;
      return { ...m, "Part A": A, "Part B": B, mine };
    },
    copyButton(v) { const b = el("button", { class: "copy", type: "button", "aria-label": `${t("copy")}: ${v}`, onclick: async () => { try { await navigator.clipboard.writeText(v); b.textContent = t("copied"); setTimeout(() => { b.textContent = t("copy"); }, 1600); } catch { /* the browser refused */ } } }, t("copy")); return b; },
  };
}
