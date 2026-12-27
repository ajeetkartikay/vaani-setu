// Checks on the details a person types into the draft form. Pure functions, no network: they look at the shape of a value and
// at whether two values agree. They cannot tell whether a phone number or an address really exists.
// The PAN, Aadhaar number, OTPs and bank account are never asked for: the owner types those only on the GST portal.
// A check returns null (fine), { bad: [en, hi] } (must be fixed) or { warn: [en, hi] } (look again, may be right).
const bad = (en, hi) => ({ bad: [en, hi] }), warn = (en, hi) => ({ warn: [en, hi] });

export const clean = {
  text: (v) => v.replace(/\s+/g, " ").trim(),
  digits: (v) => v.replace(/[\s-]+/g, ""),
  mobile: (v) => v.replace(/[\s()-]+/g, "").replace(/^(\+91|0091|0)(?=\d{10}$)/, "").replace(/^91(?=\d{10}$)/, ""),
  email: (v) => v.trim().toLowerCase(),
};

export const name = (v) => (/^[A-Za-z][A-Za-z .']*$/.test(v) ? null : bad("Write it in English letters, exactly as printed on the PAN card.", "अंग्रेज़ी अक्षरों में लिखिए, ठीक वैसे जैसे PAN कार्ड पर छपा है।"));
export const english = (v) => (/[^\x20-\x7e]/.test(v) ? warn("The real form is filled in English. Please write this in English letters.", "असली फ़ॉर्म अंग्रेज़ी में भरा जाता है। इसे अंग्रेज़ी अक्षरों में लिखिए।") : null);

export const mobile = (v) => (/^[6-9]\d{9}$/.test(v) && !/^(\d)\1{9}$/.test(v) ? null : bad("An Indian mobile number has 10 digits and starts with 6, 7, 8 or 9.", "मोबाइल नंबर में 10 अंक होते हैं और वह 6, 7, 8 या 9 से शुरू होता है।"));
/** Endings that Indian email addresses use. Anything else is nearly always a mishearing ("gmail.comcanplease"). */
const ENDS = /\.(com|in|org|net|edu|gov|info|biz|co|io|me|ai|app|dev|shop|store|online|live|uk|us|ae)$/;
export function email(v) {
  if (!/^[^\s@,;]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}$/.test(v)) return bad("This email address is not complete. Example: name@gmail.com", "यह ईमेल पता पूरा नहीं है। जैसे: name@gmail.com");
  const host = v.split("@")[1];
  if (!ENDS.test(v) || v.split("@")[0].length > 40) return bad("This email address does not look right. It should end like gmail.com. Example: name@gmail.com", "यह ईमेल पता सही नहीं लगता। अंत gmail.com जैसा होना चाहिए। जैसे: name@gmail.com");
  if (/gmail|yahoo|outlook|hotmail|rediff/.test(host) && !/^(gmail\.com|yahoo\.(com|co\.in|in)|outlook\.(com|in)|hotmail\.com|rediffmail\.com|rediff\.com)$/.test(host)) return bad(`"${host}" is not an email service I know. Is it gmail.com?`, `"${host}" ईमेल सेवा नहीं लगती। क्या यह gmail.com है?`);
  return /^(gmial|gamil|gmal|gmai|gnail|gmail)\./.test(host) && host !== "gmail.com" ? warn(`Did you mean gmail.com instead of ${host}?`, `${host} की जगह gmail.com तो नहीं?`) : null;
}

const day = (iso) => { const [y, m, d] = iso.split("-").map(Number); return Date.UTC(y, m - 1, d); };
const isDate = (v) => /^\d{4}-\d{2}-\d{2}$/.test(v) && new Date(day(v)).toISOString().slice(0, 10) === v;
const notDate = () => bad("Check the date. It needs a day, a month and a four-digit year.", "तारीख़ देखिए। दिन, महीना और चार अंकों का साल चाहिए।"), ahead = () => bad("This date has not come yet.", "यह तारीख़ अभी आई नहीं है।");
export function age(born, today) { const [a, b, c] = born.split("-").map(Number), [x, y, z] = today.split("-").map(Number); return x - a - (y < b || (y === b && z < c) ? 1 : 0); }
export function born(v, d, now) {
  if (!isDate(v)) return notDate(); if (day(v) > day(now.today)) return ahead();
  const n = age(v, now.today); if (n > 110) return bad("Check the year of birth.", "जन्म का साल फिर देखिए।");
  return n < 18 ? warn("This makes you under 18. Check the year. If it is right, ask a CA before applying.", "इस हिसाब से उम्र 18 से कम है। साल फिर देखिए। सही हो तो आवेदन से पहले CA से पूछिए।") : null;
}
export function began(v, d, now) {
  if (!isDate(v)) return notDate();
  if (d.born && day(v) < day(d.born)) return bad("This is before your date of birth.", "यह आपकी जन्म तारीख़ से पहले की है।");
  return day(v) > day(now.today) ? warn("This date has not come yet. Use it only if the business starts later.", "यह तारीख़ अभी आई नहीं है। कारोबार बाद में शुरू होगा, तभी यह रखिए।") : null;
}
/** CGST Act s.25(1): apply within thirty days of becoming liable. */
export function liable(v, d, now) {
  if (!isDate(v)) return notDate(); if (day(v) > day(now.today)) return ahead();
  if (d.began && day(v) < day(d.began)) return bad("This is before the business started.", "यह कारोबार शुरू होने से पहले की है।");
  const n = Math.round((day(now.today) - day(v)) / 864e5);
  return n > 30 ? warn(`This was ${n} days ago. The law gives 30 days to apply, so talk to a CA about tax for the late days.`, `इसे ${n} दिन हो गए। आवेदन के लिए कानून में 30 दिन हैं, इसलिए देर के दिनों के टैक्स पर CA से बात कीजिए।`) : null;
}

/** First digits of the PIN codes used in each State. Borders are not exact, so a mismatch is only a reason to look again. */
export const PIN = {
  "Delhi": "11", "Haryana": "12 13", "Punjab": "14 15 16", "Chandigarh": "16 14", "Himachal Pradesh": "17", "Jammu and Kashmir": "18 19", "Ladakh": "19", "Uttar Pradesh": "20 21 22 23 24 25 26 27 28",
  "Uttarakhand": "24 26", "Rajasthan": "30 31 32 33 34", "Gujarat": "36 37 38 39", "Dadra and Nagar Haveli and Daman and Diu": "36 39", "Maharashtra": "40 41 42 43 44", "Goa": "40", "Madhya Pradesh": "45 46 47 48", "Chhattisgarh": "49",
  "Telangana": "50", "Andhra Pradesh": "51 52 53", "Karnataka": "56 57 58 59", "Tamil Nadu": "60 61 62 63 64", "Puducherry": "60 53 67", "Kerala": "67 68 69", "Lakshadweep": "68", "West Bengal": "70 71 72 73 74", "Sikkim": "73",
  "Andaman and Nicobar Islands": "74", "Odisha": "75 76 77", "Assam": "78", "Arunachal Pradesh": "79", "Nagaland": "79", "Manipur": "79", "Mizoram": "79", "Tripura": "79", "Meghalaya": "79", "Bihar": "80 81 82 84 85", "Jharkhand": "81 82 83",
};
export function pin(v, state) {
  if (!/^[1-9]\d{5}$/.test(v) || v.endsWith("000")) return bad("This is not a PIN code. A PIN code has 6 digits, like 800020.", "यह PIN कोड नहीं है। PIN कोड में 6 अंक होते हैं, जैसे 800020।");
  return PIN[state] && !PIN[state].split(" ").includes(v.slice(0, 2)) ? warn(`PIN codes in ${state} don't usually start with ${v.slice(0, 2)}. Check the PIN code and the State.`, `${v.slice(0, 2)} से शुरू होने वाले PIN कोड आम तौर पर इस राज्य के नहीं होते। PIN कोड और राज्य फिर देखिए।`) : null;
}
const COMMON = new Set("now then here there they them he she it start started stop can please this that these what why how yes no not done wait listen hello have has had do does did will would was were been you your me my tell say said speak write again come go going get got want know just very so and or the is are of to on ok okay nothing none skip next abhi ab kya nahi haan yahan wahan bolo likho".split(" "));
/** Everyday talk that slipped into a field: "Now", "2023 they start". */
export const talk = (v) => { const w = v.toLowerCase().match(/[a-z]+/g) || []; return w.length > 0 && w.every((x) => COMMON.has(x)); };
/** A name of a place or a shop: it has letters, and it is not everyday talk. */
export const words = (v) => (!/[A-Za-z\u0900-\u097f]{2}/.test(v) ? bad("This needs a name, not only a number.", "यहाँ नाम चाहिए, सिर्फ़ अंक नहीं।") : talk(v) ? bad("This does not look like a name. Please say or type it again.", "यह नाम नहीं लगता। फिर से बोलिए या लिखिए।") : english(v));
export const town = (v) => words(v) || (Object.keys(PIN).some((s) => s.toLowerCase() === v.toLowerCase()) && !/^(delhi|chandigarh|goa|puducherry)$/i.test(v) ? warn("This is the name of a State. Write the town, village or area here.", "यह राज्य का नाम है। यहाँ शहर, गाँव या मोहल्ला लिखिए।") : null);
/** What the first two digits of an HSN code stand for (chapters of the Customs Tariff), so that a wrong code shows. */
const CHAPTER = "live animals|meat|fish|dairy, eggs, honey|other animal products|plants and flowers|vegetables|fruit and nuts|coffee, tea, spices|cereals|flour and starch|oil seeds|gums and resins|plaiting materials|oils and fats|meat and fish preparations|sugar and sweets|cocoa and chocolate|biscuits, noodles, bakery|preserved fruit and vegetables|sauces and other foods|drinks|animal feed|tobacco|salt, stone, cement|ores|fuels|chemicals|chemicals|medicines|fertilisers|paints and dyes|perfume and cosmetics|soap and washing products|glues|matches and fireworks|photographic goods|other chemical products|plastics|rubber|hides and leather|leather goods and bags|furs|wood|cork|basketware|wood pulp|paper|books and printed goods|silk|wool|cotton|other plant fibres|synthetic threads|synthetic fibres|ropes and wadding|carpets|special fabrics|coated fabrics|knitted fabrics|knitted clothes|other clothes|bed linen and made-up textiles|shoes|hats|umbrellas|feathers and artificial flowers|stone and cement articles|ceramics|glass|jewellery|iron and steel|iron and steel articles|copper|nickel|aluminium||lead|zinc|tin|other metals|tools and cutlery|metal fittings and locks|machinery|electrical goods and phones|railway goods|vehicles|aircraft|ships|optical and medical instruments|clocks and watches|musical instruments|arms|furniture and lamps|toys and sports goods|pens and other articles|art and antiques".split("|");
export const chapter = (v) => CHAPTER[Number(v.slice(0, 2)) - 1] || "";
export const hsn = (v) => (/^(\d{2}|\d{4}|\d{6}|\d{8})$/.test(v) ? (chapter(v) ? null : bad("There is no HSN chapter with these first two digits.", "इन पहले दो अंकों वाला कोई HSN अध्याय नहीं है।")) : bad("An HSN code has 2, 4, 6 or 8 digits. Leave it empty if you don't know it.", "HSN कोड में 2, 4, 6 या 8 अंक होते हैं। पता न हो तो खाली छोड़िए।"));
