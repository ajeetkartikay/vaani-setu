"""Turn one spoken sentence (English, Hindi, Hinglish) into facts and intents. Rules first, no LLM needed.

Reuses khata-vaani's normaliser and Indian number parser ("saadhe teen lakh", "dedh crore", "45 lakh").
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .rules import LAKH, STATES
from .voice.lexicon import NO_WORDS, YES_WORDS
from .voice.numbers import parse_numbers
from .voice.textnorm import has_devanagari, normalize, tokens


def _n(words) -> set[str]:
    return {normalize(w) for w in words}


STATE_ALIASES = {
    "up": "uttar pradesh", "u p": "uttar pradesh", "uttar pradesh": "uttar pradesh", "उत्तर प्रदेश": "uttar pradesh",
    "lucknow": "uttar pradesh", "लखनऊ": "uttar pradesh", "kanpur": "uttar pradesh", "varanasi": "uttar pradesh",
    "mp": "madhya pradesh", "madhya pradesh": "madhya pradesh", "मध्य प्रदेश": "madhya pradesh", "indore": "madhya pradesh",
    "bhopal": "madhya pradesh", "bihar": "bihar", "बिहार": "bihar", "patna": "bihar", "पटना": "bihar",
    "maharashtra": "maharashtra", "महाराष्ट्र": "maharashtra", "mumbai": "maharashtra", "pune": "maharashtra",
    "nagpur": "maharashtra", "मुंबई": "maharashtra", "पुणे": "maharashtra",
    "telangana": "telangana", "तेलंगाना": "telangana", "hyderabad": "telangana", "हैदराबाद": "telangana",
    "tamil nadu": "tamil nadu", "chennai": "tamil nadu", "karnataka": "karnataka", "bengaluru": "karnataka",
    "bangalore": "karnataka", "kerala": "kerala", "gujarat": "gujarat", "गुजरात": "gujarat", "ahmedabad": "gujarat",
    "surat": "gujarat", "rajasthan": "rajasthan", "राजस्थान": "rajasthan", "jaipur": "rajasthan", "जयपुर": "rajasthan",
    "delhi": "delhi", "दिल्ली": "delhi", "haryana": "haryana", "हरियाणा": "haryana", "gurgaon": "haryana",
    "punjab": "punjab", "पंजाब": "punjab", "west bengal": "west bengal", "bengal": "west bengal", "kolkata": "west bengal",
    "odisha": "odisha", "orissa": "odisha", "jharkhand": "jharkhand", "झारखंड": "jharkhand", "ranchi": "jharkhand",
    "chhattisgarh": "chhattisgarh", "छत्तीसगढ़": "chhattisgarh", "raipur": "chhattisgarh", "uttarakhand": "uttarakhand",
    "उत्तराखंड": "uttarakhand", "dehradun": "uttarakhand", "assam": "assam", "असम": "assam", "guwahati": "assam",
    "manipur": "manipur", "मणिपुर": "manipur", "imphal": "manipur", "tripura": "tripura", "त्रिपुरा": "tripura",
    "agartala": "tripura", "mizoram": "mizoram", "nagaland": "nagaland", "meghalaya": "meghalaya", "sikkim": "sikkim",
    "arunachal": "arunachal pradesh", "goa": "goa", "puducherry": "puducherry", "pondicherry": "puducherry",
    "himachal": "himachal pradesh", "हिमाचल": "himachal pradesh", "andhra": "andhra pradesh", "jammu": "jammu and kashmir",
    "kashmir": "jammu and kashmir", "chandigarh": "chandigarh",
}
STATE_ALIASES.update({s: s for s in STATES})
_STATE_KEYS = sorted(((normalize(k), v) for k, v in STATE_ALIASES.items()), key=lambda kv: -len(kv[0]))

GOODS = _n(["kirana", "किराना", "saaman", "samaan", "सामान", "maal", "माल", "goods", "products", "dukaan", "dukan",
            "दुकान", "shop", "store", "retail", "general store", "kapde", "कपड़े", "garments", "medical", "hardware",
            "stationery", "बेचता", "bechta", "bechti", "sell"])
SERVICES = _n(["service", "services", "sewa", "सेवा", "repair", "रिपेयर", "marammat", "मरम्मत", "salon", "tuition",
               "consulting", "recharge", "commission", "कमीशन", "silai", "सिलाई", "tailoring"])
BOTH = _n(["dono", "दोनों", "both"])
NOTIFIED = _n(["ice cream", "icecream", "आइसक्रीम", "आइस क्रीम", "pan masala", "पान मसाला", "gutka", "गुटखा",
               "tobacco", "तंबाकू", "तम्बाकू", "cigarette", "सिगरेट", "beedi", "bidi", "बीड़ी"])
ECOM = _n(["amazon", "flipkart", "meesho", "jiomart", "online", "ऑनलाइन", "website", "app pe", "swiggy", "zomato",
           "blinkit", "zepto", "e commerce", "ecommerce"])
INTER = _n(["dusre rajya", "दूसरे राज्य", "dusre state", "doosre state", "other state", "other states", "outside the state",
            "bahar ke rajya", "बाहर के राज्य", "rajya ke bahar", "राज्य के बाहर", "inter state", "interstate"])
LAST_FY = _n(["pichle saal", "pichhle saal", "पिछले साल", "pichla saal", "last year", "previous year", "last financial year",
              "pichhla saal", "गत वर्ष", "पिछले वर्ष"])
THIS_FY = _n(["is saal", "इस साल", "this year", "current year", "iss saal", "इस वर्ष", "abhi tak", "अब तक"])
NEW_SHOP = _n(["nayi dukaan", "नई दुकान", "new shop", "just started", "abhi shuru", "अभी शुरू", "pehla saal", "पहला साल"])
CHANGE = _n(["actually", "asal mein", "असल में", "galti", "गलती", "sorry", "change", "badlo", "बदलो", "correction",
             "nahi nahi", "नहीं नहीं", "mistake", "wait", "ruko", "रुको"])

# safety and scope
OTP_PASS = _n(["otp", "ओटीपी", "password", "पासवर्ड", "pin", "पिन", "passcode"])
FILE_FOR_ME = _n(["file kar do", "file karo", "फाइल कर दो", "submit kar do", "submit karo", "apply kar do", "apply karo",
                  "bhar do", "भर दो", "file it", "submit it", "apply for me", "file for me", "register me", "register kar do",
                  "रजिस्टर कर दो", "aap hi kar do", "आप ही कर दो"])
APPROVAL = _n(["approve", "approval pakka", "pakka milega", "पक्का मिलेगा", "guarantee", "गारंटी", "mil jayega na",
               "मिल जाएगा ना", "will i get", "will it be approved", "confirm milega"])
ESCALATE_CUES = {
    "notice": _n(["notice", "नोटिस", "summon", "show cause", "raid", "छापा", "penalty notice"]),
    "not_proprietor": _n(["company", "pvt ltd", "private limited", "partnership", "partner", "पार्टनर", "llp", "trust",
                          "society", "huf"]),
    "casual_or_special": _n(["mela", "मेला", "exhibition", "casual", "import", "export", "इंपोर्ट", "एक्सपोर्ट",
                             "reverse charge"]),
    "human_request": _n(["ca se baat", "talk to a person", "human", "insaan", "इंसान", "officer se baat", "agent",
                         "kisi se baat", "किसी से बात", "real person", "ca chahiye"]),
}
QUESTION = _n(["kyon", "kyun", "क्यों", "why", "kaise", "कैसे", "how", "kitne din", "कितने दिन", "kya hai", "क्या है",
               "what", "kab", "कब", "kaun", "कौन", "which", "konsa", "कौनसा", "batao", "बताओ", "explain", "?"])
SCHEME_COMP = _n(["composition", "कंपोजीशन", "kampozishan", "compo"])
SCHEME_REG = _n(["regular", "रेगुलर", "normal scheme"])
DOC_WORDS = {
    "pan": _n(["pan", "पैन"]), "aadhaar": _n(["aadhaar", "aadhar", "आधार"]), "photo": _n(["photo", "फोटो", "photograph"]),
    "rent_agreement": _n(["rent agreement", "kiraya nama", "किरायानामा", "lease", "agreement", "एग्रीमेंट"]),
    "electricity_bill": _n(["bijli bill", "बिजली बिल", "electricity bill", "light bill", "बिजली"]),
    "property_tax": _n(["property tax", "house tax", "गृहकर", "khata", "registry", "रजिस्ट्री"]),
    "consent_letter": _n(["consent letter", "sahmati patra", "सहमति पत्र", "noc"]),
    "bank_proof": _n(["cheque", "चेक", "passbook", "पासबुक", "bank statement"]),
}
PREMISES = {"own": _n(["apni", "अपनी", "own", "khud ki", "खुद की", "malik", "मालिक"]),
            "rented": _n(["kiraye", "किराये", "किराए", "rent", "rented", "kiraya", "किराया"]),
            "consent": _n(["papa ki", "पापा की", "father", "family", "rishtedar", "relative", "रिश्तेदार", "bhai ki",
                           "free", "consent"])}


@dataclass
class Heard:
    text: str
    lang: str | None
    facts: dict = field(default_factory=dict)
    yes: bool = False
    no: bool = False
    change: bool = False
    question: bool = False
    otp: bool = False
    aadhaar_number: bool = False
    file_request: bool = False
    approval_request: bool = False
    escalate: list[str] = field(default_factory=list)
    docs_have: set[str] = field(default_factory=set)
    docs_missing: set[str] = field(default_factory=set)
    premises: str | None = None
    numbers: list[float] = field(default_factory=list)


def _has(norm: str, words: set[str]) -> bool:
    padded = f" {norm} "
    return any(f" {w} " in padded for w in words)


HINGLISH = _n(["hai", "hoon", "hu", "mein", "ka", "ki", "ke", "nahi", "haan", "saal", "dukaan", "kar", "karta", "bhi",
               "kya", "mera", "meri", "mere", "lakh", "hain", "toh", "aur", "karo", "dijiye", "hoga", "tha", "thi", "pe", "se", "na", "milega", "pakka", "mujhe", "kitne", "din", "lagte", "aap", "hi", "do"])


def _find(toks: list[str], phrases: set[str]) -> list[tuple[int, int]]:
    """(start, end) token positions of every phrase occurrence."""
    out = []
    for ph in phrases:
        pt = ph.split()
        for i in range(len(toks) - len(pt) + 1):
            if toks[i:i + len(pt)] == pt:
                out.append((i, i + len(pt)))
    return out


ENGLISH = _n(["i", "my", "the", "is", "are", "have", "a", "and", "we", "do", "in", "this", "last", "year", "sell", "shop",
               "about", "of", "from", "what", "how", "will", "it", "to", "not", "yes", "no", "own", "all", "there"])


def detect_lang(text: str) -> str | None:
    """'hi' for Devanagari or clear Hinglish, 'en' for clear English, None if too short to tell (keep the session's)."""
    if has_devanagari(text):
        return "hi"
    toks = tokens(text)
    hi = sum(t in HINGLISH for t in toks)
    en = sum(t in ENGLISH for t in toks)
    if hi >= 2 and hi >= en:
        return "hi"
    if en >= 2 and en > hi:
        return "en"
    return None


def _turnover_value(v: float) -> float:
    """A bare small number for turnover is almost always lakh ('pachas' -> 50 lakh). The read-back confirms it."""
    return v * LAKH if v < 1000 else v


def hear(text: str, expecting: str | None = None) -> Heard:
    norm = normalize(text)
    toks = norm.split()
    h = Heard(text=text, lang=detect_lang(text))
    tokset = set(toks)
    h.yes = bool(tokset & YES_WORDS) and not (tokset & NO_WORDS)
    h.no = bool(tokset & NO_WORDS)
    h.change = _has(norm, CHANGE)
    h.question = _has(norm, QUESTION) or text.strip().endswith("?")
    h.otp = _has(norm, OTP_PASS)
    h.aadhaar_number = bool(re.search(r"(?<!\d)\d{4}\s?\d{4}\s?\d{4}(?!\d)", text)) and _has(norm, DOC_WORDS["aadhaar"]) \
        or bool(re.search(r"(?<!\d)\d{12}(?!\d)", re.sub(r"\s", "", text)))
    h.file_request = _has(norm, FILE_FOR_ME)
    h.approval_request = _has(norm, APPROVAL)
    for k, words in ESCALATE_CUES.items():
        if _has(norm, words):
            h.escalate.append(k)

    # state
    for key, state in _STATE_KEYS:
        if _has(norm, {key}):
            h.facts["state"] = state
            break

    # supply kind
    g, s = _has(norm, GOODS), _has(norm, SERVICES)
    if _has(norm, BOTH) or (g and s):
        h.facts["supply_kind"] = "both"
    elif s and not g:
        h.facts["supply_kind"] = "services"
    elif g:
        h.facts["supply_kind"] = "goods"

    if _has(norm, NOTIFIED):
        h.facts["notified_goods"] = True
    if _has(norm, ECOM):
        h.facts["ecommerce"] = not (h.no and expecting == "ecommerce")
    if _has(norm, INTER):
        h.facts["inter_state"] = not (h.no and expecting == "inter_state" and not h.yes)
    if _has(norm, SCHEME_COMP):
        h.facts["wants_scheme"] = "composition"
    elif _has(norm, SCHEME_REG):
        h.facts["wants_scheme"] = "regular"

    # numbers, tied to a year cue when one is said next to them
    spans = [sp for sp in parse_numbers(toks) if sp.value > 0]
    h.numbers = [sp.value for sp in spans]
    if spans and not h.aadhaar_number:
        cues = [(a, b, "turnover_last") for a, b in _find(toks, LAST_FY)] + \
               [(a, b, "turnover_current") for a, b in _find(toks, THIS_FY)]
        for idx, sp in enumerate(spans):
            before = [c for c in cues if c[1] <= sp.start and sp.start - c[1] <= 5
                      and not any(o.start >= c[1] and o.end <= sp.start for o in spans)]
            nxt_start = spans[idx + 1].start if idx + 1 < len(spans) else len(toks)
            after = [c for c in cues if c[0] >= sp.end and c[0] - sp.end <= 3 and c[1] <= nxt_start]
            cue = max(before, key=lambda c: c[1])[2] if before else (min(after)[2] if after else None)
            if cue and cue not in h.facts:
                h.facts[cue] = _turnover_value(sp.value)
            elif expecting in ("turnover_current", "turnover_last") and expecting not in h.facts:
                h.facts[expecting] = _turnover_value(sp.value)
            elif expecting == "service_income":
                h.facts["service_income"] = _turnover_value(sp.value)
            elif expecting == "b2b_monthly_tax":
                h.facts["b2b_monthly_tax"] = sp.value * (LAKH if sp.value < 100 and _has(norm, {"lakh", "लाख"}) else 1)
            elif "turnover_current" not in h.facts and _has(norm, _n(["turnover", "टर्नओवर", "bikri", "बिक्री", "sale", "sales", "dhanda", "धंधा"])):
                h.facts["turnover_current"] = _turnover_value(sp.value)
    if _has(norm, NEW_SHOP) and "turnover_last" not in h.facts:
        h.facts["turnover_last"] = 0.0
    # zero answers: "kuch nahi", "nil", "none"
    if expecting in ("turnover_last", "service_income", "b2b_monthly_tax") and expecting not in h.facts \
            and _has(norm, _n(["0", "kuch nahi", "कुछ नहीं", "zero", "nil", "none", "shunya", "शून्य", "nahi tha", "नहीं था"])):
        h.facts[expecting] = 0.0

    # documents
    for doc, words in DOC_WORDS.items():
        if _has(norm, words):
            (h.docs_missing if h.no else h.docs_have).add(doc)
    for kind, words in PREMISES.items():
        if _has(norm, words):
            h.premises = kind
            break

    # bare yes/no answers a boolean slot
    if expecting in ("inter_state", "ecommerce", "notified_goods", "other_reg_same_state", "aadhaar_ok") \
            and expecting not in h.facts and (h.yes or h.no):
        h.facts[expecting] = bool(h.yes)
    return h
