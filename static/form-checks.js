// Checks on the details a person types into the draft form. Pure functions, no network: they look at the shape of a value and
// at whether two values agree. They cannot tell whether a PAN, a bank account or an address really exists.
// A check returns null (fine), { bad: [en, hi] } (must be fixed) or { warn: [en, hi] } (look again, may be right).
const bad = (en, hi) => ({ bad: [en, hi] }), warn = (en, hi) => ({ warn: [en, hi] });

export const clean = {
  text: (v) => v.replace(/\s+/g, " ").trim(),
  code: (v) => v.replace(/[\s-]+/g, "").toUpperCase(),
  digits: (v) => v.replace(/[\s-]+/g, ""),
  mobile: (v) => v.replace(/[\s()-]+/g, "").replace(/^(\+91|0091|0)(?=\d{10}$)/, "").replace(/^91(?=\d{10}$)/, ""),
  email: (v) => v.trim().toLowerCase(),
};

export const name = (v) => (/^[A-Za-z][A-Za-z .']*$/.test(v) ? null : bad("Write it in English letters, exactly as printed on the PAN card.", "अंग्रेज़ी अक्षरों में लिखिए, ठीक वैसे जैसे PAN कार्ड पर छपा है।"));
export const english = (v) => (/[^\x20-\x7e]/.test(v) ? warn("The real form is filled in English. Please write this in English letters.", "असली फ़ॉर्म अंग्रेज़ी में भरा जाता है। इसे अंग्रेज़ी अक्षरों में लिखिए।") : null);

/** Fourth letter P means a person; the fifth is the first letter of the surname (Income Tax Department, "How PAN is formed"). */
export function pan(v, d) {
  if (!/^[A-Z]{5}\d{4}[A-Z]$/.test(v)) return bad("A PAN has 5 letters, 4 digits and 1 letter, like ABCPS1234K.", "PAN में 5 अक्षर, 4 अंक और 1 अक्षर होता है, जैसे ABCPS1234K।");
  if (v[3] !== "P") return bad("This looks like the PAN of a firm or company. For a shop you own alone, use your own PAN. Its fourth letter is P.", "यह किसी फ़र्म या कंपनी का PAN लगता है। अकेले मालिक की दुकान के लिए अपना PAN दीजिए, जिसका चौथा अक्षर P होता है।");
  if (v.slice(5, 9) === "0000" && !d.sample) return bad("The four digits can't all be zero. Check the card.", "चारों अंक शून्य नहीं हो सकते। कार्ड देखिए।");
  const own = (d.last || d.first || "").trim()[0];
  if (own && v[4] !== own.toUpperCase()) return warn(`The fifth letter is usually the first letter of the surname. Here it is ${v[4]}, but the name starts with ${own.toUpperCase()}. Check both.`, `पाँचवाँ अक्षर आम तौर पर उपनाम का पहला अक्षर होता है। यहाँ ${v[4]} है, पर नाम ${own.toUpperCase()} से शुरू है। दोनों फिर देखिए।`);
  return null;
}
export const mobile = (v) => (/^[6-9]\d{9}$/.test(v) && !/^(\d)\1{9}$/.test(v) ? null : bad("An Indian mobile number has 10 digits and starts with 6, 7, 8 or 9.", "मोबाइल नंबर में 10 अंक होते हैं और वह 6, 7, 8 या 9 से शुरू होता है।"));
export function email(v) {
  if (!/^[^\s@,;]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}$/.test(v)) return bad("This email address is not complete. Example: name@gmail.com", "यह ईमेल पता पूरा नहीं है। जैसे: name@gmail.com");
  const host = v.split("@")[1];
  return /^(gmial|gamil|gmal|gmai|gnail|gmail)\./.test(host) && host !== "gmail.com" ? warn(`Did you mean gmail.com instead of ${host}?`, `${host} की जगह gmail.com तो नहीं?`) : null;
}

const day = (iso) => { const [y, m, d] = iso.split("-").map(Number); return Date.UTC(y, m - 1, d); };
const isDate = (v) => /^\d{4}-\d{2}-\d{2}$/.test(v) && new Date(day(v)).toISOString().slice(0, 10) === v;
const notDate = () => bad("Choose the full date.", "पूरी तारीख़ चुनिए।"), ahead = () => bad("This date has not come yet.", "यह तारीख़ अभी आई नहीं है।");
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
  if (!/^[1-9]\d{5}$/.test(v)) return bad("A PIN code has 6 digits.", "PIN कोड में 6 अंक होते हैं।");
  return PIN[state] && !PIN[state].split(" ").includes(v.slice(0, 2)) ? warn(`PIN codes in ${state} don't usually start with ${v.slice(0, 2)}. Check the PIN code and the State.`, `${v.slice(0, 2)} से शुरू होने वाले PIN कोड आम तौर पर इस राज्य के नहीं होते। PIN कोड और राज्य फिर देखिए।`) : null;
}
export const hsn = (v) => (/^(\d{2}|\d{4}|\d{6}|\d{8})$/.test(v) ? null : bad("An HSN code has 2, 4, 6 or 8 digits. Leave it empty if you don't know it.", "HSN कोड में 2, 4, 6 या 8 अंक होते हैं। पता न हो तो खाली छोड़िए।"));
export const account = (v) => (!/^\d+$/.test(v) ? bad("Use digits only.", "सिर्फ़ अंक लिखिए।") : v.length < 9 || v.length > 18 ? warn("Bank account numbers usually have 9 to 18 digits. Check the passbook.", "खाता नंबर आम तौर पर 9 से 18 अंक का होता है। पासबुक देखिए।") : null);
export const same = (v, d) => (v === d.account ? null : bad("The two account numbers are different.", "दोनों खाता नंबर अलग हैं।"));
export const ifsc = (v) => (/^[A-Z]{4}0[A-Z0-9]{6}$/.test(v) ? null : bad("An IFSC has 11 characters: 4 letters, then a zero, then 6 more. Example: SBIN0001234", "IFSC में 11 अक्षर होते हैं: 4 अक्षर, फिर शून्य, फिर 6 और। जैसे SBIN0001234"));
