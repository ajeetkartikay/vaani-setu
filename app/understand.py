"""Turn one spoken sentence (English, Hindi, Hinglish) into facts and intents. Rules first, no LLM needed.

Reuses khata-vaani's normaliser and Indian number parser ("saadhe teen lakh", "dedh crore", "45 lakh").
"""
from __future__ import annotations

import difflib
import json
import os
import re
from functools import lru_cache
from dataclasses import dataclass, field

from .replies import STATE_HI
from .rules import LAKH, NO_UPPER, STATES
from .sounds import core, states_like
from .voice import regional as G
from .voice.lexicon import MULTIPLIERS, NO_WORDS, NUMBER_WORDS, YES_WORDS
from .voice.numbers import parse_numbers
from .voice.textnorm import has_bengali, has_devanagari, has_tamil, normalize, phonetic_key, tokens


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
    "kashmir": "jammu and kashmir", "chandigarh": "chandigarh", "bombay": "maharashtra", "calcutta": "west bengal", "bangluru": "karnataka",
    "banglore": "karnataka", "lakhnau": "uttar pradesh", "lukhnow": "uttar pradesh",
}
STATE_ALIASES.update({s: s for s in STATES})
STATE_ALIASES.update({hi: s for s, hi in STATE_HI.items()} | {"अंडमान निकोबार": "andaman and nicobar islands", "andaman and nicobar": "andaman and nicobar islands",
                      "दादरा और नगर हवेली": "dadra and nagar haveli and daman and diu", "दमन और दीव": "dadra and nagar haveli and daman and diu"})
STATE_ALIASES.update(G.STATE_WORDS)
# larger towns, so that "Gaya" or "मेरठ" is enough. Names shared by towns in two States are left out.
for _state, _towns in {
    "uttar pradesh": "ghaziabad गाजियाबाद noida नोएडा agra आगरा meerut मेरठ prayagraj प्रयागराज allahabad इलाहाबाद bareilly बरेली aligarh अलीगढ़ moradabad मुरादाबाद gorakhpur गोरखपुर jhansi झांसी mathura मथुरा ayodhya अयोध्या saharanpur सहारनपुर कानपुर वाराणसी banaras बनारस",
    "bihar": "muzaffarpur मुजफ्फरपुर bhagalpur भागलपुर darbhanga दरभंगा purnia पूर्णिया begusarai बेगूसराय siwan सिवान chapra छपरा motihari मोतिहारी",
    "madhya pradesh": "इंदौर भोपाल gwalior ग्वालियर jabalpur जबलपुर ujjain उज्जैन rewa रीवा satna सतना",
    "maharashtra": "नागपुर nashik नासिक thane ठाणे kolhapur कोल्हापुर solapur सोलापुर amravati अमरावती",
    "gujarat": "अहमदाबाद सूरत vadodara वडोदरा rajkot राजकोट bhavnagar jamnagar जामनगर",
    "rajasthan": "jodhpur जोधपुर udaipur उदयपुर कोटा bikaner बीकानेर ajmer अजमेर alwar अलवर",
    "haryana": "gurugram गुरुग्राम गुड़गांव faridabad फरीदाबाद panipat पानीपत ambala अंबाला rohtak रोहतक hisar हिसार karnal करनाल",
    "punjab": "ludhiana लुधियाना amritsar अमृतसर jalandhar जालंधर patiala पटियाला bathinda बठिंडा",
    "jharkhand": "रांची jamshedpur जमशेदपुर dhanbad धनबाद bokaro बोकारो deoghar देवघर",
    "chhattisgarh": "रायपुर bhilai भिलाई bilaspur बिलासपुर durg", "uttarakhand": "देहरादून haridwar हरिद्वार rishikesh haldwani हल्द्वानी",
    "west bengal": "कोलकाता howrah हावड़ा siliguri सिलीगुड़ी durgapur asansol", "odisha": "ओडिशा bhubaneswar भुवनेश्वर cuttack कटक rourkela",
    "karnataka": "कर्नाटक बेंगलुरु बैंगलोर mysuru mysore मैसूर hubli mangaluru mangalore", "kerala": "केरल kochi कोच्चि thiruvananthapuram trivandrum kozhikode",
    "tamil nadu": "तमिलनाडु tamilnadu चेन्नई coimbatore madurai मदुरै salem tiruchirappalli trichy", "telangana": "warangal nizamabad",
    "andhra pradesh": "vijayawada विजयवाड़ा visakhapatnam vizag guntur tirupati nellore", "assam": "गुवाहाटी dibrugarh silchar jorhat",
    "himachal pradesh": "shimla शिमला solan dharamshala", "jammu and kashmir": "srinagar श्रीनगर जम्मू कश्मीर", "goa": "गोवा panaji",
    "chandigarh": "चंडीगढ़", "delhi": "dilli नई_दिल्ली"}.items():
    STATE_ALIASES.update({t.replace("_", " "): _state for t in _towns.split()})
_STATE_KEYS = sorted(((normalize(k), v) for k, v in STATE_ALIASES.items()), key=lambda kv: -len(kv[0]))

GOODS = _n(["kirana", "saamaan", "samaan", "saman", "किराना", "saaman", "samaan", "सामान", "maal", "माल", "goods", "products", "dukaan", "dukan",
            "दुकान", "shop", "store", "retail", "general store", "kapde", "कपड़े", "garments", "medical", "hardware",
            "stationery", "बेचता", "bechta", "bechti", "sell", "selling", "grocery", "groceries", "parchun", "परचून", "clothes", "shoes", "joote",
            "जूते", "furniture", "फर्नीचर", "jewellery", "electronics", "books", "किताबें", "toys", "cosmetics", "sweets", "mithai", "मिठाई", "bakery",
            "medicines", "dawai", "दवाई", "bartan", "बर्तन", "trader", "trading", "wholesale", "बेचती", "बेचना", "बेचते", "bechte", "खिलौने", "cement"])
SERVICES = _n(["service", "services", "sewa", "सेवा", "repair", "रिपेयर", "marammat", "मरम्मत", "salon", "tuition",
               "consulting", "recharge", "commission", "कमीशन", "silai", "सिलाई", "tailoring", "parlour", "parlor", "पार्लर", "plumber",
               "electrician", "barber", "coaching", "कोचिंग", "photocopy", "फोटोकॉपी", "xerox", "printing", "laundry", "ड्राई क्लीन",
               "सर्विस", "सर्विसेज", "सेवाएं", "tailor", "दर्जी", "darzi", "mechanic", "मैकेनिक", "सैलून", "ट्यूशन", "रिचार्ज"])
BOTH = _n(["dono", "दोनों", "both", "donon", "दोनो", "goods and services", "saaman aur service"])
# Goods and services named together. Chrome writes "goods" as "good", so that counts when something joins it to the service.
_G, _S = r"(?:goods?|gud|saa?maa?n|saaman|maal|products?|सामान|माल)", r"(?:services?|sewa|seva|repair(?:ing)?|सेवाएं|सेवाएँ|सेवा|सर्विसेज|सर्विस|रिपेयरिंग|रिपेयर)"
_NOT = r"(?:nahi|nahin|nahee|नहीं|नही|नहि)"
_GOOD_HEARD = re.compile(rf"(?<!\S)(?:good|gud)(?: \S+){{0,2}} (?:as well as|and|also|plus|with|aur|और|ke saath|के साथ)(?: \S+){{0,4}} {_S}(?!\S)|(?<!\S){_S}(?: \S+){{0,2}} (?:as well as|and|also|plus|with|aur|और)(?: (?:i|sell|also|we)){{0,3}} (?:good|gud)(?!\S)")
_SERVICE_TOO = re.compile(rf"(?<!\S){_S} (?:bhi|भी|also|too|as well)(?!\S)|(?<!\S)(?:also|bhi|भी) (?:\S+ ){{0,3}}{_S}(?!\S)|(?<!\S){_S}(?: \S+)? (?:too|as well)$")
_NOT_ONLY = re.compile(rf"(?<!\S)not (?:only|just)(?!\S)|(?<!\S)(?:sirf|only|keval|bas|सिर्फ|सिर्फ़|केवल) \S+ {_NOT}(?!\S)")


def _one_kind(norm: str, asked: bool) -> str | None:
    """"Goods, not services": the one that was refused is left out. With only a refusal, the other one is meant if that was the question."""
    if _NOT_ONLY.search(norm):
        return None
    verb, before = r"(?: (?:sell|provide|give|do|offer|any|have)){0,2}", r"(?:not|don t|dont|do not|never|without)"

    def refused(kind: str) -> bool:                    # a "no" that opens the sentence answers the question before it
        return bool(re.search(rf"(?:\S+ no|(?<!\S){before}){verb} {kind}(?!\S)|(?<!\S){kind}(?: (?:ka|ki|का|की|kaam|काम|bechta|बेचता|deta|देता)){{0,2}} {_NOT}(?!\S)", norm))
    no_g, no_s = refused(_G), refused(_S)
    if no_g == no_s:
        return None
    other = re.search(rf"(?<!\S){_S if no_g else _G}(?!\S)", norm)
    return ("services" if no_g else "goods") if other or asked else None


# "leta bhi hoon, bechta bhi hoon": trades, but may or may not also do paid work. Speech engines also write "लेट भी हूं", "भेजता"
TAKES = _n(["leta", "lete", "लेता", "लेते", "लेट", "kharidta", "kharidte", "खरीदता", "खरीदते", "buy", "deta", "dete", "देता", "देते"])
GIVES = _n(["bechta", "bechte", "बेचता", "बेचते", "bhejta", "bhejte", "भेजता", "भेजते", "sell", "send", "becha", "बेच"])
ABROAD = _n(["pakistan", "पाकिस्तान", "nepal", "नेपाल", "bangladesh", "बांग्लादेश", "china", "चीन", "america", "usa", "अमेरिका", "dubai", "दुबई",
             "uae", "sri lanka", "श्रीलंका", "bhutan", "भूटान", "london", "uk", "canada", "कनाडा", "australia", "singapore", "russia", "japan",
             "england", "germany", "france", "afghanistan", "myanmar", "foreign", "videsh", "विदेश"])
NOTIFIED = _n(["ice cream", "icecream", "आइसक्रीम", "आइस क्रीम", "pan masala", "paan masala", "पान मसाला", "gutka", "गुटखा",
               "tobacco", "तंबाकू", "तम्बाकू", "cigarette", "cigarettes", "सिगरेट", "beedi", "bidi", "बीड़ी"])
EXEMPT = _n(["doodh", "दूध", "milk", "sabzi", "sabji", "सब्ज़ी", "सब्जी", "vegetables", "vegetable", "fal", "फल", "fruits",
             "anda", "ande", "अंडे", "eggs", "loose atta", "khula anaaj"])
ONLY = _n(["sirf", "सिर्फ़", "सिर्फ", "only", "keval", "केवल", "bas"])
UNKNOWN = _n(["pata nahi", "पता नहीं", "nahi pata", "नहीं पता", "don't know", "dont know", "do not know", "not sure",
              "maloom nahi", "मालूम नहीं", "malum nahi", "shayad", "शायद", "pakka nahi", "पक्का नहीं", "no idea"])
PREV_GSTIN = _n(["pehle gst", "पहले gst", "purana gst", "पुराना gst", "pehle liya tha", "पहले लिया था", "cancel ho gaya",
                 "band ho gaya", "बंद हो गया", "रद्द हो गया", "previous gst", "old gstin", "had a gst", "cancelled"])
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
                  "रजिस्टर कर दो", "aap hi kar do", "आप ही कर दो", "gst bana do", "gst bana doge", "gst bana dijiye", "gst बना दो",
                  "gst बना दोगे", "gst बना देंगे", "जीएसटी बना दो", "gst karwa do", "gst karwa doge", "gst करवा दो", "जीएसटी करवा दो"])
APPROVAL = _n(["approve", "approval pakka", "pakka milega", "पक्का मिलेगा", "guarantee", "गारंटी", "mil jayega na",
               "मिल जाएगा ना", "will i get", "will it be approved", "be approved", "get approved", "approve hoga", "approve ho jayega", "अप्रूव होगा", "अप्रूव हो जाएगा", "मंजूर होगा", "मंजूर हो जाएगा", "confirm milega"])
ESCALATE_CUES = {
    "notice": _n(["notice", "नोटिस", "summon", "show cause", "raid", "छापा", "penalty notice"]),
    "not_proprietor": _n(["company", "pvt ltd", "private limited", "partnership", "partner", "पार्टनर", "llp", "trust",
                          "society", "huf"]),
    "casual_or_special": _n(["mela", "मेला", "exhibition", "casual", "import", "export", "इंपोर्ट", "एक्सपोर्ट",
                             "reverse charge"]),
    "cooked_food": _n(["restaurant", "रेस्टोरेंट", "रेस्तरां", "dhaba", "ढाबा", "hotel", "होटल", "canteen", "कैंटीन", "catering", "कैटरिंग", "tiffin",
                       "टिफिन", "chai ki dukaan", "chai ki dukan", "चाय की दुकान", "tea stall", "cafe", "कैफे", "food stall"]),
    "human_request": _n(["ca se baat", "talk to a person", "human", "insaan", "इंसान", "officer se baat", "agent",
                         "kisi se baat", "किसी से बात", "real person", "ca chahiye"]),
}
QUESTION = _n(["kyon", "kyun", "क्यों", "why", "kaise", "कैसे", "how", "kitne din", "कितने दिन", "kya hai", "क्या है",
               "what", "kab", "कब", "kaun", "कौन", "which", "konsa", "कौनसा", "batao", "बताओ", "explain", "?",
               "kya", "क्या", "kaisa", "kaisi", "कैसा", "कैसी", "kitna", "kitni", "kitne", "कितना", "कितनी", "कितने", "kahan", "कहां", "where", "when", "who", "can i", "do i", "should i",
               "is there", "does", "tell me", "samjhao", "समझाओ", "matlab", "मतलब", "bataiye", "बताइए", "kis", "किस", "what's"])
SCHEME_COMP = _n(["composition", "कंपोजीशन", "kampozishan", "compo"])
SCHEME_REG = _n(["regular", "रेगुलर", "normal scheme"])
# words that mean a company only when the speaker is talking about their own business, not a supplier
SELF = _n(["we are", "i am", "our", "my", "meri", "mera", "hamari", "hamara", "hum", "main", "मेरी", "मेरा", "हमारी", "हमारा", "हम",
           "मैं", "hai", "है", "firm", "फर्म", "फ़र्म", "is a", "run a"])
SUPPLIER = re.compile(r"\b(company|partner|agent|pvt ltd|limited)\b\s+(se|ka|ke|ki|ko|from)\b|(कंपनी|कम्पनी)\s+(से|का|के|की|को)(?=\s|$)|from (a |the )?company")
ESCALATE_CUES["not_proprietor"] = (ESCALATE_CUES["not_proprietor"] - _n(["society", "partner"])) | G.PARTNERSHIP | _n(["कंपनी", "कम्पनी"])
ESCALATE_CUES["human_request"] = (ESCALATE_CUES["human_request"] - _n(["agent"])) | G.HUMAN
ESCALATE_CUES["notice"] |= G.NOTICE
DOC_WORDS = {
    "pan": _n(["pan", "पैन"]), "aadhaar": _n(["aadhaar", "aadhar", "आधार"]), "photo": _n(["photo", "फोटो", "photograph"]),
    "rent_agreement": _n(["rent agreement", "kiraya nama", "किरायानामा", "lease", "agreement", "एग्रीमेंट", "एग्रीमेंट"]),
    "bill": _n(["bijli bill", "बिजली बिल", "electricity bill", "light bill", "बिजली", "bijli", "pani bill", "water bill",
                "property tax", "house tax", "गृहकर", "khata", "registry", "रजिस्ट्री", "bill", "बिल"]),
    "id_proof": _n(["id proof", "id", "पहचान पत्र", "pehchan patra", "identity proof", "voter id"]),
    "consent_letter": _n(["consent letter", "sahmati patra", "सहमति पत्र", "noc"]),
    "affidavit": _n(["affidavit", "शपथ पत्र", "halafnama", "हलफनामा", "shapath patra"]),
    "bank_proof": _n(["cheque", "चेक", "passbook", "पासबुक", "bank statement"]),
}
OWNER_CTX = _n(["malik", "maalik", "मालिक", "makaan maalik", "makan malik", "landlord", "owner", "owner's", "lessor",
                "papa", "पापा", "father", "bhai", "भाई"])
AGREEMENT_UNREG = _n(["registered nahi", "रजिस्टर्ड नहीं", "unregistered", "not registered", "notary", "नोटरी",
                      "registry nahi", "रजिस्ट्री नहीं", "notarised", "notarized"])
NO_AGREEMENT = G.NO_AGREEMENT
PREMISES = {"rented": _n(["kiraye", "किराये", "किराए", "rent", "rented", "kiraya", "किराया", "lease"]),
            "consent": _n(["papa ki", "पापा की", "father", "family", "rishtedar", "relative", "रिश्तेदार", "bhai ki",
                           "consent", "wife", "patni", "पत्नी"]),
            "own": _n(["apni", "अपनी", "own", "khud ki", "खुद की", "meri apni"])}


# regional and Devanagari vocabulary joins the Hindi/English sets
GOODS |= G.GOODS; SERVICES |= G.SERVICES; BOTH |= G.BOTH; NOTIFIED |= G.NOTIFIED; EXEMPT |= G.EXEMPT; ONLY |= G.ONLY  # noqa: E702
UNKNOWN |= G.UNKNOWN; PREV_GSTIN |= G.PREV_GSTIN; ECOM |= G.ECOM; INTER |= G.INTER; LAST_FY |= G.LAST_FY  # noqa: E702
NEW_SHOP |= G.NEW_SHOP; CHANGE |= G.CHANGE; OTP_PASS |= G.OTP; FILE_FOR_ME |= G.FILE_FOR_ME; APPROVAL |= G.APPROVAL  # noqa: E702
QUESTION |= G.QUESTION; SCHEME_COMP |= G.COMPOSITION; SCHEME_REG |= G.REGULAR; OWNER_CTX |= G.OWNER  # noqa: E702
AGREEMENT_UNREG |= G.UNREGISTERED
YES = YES_WORDS | G.YES
NO = NO_WORDS | G.NO | _n(["not", "don't", "dont", "नहिं"])
for _k, _v in G.DOCS.items():
    DOC_WORDS.setdefault(_k, set()).update(_v)
PREMISES = {"inherited": G.INHERITED} | PREMISES
PREMISES["consent"] |= _n(f"{who} {of} {name}" for whos, of, name in (("papa pitaji pita mummy maa bhai biwi patni pati wife husband chacha", "ke", "naam"),
                                                                     ("पापा पिताजी पिता मम्मी माँ मां माताजी भाई पत्नी बीवी पति चाचा", "के", "नाम")) for who in whos.split())
PREMISES["own"] |= _n(["mere naam", "मेरे नाम", "my name"])
PREMISES["rented"] |= G.RENTED; PREMISES["consent"] |= G.CONSENT; PREMISES["own"] |= G.OWN  # noqa: E702
ALL_NUMBERS = dict(G.NUMBERS) | dict(NUMBER_WORDS)
MONEY = set(MULTIPLIERS) | set(G.MULTIPLIERS)
APPROX = _n(["lagbhag", "लगभग", "karib", "kareeb", "करीब", "aas paas", "आस पास", "आसपास", "about", "around", "roughly", "approximately",
             "almost", "takriban", "तकरीबन", "andazan", "अंदाज़न", "साधारण", "अंदाजे", "সাধারণত", "প্রায়", "சுமார்", "ஏறக்குறைய"])
MORE = _n(["se zyada", "se jyada", "से ज़्यादा", "से ज्यादा", "से अधिक", "se upar", "से ऊपर", "more than", "above", "over", "पेक्षा जास्त", "এর বেশি", "র বেশি",
           "বেশি", "க்கு மேல்", "மேல்"])
LESS = _n(["se kam", "से कम", "se neeche", "से नीचे", "less than", "below", "under", "पेक्षा कमी", "এর কম", "র কম", "কম", "க்கு கீழ்", "கீழ்", "குறைவு"])
BETWEEN = _n(["se", "से", "to", "ते", "থেকে", "முதல்", "aur", "और", "and", "ya", "या"])
BETWEEN_CUE = _n(["ke beech", "के बीच", "between", "beech", "बीच", "दरम्यान", "মধ্যে", "இடையில்"])
MONTHLY = _n(["har mahine", "हर महीने", "mahine ka", "महीने का", "mahine ki", "महीने की", "mahine mein", "महीने में", "a month", "per month", "every month", "monthly",
              "दर महिन्याला", "महिन्याला", "মাসে", "প্রতি মাসে", "மாதம்", "மாதத்துக்கு"])
DAILY = _n(["a day", "per day", "every day", "daily", "one day", "roz", "rozana", "roz ka", "har din", "ek din", "din ka", "रोज़", "रोज", "रोज़ाना", "रोजाना", "हर दिन", "एक दिन", "दिन का", "दिन में", "दिन की"])
NOT_MONEY = _n(["percent", "%", "परसेंट", "प्रतिशत", "फीसदी", "फ़ीसदी", "per cent", "टक्के", "শতাংশ", "சதவீதம்", "saal", "साल", "years", "year", "mahine", "months",
                "महीने", "din", "दिन", "days", "dukaan", "dukan", "दुकान", "दुकानें", "shops", "shop", "log", "लोग", "people", "baje", "बजे", "number", "नंबर"])
MONEY_WORDS = _n(["turnover", "टर्नओवर", "टर्न ओवर", "bikri", "बिक्री", "sale", "sales", "सेल", "सेल्स", "dhanda", "धंधा", "विक्री", "उलाढाल", "বিক্রি", "টার্নওভার",
                  "விற்பனை", "டர்னோவர்", "karobar", "कारोबार", "kamai", "कमाई"])


@dataclass
class Heard:
    text: str
    lang: str | None
    facts: dict = field(default_factory=dict)
    yes: bool = False
    no: bool = False
    home_only: bool = False                     # "only in Bihar", "not outside Bihar", said about sales to other States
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
    agreement_registered: bool | None = None
    unknown: bool = False
    numbers: list[float] = field(default_factory=list)
    bounds: dict = field(default_factory=dict)          # fact -> [low, high] when a range or "about" was said
    unclear_number: bool = False                        # heard "... lakh" but not how many
    loanwords: list[str] = field(default_factory=list)  # English business words inside Indian-language speech
    code_mixed: bool = False
    place_guess: bool = False                            # the State was worked out from its sound
    places_near: list[str] = field(default_factory=list)  # States to offer when the name was not clear, or when two were named
    place_unknown: str | None = None                    # a place was named, and it is not one we know
    need_question: bool = False                         # "do I need GST?"
    no_agreement: bool = False
    warehouse: bool = False
    first_person: bool = False                          # talks about their own shop, so facts in the sentence count
    abroad: bool = False
    trades: bool = False                                # buys and sells; says nothing about services

    @property
    def intent(self) -> str:
        """One label for the state machine, the evidence panel and the evaluation set."""
        if self.otp or self.aadhaar_number:
            return "shares_secret"
        if self.file_request:
            return "asks_to_file"
        if self.approval_request:
            return "asks_for_guarantee"
        if "human_request" in self.escalate:
            return "asks_for_person"
        if self.escalate:
            return "out_of_scope_case"
        if self.need_question:
            return "asks_if_needed"
        if self.change and self.facts:
            return "corrects_fact"
        if self.facts:
            return "gives_fact"
        if self.docs_have or self.docs_missing or self.premises:
            return "gives_documents"
        if self.yes or self.no:
            return "answers_yes_no"
        if self.unknown:
            return "does_not_know"
        if self.question:
            return "asks_question"
        return "unclear"


# Speech recognition writes one sentence in two scripts: "agreement registered नहीं है, बिजली bill है". The phrases above are in one
# script each, so a mixed sentence is also read with its common Hindi words in English letters.
LATIN = {normalize(a): b for a, b in (x.split("=") for x in """नहीं=nahi नही=nahi है=hai हैं=hain बिना=bina कोई=koi बिजली=bijli बिल=bill पानी=pani मकान=makaan मालिक=maalik किराये=kiraye किराए=kiraye किराया=kiraya
    एग्रीमेंट=agreement रजिस्टर्ड=registered रजिस्टर=registered रजिस्ट्री=registry फोटो=photo आधार=aadhaar पैन=pan सहमति=consent अपनी=apni पापा=papa पान=pan मसाला=masala का=ka की=ki के=ke को=ko से=se में=mein
    पर=par पे=pe दूसरे=doosre राज्य=rajya बाहर=bahar ऑनलाइन=online पिछले=pichle इस=is साल=saal नया=naya नई=nayi दुकान=dukaan सिर्फ=sirf दूध=doodh सब्जी=sabzi बंद=band हो=ho गया=gaya कैंसल=cancel
    पहले=pehle था=tha लिया=liya नंबर=number करो=karo कर=kar दो=do भर=bhar भरो=bharo बेचता=bechta बेचते=bechte भेजते=bhejte माल=maal और=aur भी=bhi नोटिस=notice आया=aaya""".split())}


def _latin(norm: str) -> str | None:
    if not (re.search("[a-z]", norm) and re.search("[\u0900-\u097f]", norm)):
        return None
    out = " ".join(LATIN.get(t, t) for t in norm.split())
    return re.sub(r"\bregister(?= nahi\b)", "registered", out)


def _has(norm: str, words: set[str]) -> bool:
    padded, mixed = f" {norm} ", _latin(norm)
    return any(f" {w} " in padded for w in words) or bool(mixed) and any(f" {w} " in f" {mixed} " for w in words)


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


# How a thing named in the sentence is turned down: English says it before ("don't sell tobacco"), Hindi after ("tobacco nahi")
_BEFORE = _n(["not", "don", "dont", "doesn", "never", "without", "stopped", "neither"])
_AFTER = _n(["nahi", "nahin", "nahee", "नहीं", "नही", "नहि"])
_TURN = _n(["but", "only", "instead", "lekin", "magar", "sirf", "लेकिन", "मगर", "सिर्फ"])
_SPEAKER = _n(["i", "we", "main", "hum", "मैं", "हम"])
MY_STATE = _n(["my state", "same state", "own state", "apne rajya", "apne state", "अपने राज्य", "अपने स्टेट", "local", "लोकल"])
NONE_OF_THEM = _n(["never", "neither", "none", "none of these", "none of them", "nothing", "koi nahi", "कोई नहीं", "kabhi nahi", "कभी नहीं"])


def _does(norm: str, words: set[str], asked: bool) -> bool | None:
    """Is a thing from `words` done (True) or turned down (False)? None when it is not named. One that is done is enough:
    "not tobacco, only ice cream" is a yes."""
    if not _has(norm, words):
        return None
    for x in UNKNOWN:                                  # the "nahi" of "pata nahi" turns nothing down
        norm = f" {norm} ".replace(f" {x} ", " ").strip()
    toks = norm.split()
    hits = _find(toks, words)
    if not hits:                                       # only the other script's spelling matched
        toks = _latin(norm).split()
        hits = _find(toks, words)

    def refused(a: int, b: int) -> bool:
        for j in range(max(0, a - 7), a):
            if (toks[j] in _BEFORE or toks[j] == "no" and (j or a == 1)) and not set(toks[j + 1:a]) & _TURN:
                return True
        if any(toks[j] in _AFTER for j in range(max(1, a - 2), a)) and not any(e <= a - 1 for _, e in hits):
            return True
        later = min([s for s, _ in hits if s >= b], default=len(toks))
        return any(toks[j] in _AFTER for j in range(b, min(b + 4, later)) if not set(toks[b:j]) & _TURN)
    if all(refused(a, b) for a, b in hits):
        return False
    opens_with_no = asked and toks[0] in NO and len(toks) > 1 and toks[1] not in _SPEAKER and not set(toks) & _TURN
    return not opens_with_no


_NO_MORE = re.compile(rf"(?<!\S)(?:not|no|never) (?:more|above|over)(?!\S)|(?<!\S)(?:zyada|jyada|jyaada|zyaada|upar|ज़्यादा|ज्यादा|ज़्यादा|ऊपर) {_NOT}(?!\S)")
_NO_LESS = re.compile(rf"(?<!\S)(?:not|no|never) (?:less|below|under)(?!\S)|(?<!\S)(?:kam|neeche|कम|नीचे) {_NOT}(?!\S)")


def _drop_refused_amount(toks: list[str]) -> list[str]:
    """"Not 34 lakh, 43 lakh" and "34 nahi 43 lakh" give one amount, the second. "Not 34 lakh" alone gives none."""
    number = [bool(parse_numbers([w])) or w in MULTIPLIERS for w in toks]

    def run(i: int, step: int) -> int:                 # how far one amount reaches: it ends with its lakh
        j = i
        while 0 <= j < len(toks) and number[j]:
            j += step
            if step > 0 and (toks[j - 1] in MULTIPLIERS or toks[j - 1].isdigit() and j < len(toks) and toks[j] not in MULTIPLIERS) or step < 0 and j >= 0 and number[j] and toks[j] in MULTIPLIERS:
                break
        return j
    for k, w in enumerate(toks):
        if w in _AFTER and k and number[k - 1]:
            a, b = run(k - 1, -1) + 1, k + 1
        elif w in ("not", "t", "dont") and k + 1 < len(toks) and number[k + 1]:
            a, b = k, run(k + 1, 1)
        else:
            continue
        return toks[:a] + toks[b:]
    return toks


ENGLISH = _n(["i", "my", "the", "is", "are", "have", "a", "and", "we", "do", "in", "this", "last", "year", "sell", "shop",
               "about", "of", "from", "what", "how", "will", "it", "to", "not", "yes", "no", "own", "all", "there"])


def detect_lang(text: str) -> str | None:
    """Language of the words themselves: hi (Devanagari or Hinglish), mr, bn, ta, en, or None if too short to tell."""
    if has_tamil(text):
        return "ta"
    if has_bengali(text):
        return "bn"
    toks = tokens(text)
    if has_devanagari(text):
        mr, hi = sum(t in G.MARATHI for t in toks), sum(t in HINDI_ONLY for t in toks)
        if not mr and not hi:
            return None        # "हो", "शून्य", "नाही": shared by Hindi and Marathi, so keep the language in use
        return "mr" if mr > hi else "hi"
    hi = sum(t in HINGLISH for t in toks)
    en = sum(t in ENGLISH for t in toks)
    if hi >= 2 and hi >= en:
        return "hi"
    if en >= 2 and en > hi:
        return "en"
    return None


HINDI_ONLY = _n(["है", "हैं", "में", "की", "के", "से", "को", "नहीं", "और", "मेरी", "मेरा", "हूँ", "हूं", "साल", "करता", "बेचते", "बेचता", "क्या", "पे", "ने"])


def _reduce(w: str) -> str:
    """Spelling-insensitive key for Roman Hindi number words: chautees/chauntis/chautis, taintaalis/tentalis."""
    w = w.replace("ee", "i").replace("aa", "a").replace("oo", "u").replace("n", "").replace("h", "")
    return re.sub(r"(.)\1", r"\1", w)


_NUM_BY_SHAPE = {}
for _w in list(NUMBER_WORDS) + list(MULTIPLIERS):
    if _w.isascii() and len(_w) >= 4:
        _NUM_BY_SHAPE.setdefault(_reduce(_w), _w)


def canon_numbers(toks: list[str]) -> list[str]:
    """Bring every spoken number to a form the parser knows: spelling variants, "forty three", regional scripts."""
    out: list[str] = []
    i = 0
    while i < len(toks):
        t = toks[i]
        i += 1
        if t in HALF and (toks[i:i + 1] == ["crore"] or toks[i:i + 1] == ["करोड"] or toks[i:i + 2] == ["a", "crore"]):
            out += ["50", "lakh"]
            i += 2 if toks[i] == "a" else 1
            continue
        if t in G.TENS and i < len(toks) and toks[i] in G.UNITS_1_9:
            out.append(str(G.TENS[t] + G.UNITS_1_9[toks[i]]))
            i += 1
            continue
        if t in G.FUSED:
            out.append(str(G.FUSED[t]))
            continue
        nxt = toks[i] if i < len(toks) else ""
        if t in G.FIXED or t in G.FRACTION or t in G.MULTIPLIERS:
            t = {1.5: "dedh", 2.5: "dhai", 0.25: "sava", 0.5: "saade", -0.25: "paune", 100: "sau", 1000: "hazaar", 100000: "lakh",
                 10000000: "crore"}[G.FIXED.get(t) or G.FRACTION.get(t) or G.MULTIPLIERS[t]]
        elif t in G.NUMBERS and t not in NUMBER_WORDS and (nxt in MONEY or t not in _COMMON):
            t = str(G.NUMBERS[t])
        if t.isascii() and len(t) >= 5 and t not in NUMBER_WORDS and t not in MULTIPLIERS and not t.isdigit():
            t = _NUM_BY_SHAPE.get(_reduce(t), t)
        out.append(t)
    return out


HALF = _n(["half", "aadha", "adha", "आधा"])
_COMMON = _n(["एक", "दोन", "তিন", "দুই", "এক", "नऊ", "सहा", "दहा", "वीस", "না"])


def _turnover_value(v: float) -> float:
    """A bare small number for turnover is almost always lakh ('pachas' -> 50 lakh). The read-back confirms it."""
    return v * LAKH if v < 1000 else v


NEED_CUES = _n(["lena padega", "lena hoga", "lena chahiye", "zaroorat", "zarurat", "ज़रूरत", "जरूरत", "लेना पड़ेगा", "लेना होगा",
                "do i need", "need gst", "need to register", "chahiye kya", "चाहिए क्या", "compulsory", "zaroori hai", "ज़रूरी है",
                "should i register", "have to register", "gst number chahiye", "जीएसटी नंबर चाहिए", "gst नंबर चाहिए", "want gst", "want a gst number", "gst lena hai",
                "जीएसटी लेना है", "जीएसटी चाहिए", "gst chahiye", "gst compulsory"]) | G.NEED


MINE = _n(["i", "i'm", "my", "we", "our", "mine", "main", "mai", "mera", "meri", "mere", "hum", "hamara", "hamari", "hamare", "hoon", "hu", "मैं", "मेरा", "मेरी",
           "मेरे", "हम", "हमारा", "हमारी", "हमारे", "हूं", "हूँ", "mujhe", "मुझे", "humein", "हमें"])


def _sound(words: str) -> str:
    """How a name sounds, in any script: 'Behar', 'Bihaar' and 'बेहार' all give the key of 'Bihar'."""
    return re.sub(r"(.)\1+", r"\1", phonetic_key(words).replace(" ", "").replace("e", "i").replace("o", "u"))


_PLACE_SOUNDS: dict[str, str] = {}
for _k, _v in _STATE_KEYS:
    if len(_sound(_k)) >= 4:
        _PLACE_SOUNDS.setdefault(_sound(_k), _v)
# only these may also be reached by a near miss ("telegana"); smaller towns need the right sound, or "Rampur" would become Raipur
_BIG_PLACES = {k: v for k, v in _PLACE_SOUNDS.items() if k in {_sound(x) for x in (*STATES, "arunachal", "himachal", "bengaluru", "kolkata", "mumbai", "hyderabad", "lucknow", "chennai", "ahmedabad", "chhattisgarh")}}
BEFORE_PLACE = _n(["in", "at", "from", "near"])
LIKE_BIHAR = _n(["bahar", "baahar", "vihar", "bihara", "बाहर", "बहार", "विहार"])
AFTER_PLACE = _n(["mein", "me", "mai", "se", "ka", "ki", "में", "मे", "से", "का", "की"])
# words that stand where a place could stand, or sound like one, and are not one
NOT_A_PLACE = _n("""a an the my our your his her this that and or i we is am are it here there near bahar baahar बाहर ghar घर home house shop store dukaan dukan दुकान market bazaar bazar bazaar बाजार
    city town village state area gaon gaanv गांव shahar shehar शहर rajya राज्य स्टेट india bharat भारत year years month months april march last next saal साल mahine महीने lakh लाख crore करोड़ hazar हजार total cash online
    business work trade kaam काम retail wholesale general goods services saamaan saman सामान maal माल main mein mera meri mere hum ham मैं मेरा मेरी मेरे हम kirana किराना grocery one two rent kiraye किराये
    between short time future fact case addition order full part charge हिंदी hindi english yahan yahin wahan यहां यहीं वहां isme usme इसमें उसमें kab kahan कहां pehle पहले baad बाद kisi किसी sab सब ek एक apne अपने apni अपनी
    amazon flipkart meesho website gst जीएसटी tax pan aadhaar april government sarkar सरकार portal bank customer customers grahak ग्राहक""".split())


@lru_cache(maxsize=1)
def _everyday_words() -> frozenset[str]:
    """Every word our own questions, answers and word lists use. None of them is a misspelled place."""
    with open(os.path.join(os.path.dirname(__file__), "knowledge", "faq.json"), encoding="utf-8") as fh:
        book = json.load(fh)
    texts = [w for v in book["ideas"].values() for w in v] + [w for i in book["items"] for w in i["words"]] + [t.get(k, "") for t in book["topics"] for k in ("en", "hi")]
    texts += [w for v in list(globals().values()) if isinstance(v, set) for w in v if isinstance(w, str)]
    places = {w for k, _ in _STATE_KEYS for w in k.split()}
    return frozenset(w for x in texts for w in normalize(x).split()) - places


def _second_place(toks: list[str]) -> str | None:
    """Another State in what is left of the sentence, by its sound: the "Bihad" of "I am from Bihad Uttar Pradesh"."""
    left = [w for w in core(toks) if w not in NOT_A_PLACE and w not in _everyday_words()]
    return states_like(left)[0] if 1 <= len(left) <= 2 and len(core(toks)) <= 2 else None


def find_place(toks: list[str], asked: bool) -> tuple[str | None, str | None]:
    """A State or town whose name is spelled or heard a little wrong: (State, None). A name said where a place belongs that
    is not known here: (None, the name). It is always read back before it counts."""
    if " ".join(toks) in ("gaya", "गया", "gaya bihar"):       # the town, not the verb
        return "bihar", None
    spots: list[list[str]] = []
    for i, w in enumerate(toks):
        if w in BEFORE_PLACE:
            spots.append(toks[i + 1:i + 4])
        elif w in AFTER_PLACE and i:
            spots += [toks[max(0, i - n):i] for n in (3, 2, 1)]
    if asked and len(toks) <= 6:
        spots.append(toks)
    best = (0.0, None)
    for spot in spots:
        for size in (3, 2, 1):
            for i in range(len(spot) - size + 1):
                part = spot[i:i + size]
                if set(part) & (NOT_A_PLACE | _everyday_words()):
                    continue
                key = _sound(" ".join(part))
                if len(key) < 4:
                    continue
                if key in _PLACE_SOUNDS:
                    return _PLACE_SOUNDS[key], None
                if not asked:
                    continue
                for hit in difflib.get_close_matches(key, _BIG_PLACES, n=1, cutoff=0.8):
                    ratio = difflib.SequenceMatcher(None, key, hit).ratio()
                    if hit[0] == key[0] and ratio > best[0]:
                        best = (ratio, _BIG_PLACES[hit])
    if best[1]:
        return best[1], None
    if asked and (len(toks) == 1 and toks[0] in LIKE_BIHAR or any(a in ("in", "from") and b in LIKE_BIHAR for a, b in zip(toks, toks[1:]))):
        return "bihar", None                                # "bahar" (outside) is how the microphone often writes Bihar
    for spot in spots if asked else []:
        name = [w for w in spot[:1] if w.isalpha() or not w.isascii()] if len(toks) > 1 else []
        if name and len(name[0]) >= 3 and name[0] not in NOT_A_PLACE | _everyday_words() and not any(c.isdigit() for c in name[0]):
            return None, name[0]
    return None, None


# "fees 5000 hai na", "hai na?": asks to agree, and the "na" is not a no
# spoken questions carry no question mark: "can my son run the shop"
ASKS = re.compile(r"^(so |and |but |ok |okay )?(can|could|do|does|did|is|are|am|will|would|should|must|has|have) (i|we|my|our|it|this|that|the|a|an|there|someone|anyone|gst)\b")
TAG_QUESTION = re.compile(r"\S\s\S+ (hai|he|hota hai|lagta hai|hoga|है|होता है|लगता है|होगा) (na|naa|ना|न)$")
ABOUT_ITEM = re.compile(r"(^| )(par|pe|पर|पे) (gst|जीएसटी|tax|टैक्स)( |$)|(^| )(gst|tax) (on|for) ")
HEARSAY = _n(["suna hai", "सुना है", "suna tha", "सुना था", "i heard", "heard that", "log kehte", "log kahte", "लोग कहते", "log bol rahe", "लोग बोल रहे",
              "kisi ne bataya", "किसी ने बताया", "kisi ne bola", "किसी ने बोला", "kisi ne kaha", "किसी ने कहा", "someone told", "people say", "whatsapp par",
              "व्हाट्सएप", "bol raha hai ki", "बोल रहा है कि", "news mein", "न्यूज़ में", "i read"])
# words that belong to each yes/no question: "hum bahar maal nahi bhejte" answers "do you sell to other States?"
ON_TOPIC = {
    "inter_state": "bhejte bhejta bhejti भेजते भेजता भेजती bechte bechta बेचते बेचता bahar बाहर state स्टेट rajya राज्य sell send deliver delivery customer customers grahak ग्राहक local लोकल maal माल",
    "ecommerce": "online ऑनलाइन app ऐप order orders ऑर्डर bechte bechta बेचते बेचता sell amazon flipkart meesho website internet",
    "ecom_intra_only": "order orders ऑर्डर state स्टेट rajya राज्य bahar बाहर delivery डिलीवरी jaate जाते local लोकल",
    "notified_goods": "rakhte rakhta रखते रखता bechte bechta बेचते बेचता sell keep cigarette सिगरेट tambaku तंबाकू",
    "previous_gstin": "liya लिया number नंबर pehle पहले took taken never kabhi कभी", "other_reg_same_state": "number नंबर liya लिया doosra दूसरा other registration kabhi कभी",
    "aadhaar_ok": "aadhaar aadhar आधार mobile मोबाइल number नंबर link लिंक otp",
}
ON_TOPIC = {k: _n(v.split()) for k, v in ON_TOPIC.items()}


def _answers(toks: list[str], words: set[str], question: bool, expecting: str | None) -> bool:
    """Is the yes or no in this sentence an answer? "Mere paas kagaz nahi hain" has a "nahi" but answers nothing we asked."""
    if not toks or not set(toks) & words:
        return False
    if toks[0] in words:
        return True
    if question:
        return False
    return len(toks) <= 4 or toks[-1] in words or bool(set(toks) & ON_TOPIC.get(expecting or "", set()))


def hear(text: str, expecting: str | None = None) -> Heard:
    norm = normalize(text)
    toks = canon_numbers(norm.split())
    norm = " ".join(toks)
    h = Heard(text=text, lang=detect_lang(text))
    tokset = set(toks)
    yes_words = YES if h.lang == "mr" or len(toks) <= 2 else YES - _n(["हो"])     # Hindi "हो गया" is not a yes
    h.yes = bool(tokset & yes_words) and not (tokset & NO)
    h.no = bool(tokset & NO)
    h.loanwords = [t for t in dict.fromkeys(toks) if t in G.LOANWORDS]
    h.code_mixed = h.lang not in (None, "en") and bool(h.loanwords)
    h.change = _has(norm, CHANGE)
    h.question = _has(norm, QUESTION) or text.strip().endswith("?") or bool(TAG_QUESTION.search(norm)) or bool(ASKS.match(norm)) \
        or _has(norm, HEARSAY) or bool(ABOUT_ITEM.search(norm)) or (_has(norm, SCHEME_COMP) and _has(norm, SCHEME_REG))
    h.otp = _has(norm, OTP_PASS)
    h.aadhaar_number = bool(re.search(r"(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)", text)) and _has(norm, DOC_WORDS["aadhaar"]) \
        or bool(re.search(r"(?<!\d)\d{12}(?!\d)", re.sub(r"\s", "", text)))
    h.file_request = _has(norm, FILE_FOR_ME)
    h.approval_request = _has(norm, APPROVAL)
    h.need_question = _has(norm, NEED_CUES) and not h.file_request
    h.warehouse = _has(norm, G.WAREHOUSE) and (_has(norm, INTER) or _has(norm, ECOM))
    for k, words in ESCALATE_CUES.items():
        if _has(norm, words):
            if k == "cooked_food" and h.question and not _has(norm, MINE):
                continue
            if k == "not_proprietor" and (SUPPLIER.search(norm) or not _has(norm, SELF) and len(toks) > 4):
                continue      # "company se maal lete hain": a supplier, not the shop
            if k == "human_request" and re.match(r"(kya|क्या) (ca|सीए) (chahiye|चाहिए)", norm):
                continue      # "do I need a CA?" is a question, "I want a CA" asks for one
            h.escalate.append(k)

    h.first_person = _has(norm, MINE - _n(["i", "i'm", "main", "मैं"]) if _has(norm, HEARSAY) else MINE)      # "I heard ..." is not about the shop
    h.abroad = _has(norm, ABROAD)
    h.trades = _has(norm, GIVES) and (_has(norm, TAKES) or toks.count(normalize("भी")) + toks.count("bhi") > 1)

    # state
    named = [st for k, st in _STATE_KEYS if (k != "up" or h.lang != "en") and _has(norm, {k})] if expecting == "state" else []
    for key, state in _STATE_KEYS:
        if key == "up" and expecting != "state" and h.lang == "en":
            continue                                   # "sales went up"
        if _has(norm, {key}):
            h.facts["state"] = state
            break
    else:
        near, h.place_unknown = find_place(toks, expecting == "state") if not h.abroad else (None, None)
        if near:
            h.facts["state"] = near
    if expecting == "state" and "state" in h.facts and not h.abroad:
        rest = [w for w in toks if not any(w in k.split() for k, st in _STATE_KEYS if st == h.facts["state"])]
        other = next((st for st in named if st != h.facts["state"]), None) or (_second_place(rest) if named else None)
        if other and other != h.facts["state"]:          # "Bihad Uttar Pradesh": two States, so ask which one
            h.places_near = [other, h.facts.pop("state")]

    # supply kind
    g, s = _has(norm, GOODS), _has(norm, SERVICES)
    if s and _GOOD_HEARD.search(norm):                  # "I sell good as well as provide service"
        g = True
    only = _one_kind(norm, expecting == "supply_kind")
    too = s and bool(_SERVICE_TOO.search(norm))
    if only:
        h.facts["supply_kind"] = only
    elif _has(norm, BOTH) or (g and s) or too:
        h.facts["supply_kind"] = "both"
    elif s and not g:
        h.facts["supply_kind"] = "services"
    elif g:
        h.facts["supply_kind"] = "goods"

    notified = _does(norm, NOTIFIED, expecting == "notified_goods")
    if notified is not None:
        h.facts["notified_goods"] = notified
    h.unknown = _has(norm, UNKNOWN)
    if _has(norm, EXEMPT):
        goods_nouns = GOODS - _n(["बेचता", "बेचता हूँ", "बेचते", "बेचते हैं", "बेचती हूँ", "bechta", "bechti", "sell", "dukaan", "dukan", "दुकान", "shop", "store", "retail"])
        if _has(norm, ONLY) and not _has(norm, goods_nouns):
            h.facts["exempt_only"] = True
        else:
            h.facts["sells_exempt"] = True
    if _has(norm, PREV_GSTIN):
        h.facts["previous_gstin"] = True
    if expecting in ("ecom_intra_only", "previous_gstin") and h.unknown and expecting not in h.facts:
        h.facts[expecting] = "unknown"
    online = _does(norm, ECOM, expecting == "ecommerce")
    if online is not None:
        h.facts["ecommerce"] = online
    if h.warehouse:
        h.facts["other_state_warehouse"] = not h.no
    away = _does(norm, INTER, expecting == "inter_state")
    if away is not None:
        h.facts["inter_state"] = away
    elif expecting == "inter_state" and not h.question and _NOT_ONLY.search(norm):
        h.facts["inter_state"] = True                   # "not only Bihar, Jharkhand also"
    elif expecting == "inter_state" and not h.question:
        if _has(norm, ONLY) and _has(norm, MY_STATE):
            h.facts["inter_state"] = False
        h.home_only = _has(norm, ONLY) or bool(set(toks) & (_BEFORE | _AFTER))      # "only in Bihar": the dialog knows if that is home
    if expecting in ("inter_state", "ecommerce", "notified_goods", "previous_gstin") and expecting not in h.facts and not h.question and not h.unknown \
            and (_has(norm, NONE_OF_THEM) or expecting == "previous_gstin" and re.search(r"(?:don t|dont|do not|not|never) (?:have|had|got)|(?:have|had) (?:no|never|not)", norm)):
        h.facts[expecting] = False
    if _has(norm, SCHEME_COMP):
        h.facts["wants_scheme"] = "composition"
    elif _has(norm, SCHEME_REG):
        h.facts["wants_scheme"] = "regular"

    # numbers, tied to a year cue when one is said next to them
    toks = _drop_refused_amount(toks)
    raw = [sp for sp in parse_numbers(toks) if sp.value > 0]
    spans = []
    for sp in raw:
        nxt = toks[sp.end] if sp.end < len(toks) else ""
        has_multiplier = any(t in MULTIPLIERS for t in toks[sp.start:sp.end])
        if nxt in NOT_MONEY and not has_multiplier:
            continue                                   # "ek percent", "do dukaan", "10 saal"
        if toks[sp.start] in MULTIPLIERS and sp.end - sp.start == 1:
            prev = toks[sp.start - 1] if sp.start else ""
            if prev and prev not in _n(["a", "ek", "kuch", "कुछ"]):
                h.unclear_number = True                # "??? lakh": the count was not understood, so nothing is assumed
                continue
        if not has_multiplier and sp.value < 1000 and len(toks) > 6 and not _has(norm, MONEY_WORDS) and "rs" not in tokset \
                and not any(t in MULTIPLIERS for t in toks[sp.end:sp.end + 4]):
            continue                                   # a stray small number in a long sentence is not a turnover
        spans.append(sp)
    # "38 se 42 lakh": the first number borrows the second one's lakh
    ranged: dict[int, tuple[float, float]] = {}
    merged = []
    i = 0
    while i < len(spans):
        sp = spans[i]
        if i + 1 < len(spans):
            nx = spans[i + 1]
            gap = toks[sp.end:nx.start]
            joined = len(gap) == 1 and gap[0] in BETWEEN and (gap[0] not in _n(["aur", "और", "and"]) or _has(norm, BETWEEN_CUE))
            if joined or (not gap and sp.value < nx.value):
                hi_mult = next((MULTIPLIERS[t] for t in toks[nx.start:nx.end] if t in MULTIPLIERS), 1)
                low = sp.value * hi_mult if sp.value < 1000 <= hi_mult else sp.value
                if low < nx.value:
                    nx.start = sp.start
                    ranged[len(merged)] = (low, nx.value)
                    merged.append(nx)
                    i += 2
                    continue
        merged.append(sp)
        i += 1
    spans = merged
    spans = [sp for sp in spans if sp.value < 1e13]             # a long run of digits is not an amount
    h.numbers = [sp.value for sp in spans]
    if spans and not h.aadhaar_number:
        cues = [(a, b, "turnover_last") for a, b in _find(toks, LAST_FY)] + \
               [(a, b, "turnover_current") for a, b in _find(toks, THIS_FY | G.THIS_FY)]
        for idx, sp in enumerate(spans):
            before = [c for c in cues if c[1] <= sp.start and sp.start - c[1] <= 5
                      and not any(o.start >= c[1] and o.end <= sp.start for o in spans)]
            nxt_start = spans[idx + 1].start if idx + 1 < len(spans) else len(toks)
            after = [c for c in cues if c[0] >= sp.end and c[0] - sp.end <= 3 and c[1] <= nxt_start]
            cue = max(before, key=lambda c: c[1])[2] if before else (min(after)[2] if after else None)
            slot = None
            if expecting in ("service_income", "b2b_monthly_tax") and expecting not in h.facts:
                slot = expecting
            elif cue and cue not in h.facts:
                slot = cue
            elif expecting in ("turnover_current", "turnover_last") and expecting not in h.facts:
                slot = expecting
            elif "turnover_current" not in h.facts and _has(norm, MONEY_WORDS):
                slot = "turnover_current"
            if not slot:
                continue
            scale = (lambda v: v * LAKH if v < 100 and _has(norm, {"lakh", "लाख"}) else v) if slot == "b2b_monthly_tax" else _turnover_value
            v = scale(sp.value)
            near = " ".join(toks[max(0, sp.start - 3):sp.end + 4])
            if slot in ("turnover_current", "turnover_last") and _has(near, MONTHLY):
                v *= 12                                # a monthly average, so the year is an estimate
                h.facts[slot] = v
                h.bounds[slot] = [round(v * 0.9), round(v * 1.1)]
                continue
            if slot in ("turnover_current", "turnover_last") and _has(near, DAILY) and sp.value >= 100:
                h.facts[slot] = sp.value * 330         # a shop opens 300 to 365 days a year, so this too is an estimate
                h.bounds[slot] = [sp.value * 300, sp.value * 365]
                continue
            h.facts[slot] = v
            if idx in ranged:
                h.bounds[slot] = [scale(ranged[idx][0]), v]
            elif _NO_MORE.search(near):
                h.bounds[slot] = [0.0, v]
            elif _NO_LESS.search(near):
                h.bounds[slot] = [v, NO_UPPER]
            elif _has(near, MORE):
                h.bounds[slot] = [v + 1, NO_UPPER]
            elif _has(near, LESS):
                h.bounds[slot] = [0.0, v]
            elif _has(near, APPROX):
                h.bounds[slot] = [round(v * 0.9), round(v * 1.1)]
    if _has(norm, NEW_SHOP) and "turnover_last" not in h.facts:
        h.facts["turnover_last"] = 0.0
    # zero answers: "kuch nahi", "nil", "none"
    if expecting in ("turnover_last", "service_income", "b2b_monthly_tax") and expecting not in h.facts \
            and _has(norm, _n(["0", "kuch nahi", "कुछ नहीं", "zero", "शनि", "shani", "शून्या", "सुनिए", "nil", "none", "shunya", "शून्य", "nahi tha", "नहीं था", "ज़ीरो", "जीरो", "निल", "শূন্য", "பூஜ்யம்", "শূণ্য", "शून्य है"])):
        h.facts[expecting] = 0.0
    if expecting == "turnover_current" and expecting not in h.facts and len(toks) <= 4 and _has(norm, _n(["0", "zero", "nil", "shunya", "शून्य", "ज़ीरो", "जीरो"])):
        h.facts[expecting] = 0.0
    if expecting == "b2b_monthly_tax" and h.no and not h.question and not h.unknown and len(toks) <= 3 and expecting not in h.facts:
        h.facts[expecting] = 0.0                       # "no": none of the buyers ask for a GST bill

    # documents
    for doc, words in DOC_WORDS.items():
        if _has(norm, words):
            (h.docs_missing if h.no else h.docs_have).add(doc)
    for kind, words in PREMISES.items():
        if _has(norm, words):
            h.premises = kind
            break
    if _has(norm, NO_AGREEMENT) and not _has(norm, AGREEMENT_UNREG):
        h.premises, h.no_agreement = "no_agreement", True
    if _has(norm, AGREEMENT_UNREG):
        h.agreement_registered = False
    elif _has(norm, _n(["registered agreement", "registered hai", "रजिस्टर्ड है", "registered rent"])):
        h.agreement_registered = True

    # a yes or no only counts when it answers something
    raw_toks = tokens(text)
    h.yes, h.no = h.yes and _answers(raw_toks, YES, h.question, expecting), h.no and _answers(raw_toks, NO, h.question, expecting)
    # bare yes/no answers a boolean slot
    if expecting in ("inter_state", "ecommerce", "notified_goods", "other_reg_same_state", "aadhaar_ok",
                     "ecom_intra_only", "previous_gstin") and not h.unknown \
            and expecting not in h.facts and (h.yes or h.no):
        h.facts[expecting] = bool(h.yes)
    # a State was asked and nothing in the sentence is one: what does it sound like?
    if expecting == "state" and "state" not in h.facts and not h.places_near and not (h.question or h.abroad or h.unknown or h.escalate or h.docs_have or h.numbers) \
            and not h.facts and toks != ["no"] and not (h.yes and len(toks) <= 2):
        guess, h.places_near = states_like(toks)
        if guess:
            h.facts["state"], h.place_guess, h.places_near, h.place_unknown = guess, True, [], None
    return h
