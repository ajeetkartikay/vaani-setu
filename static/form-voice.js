// Turns one spoken answer into the value of one form field. Pure functions, so they can be tested without a microphone.
import { PIN } from "./form-checks.js";

const tidy = (x) => x.normalize("NFC").replace(/[।.,!?;:]+(?=\s|$)/g, " ").replace(/\s+/g, " ").trim();
const words = (x) => tidy(x).toLowerCase().split(" ").filter(Boolean);
const set = (x) => new Set(x.split(" ").map((w) => w.normalize("NFC")));
const YES = set("yes yeah yep yup correct right ok okay sure fine haan han haa ha ji jee sahi theek thik hai hain bilkul हाँ हां हा जी सही ठीक है बिल्कुल यस ओके करेक्ट राइट it's its that's that is please all sab सब");
const NO = set("no nope nahin nahi nai na wrong galat incorrect नहीं नही ना गलत ग़लत नो");
/** "yes", "no", or null when the sentence is something else. */
export function yesNo(text) {
  const w = words(text); if (!w.length) return null;
  if (NO.has(w[0]) || (w.length <= 4 && w.some((x) => NO.has(x)))) return "no";
  return w.every((x) => YES.has(x)) ? "yes" : null;
}
/** "no, Rakesh" gives "Rakesh"; a plain "no" gives "". */
export const afterNo = (text) => tidy(tidy(text).split(" ").reduce((out, x) => (!out && (NO.has(x.toLowerCase()) || /^(it's|it|is|its|yeh|ye|hai|यह|ये|है)$/i.test(x)) ? "" : `${out} ${x}`), ""));

const COMMANDS = [
  ["stop", /^(stop|pause|wait|ruko|ruk jao|band karo|i('| wi)ll type|type|रुको|रुकिए|रुक जाओ|बंद करो|मैं लिखूँगा|मैं लिखूंगा|स्टॉप)$/], ["back", /^(go back|back|previous|peeche|piche|पीछे|पीछे जाओ|वापस|बैक)$/],
  ["repeat", /^(repeat|again|say again|say that again|what|pardon|phir se|fir se|dobara|फिर से|दोबारा|फिर से बोलो|क्या|रिपीट)$/],
  ["skip", /^(skip|skip it|skip this|leave it|leave it empty|next|none|nothing|chhodo|chodo|chhod do|aage|aage badho|khali|छोड़ो|छोड़ो|छोड़ दो|छोड़ दो|आगे|आगे बढ़ो|आगे बढ़ो|खाली|कुछ नहीं|कोई नहीं|नेक्स्ट|स्किप)$/],
];
export function command(text) { const x = tidy(text).toLowerCase(); const hit = COMMANDS.find(([, re]) => re.test(x) || re.test(x.normalize("NFD"))); return hit ? hit[0] : null; }

// ---------------------------------------------------------------- numbers and dates
const EN = Object.fromEntries("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(" ").map((x, i) => [x, i]));
"twenty thirty forty fifty sixty seventy eighty ninety".split(" ").forEach((x, i) => { EN[x] = 20 + 10 * i; });
"first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth".split(" ").forEach((x, i) => { EN[x] = i + 1; }); EN.thirtieth = 30; EN.oh = 0;
const HI = Object.fromEntries(("शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास "
  + "इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे").split(" ").map((x, i) => [x.normalize("NFC"), i]));
Object.assign(HI, { "पांच": 5, "छः": 6, "छे": 6, "पहली": 1, "ज़ीरो": 0, "जीरो": 0 });
const unit = (w) => (/^\d+(st|nd|rd|th)?$/.test(w) ? parseInt(w, 10) : w in EN ? EN[w] : w in HI ? HI[w] : null);
const western = (x) => x.replace(/[०-९]/g, (c) => "०१२३४५६७८९".indexOf(c));

/** "98765 43210", "nine eight double seven": digits said one by one or in groups. */
export function digits(text) {
  let out = "", times = 1;
  for (const w of words(western(text).replace(/[-–/]/g, " "))) {
    if (/^(double|डबल)$/.test(w)) { times = 2; continue; } if (/^(triple|ट्रिपल)$/.test(w)) { times = 3; continue; }
    const n = /^\+?\d+$/.test(w) ? w.replace("+", "") : unit(w); if (n !== null && n !== undefined) out += String(n).repeat(times); times = 1;
  }
  return out;
}

export const MONTHS = [["January", "जनवरी"], ["February", "फ़रवरी"], ["March", "मार्च"], ["April", "अप्रैल"], ["May", "मई"], ["June", "जून"], ["July", "जुलाई"], ["August", "अगस्त"], ["September", "सितंबर"], ["October", "अक्टूबर"], ["November", "नवंबर"], ["December", "दिसंबर"]];
const MONTH = [/^(jan|जनवरी)/, /^(feb|फरवरी|फ़रवरी|फ़रवरी)/, /^(mar|मार्च)/, /^(apr|अप्रैल|अप्रेल)/, /^(may$|मई)/, /^(jun|जून)/, /^(jul|जुलाई)/, /^(aug|अगस्त)/, /^(sep|सितंबर|सितम्बर)/, /^(oct|अक्टूबर|अक्तूबर)/, /^(nov|नवंबर|नवम्बर)/, /^(dec|दिसंबर|दिसम्बर)/];
const iso = (y, m, d) => (y && m >= 1 && m <= 12 && d >= 1 && d <= 31 ? `${y}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}` : null);
const shift = (today, n) => new Date(Date.parse(`${today}T00:00Z`) + n * 864e5).toISOString().slice(0, 10);
function year(ws) {   // "1999", "nineteen ninety nine", "two thousand five", "उन्नीस सौ निन्यानवे", "दो हज़ार पाँच"
  const full = ws.find((w) => /^(19|20)\d\d$/.test(w)); if (full) return Number(full);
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
  const x = western(text).toLowerCase().normalize("NFC");
  if (/^(today|aaj|आज)( |$)/.test(x)) return today; if (/^(yesterday|कल)( |$)/.test(x)) return shift(today, -1);
  const ago = x.match(/(\d+|[^\s\d]+) (days?|दिन) (ago|पहले)/); if (ago) { const n = unit(ago[1]); if (n) return shift(today, -n); }
  const flat = x.match(/(\d{1,2})\s*[-/. ]\s*(\d{1,2})\s*[-/. ]\s*((?:19|20)\d\d)/); if (flat) return iso(Number(flat[3]), Number(flat[2]), Number(flat[1]));
  const run = x.replace(/\s/g, "").match(/^(\d{2})(\d{2})((?:19|20)\d\d)$/); if (run) return iso(Number(run[3]), Number(run[2]), Number(run[1]));
  const ws = words(x.replace(/[-/]/g, " ")).filter((w) => !/^(of|the|on|and|ko|को|सन|san|साल|तारीख|तारीख़|में|की|का)$/.test(w)), at = ws.findIndex((w) => MONTH.some((m) => m.test(w))); if (at < 0) return null;
  const m = MONTH.findIndex((re) => re.test(ws[at])) + 1, before = ws.slice(0, at), after = ws.slice(at + 1), add = (list) => list.map(unit).filter((n) => n != null).reduce((a, n) => a + n, 0);
  if (before.length) return iso(year(after), m, add(before.slice(-2)));
  return iso(year(after.slice(1)), m, unit(after[0]) || 0);          // "June 9 1999"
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
const title = (x) => x.replace(/(^|[\s(/-])([a-z])/g, (_, a, b) => a + b.toUpperCase());
/** Leave out the words around the answer: "my name is Ramesh" gives "Ramesh". */
const LEAD = /^(my |our |the |his |mera |meri |mere |hamari |hamara |mera |मेरा |मेरी |मेरे |हमारी |हमारा )?((full |first |last |shop |shop's |father's |father |papa ka |pitaji ka |dukaan ka |dukan ka |पूरा |पिता का |पिताजी का |पापा का |दुकान का )?(name|naam|नाम)|(road|street|town|city|village|district|sheher|shahar|jila|zila|शहर|गाँव|गांव|ज़िला|ज़िला|जिला)) (is |hai |है )?|^(it is |it's |i am |मैं |he is )/i;
const TAIL = /( (hai|hain|he|है|हैं|hoon|हूँ|हूं|ji|जी|please))+$/i;
const plain = (x) => tidy(x).replace(LEAD, "").replace(TAIL, "").trim();
export const text = (x) => title(latin(plain(x)));
export const name = (x) => title(latin(plain(x)).toLowerCase().replace(/[^a-z .']/g, " ").replace(/\s+/g, " ").trim());
/** A full name goes into the form's three boxes. */
export function fullName(x) { const p = name(x).split(" ").filter(Boolean); return p.length ? { first: p[0], middle: p.slice(1, -1).join(" "), last: p.length > 1 ? p.at(-1) : "" } : null; }
export function email(x) {
  let v = latin(tidy(western(x).normalize("NFC").replace(/एट द रेट|ऐट द रेट|एट|ऐट/g, "@").replace(/डॉट/g, ".").replace(/जीमेल/g, "gmail").replace(/कॉम/g, "com"))).toLowerCase();
  v = v.replace(/^(my |mera )?(email|e-mail|e mail|mail)( id| address)? (is |hai )?/, "").replace(/\bat the rate( of)?\b|\bat\b/g, "@").replace(/\b(dot|point|period)\b/g, ".").replace(/\b(underscore|under score)\b/g, "_").replace(/\b(dash|hyphen|minus)\b/g, "-").replace(/\bg mail\b/g, "gmail");
  v = v.split(" ").map((w) => (w in EN ? EN[w] : w)).join("").replace(/(hai|है)$/, "");
  return v.includes("@") ? v : v.replace(/(gmail|yahoo|outlook|hotmail|rediffmail)(\.com|\.in|\.co\.in)?$/, (_, h, t) => `@${h}${t || ".com"}`);
}
/** "biscuits, soap and tea": up to five items. */
export const items = (x) => x.normalize("NFC").trim().replace(/^(i|we|main|hum|मैं|हम) (sell |mostly sell |bechta hoon |बेचता हूँ )?/i, "").split(/\s*[,।]\s*|\s+(?:and|aur|और|or|then|phir)\s+/i).map((v) => text(v)).filter((v) => v.length > 1).slice(0, 5);
export function gender(x) { const w = words(x); if (w.some((v) => /^(female|woman|lady|girl|mahila|aurat|stri|महिला|औरत|स्त्री|फीमेल|फ़ीमेल)$/.test(v))) return "Female"; if (w.some((v) => /^(male|mail|man|boy|purush|mard|aadmi|पुरुष|मर्द|आदमी|मेल)$/.test(v))) return "Male"; return w.some((v) => /^(other|others|third|transgender|anya|अन्य|दूसरा)$/.test(v)) ? "Others" : null; }

const sound = (x) => latin(x).toLowerCase().replace(/[^a-z]/g, "").replace(/ph/g, "f").replace(/w/g, "v").replace(/([bcdgjkpts])h/g, "$1").replace(/ee|[ey]/g, "i").replace(/oo|o/g, "u").replace(/(.)\1+/g, "$1");
function far(a, b) { let row = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { const next = [i]; for (let j = 1; j <= b.length; j++) next[j] = Math.min(next[j - 1] + 1, row[j] + 1, row[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); row = next; } return row[b.length]; }
/** The State that sounds closest, or null: "Behar", "bihaar" and "बिहार" are all Bihar. */
export function state(x) {
  const said = sound(plain(x).replace(/\b(state|rajya|in|mein|me)\b|राज्य|में/gi, "")); if (/^(up|iupi|iup)$/.test(said) || /^यूपी$/.test(tidy(x))) return "Uttar Pradesh"; if (/^mp$/.test(said) || /^एमपी$/.test(tidy(x))) return "Madhya Pradesh";
  let best = null, least = 9; for (const s of Object.keys(PIN)) { const n = far(said, sound(s)); if (n < least) { least = n; best = s; } }
  return said.length >= 3 && least <= Math.max(1, Math.floor(sound(best).length / 4)) ? best : null;
}
