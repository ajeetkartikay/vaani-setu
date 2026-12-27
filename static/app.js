// Vaani Setu screens. All wording about the law comes from the engine; this file only draws it.
import { munim, shop, VERDICT, CASE, DOC, KIND, papersArt, journey } from "./art.js";
import { ear } from "./ear.js";
import { serverEngine } from "./engine-server.js";
import { draftForm } from "./form.js";
import { noise, unfinished, yesNo, plainYes } from "./form-voice.js";

const $ = (s) => document.querySelector(s);
const browserEngine = $("meta[name=engine]").content === "browser";

// ------------------------------------------------------------------ words on the screen
const T = {
  brandSub: ["GST helper for shops", "वाणी सेतु"],
  h1: ["Does my shop need GST? Just ask.", "मेरी दुकान को GST चाहिए क्या? बोलकर पूछिए।"],
  lead: ["Speak in Hindi, Hinglish or English. Get a clear answer, with the official rule behind it.", "हिंदी, हिंग्लिश या अंग्रेज़ी में बोलिए। साफ़ जवाब मिलेगा, सरकारी नियम के साथ।"],
  speak: ["Tap and speak", "दबाइए और बोलिए"], orType: ["Type", "लिखकर पूछिए"], kindsHead: ["What do you sell?", "आप क्या बेचते हैं?"],
  sDone: ["Answer", "जवाब"], sPapers: ["Papers", "कागज़"], sForm: ["Form", "फ़ॉर्म"], sFile: ["You file it", "आप भरें"], steps: ["Your steps", "आपके कदम"],
  casesHead: ["Watch a shopkeeper ask", "देखिए, दुकानदार कैसे पूछते हैं"],
  casesSub: ["Five situations. The shopkeeper's lines are scripted; the answers are worked out live.", "दुकानदार की बातें पहले से लिखी हैं; जवाब उसी समय निकाले जाते हैं।"],
  p1: ["Fixed rules decide, never a chatbot", "फ़ैसला तय नियम करते हैं, चैटबॉट नहीं"], p2: ["Nothing is filed for you", "आपकी तरफ़ से कुछ फाइल नहीं होता"], p3: ["Never asks for an OTP or password", "OTP या पासवर्ड कभी नहीं माँगता"],
  tTalk: ["Talk", "बातचीत"], tRules: ["Rules", "नियम"], tPapers: ["Papers", "कागज़"], tForm: ["Mock form", "नमूना फ़ॉर्म"], tNote: ["Note for a CA", "CA के लिए नोट"], tFormS: ["Form", "फ़ॉर्म"], tNoteS: ["CA note", "CA नोट"],
  seeNote: ["See the CA note", "CA का नोट देखें"], change: ["Change an answer", "जवाब बदलें"], changeSub: ["Tap the answer you want to change. I'll ask that question again.", "जो जवाब बदलना है उस पर दबाइए। मैं वही सवाल फिर पूछूँगा।"], watch: ["Watch an example", "उदाहरण देखिए"],
  skip: ["Skip to the end", "आख़िर तक जाएँ"], install: ["Add to home screen", "होम स्क्रीन पर जोड़ें"], ready: ["ready", "तैयार"], of: ["of", "में से"], limit: ["Limit", "सीमा"], seeWhy: ["Continue", "आगे बढ़ें"], hello: ["Let's find out", "चलिए पता करते हैं"],
  q: ["GST registration", "GST रजिस्ट्रेशन"], working: ["Working it out", "जानकारी ले रहा हूँ"], left: ["questions to go", "सवाल बाकी"], left1: ["question to go", "सवाल बाकी"],
  yes: ["Yes", "हाँ"], no: ["No", "नहीं"], dunno: ["I don't know", "पता नहीं"],
  type: ["Type in Hindi, Hinglish or English", "यहाँ लिखिए"], listening: ["Listening. Speak now.", "सुन रहा हूँ। बोलिए।"], speaking: ["Tap the mic to speak now", "बीच में बोलना हो तो माइक दबाइए"], thinking: ["One moment", "एक पल"], pause: ["Tap the mic to pause", "रोकने के लिए माइक दबाइए"], paused: ["Paused. Tap the mic when you want to talk.", "रुका हुआ हूँ। बोलना हो तो माइक दबाइए।"],
  noVoice: ["This device has no English voice, so replies are only shown.", "इस डिवाइस में हिंदी आवाज़ नहीं है, इसलिए जवाब सिर्फ़ लिखे दिखेंगे।"], soundOn: ["Turn spoken replies on", "जवाब बोलकर सुनाना चालू करें"], soundOff: ["Turn spoken replies off", "जवाब बोलकर सुनाना बंद करें"], split: ["Drag to make the chat wider or narrower", "बातचीत चौड़ी या पतली करने के लिए खिसकाइए"],
  noMic: ["This browser can't turn speech into text. Please type, or open the page in Chrome.", "यह ब्राउज़र आवाज़ नहीं समझ सकता। लिखकर पूछिए, या Chrome में खोलिए।"],
  micBlocked: ["The microphone is blocked. Allow it in the browser's settings, or type.", "माइक बंद है। ब्राउज़र की सेटिंग में अनुमति दीजिए, या लिखिए।"], heardNothing: ["I didn't hear anything. Tap and try again.", "कुछ सुनाई नहीं दिया। फिर से दबाकर बोलिए।"], netMic: ["Speech needs an internet connection. Please type.", "आवाज़ के लिए इंटरनेट चाहिए। लिखकर पूछिए।"],
  sources: ["official sources", "सरकारी स्रोत"], source1: ["official source", "सरकारी स्रोत"], sourcesHead: ["Where this comes from", "यह जानकारी कहाँ से है"], sourcesSub: ["Tap one to read what it says.", "किसी एक पर दबाइए और पढ़िए वह क्या कहता है।"], allSources: ["All sources", "सभी स्रोत"],
  waits: ["Waiting for your answers", "आपके जवाब का इंतज़ार"],
  again: ["Listen", "सुनिए"], rulesSub: ["Every rule was checked against what you confirmed.", "आपकी बताई बातों पर हर नियम जाँचा गया।"], needs: ["Still needed:", "अभी चाहिए:"], ruledOut: ["checked and ruled out", "जाँचे गए, लागू नहीं"],
  papersEmpty: ["The list appears once registration is needed and you've said whether the shop is owned or rented.", "रजिस्ट्रेशन ज़रूरी निकलने और दुकान अपनी है या किराये की, यह बताने पर सूची यहाँ दिखेगी।"],
  papersSub: ["Tap to mark what you have. The mock form follows.", "जो कागज़ है उस पर निशान लगाइए। नमूना फ़ॉर्म उसी से बदलता है।"], have: ["Have it", "है"], missing: ["Missing", "नहीं है"], unconfirmed: ["Not sure", "पता नहीं"], later: ["Can be added after registration.", "रजिस्ट्रेशन के बाद भी जोड़ सकते हैं।"], roundTwo: ["Checking a photo of each paper is planned for Round 2.", "कागज़ की फ़ोटो जाँचना Round 2 में आएगा।"],
  formEmpty: ["This fills in as you talk.", "बातचीत के साथ यह भरता जाएगा।"], print: ["Print or save as PDF", "प्रिंट या PDF"], share: ["Share with a CA", "CA को भेजिए"], copied: ["Copied. Paste it into any message.", "कॉपी हो गया। किसी भी मैसेज में पेस्ट कीजिए।"],
  fillNow: ["Fill my form", "मेरा फ़ॉर्म भरें"], seeForm: ["See my form", "मेरा फ़ॉर्म देखें"], shareLess: ["Sharing leaves out your personal details. Printing includes them.", "भेजने पर आपकी निजी जानकारी नहीं जाती। प्रिंट में वह होती है।"],
  open: ["Open the source page", "मूल पन्ना खोलिए"], ok: ["Continue", "आगे बढ़ें"], useType: ["Type instead", "लिखकर पूछें"], micHead: ["Before you speak", "बोलने से पहले"],
  micSarvam: ["Your voice goes through our server to Sarvam AI, an Indian speech service, which turns it into words. We don't keep the recording. If Sarvam is not available, your browser's own service does it (Google, in Chrome). Never say an OTP, password or ID number. If you'd rather not send sound, type.", "आपकी आवाज़ हमारे सर्वर से होकर भारतीय कंपनी Sarvam AI को जाती है, जो उसे शब्दों में बदलती है। हम रिकॉर्डिंग नहीं रखते। Sarvam न चले तो आपके ब्राउज़र की सेवा (Chrome में Google) यह काम करती है। OTP, पासवर्ड या कोई पहचान नंबर कभी मत बोलिए। आवाज़ नहीं भेजनी तो लिखिए।"],
  formMicSarvam: ["To fill the form by voice, the sound of your answers (name, phone number, address) goes through our server to Sarvam AI, an Indian speech service. We don't keep the recording. If Sarvam is not available, your browser's own service does it (Google, in Chrome). The answers may be read back with your browser's voice.", "बोलकर फ़ॉर्म भरने के लिए आपके जवाबों की आवाज़ (नाम, फ़ोन नंबर, पता) हमारे सर्वर से होकर भारतीय कंपनी Sarvam AI को जाती है। हम रिकॉर्डिंग नहीं रखते। Sarvam न चले तो आपके ब्राउज़र की सेवा (Chrome में Google) यह काम करती है। जवाब आपके ब्राउज़र की आवाज़ में पढ़कर सुनाए जा सकते हैं।"],
  backupEar: ["Switched to your browser's speech service for now.", "अभी के लिए आपके ब्राउज़र की आवाज़ सेवा चल रही है।"], own: ["Check my own shop", "मेरी दुकान की जाँच करें"],
  formMicNote: ["To fill the form by voice, Chrome sends the sound of your answers (name, phone number, address) to Google, which turns it into words. It may also use Google's voice to read them back. Nothing goes to our server or to an AI model.", "बोलकर फ़ॉर्म भरने के लिए Chrome आपके जवाबों की आवाज़ (नाम, फ़ोन नंबर, पता) Google को भेजता है, जो उसे शब्दों में बदलता है। पढ़कर सुनाने में भी Google की आवाज़ लग सकती है। हमारे सर्वर या किसी AI मॉडल को कुछ नहीं जाता।"],
  formMicHands: ["Never say your PAN, Aadhaar, OTP, password or bank account. I won't ask for them. To keep any detail private, type it instead.", "PAN, आधार, OTP, पासवर्ड या बैंक खाता कभी मत बोलिए। मैं ये पूछूँगा भी नहीं। जो जानकारी आवाज़ से नहीं भेजनी, उसे लिखिए।"],
  micNote: ["Your browser turns speech into text, and Chrome sends the sound to Google to do it. Never say an OTP, password or ID number. If you'd rather not send sound, type.", "आवाज़ को शब्दों में आपका ब्राउज़र बदलता है, और Chrome इसके लिए आवाज़ Google को भेजता है। OTP, पासवर्ड या कोई ID नंबर मत बोलिए। आवाज़ नहीं भेजनी तो लिखकर पूछिए।"], micHands: ["After each reply I start listening again by myself. Tap the mic any time to pause.", "हर जवाब के बाद मैं खुद फिर सुनने लगता हूँ। रोकना हो तो कभी भी माइक दबाइए।"],
  askNote: ["The note for a CA is ready, with the exact question to ask.", "CA के लिए नोट तैयार है, उसमें पूछने का सही सवाल लिखा है।"], noForm: ["No form is needed now.", "अभी किसी फ़ॉर्म की ज़रूरत नहीं।"], formLang: ["", "असली फ़ॉर्म अंग्रेज़ी में होता है, इसलिए यह नमूना भी अंग्रेज़ी में है।"], noteLang: ["", "यह नोट CA के पढ़ने के लिए अंग्रेज़ी में है।"],
  summary: ["This is a short summary, not the full legal text.", "यह छोटा सार है, पूरा कानूनी पाठ नहीं।"], checkedOn: ["Checked on", "जाँच की तारीख़:"], unchecked: ["Not yet compared line by line with the official text.", "सरकारी पाठ से पंक्ति-दर-पंक्ति मिलान बाकी है।"], copy: ["Open the copy we read", "जो कॉपी हमने पढ़ी, वह खोलिए"],
  slide: ["Slide up for a bigger chat, down for a smaller one", "बातचीत बड़ी करने के लिए ऊपर, छोटी करने के लिए नीचे खिसकाइए"], error: ["Something went wrong. Please try again.", "कुछ गड़बड़ हो गई। फिर से कोशिश कीजिए।"],
  cloudHead: ["Use a language model for answers?", "जवाब के लिए भाषा मॉडल इस्तेमाल करें?"], cloudNote: ["This server can send what you say, with the shop details you have given (such as State and sales), to an outside language model that words the answer. Aadhaar numbers and OTPs are removed first. Whether you need GST is still decided by fixed rules.", "यह सर्वर आपकी बात और दुकान की बताई जानकारी (जैसे राज्य और बिक्री) बाहर के भाषा मॉडल को भेज सकता है ताकि जवाब आसान शब्दों में बने। आधार नंबर और OTP पहले हटा दिए जाते हैं। GST चाहिए या नहीं, यह तय नियम ही बताते हैं।"], cloudYes: ["Allow", "हाँ, भेजिए"], cloudNo: ["Keep it on this server", "नहीं, यहीं रखिए"],
  waking: ["The server is starting. This can take up to a minute…", "सर्वर चालू हो रहा है। एक मिनट तक लग सकता है…"],
  loading: ["Getting the rules ready on your device…", "नियम आपके फ़ोन पर तैयार हो रहे हैं…"], failed: ["The rules engine could not start in this browser. Please update it, or try Chrome.", "इस ब्राउज़र में नियम नहीं चल पाए। Chrome में खोलिए।"],
};
const V = {   // the large word, in both languages
  REQUIRED: ["Required", "ज़रूरी है"], NOT_REQUIRED: ["Not required", "अभी ज़रूरी नहीं"], AMBIGUOUS: ["Unresolved", "अभी तय नहीं"], ESCALATE: ["Needs a person", "इंसान की मदद चाहिए"],
  INCOMPLETE: ["More facts needed", "और जानकारी चाहिए"],
};
const FLIP = { REQUIRED: ["Mandatory", "ज़रूरी"], NOT_REQUIRED: ["Not required", "ज़रूरी नहीं"], AMBIGUOUS: ["Unresolved", "तय नहीं"], ESCALATE: ["Needs a person", "इंसान की मदद"], INCOMPLETE: ["More facts needed", "और जानकारी चाहिए"] };
const LABEL = { APPLICABLE: ["APPLICABLE", "लागू"], CONDITIONAL: ["CONDITIONAL", "शर्त पर"], NOT_APPLICABLE: ["NOT APPLICABLE", "लागू नहीं"], UNRESOLVED: ["UNRESOLVED", "तय नहीं"] };

const store = { get: (k) => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* private mode */ } } };
let ui = store.get("ui") || (navigator.language.startsWith("hi") ? "hi" : "en");
let last = null, sound = store.get("sound") !== "off", tab = "talk", play = null, about = null, askTotal = 0, crossed = 0, before = {}, typing = false;
const SAY = [["“Sales are ₹34 lakh. Do I need GST?”", "“34 लाख की बिक्री है, GST लगेगा?”"], ["“I sell a little on Meesho too”", "“थोड़ा Meesho पर भी बेचता हूँ”"], ["“The shop is rented. Which papers?”", "“दुकान किराये की है, कौन से कागज़?”"]];
const calm = matchMedia("(prefers-reduced-motion: reduce)"), wide = matchMedia("(min-width: 980px)");
const inUi = (pair) => pair[ui === "hi" ? 1 : 0], t = (k) => inUi(T[k]);
/** A field the engine sends in both languages: name and name_hi, or label_en and label_hi. */
const both = (o, k) => (ui === "hi" && o[`${k}_hi`]) || (`${k}_en` in o ? o[`${k}_en`] : o[k]);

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
})() : serverEngine((on) => { if (on) live(t("waking")); $("#engineLine").textContent = on ? t("waking") : ""; if (!on && about) words(); });

// ------------------------------------------------------------------ drawing
function words() {
  document.documentElement.lang = ui;
  document.querySelectorAll("[data-t]").forEach((n) => { n.textContent = t(n.dataset.t); });
  document.querySelectorAll("[data-ui]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.ui === ui)));
  $("#text").placeholder = t("type"); $("#text").setAttribute("aria-label", t("type")); $("#heroMic").setAttribute("aria-label", t("speak")); $("#mic").setAttribute("aria-label", t("speak"));
  soundIcon(); signs(); handsLine(); $("#split").setAttribute("aria-label", t("split")); $("#sheetClose").setAttribute("aria-label", "Close");
  $("#playPause").setAttribute("aria-label", "Pause or continue"); example();
  $("#grab").setAttribute("aria-label", t("slide")); document.querySelectorAll("#chat .msg").forEach((n) => { if (n.reword) n.reword(); });
  drawKinds(); if (about) drawDemos(); if (last) draw(last); fill.language();
}
/** The picked language is the language of the whole conversation: what is shown, tapped, spoken and heard. */
async function setLanguage(lang) {
  if (lang === ui) return; ui = lang; store.set("ui", ui); quiet(); cut(); words();
  if (last) { const me = run, r = await engine.call("set_lang", { sid: last.session.id, lang }); if (me === run) { last = { ...last, session: r.session }; draw(last); follow(true); again(); } }
}
/** Words painted inside the pictures: shop board, stamp, signpost. */
const SIGN = { "शर्मा जनरल स्टोर": ["Sharma General Store", 22], "किराना": ["Kirana"], "बिहार": ["Bihar"], "रद्द 2021": ["Cancelled 2021", 9], "ज़रूरी": ["NEEDED", 15] };
function signs(root = document) {
  root.querySelectorAll("svg text").forEach((n) => {
    if (!n.dataset.hi) { const k = Object.keys(SIGN).find((x) => x.normalize("NFC") === n.textContent.trim().normalize("NFC")); if (!k) return; n.dataset.hi = k; n.dataset.size = n.getAttribute("font-size"); }
    const [en, size] = SIGN[n.dataset.hi]; n.textContent = ui === "hi" ? n.dataset.hi : en; n.setAttribute("font-size", (ui !== "hi" && size) || n.dataset.size);
  });
}
let sayAt = 0;
function example() { $("#say").replaceChildren(el("span", {}, SAY[sayAt % SAY.length][ui === "hi" ? 1 : 0])); }

/** One tap says what the shop sells. The words go through the same engine as speech, which still asks to confirm them. */
const KINDS = [["kirana", "Kirana", "किराना", "I have a kirana shop", "मेरी किराना की दुकान है"], ["clothes", "Clothes", "कपड़े", "I have a clothes shop", "मेरी कपड़े की दुकान है"], ["mobile", "Mobiles", "मोबाइल", "I have a mobile phone shop", "मेरी मोबाइल की दुकान है"], ["medicine", "Medicines", "दवा", "I have a medicine shop", "मेरी दवा की दुकान है"],
  ["sweets", "Sweets", "मिठाई", "I have a sweet shop", "मेरी मिठाई की दुकान है"], ["vegetables", "Vegetables", "सब्ज़ी", "I sell vegetables", "मेरी सब्ज़ी की दुकान है"], ["salon", "Salon", "सैलून", "I run a salon", "मेरा सैलून है"], ["hardware", "Hardware", "हार्डवेयर", "I have a hardware shop", "मेरी हार्डवेयर की दुकान है"]];
function drawKinds() {
  $("#kinds").replaceChildren(...KINDS.map(([k, en, hi, sayEn, sayHi]) => el("button", { onclick: () => startWith(inUi([sayEn, sayHi])) }, el("i", {}, art(KIND[k]())), inUi([en, hi]))));
}
async function startWith(words) { play = null; buzz(10); if (!await begin(ui)) return; const me = run; await askCloud(); if (me === run) send(words, "tap"); }

function drawDemos() {
  $("#demoList").replaceChildren(...about.demos.map((d, i) => el("li", { style: `--i:${i}` }, el("button", { class: "demo", onclick: () => playDemo(d) },
    art(CASE[d.id]()), el("i", { class: "go" }, icon("play")), el("span", { class: "on" }, el("em", { class: `tag ${d.ends}` }, inUi(V[d.ends])), el("b", {}, both(d, "title")), el("span", { class: "about" }, both(d, "about")))))));
  signs($("#demoList"));
  $("#engineLine").textContent = ui === "hi" ? `${about.rules} नियम, संस्करण ${about.ruleset}, ${date(about.effective_from)} से लागू। स्रोत ${date(about.sources_as_of)} को जाँचे गए।`
    : `${about.rules} rules, version ${about.ruleset}, in force from ${date(about.effective_from)}. Sources last checked on ${date(about.sources_as_of)}.`;
}
const date = (iso) => new Date(`${iso}T00:00`).toLocaleDateString(ui === "hi" ? "hi-IN" : "en-IN", { day: "numeric", month: "long", year: "numeric" });

function clauses(list) {
  if (!list.length) return null; const one = list.length === 1;
  return el("button", { class: "clause", onclick: () => (one ? openClause(list[0].id) : openSources(list)) }, icon("book"), el("span", {}, one ? short(list[0].cite) : `${list.length} ${t("sources")}`));
}
/** Every source behind one answer, in plain words first and the clause number under it. */
async function openSources(list) {
  const all = await Promise.all(list.map((c) => engine.call("source", { pid: c.id })));
  openSheet(el("h3", {}, t("sourcesHead")), el("p", { class: "muted" }, t("sourcesSub")), el("div", { class: "answers sources" }, all.map((p, i) => el("button", { onclick: () => openClause(list[i].id, list) },
    el("b", {}, ui === "hi" && p.text_hi ? p.text_hi : p.title), el("span", {}, short(p.cite)), icon("arrow")))));
}
const short = (c) => c.replace("CGST Act 2017, ", "").replace("CGST Rules 2017, ", "").replace(/^FORM GST REG-01 as substituted.*/, "New REG-01, list of documents").replace(/^Notification No\. ([\d/]+)-Central Tax.*/, "Notification $1")
  .replace(/^Circular No\. ([\d/]+)-GST, 26 October 2026, /, "Circular $1, ").replace(/;.*$/, "").replace(/, inserted by.*/, "");

async function openClause(id, from) {
  const p = await engine.call("source", { pid: id });
  const copy = /uncomplycate|knowyourgst/.test(p.url);
  const hi = ui === "hi" && p.text_hi;
  openSheet(from ? el("button", { class: "small-btn", onclick: () => openSources(from) }, t("allSources")) : null, el("h3", {}, hi ? p.cite : p.title), hi ? null : el("p", { class: "cite" }, p.cite), el("blockquote", {}, el("p", { lang: hi ? "hi" : "en" }, hi || p.text)),
    el("p", { class: "muted" }, `${t("summary")} `, p.verification.state === "confirmed" ? `${t("checkedOn")} ${date(p.verification.on)}. ` : `${t("unchecked")} `, hi ? null : p.verification.note),
    el("a", { href: p.url, target: "_blank", rel: "noopener noreferrer" }, t(copy ? "copy" : "open")));
}
function openSheet(...kids) { $("#sheetBody").replaceChildren(...kids.filter(Boolean)); if (!$("#sheet").open) $("#sheet").showModal(); $("#sheet").scrollTop = 0; }
/** Let a dialog play its closing movement first. */
function shut(d) {
  if (!d.open || d.classList.contains("bye")) return; if (calm.matches) { d.close(); return; }
  d.classList.add("bye"); setTimeout(() => { d.classList.remove("bye"); if (d.open) d.close(); }, 200);
}

const mood = (m) => { $("#stage").dataset.mood = m; };
/** The shopkeeper rides along the road; the gate at the far end is the answer. */
let stepping = 0;
function cross(to) {
  const from = crossed, t0 = performance.now(), me = ++stepping, rider = $("#rider"), road = $("#road"), len = road.getTotalLength(); crossed = to;
  const put = (u) => { const p = road.getPointAtLength(len * (.17 + .75 * u)); rider.setAttribute("transform", `translate(${p.x.toFixed(1)} ${(p.y + 4).toFixed(1)}) scale(${(1.25 - .55 * u).toFixed(3)})`); road.setAttribute("stroke-dasharray", `${(17 + u * 75).toFixed(1)} 200`); };
  if (calm.matches) return put(to);
  const step = (now) => { if (me !== stepping) return; const k = Math.min(1, (now - t0) / 700), e = 1 - (1 - k) ** 3; put(from + (to - from) * e); if (k < 1) requestAnimationFrame(step); };
  requestAnimationFrame(step);
}

const flipped = (s) => { const m = s.impact; return m && (m.status_from !== m.status_to || m.moved.length) && m.status_from !== "INCOMPLETE" ? m : null; };
function flipBox(m) {
  const c = both(m, "changes")[0], pair = (a, b) => el("div", { class: "v" }, el("span", { class: "old" }, a), icon("arrow"), el("span", { class: "new" }, b));
  return el("div", { class: "flip" }, el("span", { class: "k" }, c.name), pair(c.from, c.to),
    m.status_from !== m.status_to ? pair(inUi(FLIP[m.status_from]), inUi(FLIP[m.status_to])) : m.moved.slice(0, 2).map((x) => [el("span", { class: "k" }, both(x, "title")), pair(inUi(LABEL[x.from]), inUi(LABEL[x.to]))]));
}
/** After "required", the way still to go, like tracking an order: answer, papers, form, and the filing that only the person can do. */
function drawSteps(s) {
  const box = $("#steps"), on = s.decision && s.decision.status === "REQUIRED"; box.hidden = !on; if (!on) return;
  const docs = s.premises ? s.documents.filter((d) => !d.optional_now) : [], have = docs.filter((d) => d.status === "have").length, papers = docs.length > 0 && have === docs.length, form = fill.filled(), now = !papers ? 1 : !form ? 2 : 3;
  const step = (i, name, done, open) => el(open ? "button" : "div", { class: `step${done ? " done" : ""}${i === now ? " now" : ""}`, onclick: open || null }, el("i", {}, done ? icon("check") : String(i + 1)), el("span", {}, name));
  box.setAttribute("aria-label", t("steps")); box.replaceChildren(step(0, t("sDone"), true, () => openTab("rules")), step(1, docs.length ? `${t("sPapers")} ${have}/${docs.length}` : t("sPapers"), papers, () => openTab("papers")), step(2, t("sForm"), form, () => openTab("form")), step(3, t("sFile"), false));
}
let pictured = "";
function drawVerdict(s) {
  const d = s.decision, st = d ? d.status : "INCOMPLETE", box = $("#verdict"); $("#stage").dataset.s = box.dataset.s = st;
  if (st === "INCOMPLETE") {
    const left = s.progress.questions_left; askTotal = Math.max(askTotal, left, 1);
    cross(d ? Math.max(.06, Math.min(.94, 1 - left / (askTotal + 1))) : 0);
    box.replaceChildren(el("p", { class: "left" }, d ? `${left} ${t(left === 1 ? "left1" : "left")}` : t("hello")));
  } else {
    const m = flipped(s);
    if (pictured !== st) { pictured = st; $("#answerArt").replaceChildren(art(VERDICT[st]())); signs($("#answerArt")); }
    box.replaceChildren(el("p", { class: "q" }, t("q")), el("h2", {}, inUi(V[st])), m ? flipBox(m) : el("p", { class: "why" }, why(s)));
  }
}
function why(s) {
  const d = s.decision, by = Object.fromEntries(s.requirements.map((r) => [r.id, r]));
  if (d.status === "ESCALATE") return t("askNote"); const say = (r) => (r ? both(r, "explanation") : "");
  if (d.status === "AMBIGUOUS") return say(["R6", "R1", "R2"].map((k) => by[k]).find((r) => r.label === "UNRESOLVED"));
  const hit = ["R5", "R4", "R6", "R1", "R2"].map((k) => by[k]).find((r) => r.label === "APPLICABLE") || ["R1", "R2"].map((k) => by[k]).find((r) => r.explanation.startsWith("Turnover"));
  return say(hit);
}


/** The answer, once, as a full screen: the picture, the word, and what moved it. */
function showReveal(s) {
  const st = s.decision.status, m = flipped(s), box = $("#reveal"); box.dataset.s = st;
  $("#revealBody").replaceChildren(...[art(VERDICT[st]()), el("p", { class: "q" }, t("q")), el("h2", {}, inUi(V[st])),
    m ? meter(m, s.decision.threshold) || flipBox(m) : el("p", { class: "why" }, why(s)), el("button", { class: "btn", onclick: () => shut(box) }, t("seeWhy"))].filter(Boolean));
  signs(box);
  if (!box.open) box.showModal(); buzz([18, 60, 30]);
}
/** Sales against the limit, drawn to scale. Only when the changed fact is this year's sales and both amounts are exact. */
function meter(m, limit) {
  const lakh = (x) => { const hit = /^₹([\d.]+) lakh$/.exec(x); return hit ? Number(hit[1]) : null; }, f = m.facts && m.facts[0], c = m.changes[0], shown = both(m, "changes")[0], money = (x) => `₹${x} ${ui === "hi" ? "लाख" : "lakh"}`;
  if (!f || f.fact !== "turnover_current" || !limit || m.status_from === m.status_to) return null;
  const a = lakh(c.from), b = lakh(c.to), top = limit / 1e5; if (a === null || b === null) return null;
  const full = Math.max(a, b, top) * 1.18, pc = (x) => `${(100 * x / full).toFixed(1)}%`, n = el("b", {}, shown.to);
  const box = el("div", { class: "meter" }, el("p", {}, el("span", {}, shown.name), n), el("div", { class: "rail" }, el("i", { class: "fill", style: `--a:${pc(a)};--b:${pc(b)}` }), el("i", { class: "mark", style: `left:${pc(top)}` }, el("span", {}, `${t("limit")} ${money(top)}`))),
    el("div", { class: "v" }, el("span", { class: "old" }, inUi(FLIP[m.status_from])), icon("arrow"), el("span", { class: "new" }, inUi(FLIP[m.status_to]))));
  if (!calm.matches) {
    const t0 = performance.now() + 700, step = (now) => { const k = Math.max(0, Math.min(1, (now - t0) / 1100)), e = 1 - (1 - k) ** 3; n.textContent = k < 1 ? money(Math.round(a + (b - a) * e)) : shown.to; if (k < 1 && n.isConnected) requestAnimationFrame(step); };
    n.textContent = shown.from; requestAnimationFrame(step);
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
  const row = (r) => el("article", { class: `rule ${r.label}` }, el("b", {}, both(r, "title")),
    el("p", {}, both(r, "explanation")), r.needs.length ? el("p", { class: "muted" }, `${t("needs")} ${both(r, "needs").join(", ")}`) : null, clauses(r.sources));
  const early = !s.decision || s.decision.status === "INCOMPLETE", of = (k) => s.requirements.filter((r) => r.label === k), out = s.requirements.filter((r) => r.label === "NOT_APPLICABLE");
  $("#p-rules").replaceChildren(el("h3", {}, t("tRules")), el("p", { class: "muted" }, t("rulesSub")), ...ORDER.filter((k) => of(k).length).flatMap((k) => k === "UNRESOLVED" && early   // before the answer these are only questions still to come
    ? [el("h4", { class: "group" }, el("span", { class: "tag" }, t("waits")), String(of(k).length)), el("ul", { class: "waiting" }, of(k).map((r) => el("li", {}, el("b", {}, both(r, "title")), r.needs.length ? el("span", {}, both(r, "needs").join(", ")) : null)))]
    : [el("h4", { class: "group" }, el("span", { class: `tag ${k}` }, inUi(LABEL[k])), String(of(k).length)), ...of(k).map(row)]),
    ...(out.length ? [el("details", {}, el("summary", {}, `${out.length} ${t("ruledOut")}`), out.map(row))] : []));
}


function drawPapers(s) {
  const docs = s.premises ? s.documents : [], due = docs.filter((d) => !d.optional_now), have = due.filter((d) => d.status === "have").length, p = $("#p-papers");
  const head = el("div", { class: "panel-head" }, el("div", {}, el("h3", {}, t("tPapers")), el("p", { class: "muted" }, t(docs.length ? "papersSub" : "papersEmpty"))));
  if (!docs.length) { p.replaceChildren(head, art(papersArt())); before = {}; return; }
  head.append(el("div", { class: "ring", style: `--p:${have / due.length}` }, el("b", {}, `${have}/${due.length}`), el("span", {}, t("ready"))));
  p.replaceChildren(head, ...docs.map((d) => el("article", { class: `paper ${d.status}${before[d.doc] && before[d.doc] !== d.status ? " just" : ""}` },
    el("span", { class: "pic" }, art((DOC[d.doc] || DOC.other)()), el("i", {}, icon(d.status === "missing" ? "close" : "check"))), el("div", {}, el("b", {}, cap(both(d, "label"))),
      d.optional_now ? el("p", {}, t("later")) : null, both(d, "note") ? el("p", {}, both(d, "note")) : null, d.status === "missing" && both(d, "fix") ? el("p", {}, both(d, "fix")) : null),
    el("div", { class: "pick", role: "group", "aria-label": both(d, "label") }, ["have", "missing", "unconfirmed"].map((k) => el("button", { class: k, "aria-pressed": String(d.status === k), onclick: () => { buzz(10); act("set_doc", { doc: d.doc, status: k }); } }, t(k)))))),
    el("p", { class: "muted foot" }, t("roundTwo")));
  before = Object.fromEntries(docs.map((d) => [d.doc, d.status]));
}
const cap = (x) => x[0].toUpperCase() + x.slice(1);

async function drawForm(s) {
  const p = await engine.call("dossier", { sid: s.id }); if (!last || last.session.id !== s.id) return;
  const box = $("#p-form"), actions = el("div", { class: "actions" }, el("button", { class: "btn", onclick: () => print() }, t("print")), el("button", { class: "btn alt", onclick: (e) => share(e.target, s.id) }, t("share")));
  const dl = (rows, mine) => el("dl", {}, Object.entries(rows).map(([k, v]) => el("div", {}, el("dt", {}, k), el("dd", { class: /^\[/.test(v) ? "you" : /MISSING|NOT READY|UNCONFIRMED/.test(v) ? "gap" : null }, v.replace(/^\[|\]$/g, ""), mine && mine.has(k) ? fill.copyButton(v) : null))));
  if (p.mock_reg01) {
    fill.keep(s.id, p.mock_reg01["Part A"].State); const full = fill.filled(), m = full ? fill.merge(p.mock_reg01) : p.mock_reg01;
    box.replaceChildren(el("h3", {}, t("tForm")), el("p", { class: "muted" }, t("formLang")), fill.card(), actions, ...(full ? [el("p", { class: "muted" }, t("shareLess"))] : []), el("div", { class: "form" }, el("span", { class: "stamp" }, full && fill.sample() ? "SAMPLE · NOT FILED" : "MOCK · NOT FILED"), el("p", { class: "muted" }, m.form), el("h4", {}, "Part A"), dl(m["Part A"], m.mine), el("h4", {}, "Part B"), dl(m["Part B"], m.mine),
      el("h4", {}, "Next steps, which you do yourself"), el("ul", {}, p.next_steps.map((x) => el("li", {}, x)))));
  } else if (p.escalation) {
    const e = p.escalation;
    box.replaceChildren(el("h3", {}, t("tNote")), el("p", { class: "muted" }, t("noteLang")), actions, el("div", { class: "form note" }, el("p", { class: "muted" }, `For: ${e.for}`), el("h4", {}, "Question to ask"), el("p", { class: "big-q" }, e.question_for_the_expert),
      el("h4", {}, "Why this needs a person"), el("ul", {}, e.why_escalated.map((x) => el("li", {}, cap(x)))), el("h4", {}, "What the shopkeeper confirmed"), el("ul", {}, Object.values(e.what_we_know).map((x) => el("li", {}, cap(x)))),
      el("p", { class: "muted", style: "margin-top:14px" }, e.do_not)));
  } else if (p.next_steps) box.replaceChildren(el("h3", {}, t("tForm")), el("div", { class: "form note" }, el("p", {}, t("noForm")), ui === "hi" ? null : el("ul", {}, p.next_steps.map((x) => el("li", {}, x)))));
  else box.replaceChildren(el("h3", {}, t("tForm")), el("p", { class: "muted" }, t("formEmpty")), art(papersArt()));
}
/** The person's own details live in form.js, in this tab only. The engine never sees them. */
const fill = draftForm({ el, icon, lang: () => ui, say: (x) => { if (voiced()) speak(x); }, canHear: () => canHear(), own: () => ownShop(), agreed: () => micAgreed("form"), stop: () => { cut(); quiet(); }, example: () => !!last && last.session.id === exampleSid,
  tell: async (x) => { if (voiced()) { if (!await speak(x, true)) return false; await wait(better() ? 100 : 280); } else await wait(700); return true; }, listen: hearOnce, hushed: () => { hands = false; cut(); quiet(); sarvam.close(); handsLine(); },
  stateName: (lang) => { const s = last.session.facts.state; return (lang || ui) === "hi" ? both(last.session.fact_rows.find((r) => r.fact === "state") || {}, "value") || s : s.replace(/\b(?!and\b)[a-z]/g, (x) => x.toUpperCase()); },
  changed: (show) => { if (!last) return; drawForm(last.session); drawQuick(last.session); if (show) { if (tab !== "form") openTab("form"); else $("#p-form").scrollTop = 0; } } });
async function share(btn, sid) {
  const text = await engine.call("dossier_text", { sid });
  if (navigator.share) { try { await navigator.share({ title: "Vaani Setu", text }); } catch { /* closed by the person */ } return; }
  await navigator.clipboard.writeText(text); btn.textContent = t("copied");
}


/** A form is offered only when one is needed and every question is settled. */
const canFill = (s) => !play && !Object.keys(s.pending).length && !s.choices.length && s.premises && s.phase === "done" && s.decision && s.decision.status === "REQUIRED";
const FILL = /\b(fill|bhar\w*|start)\b.*\bform\b|\bform\b.*\b(fill|bhar\w*|start)\b|फ़?़?ॉ?र्म.*भर/i;
async function openForm(aloud) { await drawForm(last.session); openTab("form"); if (!fill.filled()) fill.open(aloud); }
/** Leaves the example and starts a conversation about the person's own shop. */
async function ownShop() { fill.close(); const aloud = hands; if (!await begin(ui)) return; hands = aloud; await askCloud(); reply(last.say); }
/** Buttons for the answers that fit the question. The engine says which ones: Yes and No only come with a yes/no question. */
function drawQuick(s) {
  const pending = Object.keys(s.pending).length, settled = !play && !pending && !s.rechecking && s.phase === "done" && s.decision && s.decision.status === "AMBIGUOUS";
  if (settled && !typing) {   // nothing was asked, so there is nothing to say yes or no to
    $("#typebar").hidden = true;
    $("#quick").replaceChildren(el("button", { class: "main", onclick: () => openTab("form") }, t("seeNote")), el("button", { class: "change", onclick: pickAnswer }, t("change")));
    return;
  }
  if (!play && s.misses > 1) typing = true;          // two misses in a row: the text box is there without asking for it
  const list = play || settled ? [] : s.choices, yn = list.some((c) => c.kind === "yes");
  $("#quick").classList.toggle("many", list.length > 4); $("#quick").classList.toggle("chips", list.length > 0 && !yn); $("#quick").scrollLeft = 0;
  $("#quick").replaceChildren(...(!play && last && last.session.id === exampleSid ? [el("button", { class: "main", id: "ownNow", onclick: ownShop }, t("own"))] : []), ...(canFill(s) ? [el("button", { class: !play && last && last.session.id === exampleSid ? "change" : "main", id: "fillNow", onclick: () => openForm(hands) }, t(fill.filled() ? "seeForm" : "fillNow"))] : []), ...list.map((c) => el("button", { class: c.kind || "chip", onclick: () => send(c.say, "tap", null, c) }, inUi([c.en, c.hi]))),
    ...(yn ? [el("button", { class: "keys", id: "keys", "aria-label": t("useType"), "aria-expanded": String(typing), onclick: () => { if (typing) { typing = false; drawQuick(last.session); } else showType(); } }, icon("keys"))] : []));
  $("#typebar").hidden = !!play || !(typing || !yn);
}
/** "Change an answer": the confirmed answers, the undecided one first. The engine then asks that question again. */
function pickAnswer() {
  const s = last.session, rows = s.fact_rows.filter((r) => r.can_change).sort((a, b) => (b.fact === s.asked) - (a.fact === s.asked));
  openSheet(el("h3", {}, t("change")), el("p", { class: "muted" }, t("changeSub")), el("div", { class: "answers" }, rows.map((r) => el("button", { onclick: () => reask(r.fact) }, el("span", {}, both(r, "name")), el("b", {}, cap(both(r, "value"))), icon("arrow")))));
}
async function reask(fact) {
  shut($("#sheet")); const me = run; cut(); quiet(); if (tab !== "talk" && !wide.matches) openTab("talk");
  const r = await engine.call("ask_again", { sid: last.session.id, fact }); if (me !== run) return;
  $("#chat").append(el("div", { class: "turn" })); draw(r); bubble("bot", r.say_by); reply(r.say);
}
function draw(r) {
  last = r; const s = r.session;
  drawVerdict(s); drawSteps(s); drawTabs(s); drawRules(s); drawPapers(s); drawForm(s); drawQuick(s);
}

/** A reply in parts, so it can be read at a glance: the point, the detail, and the question to answer. Every word stays, in the same order. */
function parts(text) {
  const all = text.split(/(?<=[।?])\s+|(?<=\.)\s+(?=[A-Z₹])/), q = all.length > 1 ? all.findLastIndex((x) => x.endsWith("?")) : -1;
  if (q < 0) return [["lead", all[0]], ["more", all.slice(1).join(" ")]].filter(([, x]) => x);
  const first = all[0].length < 26 && q > 0 ? "more" : "lead";         // "Thanks." is only a nod, the question matters
  return [[first, q > 0 ? all[0] : ""], ["more", all.slice(1, q).join(" ")], ["asks", all[q]], ["more", all.slice(q + 1).join(" ")]].filter(([, x]) => x);
}
/** Words arrive one after another, like speech. */
function spoken(text, still) {
  let n = 0; const word = (w) => (/\S/.test(w) ? el("span", { class: "w", style: `--i:${Math.min(n++, 44)}` }, w) : w);
  return parts(text).map(([kind, x]) => el("p", { class: kind }, still || calm.matches || (play && play.fast) ? `${x} ` : [...x.split(/(\s+)/).map(word), " "]));
}
function dots(label) { return el("div", { class: "msg bot dots", role: "status", "aria-label": label || "Working it out" }, label ? el("p", {}, label) : null, el("i"), el("i"), el("i")); }
const undot = () => document.querySelectorAll(".dots").forEach((n) => n.remove());
/** One message. `says` is what was typed or heard, or {en, hi} when we have it in both languages; only the picked language is shown. */
function bubble(who, says, cites, caption) {
  const chat = $("#chat"), now = () => (typeof says === "string" ? says : inUi([says.en, says.hi])), langOf = (x) => (/[\u0900-\u097f]/.test(x) ? "hi" : "en"); if (who === "me" || !chat.lastElementChild) chat.append(el("div", { class: "turn" }));
  undot(); const text = now(), line = who === "bot" ? el("div", { lang: langOf(text), class: "orig" }, spoken(text)) : el("p", { lang: langOf(text) }, text);
  const n = el("div", { class: `msg ${who}${text.length > 220 ? " long" : ""}` }, line, caption && caption !== text ? el("p", { class: "en", lang: "en" }, caption) : null,
    who === "bot" ? el("div", { class: "after" }, cites ? clauses(cites) : null, "speechSynthesis" in window ? el("button", { class: "say-again", onclick: () => speak(now()) }, icon("sound"), el("span", { "data-t": "again" }, t("again"))) : null) : null);
  n.reword = (other) => { if (other) says = other; line.replaceChildren(...(who === "bot" ? spoken(now(), true) : [now()])); line.lang = langOf(now()); };
  chat.lastElementChild.append(n); follow(); return n;
}
/** Show the newest message, but never scroll the start of a long reply out of sight. */
function follow(jump) {
  requestAnimationFrame(() => { const p = $("#p-talk"), n = $("#chat").lastElementChild; if (!n || p.hidden) return;
    const reply = n.querySelector(".bot:not(.dots)") || n, top = reply.getBoundingClientRect().top - p.getBoundingClientRect().top + p.scrollTop - 14;
    p.scrollTo({ top: Math.max(0, Math.min(p.scrollHeight - p.clientHeight, top)), behavior: jump || calm.matches ? "auto" : "smooth" }); });
}

/** While the microphone is open the question itself has to be readable, even when the reply is longer than the window. */
function showAsked() {
  requestAnimationFrame(() => { const p = $("#p-talk"), q = $("#chat").lastElementChild?.querySelector(".asks"); if (!q || p.hidden) return;
    const box = p.getBoundingClientRect(), r = q.getBoundingClientRect(), under = r.bottom + 10 - box.bottom; if (under > 0) p.scrollTop += Math.min(under, r.top - box.top - 8); });
}

// ------------------------------------------------------------------ the chat window slides up and down
let sized = false;   // the person set the size, so leave it alone
const LOW = 138;
function chatSize(height, free) {
  const stage = $("#stage"), top = $("#case").clientHeight * .6;
  if (height === null) stage.style.height = ""; else stage.style.height = `${Math.round(Math.max(LOW, Math.min(top, height)))}px`;
  stage.classList.toggle("sizing", !!free); stage.classList.toggle("low", height !== null && height < 200); $("#grab").setAttribute("aria-expanded", String(stage.classList.contains("low")));
}
/** The picture stays while the reply is short. A long one, or an answer already given, gets the room instead. */
const roomy = (s, text) => (s.phase === "done" || !s.decision || s.decision.status === "INCOMPLETE") && text.length < (wide.matches ? 300 : 230);
function wireGrab() {
  const g = $("#grab"), stage = $("#stage"); let from = null;
  const done = () => { if (!from) return; const moved = from.moved, h = stage.offsetHeight; from = null; if (!moved) toggle(); else { chatSize(h < 160 ? LOW : h); sized = true; } setTimeout(() => follow(true), 320); };
  const toggle = () => { sized = true; chatSize(stage.classList.contains("low") ? null : LOW); };
  g.onpointerdown = (e) => { from = { y: e.clientY, h: stage.offsetHeight, moved: false }; g.setPointerCapture(e.pointerId); };
  g.onpointermove = (e) => { if (!from) return; const d = e.clientY - from.y; if (Math.abs(d) > 5) from.moved = true; if (from.moved) chatSize(from.h + d, true); };
  g.onpointerup = done; g.onpointercancel = done;
  g.onkeydown = (e) => { const step = { ArrowUp: -60, ArrowDown: 60 }[e.key]; if (step) { e.preventDefault(); sized = true; chatSize(stage.offsetHeight + step); } else if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(); } else return; setTimeout(() => follow(true), 320); };
}

/** On a wide screen the line between the chat and the panel moves left and right. */
function wireSplit() {
  const g = $("#split"), box = $("#case"); let on = false;
  const put = (x) => { const w = box.clientWidth, at = Math.max(360, Math.min(w - 440, x)); box.style.setProperty("--split", `${(100 * at / w).toFixed(2)}%`); g.setAttribute("aria-valuenow", String(Math.round(100 * at / w))); store.set("split", box.style.getPropertyValue("--split")); };
  if (/^[\d.]+%$/.test(store.get("split") || "")) box.style.setProperty("--split", store.get("split"));
  g.onpointerdown = (e) => { on = true; g.setPointerCapture(e.pointerId); document.body.classList.add("splitting"); e.preventDefault(); };
  g.onpointermove = (e) => { if (on) put(e.clientX - box.getBoundingClientRect().left); };
  g.onpointerup = g.onpointercancel = () => { on = false; document.body.classList.remove("splitting"); follow(true); };
  g.ondblclick = () => { box.style.removeProperty("--split"); store.set("split", ""); };
  g.onkeydown = (e) => { const d = { ArrowLeft: -40, ArrowRight: 40 }[e.key]; if (d) { e.preventDefault(); put($("#p-talk").getBoundingClientRect().right - box.getBoundingClientRect().left + d); } };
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
  stopAll(); const me = ++run; last = null; tab = "talk"; askTotal = 0; before = {}; typing = false; crossed = 0; sized = false; chatSize(null);
  await go("case", () => {
    $("#stage").dataset.s = $("#verdict").dataset.s = "INCOMPLETE"; $("#case").dataset.tab = "talk"; $("#verdict").replaceChildren(el("p", { class: "left" }, t("hello"))); $("#tabs").replaceChildren(); $("#quick").replaceChildren(); $("#typebar").hidden = true;
    for (const k of ["rules", "papers", "form"]) $(`#p-${k}`).hidden = true; $("#p-talk").hidden = false; cross(0); mood("thinking"); $("#chat").replaceChildren(el("div", { class: "turn" }, dots(about ? null : t("loading"))));
  });
  history.replaceState(null, "", play ? `#${play.id}` : location.pathname);
  try { await engine.ready; } catch { undot(); bubble("bot", { en: T.failed[0], hi: T.failed[1] }); mood("idle"); return false; }
  let r = await engine.call("start", { lang }); if (me !== run) return false;
  if (ui !== lang) r = { ...r, session: (await engine.call("set_lang", { sid: r.session.id, lang: ui })).session, say: r.say_by[ui] };
  if (!r.say) r.say = r.say_by[ui]; draw(r); bubble("bot", r.say_by); talkFor(r.say); return true;
}
let hush = 0;
function talkFor(text) { mood("speaking"); clearTimeout(hush); hush = setTimeout(() => { if ($("#stage").dataset.mood === "speaking" && !(window.speechSynthesis && speechSynthesis.speaking)) mood("idle"); }, Math.min(3600, 700 + text.length * 14)); }
async function send(text, source = "typed", confidence = null, shown = null, caption = null, others = []) {
  if (!text.trim() || !last) return;
  if (canFill(last.session) && FILL.test(text) && !/\?|\b(how|kaise|why|kyon)\b|कैसे|क्यों/i.test(text)) { const aloud = source === "voice"; quiet(); cut(); bubble("me", text); return openForm(aloud); }
  const me = run, was = last.session, status = was.decision && was.decision.status, seen = was.impact && was.impact.t;
  quiet(); cut(); typing = false; if (tab !== "talk" && !wide.matches && !play) openTab("talk"); $("#quick").replaceChildren(); const mine = bubble("me", shown || text, null, caption); mood("thinking");
  $("#chat").lastElementChild.append(dots());
  try {
    const [r] = await Promise.all([engine.call("turn", { sid: was.id, text, source, confidence, others }), wait(play ? (play.fast ? 0 : 520) : source === "voice" ? 0 : 250)]); if (me !== run) return;
    const s = r.session, now = s.decision && s.decision.status, moved = flipped(s);
    if (r.text !== text) mine.reword(r.text); draw(r); if (!sized) chatSize(roomy(s, r.say) ? null : LOW); bubble("bot", r.say_by, r.citations); reply(r.say);
    if (now && now !== "INCOMPLETE" && (now !== status || (moved && moved.t !== seen && moved.status_from !== moved.status_to)) && !(play && play.fast)) { await wait(350); if (me === run) showReveal(s); }
  } catch (e) { if (me !== run) return; undot(); mood("idle"); bubble("bot", { en: T.error[0], hi: T.error[1] }); drawQuick(last.session); console.error(e); again(); }
}
async function act(name, args) { const me = run, r = await engine.call(name, { sid: last.session.id, ...args }); if (me === run) draw({ ...last, session: r.session }); }

// ------------------------------------------------------------------ the voice: the browser's own, one sentence at a time
let saying = 0, talking = false;
const voices = () => ("speechSynthesis" in window ? speechSynthesis.getVoices() : []); voices();
/** Personal details are read back with a voice that works on the device, when there is one. */
function voiceFor(lang, personal) { let fit = voices().filter((v) => v.lang.replace("_", "-").startsWith(lang)); if (personal && fit.some((v) => v.localService)) fit = fit.filter((v) => v.localService); return fit.find((v) => v.lang.endsWith("IN") && /google|natural|online/i.test(v.name)) || fit.find((v) => v.lang.endsWith("IN")) || fit[0]; }
/** Says a reply. Resolves to true when it is finished, false when something cut it off. Browsers stop long speech midway, so it goes in short pieces. */
async function speak(text, personal) {
  quiet(); if (!("speechSynthesis" in window) || !text) return true;
  const me = saying, hi = /[\u0900-\u097f]/.test(text), voice = voiceFor(hi ? "hi" : "en", personal);
  if (!voice && voices().length) { live(t("noVoice")); return true; }
  const aloud = text.replace(/₹([\d.,]*\d)(\s*(?:लाख|करोड़|हज़ार|lakh|crore))?/g, (_, n, unit = "") => `${n}${unit} ${hi ? "रुपये" : "rupees"}`), parts = [];
  for (const x of aloud.split(/(?<=[।!?;:])\s+|(?<=\D\.)\s+/)) { if (parts.length && (parts.at(-1) + x).length < 90) parts[parts.length - 1] += ` ${x}`; else parts.push(x); }
  talking = true; mood("speaking");
  for (const part of parts) {
    await new Promise((done) => {
      const u = speak.now = new SpeechSynthesisUtterance(part); u.lang = hi ? "hi-IN" : "en-IN"; if (voice) u.voice = voice; u.rate = 1.08;
      let guard = setTimeout(done, 3000);        // some browsers never say that they failed to start
      u.onstart = () => { clearTimeout(guard); guard = setTimeout(done, 4000 + part.length * 160); };
      u.onend = u.onerror = () => { clearTimeout(guard); done(); }; speak.cut = u.onend; speechSynthesis.speak(u);
    });
    if (me !== saying) return false;
  }
  talking = false; speechSynthesis.cancel(); if ($("#stage").dataset.mood === "speaking") mood("idle"); return true;
}
function quiet() { saying += 1; talking = false; if ($("#stage").dataset.mood === "speaking") mood("idle"); if ("speechSynthesis" in window) speechSynthesis.cancel(); if (speak.cut) { speak.cut(); speak.cut = null; } }
const voiced = () => (play ? play.sound : sound);
function soundIcon() { const on = voiced(); $("#sound use").setAttribute("href", on ? "#i-sound" : "#i-mute"); $("#sound").setAttribute("aria-label", t(on ? "soundOff" : "soundOn")); $("#sound").setAttribute("aria-pressed", String(on)); }

// ------------------------------------------------------------------ hands-free: one tap starts a conversation, and the microphone opens again after each reply
let hands = false, silent = 0;
function handsLine(words) {
  const box = $("#hearing"), on = hands || !!rec; box.hidden = !on; if (!on) return; const now = rec ? "listening" : talking ? "speaking" : "thinking";
  if (now === "listening" && box.dataset.now !== now) showAsked();
  box.dataset.now = now; $("#heard").textContent = words || t(now); $("#heard").classList.toggle("words", !!words); $("#hint").textContent = rec ? t("pause") : ""; $("#hint").hidden = !rec || !!words;
}
/** After a reply is shown: say it if the sound is on, then listen again. */
async function reply(text) {
  const me = run, turn = reply.turn = (reply.turn || 0) + 1; let done = true;
  if (voiced()) { const p = speak(text); handsLine(); done = await p; } else { talkFor(text); handsLine(); if (hands) await wait(500); }
  if (!done || me !== run || turn !== reply.turn) return;
  if (hands && $("#reveal").open) { await wait(voiced() ? 1200 : 4200); if (me !== run || turn !== reply.turn) return; shut($("#reveal")); }
  await wait(280); if (me === run && turn === reply.turn) again();      // let the last word leave the speaker first
}
function again() { if (hands && !rec && !talking && !play && last && !document.hidden && !$("#sheet").open && !$("#reveal").open) hear(); else handsLine(); }
function pauseHands(why) { hands = false; sarvam.close(); silent = 0; cut(); handsLine(); if (why) live(t(why)); }

// ------------------------------------------------------------------ microphone (the browser's own speech recognition)
const SR = window.SpeechRecognition || window.webkitSpeechRecognition; let rec = null, toast = 0;
function live(text) { const n = $("#live"); clearTimeout(toast); n.hidden = !text; n.textContent = text || ""; if (text) toast = setTimeout(() => { n.hidden = true; }, 6000); }
function micOff() { rec = null; $("#mic").classList.remove("on"); $("#mic use").setAttribute("href", "#i-mic"); $("#mic").setAttribute("aria-label", t("speak")); if ($("#stage").dataset.mood === "listening") mood("idle"); handsLine(); }
/** Stop listening and throw away what was heard. */
function cut() { if (!rec) return; const r = rec; r.onresult = r.onerror = r.onend = null; try { r.abort(); } catch { /* not started yet */ } micOff(); }
/** The microphone button: start, interrupt a reply, send what was said so far, or pause. */
async function listen() {
  if (rec) { if (rec.said) rec.stop(); else pauseHands("paused"); return; }
  if (!last) return; if (tab !== "talk" && !wide.matches) openTab("talk");
  if (!canHear()) { live(t("noMic")); showType(); return; }
  if (!await micAgreed()) return;
  hands = true; silent = 0; quiet(); live(""); hear();
}
/** Where the sound goes, shown once before the first use. */
function micAgreed(kind) {
  const far = !!(about && about.ear) && !browserEngine, key = (kind === "form" ? "form-mic-ok" : "mic-ok") + (far ? "-sarvam" : ""); if (store.get(key)) return true;
  return new Promise((pick) => {
    const sheet = $("#sheet"); let yes = false;
    openSheet(el("h3", {}, t("micHead")), el("blockquote", {}, el("p", {}, t(far ? (kind ? "formMicSarvam" : "micSarvam") : kind ? "formMicNote" : "micNote")), el("p", {}, t(kind ? "formMicHands" : "micHands"))), el("div", { class: "actions" }, el("button", { class: "btn", onclick: () => { yes = true; store.set(key, "1"); sheet.close(); } }, t("ok")), el("button", { class: "btn alt", onclick: () => { sheet.close(); if (!kind) showType(); } }, t("useType"))));
    sheet.addEventListener("close", () => pick(yes), { once: true });
  });
}
const plain = (x) => x.toLowerCase().replace(/[^\p{L}\p{M}\p{N}]+/gu, " ").trim();
/** Sound that starts and stops the turn: people answer before the microphone is open unless they can hear that it is. */
function chime() {
  if (!voiced()) return; try { const a = chime.ctx = chime.ctx || new AudioContext(), o = a.createOscillator(), g = a.createGain(), at = a.currentTime; if (a.state === "suspended") a.resume(); o.frequency.value = 880; g.gain.setValueAtTime(0.0001, at); g.gain.exponentialRampToValueAtTime(0.08, at + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, at + 0.12); o.connect(g).connect(a.destination); o.start(at); o.stop(at + 0.13); } catch { /* no sound output */ }
}
/** Which ear is in use: Sarvam through our own server where it is set up, otherwise the browser's recognition. If Sarvam fails, the browser takes over for a minute, and for ten if it fails again. */
const sarvam = ear(); let backupUntil = 0, misfires = 0;
const better = () => !!(about && about.ear) && !browserEngine && Date.now() > backupUntil && !!navigator.mediaDevices && !!window.AudioWorkletNode;
const canHear = () => better() || !!SR;
/** One answer in words, from whichever ear works. `what` says what kind of answer it is, and words to expect. */
async function listenFull(lang, words, patience, what = {}) {
  const asked = what.kind === "yesno", quietFor = patience; if (asked) patience = (x) => quietFor(plainYes(x));
  const fix = (g) => (asked && g.text ? { ...g, text: plainYes(g.text) } : g);
  if (!better()) { if (SR) return fix(await listenBrowser(lang, words, patience)); return { problem: t("noMic"), code: "noMic" }; }
  cut(); const mine = rec = { abort: () => sarvam.stop(), stop: () => {} }; mood("thinking");
  const got = await sarvam.hear({ kind: what.kind || "chat", terms: what.terms, lang, patience, ready: () => { hear.worked = true; mood("listening"); chime(); words(""); }, level: (x) => document.documentElement.style.setProperty("--voice", x.toFixed(2)), thinking: () => words("…") });
  if (rec === mine) micOff(); if (got.text) words(asked ? plainYes(got.text) : got.text);
  if (got.blocked) return { problem: t("micBlocked"), code: "micBlocked" };
  if (got.failed) { misfires += 1; backupUntil = Date.now() + (misfires > 1 ? 6e5 : 6e4); live(t("backupEar")); if (!SR) return { problem: t("netMic"), code: "netMic" }; return fix(await listenBrowser(lang, words, patience)); }
  misfires = 0; return fix({ text: got.text || "", others: [], sure: null });
}
/** The same with the browser's own recognition. Listens until the person has finished, not until the first pause. Every piece the browser recognises is kept and joined.
    `patience(words)` says how many milliseconds of quiet end the answer. Resolves with { text, others, sure } or { problem }. */
function listenBrowser(lang, words, patience) {
  cut(); return new Promise((done) => {
    let before = [], pieces = [], now = "", problem = null, quietFor = 0, timer = 0, over = false, tries = 0, mine = null;
    const text = (n = 0) => [...before, ...pieces].map((x) => x[n] || x[0]).concat(now).join(" ").replace(/\s+/g, " ").trim();
    const finish = () => { if (over) return; over = true; clearTimeout(timer); const all = [...before, ...pieces], said = text(), sure = all.map((x) => x.sure).filter(Boolean); if (rec === mine) { mine.onresult = mine.onerror = mine.onend = null; try { mine.abort(); } catch { /* already stopped */ } micOff(); }
      done(said ? { text: said, others: [1, 2, 3].map(text).filter((x, i, l) => x !== said && l.indexOf(x) === i), sure: sure.length ? Math.min(...sure) : null } : { problem: problem && t(problem), code: problem }); };
    const end = () => { try { mine.stop(); } catch { return finish(); } timer = setTimeout(finish, 1200); };          // stop() gives the last words a moment to arrive
    const later = () => { clearTimeout(timer); quietFor = Date.now(); timer = setTimeout(end, Math.max(now ? 700 : 300, patience(text()) - (now ? 0 : 350))); };          // words marked final already had a pause after them
    const start = () => {
      mine = rec = new SR(); mine.lang = lang === "hi" ? "hi-IN" : "en-IN"; mine.interimResults = true; mine.continuous = true; mine.maxAlternatives = 4;
      mine.onresult = (e) => {
        pieces = []; now = "";
        for (const x of e.results) {
          if (!x.isFinal) { now += ` ${x[0].transcript}`; continue; } const got = [...x].map((o) => o.transcript.trim()); got.sure = x[0].confidence || null; if (!got[0]) continue;
          const last = pieces.at(-1); if (last && plain(got[0]).startsWith(plain(last[0]))) pieces.pop(); pieces.push(got);          // Android repeats the sentence so far in each piece
        }
        mine.said = text(); words(mine.said); if (mine.said) later();
      };
      mine.onstart = () => { hear.worked = true; }; mine.onaudiostart = () => { if (!mine.rung && !tries) { mine.rung = true; chime(); } };          // the beep comes when the microphone is really open
      mine.onerror = (e) => { problem = { "not-allowed": "micBlocked", "service-not-allowed": "micBlocked", network: "netMic", "audio-capture": "micBlocked" }[e.error] || null; };
      mine.onend = () => {
        if (now) pieces.push([now.trim()]); now = ""; before = [...before, ...pieces]; pieces = [];
        const need = patience(text()), left = need - (Date.now() - quietFor);          // the browser stopped by itself in the middle of an answer: go on listening
        if (!problem && text() && need >= 2000 && left > 300 && tries < 3) { tries += 1; clearTimeout(timer); timer = setTimeout(finish, left + 700); try { return start(); } catch { /* finish below */ } }
        finish();
      };
      mine.start();
    };
    try { start(); mood("listening"); } catch { problem = "micBlocked"; finish(); }
  });
}
/** Quiet that ends a sentence in the chat: short after a plain yes or no, long when the sentence is not finished. */
const chatPatience = (x) => (yesNo(x) ? 450 : noise(x) || unfinished(x) ? 2800 : x.split(" ").length < 3 ? 600 : 1000);
async function hear() {
  if (rec || !last) return; const me = hear.turn = (hear.turn || 0) + 1; if (!silent) buzz(15);
  const wait = listenFull(last.session.ear || last.session.lang, (x) => handsLine(x), chatPatience, { kind: last.session.choices.some((c) => c.kind === "yes") ? "yesno" : "chat" });
  if (rec) { $("#mic").classList.add("on"); $("#mic use").setAttribute("href", "#i-stop"); $("#mic").setAttribute("aria-label", t("pause")); } handsLine();
  const got = await wait; if (me !== hear.turn) return; const heard = plain(got.text || "");
  if (heard && !(noise(got.text) && !yesNo(got.text)) && !(heard.length > 14 && plain(last.say || "").includes(heard))) { silent = 0; send(got.text, "voice", got.sure, null, null, got.others); return; }      // our own voice or a stray "and" is not an answer
  if (got.code) return pauseHands(got.code === "micBlocked" && hear.worked ? "paused" : got.code);
  silent += 1; if (hands && silent < 4) setTimeout(again, 250); else pauseHands("paused");
}
/** One answer for the draft form. */
function hearOnce(lang, words, patience, what) { return listenFull(lang, words, patience, what); }
function showType() { typing = true; hands = false; cut(); handsLine(); if (last) drawQuick(last.session); $("#text").focus(); }

// ------------------------------------------------------------------ the five situations
let exampleSid = null;          // the conversation that came from an example, whose answers are not the person's own
async function playDemo(d) {
  const me = play = { id: d.id, paused: false, fast: false, sound: false }; stopSpeechOnly(); soundIcon();
  $("#talkControls").hidden = true; $("#playControls").hidden = false; $("#playPause use").setAttribute("href", "#i-pause"); $("#playTitle").textContent = both(d, "title"); $("#playBar").style.width = "0";
  if (!await begin(ui)) { if (play === me) endDemo(); return; } if (play !== me) return; exampleSid = last.session.id;
  const pace = async (ms) => { let n = 0; while (play === me && (me.paused || (!me.fast && (n < ms || talking)))) { await wait(60); if (!me.paused) n += 60; } };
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
function endDemo() { play = null; if (location.hash) history.replaceState(null, "", location.pathname);          // a refresh starts fresh, not with the example again
  soundIcon(); $("#playControls").hidden = true; $("#talkControls").hidden = false; if (last) drawQuick(last.session); }
function stopSpeechOnly() { hands = false; quiet(); cut(); sarvam.close(); handsLine(); live(""); }
function stopAll() { stopSpeechOnly(); if (!play) endDemo(); }

/** Only on a server with a language model: nothing goes to it before the person agrees. The public demo has none. */
async function askCloud() {
  if (!about || !about.llm) return; let yes = store.get("cloud-ok");
  if (!yes) yes = await new Promise((pick) => { const done = (v) => { store.set("cloud-ok", v); $("#sheet").close(); pick(v); };
    openSheet(el("h3", {}, t("cloudHead")), el("blockquote", {}, el("p", {}, t("cloudNote"))), el("div", { class: "actions" }, el("button", { class: "btn", onclick: () => done("yes") }, t("cloudYes")), el("button", { class: "btn alt", onclick: () => done("no") }, t("cloudNo"))));
    $("#sheet").addEventListener("close", () => pick("no"), { once: true }); });
  if (yes === "yes" && last) await engine.call("set_consent", { sid: last.session.id, cloud_llm: true });
}

// ------------------------------------------------------------------ wiring
wireGrab(); wireSplit();
$("#picture").append(art(shop())); $("#guide").append(art(munim())); $("#crossing").append(art(journey()));
document.querySelectorAll("[data-ui]").forEach((b) => { b.onclick = () => setLanguage(b.dataset.ui); });
$("#heroMic").onclick = async () => { play = null; buzz(12); if (!await begin(ui)) return; await askCloud(); if (!canHear()) { live(t("noMic")); showType(); } else if (await micAgreed()) { hands = true; silent = 0; } reply(last.say); };

$("#heroType").onclick = async () => { play = null; if (await begin(ui)) { await askCloud(); showType(); reply(last.say); } };
$("#watch").onclick = async () => { try { await engine.ready; if (!about) about = await engine.call("about"); playDemo(about.demos[0]); } catch { $("#engineLine").textContent = t("failed"); } };
$("#mic").onclick = listen;
$("#sound").onclick = () => {
  if (play) play.sound = !play.sound; else { sound = !sound; store.set("sound", sound ? "on" : "off"); }
  soundIcon(); if (!voiced()) { quiet(); again(); } else if (last && last.say) { cut(); reply(last.say); }
};
document.addEventListener("visibilitychange", () => { if (document.hidden) { cut(); quiet(); sarvam.close(); handsLine(); } else again(); });
$("#reveal").addEventListener("close", () => { if (!talking) again(); }); $("#sheet").addEventListener("close", () => { if (!talking) again(); });
$("#typebar").onsubmit = (e) => { e.preventDefault(); const v = $("#text").value; $("#text").value = ""; live(""); send(v); };
$("#playPause").onclick = () => { if (!play) return; play.paused = !play.paused; $("#playPause use").setAttribute("href", play.paused ? "#i-play" : "#i-pause"); };
$("#playSkip").onclick = () => { if (play) { play.fast = true; play.paused = false; } };
$("#back").onclick = $("#brand").onclick = (e) => { e.preventDefault(); play = null; run += 1; stopAll(); last = null; fill.erase(); for (const d of ["#reveal", "#sheet", "#fill"]) if ($(d).open) $(d).close(); go("home"); history.replaceState(null, "", location.pathname); };
$("#sheetClose").onclick = () => shut($("#sheet")); $("#sheet").onclick = (e) => { if (e.target === $("#sheet")) shut($("#sheet")); };
wide.onchange = () => { if (last) { if (!wide.matches) tab = "talk"; drawTabs(last.session); } };
setInterval(() => { if (document.body.dataset.view === "home" && !document.hidden) { sayAt += 1; example(); } }, 3800);

let offer = null; addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); offer = e; $("#install").hidden = false; });
$("#install").onclick = async () => { if (!offer) return; offer.prompt(); await offer.userChoice; offer = null; $("#install").hidden = true; };
if ("serviceWorker" in navigator) navigator.serviceWorker.register(browserEngine ? "sw.js" : "sw-live.js").catch(() => { /* the app still works online */ });

if (!browserEngine && "serviceWorker" in navigator) navigator.serviceWorker.ready.then((r) => setTimeout(() => r.active.postMessage({ keep: ["./", ...new Set(performance.getEntriesByType("resource").map((x) => x.name.split("#")[0]).filter((x) => x.startsWith(location.origin) && !x.includes("/api/")))] }), 1500));

words(); $("#engineLine").textContent = t("loading");
engine.ready.then(() => engine.call("about")).then((a) => {
  about = a; drawDemos(); const d = a.demos.find((x) => x.id === location.hash.slice(1)); if (d) playDemo(d);
}).catch((e) => { console.error(e); $("#engineLine").textContent = t("failed"); });
