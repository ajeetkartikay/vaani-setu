// Turns one spoken answer into the value of one form field. Pure functions, so they can be tested without a microphone.
import { PIN, talk } from "./form-checks.js";

const tidy = (x) => x.normalize("NFC").replace(/[।.,!?;:]+(?=\s|$)/g, " ").replace(/\s+/g, " ").trim();
const words = (x) => tidy(x).toLowerCase().split(" ").filter(Boolean);
const set = (x) => new Set(x.split(" ").map((w) => w.normalize("NFC")));
const YES = set("yes yeah yep yup correct right ok okay sure fine haan han haa ha ji jee sahi theek thik hai hain bilkul हाँ हां हा जी सही ठीक है बिल्कुल यस ओके करेक्ट राइट it's its that's that is please all sab सब");
const NO = set("no nope nahin nahi nai na wrong galat incorrect नहीं नही ना गलत ग़लत नो");
/** "yes", "no", or null when the sentence is something else. */
export function yesNo(text) {
  const w = words(text).filter((x, i, all) => !(x === "is" && all[i - 1] === "it") && !(x === "it" && all[i + 1] === "is")); if (!w.length) return null;
  if (NO.has(w[0]) || (w.length <= 4 && w.some((x) => NO.has(x)))) return "no";
  return w.every((x) => YES.has(x)) ? "yes" : null;
}
/** A short "हाँ" often comes back as "Ah" or "H". When yes or no was asked, that is a yes. */
export const plainYes = (text) => (/^(a+h*|h|ha+h*|ha+hn|hahn|haan|hun|har|thar|ghar|hua|हर|घर|थर|हार|हन|आ|आह|अह|ह|हा|हान|हां)$/i.test(tidy(text)) ? (/[\u0900-\u097f]/.test(text) ? "हाँ" : "haan") : text);
/** "no, Rakesh" gives "Rakesh"; a plain "no" gives "". */
export const afterNo = (text) => tidy(tidy(text).split(" ").reduce((out, x) => (!out && (NO.has(x.toLowerCase()) || /^(it's|it|is|its|yeh|ye|hai|यह|ये|है)$/i.test(x)) ? "" : `${out} ${x}`), ""));

const COMMANDS = [
  ["stop", /^(stop|pause|wait|ruko|ruk jao|band karo|i('| wi)ll type|type|रुको|रुकिए|रुक जाओ|बंद करो|मैं लिखूँगा|मैं लिखूंगा|स्टॉप)$/], ["back", /^(go back|back|previous|peeche|piche|पीछे|पीछे जाओ|वापस|बैक)$/],
  ["repeat", /^(repeat|again|say again|say that again|what|pardon|phir se|fir se|dobara|फिर से|दोबारा|फिर से बोलो|क्या|रिपीट)$/],
  ["skip", /^(skip|skip it|skip this|leave it|leave it empty|next|none|nothing|chhodo|chodo|chhod do|aage|aage badho|khali|छोड़ो|छोड़ो|छोड़ दो|छोड़ दो|आगे|आगे बढ़ो|आगे बढ़ो|खाली|कुछ नहीं|कोई नहीं|नेक्स्ट|स्किप)$/],
];
export function command(text) { const x = tidy(text).toLowerCase(); const hit = COMMANDS.find(([, re]) => re.test(x) || re.test(x.normalize("NFD"))); return hit ? hit[0] : null; }

// ---------------------------------------------------------------- sentences that are not an answer yet
const FILLER = set("and or so um uh hmm mm ah oh er the a an to of but then well like aur or toh to matlab yani accha acha achha haan ha ji okay ok yes hello hi और तो मतलब यानी अच्छा हाँ हां जी हैलो अरे या");
/** Only filler, such as the "And" a microphone makes out of a breath or a noise. Never an answer. */
export const noise = (text) => words(text).every((w) => FILLER.has(w) || /^[^\p{L}\p{N}]+$/u.test(w));
const EDGE = new Set([...FILLER].filter((w) => !["a", "an", "to", "of", "er", "या"].includes(w)));
const trim = (x) => { const w = tidy(x).split(" "); while (w.length && EDGE.has(w[0].toLowerCase())) w.shift(); while (w.length > 1 && EDGE.has(w.at(-1).toLowerCase())) w.pop(); return w.join(" "); };
/** The person has started a sentence and not reached the answer: "my father's name is". */
export const unfinished = (text) => /(^|\s)(is|are|am|my|the|and|at|of|in|on|dot|double|triple|number|name|naam|mera|meri|mere|ka|ki|ke|aur|के|का|की|और|मेरा|मेरी|मेरे|नाम|नंबर)$/i.test(tidy(text)) && !/^(no|wrong)\b/i.test(text);
/** Talk about the question ("what should I say", "I don't know") is not a name or an address. */
export const chatter = (text) => /^(what|why|how|who|when|where|which|can you|could you|should|do you|are you|i don'?t|i can'?t|tell me|kya|kyon|kyu|kaise|kaun|mujhe|क्या|क्यों|कैसे|कौन|मुझे)(\s|$)/i.test(tidy(text)) || /\b(don'?t know|not sure|pata nahi|wait a|one minute|one second|ek minute)\b|पता नहीं|एक मिनट/i.test(text);

const IS = String.raw`(?:\s+(?:is|are|was|will be|should be|to|ko|hai|है|को))?\s*:?\s*`, SURE = String.raw`(?:\s+(?:is|should be|to|hai|है)\s+|\s*:\s*|\s+(?=[\d०-९]))`;
const label = (x, end) => new RegExp(`(?:^|\\s)(?:and |aur |और )?(?:my |the |our |mera |meri |mere |hamara |hamare |मेरा |मेरी |मेरे )?(?:${x})${end}`, "iu");
const LABEL = {
  father: label("father'?s? (?:full )?name|name of my father|(?:papa|pita|pitaji|pita ji)(?: ji)? ka (?:poora |pura )?naam|(?:पिता|पिताजी|पापा)(?: जी)? का (?:पूरा )?नाम", IS), trade: label("(?:shop|store|business)'?s? name|name of my shop|(?:dukaan|dukan) ka naam|दुकान का नाम", IS),
  name: label("(?<=my |mera |मेरा )(?:full |poora )?(?:name|naam|नाम)", IS), mobile: label("(?:mobile|phone|contact|मोबाइल|फ़ोन|फोन)(?: number| no| नंबर)?", SURE), email: label("e-?mail(?: id| address)?|ईमेल(?: आईडी)?", SURE), born: label("date of birth|birth ?date|birthday|d ?o ?b|janm (?:din|tareekh|tithi)|जन्म ?(?:दिन|तारीख़|तारीख|तिथि)", SURE),
  pin: label("pin ?code|pin|पिन(?: कोड)?", SURE), district: label("district|zila|jila|ज़िला|जिला", SURE), town: label("town|city|village|sheher|shahar|शहर|गाँव|गांव", SURE), road: label("road|street|सड़क|गली", SURE), state: label("state|rajya|राज्य", SURE), gender: label("gender|ling|लिंग", SURE),
};
/** Answers that name their own field, in any order: "my name is Ajeet Kumar and my father's name is Navin Kumar Singh". */
export function labelled(text) {
  const x = tidy(text), found = [];
  for (const [n, re] of Object.entries(LABEL)) { const m = re.exec(x); if (m && !found.some((f) => m.index < f.to && m.index + m[0].length > f.at)) found.push({ n, at: m.index, to: m.index + m[0].length }); }
  found.sort((a, b) => a.at - b.at); return found.map((f, i) => ({ n: f.n, value: trim(x.slice(f.to, found[i + 1] ? found[i + 1].at : undefined)) }));
}
/** Asking to change something, without saying the new value yet. */
export const change = (text) => /\b(change|correct|edit|fix|wrong|update|badlo|badal|badalna|galat)\b|बदल|ग़लत|गलत|ठीक कर/i.test(text);

// ---------------------------------------------------------------- numbers and dates
const EN = Object.fromEntries("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(" ").map((x, i) => [x, i]));
"twenty thirty forty fifty sixty seventy eighty ninety".split(" ").forEach((x, i) => { EN[x] = 20 + 10 * i; });
"first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth".split(" ").forEach((x, i) => { EN[x] = i + 1; }); EN.thirtieth = 30; EN.oh = 0;
const HI = Object.fromEntries(("शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास "
  + "इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे").split(" ").map((x, i) => [x.normalize("NFC"), i]));
Object.assign(HI, { "पांच": 5, "छः": 6, "छे": 6, "पहली": 1, "ज़ीरो": 0, "जीरो": 0 });
const RO = {}; "shunya ek do teen char paanch chhe saat aath nau das gyarah barah terah chaudah pandrah solah satrah atharah unnis bees ikkis bais teis chaubis pachchis chhabbis sattais atthais untis tees ikattis".split(" ").forEach((x, i) => { RO[x] = i; }); Object.assign(RO, { chaar: 4, panch: 5, che: 6, chah: 6, chhah: 6, sat: 7, aat: 8, no: null, zeero: 0, jero: 0 });
const roman = (w) => { const k = w in RO ? w : w.replace(/aa/g, "a"); return k in RO ? RO[k] : null; };
const unit = (w) => (/^\d+(st|nd|rd|th)?$/.test(w) ? parseInt(w, 10) : w in EN ? EN[w] : w in HI ? HI[w] : roman(w));
const western = (x) => x.replace(/[०-९]/g, (c) => "०१२३४५६७८९".indexOf(c));

/** "98765 43210", "nine eight double seven": digits said one by one or in groups. */
const MISHEARD = { to: 2, too: 2, for: 4, ate: 8, won: 1, tree: 3, o: 0, nil: 0, sex: 6 };          // digits that sound like other words
export function digits(text) {
  let out = "", times = 1, ten = false;
  for (const w of words(western(text).replace(/[-–/]/g, " ").replace(/\bh(?=[\d ]{4,}\d\b)/gi, "8"))) {          // "eight" said fast is heard as "H"
    if (/^(double|डबल)$/.test(w)) { times = 2; continue; } if (/^(triple|ट्रिपल)$/.test(w)) { times = 3; continue; }
    const n = /^\+?\d+$/.test(w) ? w.replace("+", "") : unit(w) ?? (out || times > 1 ? MISHEARD[w] : null); if (n !== null && n !== undefined) { if (ten && n > 0 && n < 10 && w in EN) out = out.slice(0, -1) + n; else out += String(n).repeat(times); }
    ten = w in EN && EN[w] >= 20; times = 1;          // "seventy six" is 76, not 706
  }
  return out;
}

export const MONTHS = [["January", "जनवरी"], ["February", "फ़रवरी"], ["March", "मार्च"], ["April", "अप्रैल"], ["May", "मई"], ["June", "जून"], ["July", "जुलाई"], ["August", "अगस्त"], ["September", "सितंबर"], ["October", "अक्टूबर"], ["November", "नवंबर"], ["December", "दिसंबर"]];
const MONTH = [/^(jan|जनवरी)/, /^(feb|फरवरी|फ़रवरी|फ़रवरी)/, /^(mar|मार्च)/, /^(apr|अप्रैल|अप्रेल)/, /^(may$|मई)/, /^(jun|जून)/, /^(jul|जुलाई)/, /^(aug|अगस्त)/, /^(sep|सितंबर|सितम्बर)/, /^(oct|अक्टूबर|अक्तूबर)/, /^(nov|नवंबर|नवम्बर)/, /^(dec|दिसंबर|दिसम्बर)/];
const iso = (y, m, d) => (y && m >= 1 && m <= 12 && d >= 1 && d <= 31 ? `${y}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}` : null);
const shift = (today, n) => new Date(Date.parse(`${today}T00:00Z`) + n * 864e5).toISOString().slice(0, 10);
const century = (n) => (n > new Date().getFullYear() % 100 ? 1900 : 2000) + n;          // "99" is 1999, "05" is 2005
function year(ws) {   // "1999", "nineteen ninety nine", "two thousand five", "उन्नीस सौ निन्यानवे", "दो हज़ार पाँच"
  const full = ws.find((w) => /^(19|20)\d\d$/.test(w)); if (full) return Number(full);
  if (ws.length === 1 && /^'?\d\d$/.test(ws[0])) return century(Number(ws[0].replace("'", "")));
  let total = 0, part = null; const seen = [];
  for (const w of ws) {
    const n = unit(w);
    if (/^(hundred|सौ)$/.test(w) && part !== null) { total += part * 100; part = null; } else if (/^(thousand|हज़ार|हज़ार|हजार)$/.test(w) && part !== null) { total += part * 1000; part = null; }
    else if (n !== null && n !== undefined) { seen.push(n); part = part !== null && part >= 20 && part % 10 === 0 && n < 10 ? part + n : part !== null ? part * 100 + n : n; }
  }
  total += part || 0; return total >= 1900 && total < 2100 ? total : null;
}
/** A spoken date as YYYY-MM-DD, or null. Day comes first, as people say it in India. */
export function date(text, today) {
  const x = tidy(western(text)).toLowerCase();
  const ago = x.match(/(\d+|[^\s\d]+) (days?|din|दिन) (ago|pehle|पहले)/); if (ago) { const n = unit(ago[1]); if (n) return shift(today, -n); }
  const weeks = x.match(/(\d+|[^\s\d]+) (weeks?|hafte|हफ्ते|हफ़्ते|सप्ताह) (ago|pehle|पहले)/); if (weeks) { const n = /^(a|one)$/.test(weeks[1]) ? 1 : unit(weeks[1]); if (n) return shift(today, -7 * n); }
  if (/^((the )?day before yesterday|parso|parson|परसों)( |$)/.test(x)) return shift(today, -2);
  if (/^(today|aaj|आज)( |$)/.test(x)) return today; if (/^(yesterday|kal|कल)( |$)/.test(x)) return shift(today, -1);
  const flat = x.match(/(?:^|\s)(\d{1,2})\s*[-/. ]\s*(\d{1,2})\s*[-/. ]\s*((?:19|20)\d\d|\d\d)(?!\d)/); if (flat) return iso(flat[3].length === 2 ? century(Number(flat[3])) : Number(flat[3]), Number(flat[2]), Number(flat[1]));
  const run = x.replace(/\s/g, "").match(/^(\d{2})(\d{2})((?:19|20)\d\d)$/); if (run) return iso(Number(run[3]), Number(run[2]), Number(run[1]));
  const ws = words(x.replace(/[-/]/g, " ")).filter((w) => !/^(of|the|on|and|ko|को|सन|san|साल|तारीख|तारीख़|में|की|का)$/.test(w)), at = ws.findIndex((w) => MONTH.some((m) => m.test(w))); if (at < 0) return null;
  const m = MONTH.findIndex((re) => re.test(ws[at])) + 1, before = ws.slice(0, at), after = ws.slice(at + 1), add = (list) => list.map(unit).filter((n) => n != null).reduce((a, n) => a + n, 0);
  if (before.length && !/^(19|20)\d\d$/.test(before[0])) return iso(year(after), m, add(before.slice(-2)));
  if (/^(19|20)\d\d$/.test(before[0] || "")) return iso(Number(before[0]), m, unit(after[0]) || 0);
  return after.length < 2 ? null : iso(year(after.slice(1)), m, unit(after[0]) || 0);          // "June 9 1999"
}
/** The day as a person reads it: "9 June 1999". */
export const dateWords = (v, lang) => { const [y, m, d] = v.split("-").map(Number); return `${d} ${MONTHS[m - 1][lang === "hi" ? 1 : 0]} ${y}`; };

// ---------------------------------------------------------------- names, addresses, choices
const CON = { "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "n", "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "n", "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n", "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n", "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m", "य": "y", "र": "r", "ल": "l", "व": "v", "श": "sh", "ष": "sh", "स": "s", "ह": "h" };
const VOW = { "अ": "a", "आ": "a", "इ": "i", "ई": "i", "उ": "u", "ऊ": "u", "ऋ": "ri", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "ऑ": "o" }, SIGN = { "ा": "a", "ि": "i", "ी": "i", "ु": "u", "ू": "u", "ृ": "ri", "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "ॉ": "o" };
/** The form is filled in English letters, so Hindi letters are written by sound. It is read back and shown, because a sound can be spelled in more than one way. */
export function latin(text) {
  return western(text).normalize("NFD").replace(/\u093c/g, "").replace(/[\u0900-\u097f]+/g, (word) => {
    let out = "", open = false;
    for (const c of word) { if (CON[c]) { out += (open ? "ə" : "") + CON[c]; open = true; } else if (SIGN[c]) { out += SIGN[c]; open = false; } else if (c === "्") open = false; else if (VOW[c]) { out += (open ? "a" : "") + VOW[c]; open = false; } else if (c === "ं" || c === "ँ") { out += `${open ? "a" : ""}n`; open = false; } }
    return out.replace(/([aeiouə](?:chh|[kgcjtdpbs]h|[a-z]))ə(?=(?:chh|[kgcjtdpbs]h|[^aeiouəh])[aeiou])/g, "$1").replace(/ə/g, "a");       // पटना is said "patna", not "patana"
  });
}
/** Hindi words whose usual English spelling is not what the letters alone would give: "राय" is Rai, "रोड" is Road. */
const USUAL = Object.fromEntries(("सरस्वती Saraswati|तिवारी Tiwari|चौधरी Chaudhary|श्रीवास्तव Shrivastava|अग्रवाल Agrawal|जायसवाल Jaiswal|जैसवाल Jaiswal|राय Rai|अहमद Ahmad|रेड्डी Reddy|नायर Nair|बेगम Begum|वर्मा Verma|ओझा Ojha|द्विवेदी Dwivedi|त्रिवेदी Trivedi|चतुर्वेदी Chaturvedi|कुशवाहा Kushwaha|राजपूत Rajput|"
  + "ठाकुर Thakur|बनर्जी Banerjee|मुखर्जी Mukherjee|चटर्जी Chatterjee|घोष Ghosh|बोस Bose|हुसैन Hussain|इकबाल Iqbal|शेख Sheikh|कुरैशी Qureshi|सिद्दीकी Siddiqui|जोसेफ Joseph|थॉमस Thomas|जॉन John|दुबे Dubey|चौबे Choubey|पांडे Pandey|पाण्डेय Pandey|पांडेय Pandey|स्वामी Swami|विश्वकर्मा Vishwakarma|ईश्वर Ishwar|"
  + "रोड Road|मार्केट Market|स्टेशन Station|बाज़ार Bazar|बाजार Bazar|चौक Chowk|कॉलोनी Colony|स्ट्रीट Street|मेन Main|नंबर Number|नम्बर Number|दुकान Dukan|शॉप Shop|हाउस House|प्लॉट Plot|फ्लोर Floor|स्टोर Store|स्टोर्स Stores|ट्रेडर्स Traders|जनरल General|मेडिकल Medical|किराना Kirana|बिस्कुट Biscuit|साबुन Soap|चावल Rice|आटा Atta|मोबाइल Mobile|शूज Shoes|"
  + "एमजी MG|सेक्टर Sector|फेज Phase|ब्लॉक Block|न्यू New|ओल्ड Old|कैंप Camp|सिटी City|टावर Tower|कॉम्प्लेक्स Complex|हॉस्पिटल Hospital|स्कूल School|बैंक Bank").split("|").map((x) => { const [hi, en] = x.split(" "); return [hi.normalize("NFD").replace(/\u093c/g, ""), en]; }));
const usual = (x) => x.replace(/[\u0900-\u097f]+/g, (w) => USUAL[w.normalize("NFD").replace(/\u093c/g, "")] || w);
const title = (x) => x.replace(/(^|[\s(/-])([a-z])/g, (_, a, b) => a + b.toUpperCase());
/** Leave out the words around the answer: "my name is Ramesh" gives "Ramesh". */
const LEAD = /^(the )?name of my (father|shop) is |^(my |our |the |his |mera |meri |mere |hamari |hamara |mera |मेरा |मेरी |मेरे |हमारी |हमारा )?((full |first |last |shop |shop's |(father's |father |fathers )(full )?|papa ka |pitaji ka |pita ji ka |pita ka |dukaan ka |dukan ka |पूरा |पिता का |पिताजी का |पापा का |दुकान का )?(name|naam|नाम)|(road|street|town|city|village|district|sheher|shahar|jila|zila|शहर|गाँव|गांव|ज़िला|ज़िला|जिला)) (is |hai |है )?|^(it is |it's |i am |मैं |he is |his name is |the name of my father is |name of my father is )/i;
const TAIL = /( (is my (father'?s? |shop )?name|okay|ok|only|bas|बस|hai|hain|he|है|हैं|hoon|हूँ|हूं|ji|जी|please))+$/i;
const plain = (x) => trim(trim(x).replace(LEAD, "").replace(LEAD, "").replace(TAIL, ""));
const letters = (x) => { const w = tidy(x).replace(/[.-]/g, " ").replace(/^.*\b(spelling|spelled|spell)( is| hai)? /i, "").split(/\s+/); return w.length >= 3 && w.every((c) => /^[a-z]$/i.test(c)) ? w.join("").toLowerCase() : null; };
/** "N A V I N" puts right the one word of the answer that sounds the same: Naveen Kumar Singh becomes Navin Kumar Singh. */
export function spelled(x, before = "") {
  const v = letters(x); if (!v) return null; const w = before.split(" ").filter(Boolean), at = w.map((o) => far(sound(v), sound(o))), least = Math.min(...at);
  if (w.length > 1 && least <= Math.max(1, Math.floor(v.length / 3))) { w[at.indexOf(least)] = title(v); return w.join(" "); } return title(v);
}
export const text = (x) => (noise(x) || chatter(x) || talk(plain(x)) ? "" : title(latin(usual(plain(x)))));
export const name = (x) => (noise(x) || chatter(x) || talk(plain(x)) ? "" : title(letters(x) || latin(usual(plain(x))).toLowerCase().replace(/[^a-z .']/g, " ").replace(/\s+/g, " ").trim()));
/** A full name goes into the form's three boxes. */
export function fullName(x) { const p = name(x).split(" ").filter(Boolean); return p.length ? { first: p[0], middle: p.slice(1, -1).join(" "), last: p.length > 1 ? p.at(-1) : "" } : null; }
export function email(x) {
  let v = latin(tidy(western(x)).split(" ").reduce((out, w) => {          // "double two" and Hindi number words, one word at a time
    if (/^(double|डबल|triple|ट्रिपल)$/i.test(w)) return [...out, w]; const n = w in HI ? HI[w] : /^\d$/.test(w) ? Number(w) : w.toLowerCase() in EN ? EN[w.toLowerCase()] : null, times = /^(double|डबल)$/i.test(out.at(-1) || "") ? 2 : /^(triple|ट्रिपल)$/i.test(out.at(-1) || "") ? 3 : 1;
    return times > 1 ? [...out.slice(0, -1), String(n ?? w).repeat(times)] : [...out, n !== null && w in HI ? String(n) : w];
  }, []).join(" ").replace(/एट द रेट|ऐट द रेट|एट|ऐट/g, "@").replace(/डॉट/g, ".").replace(/जीमेल/g, "gmail").replace(/कॉम/g, "com")).toLowerCase();
  v = v.replace(/^(it is|it's|its|this is|yeh hai|ye hai) (?=.)/, "").replace(/^(my |mera )?(email|e-mail|e mail|mail)( id| address)? (is |hai )?/, "").replace(/\b(at|add|ate|and) (the )?(rate|red|right|great|rated|raat|reate)( of)?( the)?\b|\bat\b/g, "@").replace(/\b(dot|point|period)\b/g, ".").replace(/\b(underscore|under score)\b/g, "_").replace(/\b(dash|hyphen|minus)\b/g, "-").replace(/\bg mail\b/g, "gmail");
  v = v.split(" ").map((w) => (w in EN ? EN[w] : w)).join("").replace(/@+/g, "@").replace(/^(and|my|is)?(?=[a-z0-9])/, "");
  v = v.replace(/@(?:the|a)?(?:red|rate)?(?=(gmail|yahoo|outlook|hotmail|rediffmail)\b)/, "@").replace(/(\.(?:co\.in|com|in|org|net))(?=[a-z]).*$/, "$1").replace(/@(gmail|yahoo|outlook|hotmail|rediffmail)$/, "@$1.com").replace(/(hai|है)$/, "");
  return v.includes("@") ? v : v.replace(/(gmail|yahoo|outlook|hotmail|rediffmail)(\.com|\.in|\.co\.in)?$/, (_, h, t) => `@${h}${t || ".com"}`);
}
/** "biscuits, soap and tea": up to five items. */
export const items = (x) => x.normalize("NFC").trim().replace(/^(i|we|main|hum|मैं|हम) (sell |mostly sell |bechta hoon |बेचता हूँ )?/i, "").split(/\s*[,।]\s*|\s+(?:and|aur|और|or|then|phir)\s+/i).map((v) => text(v)).filter((v) => v.length > 1).slice(0, 5);
export function gender(x) { const w = words(x); if (w.some((v) => /^(female|woman|lady|girl|mahila|aurat|stri|महिला|औरत|स्त्री|फीमेल|फ़ीमेल)$/.test(v))) return "Female"; if (w.some((v) => /^(male|mail|man|boy|purush|purus|puru|पुरूष|पुरुस|पुरु|पुर|पर|mard|aadmi|पुरुष|मर्द|आदमी|मेल)$/.test(v))) return "Male"; return w.some((v) => /^(other|others|third|transgender|anya|अन्य|दूसरा)$/.test(v)) ? "Others" : null; }

const sound = (x) => latin(x).toLowerCase().replace(/[^a-z]/g, "").replace(/ph/g, "f").replace(/w/g, "v").replace(/([bcdgjkpts])h/g, "$1").replace(/ee|[ey]/g, "i").replace(/oo|o/g, "u").replace(/(.)\1+/g, "$1");
function far(a, b) { let row = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { const next = [i]; for (let j = 1; j <= b.length; j++) next[j] = Math.min(next[j - 1] + 1, row[j] + 1, row[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); row = next; } return row[b.length]; }
const VOWEL = /[aiu]/, ALIKE = ["drlt", "bvpf", "sjc", "kg", "mn"], cost = (c) => (VOWEL.test(c) ? 0.3 : c === "h" ? 0.6 : 0.9);
const swap = (a, b) => (a === b ? 0 : VOWEL.test(a) && VOWEL.test(b) ? 0.2 : VOWEL.test(a) || VOWEL.test(b) ? 1.1 : ALIKE.some((g) => g.includes(a) && g.includes(b)) ? 0.5 : 1);
/** How far apart two sounds are; the same measure as app/sounds.py. */
function apart(a, b) {
  let row = [0]; for (const c of b) row.push(row.at(-1) + cost(c)); for (const x of a) { const next = [row[0] + cost(x)]; for (let j = 0; j < b.length; j++) next.push(Math.min(next[j] + cost(b[j]), row[j + 1] + cost(x), row[j] + swap(x, b[j]))); row = next; }
  return b.length > 4 && a.startsWith(b) && a.length - b.length < 4 ? Math.min(row.at(-1), 0.8) : row.at(-1);
}
const HEARD = { "Bihar": "bear|beer|be her|b heart|be heart|the heart|behind|be hurt|vihar|bahar", "Uttar Pradesh": "up|u p|you pee|you p|यूपी", "Madhya Pradesh": "mp|m p|em pee|empty|एमपी", "Goa": "go a|gova|गोवा", "Assam": "awesome|assume", "Haryana": "ariana", "Odisha": "orissa|odyssey", "Delhi": "daily|deli|dilli|dehli|telly", "West Bengal": "bengal|bangla|paschim bengal|पश्चिम बंगाल|बंगाल|pashchim bangal", "Andaman and Nicobar Islands": "andaman|andaman nicobar|andaman and nicobar|अंडमान|अंडमान निकोबार|अंडमान और निकोबार|अंडमान और निकोबार द्वीपसमूह", "Dadra and Nagar Haveli and Daman and Diu": "daman|diu|daman and diu|dadra|silvassa|दमन|दीव|दमन और दीव|दादरा और नगर हवेली|सिलवासा", "Jammu and Kashmir": "jammu|kashmir|j and k|j k|जम्मू|कश्मीर", "Kerala": "carol a", "Punjab": "pun job" };
/** "up" is a State and also a common noise word, so it is asked about. */
export const shaky = (x) => /\bup\b/i.test(x) || !Object.keys(PIN).some((s) => tidy(x).toLowerCase().includes(s.toLowerCase()));
/** The district of a State that sounds closest to what was said, from the list of all districts, or null. */
const OLD_NAMES = { "lakhnau": "Lucknow", "banaras": "Varanasi", "benares": "Varanasi", "kashi": "Varanasi", "allahabad": "Prayagraj", "ilahabad": "Prayagraj", "faizabad": "Ayodhya", "gurgaon": "Gurugram", "calcutta": "Kolkata", "kalkatta": "Kolkata", "bombay": "Mumbai", "baroda": "Vadodara", "poona": "Pune", "mysore": "Mysuru", "bangalore": "Bengaluru", "banglor": "Bengaluru" };
export function district(x, names) {
  const old = OLD_NAMES[latin(plain(x)).toLowerCase().replace(/ (district|zila|jila)$/, "")]; if (old) { const now = names.find((n) => n === old) || names.find((n) => n.startsWith(old)); if (now) return now; }
  const said = sound(plain(x).replace(/\b(district|zila|jila)\b|ज़िला|जिला/gi, "")); if (said.length < 3 || !names.length) return null;
  const rank = names.map((n) => [Math.min(...[n, n.replace(/\s*\(.*/, ""), ...(n.match(/\((.*)\)/) || []).slice(1)].map((y) => { const k = sound(y); return apart(said, k) / Math.max(2, k.replace(/[aiu]/g, "").length); })), n]).sort((a, b) => a[0] - b[0]);
  return rank[0][0] === 0 || (rank[0][0] <= 0.3 && (rank.length < 2 || rank[1][0] - rank[0][0] >= 0.1)) ? rank[0][1] : null;
}
const near = (said, names) => names.map((n) => { const k = sound(n); return [apart(said, k) / Math.max(2, k.replace(/[aiu]/g, "").length), n]; }).sort((a, b) => a[0] - b[0]);
/** The town, village or area that was said, if it sounds like one on the list. `own` are the post offices of the PIN code, `around` well-known areas nearby. */
export function area(x, own, around = []) {
  const said = sound(plain(x)); if (said.length < 3) return null;
  for (const names of [own, around]) { const rank = near(said, names).filter((r, i, all) => !i || sound(r[1]) !== sound(all[0][1])); if (rank.length && (rank[0][0] === 0 || (rank[0][0] <= 0.4 && (rank.length < 2 || rank[1][0] - rank[0][0] >= (rank[0][0] <= 0.3 ? 0.08 : 0.15))))) return rank[0][1]; }
  return null;
}
/** "Dukan number baarah" and "Shop number twelve" end in a number, so it is written as one. */
export const house = (x) => { const v = text(x), w = v.split(" "), last = unit(w.at(-1).toLowerCase()); return v && !/\d/.test(v) && last !== null && last !== undefined ? [...w.slice(0, -1), last].join(" ") : v; };
/** Names that sound the same and are written in more than one way on PAN cards. */
const SPELLINGS = "Ajeet Ajit|Navin Naveen|Sanjeev Sanjiv|Rajeev Rajiv|Praveen Pravin|Amit Ameet|Vineet Vinit|Lakshmi Laxmi|Mohammad Mohammed Muhammad Mohd|Singh Sinh|Sharma Sarma|Verma Varma|Mishra Misra|Chaudhary Choudhary Chowdhury Chaudhari|Pandey Pande|Tiwari Tewari|Shrivastava Srivastava|Vijay Bijay|Vikas Bikas|Vinod Binod|Pooja Puja|Neeraj Niraj|Deepak Dipak|Sandeep Sandip|Pradeep Pradip|Dileep Dilip|Manish Maneesh|Prasad Prashad|Sah Shah Saha|Agarwal Aggarwal Agrawal|Geeta Gita|Seema Sima|Meena Mina|Reena Rina|Kishor Kishore|Jitendra Jeetendra|Ravindra Rabindra|Narayan Narain|Krishna Krishan|Sangeeta Sangita|Anu Annu|Ansari Ansary|Kaur Kour Kaul|Suneel Sunil|Ashish Asheesh|Rasheed Rashid|Jeet Jit|Sita Seeta|Jyoti Jyothi|Shiv Siva|Preeti Priti|Sumit Sumeet|Ranjeet Ranjit|Manjeet Manjit|Surjeet Surjit|Subodh Suboth|Anupriya Anupiya|Priya Pria Piya|Ritu Reetu Rita|Iqbal Eqbal Ikbal|Hussain Husain Hussein Hossain|Yadav Jadav Yadaw|Rai Ray Roy|Ahmad Ahmed Ahamad|Reddy Reddi|Nair Nayar|Begum Begam|Saraswati Sarasvati Saraswathi|Jaiswal Jayaswal|Md Mohd|Sheikh Shaikh Shekh|Siddiqui Siddiqi|Dubey Dube|Ojha Ozha|Swati Swathi|Kavita Kavitha|Vishal Bishal|Vivek Bibek|Vishnu Bishnu|Biswas Vishwas|Banerjee Banerji|Mukherjee Mukherji|Chatterjee Chatterji|Raushan Roshan|Shyam Sham|Ghanshyam Ghansyam|Satyendra Satendra|Surendra Surender|Narendra Narender|Mahendra Mahender|Rajendra Rajender|Virendra Birendra Virender|Dharmendra Dharmender".split("|").map((x) => x.split(" "));
/** The other ways to write one word of a name: Ajit gives Ajeet. */
export const spellings = (word) => (SPELLINGS.find((g) => g.some((x) => x.toLowerCase() === word.toLowerCase())) || []).filter((x) => x.toLowerCase() !== word.toLowerCase());
/** An email address often holds the person's own name, which was already written and checked: "ramish.verma" becomes "ramesh.verma" for Ramesh Verma. */
export function likeName(mail, names) {
  const [local, host] = mail.split("@"), n = names.map((x) => x.toLowerCase().replace(/[^a-z]/g, "")).filter((x) => x.length > 2), pairs = [...n, n.join(""), n[0] + n.at(-1)];
  return host ? `${local.replace(/[a-z]{3,}/g, (w) => (n.length && pairs.find((p) => p[0] === w[0] && (far(sound(p), sound(w)) === 0 || spellings(p).some((y) => y.toLowerCase() === w)))) || w)}@${host}` : mail;
}
/** The State that sounds closest, or null: "Behar", "bihaar" and "बिहार" are all Bihar. */
export function state(x) {
  const part = plain(x).toLowerCase().replace(/^((no|not|don'?t|i|am|from|it|is|in|the|my|shop|nahi|नहीं|मेरी|दुकान) )+/i, "").replace(/( (state|rajya|in|mein|me|hai)| राज्य| में| है)+$/gi, "").trim();
  for (const [name, list] of Object.entries(HEARD)) if (list.normalize("NFC").split("|").includes(part)) return name;
  const said = sound(part); if (said.length < 3 || part.split(" ").length > 9) return null;
  const rank = Object.keys(PIN).map((s) => [apart(said, sound(s)) / Math.max(2, sound(s).replace(/[aiu]/g, "").length), s]).sort((a, b) => a[0] - b[0]);
  return rank[0][0] === 0 || (rank[0][0] <= 0.3 && rank[1][0] - rank[0][0] >= 0.12) ? rank[0][1] : null;
}

/** "Kankarbagh Patna Bihar 800020" said at once: the PIN code and the State go to their own fields, the rest stays. */
export function address(x) {
  let rest = tidy(western(x)), pin = ""; const m = rest.match(/(?:\bpin ?code |\bpin |पिन कोड |पिन )?(?:is )?\b(\d{3}) ?(\d{3})$/i); if (m && m.index) { pin = m[1] + m[2]; rest = rest.slice(0, m.index).trim(); }
  const w = rest.split(" "); for (const n of [3, 2, 1]) { if (w.length <= n) continue; const end = w.slice(-n).join(" "), st = state(end); if (st && far(sound(end), sound(st)) === 0) return { rest: w.slice(0, -n).join(" "), state: st, pin }; }
  return { rest, state: "", pin };
}
