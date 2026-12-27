"""The questions shopkeepers ask, each in English, Hinglish and Hindi, with the topic that has to answer it."""
import re

import pytest

from app import faq, retrieval, webapi

DEVANAGARI = re.compile(r"[\u0900-\u097f]")
ASKED = {
    "what_is_gst": ("What is GST?", "GST kya hai?", "जीएसटी क्या है?"),
    "fee": ("How much does GST registration cost?", "GST registration ki fees kitni hai?", "जीएसटी रजिस्ट्रेशन की फीस कितनी है?"),
    "days": ("How many days does registration take?", "registration mein kitne din lagte hain?", "रजिस्ट्रेशन में कितने दिन लगते हैं?"),
    "penalty": ("What is the penalty for not registering?", "registration nahi kiya to penalty kya hai?", "रजिस्ट्रेशन नहीं किया तो जुर्माना कितना है?"),
    "limit": ("What is the GST limit?", "GST ki limit kitni hai?", "जीएसटी की सीमा कितनी है?"),
    "composition": ("What is the composition scheme?", "composition scheme kya hai?", "कंपोजीशन स्कीम क्या है?"),
    "documents": ("Which documents are needed?", "kaun se documents chahiye?", "कौन से कागज़ चाहिए?"),
    "return": ("What is a GST return?", "GST return kya hota hai?", "जीएसटी रिटर्न क्या होता है?"),
    "nil_return": ("Do I need to file a nil return?", "nil return bharna zaroori hai kya?", "निल रिटर्न भरना ज़रूरी है क्या?"),
    "itc": ("What is input tax credit?", "input tax credit kya hai?", "इनपुट टैक्स क्रेडिट क्या है?"),
    "collect": ("Can I collect GST from customers without registration?", "bina registration GST le sakta hoon kya?", "बिना रजिस्ट्रेशन जीएसटी ले सकता हूँ क्या?"),
    "loan": ("Does a loan count as turnover?", "loan turnover mein judta hai kya?", "क्या लोन टर्नओवर में जुड़ता है?"),
    "turnover": ("What is turnover?", "turnover kya hota hai?", "टर्नओवर क्या होता है?"),
    "upi": ("Do UPI payments count?", "UPI payment par GST lagta hai kya?", "यूपीआई पेमेंट पर जीएसटी लगता है क्या?"),
    "benefit": ("What is the benefit of registering?", "registration ka fayda kya hai?", "रजिस्ट्रेशन का फायदा क्या है?"),
    "cancel": ("How do I cancel my GST registration?", "GST registration cancel kaise karein?", "जीएसटी रजिस्ट्रेशन कैंसल कैसे करें?"),
    "apply": ("How do I register for GST?", "GST registration kaise karein?", "जीएसटी रजिस्ट्रेशन कैसे करें?"),
    "ca": ("Do I need a CA?", "kya CA chahiye?", "क्या सीए चाहिए?"),
    "helpline": ("What is the GST helpline number?", "GST helpline number kya hai?", "जीएसटी हेल्पलाइन नंबर क्या है?"),
    "exempt": ("Do I need GST for tax-free goods?", "tax free saamaan par GST chahiye kya?", "टैक्स फ्री सामान पर जीएसटी चाहिए क्या?"),
    "bribe": ("The officer is asking for a bribe", "officer rishwat maang raha hai", "अफसर रिश्वत मांग रहा है"),
    "evade": ("How can I avoid paying GST?", "tax chori kaise karein?", "टैक्स चोरी कैसे करें?"),
    "abolished": ("Has GST been abolished?", "GST khatam ho gaya kya?", "क्या जीएसटी खत्म हो गया?"),
    "false_info": ("What if I give false information?", "galat jaankari di to kya hoga?", "गलत जानकारी दी तो क्या होगा?"),
    "check_no": ("How do I check a GST number?", "GST number asli hai ya nahi kaise check karein?", "जीएसटी नंबर असली है कैसे चेक करें?"),
    "eway": ("What is an e-way bill?", "e-way bill kya hai?", "ई-वे बिल क्या है?"),
    "hsn": ("What is an HSN code?", "HSN code kya hota hai?", "एचएसएन कोड क्या होता है?"),
    "rcm": ("What is reverse charge?", "reverse charge kya hai?", "रिवर्स चार्ज क्या है?"),
    "fullform": ("What is the full form of GST?", "GST ka full form kya hai?", "जीएसटी का फुल फॉर्म क्या है?"),
    "jail": ("Can I go to jail?", "kya jail ho sakti hai?", "क्या जेल हो सकती है?"),
    "home": ("Can I register from home?", "ghar se registration ho sakta hai kya?", "घर से रजिस्ट्रेशन हो सकता है क्या?"),
    "no_pan": ("Can I register without PAN?", "bina PAN ke registration ho sakta hai?", "बिना पैन के रजिस्ट्रेशन हो सकता है?"),
    "no_aadhaar": ("Can I register without Aadhaar?", "bina aadhaar ke registration ho sakta hai?", "बिना आधार के रजिस्ट्रेशन हो सकता है?"),
    "village": ("Does a village shop need GST?", "gaon ki dukaan ko GST chahiye kya?", "गाँव की दुकान को जीएसटी चाहिए क्या?"),
    "bank": ("Do I need a bank account?", "bank account zaroori hai kya?", "बैंक खाता ज़रूरी है क्या?"),
    "safe": ("Is my data safe?", "mera data safe hai kya?", "मेरा डेटा सुरक्षित है क्या?"),
    "multiple": ("I have two shops, do I need two registrations?", "do dukaan hain to do registration chahiye kya?", "दो दुकानें हैं तो क्या दो रजिस्ट्रेशन चाहिए?"),
    "old_stock": ("What about my old stock?", "purane stock ka kya hoga?", "पुराने स्टॉक का क्या होगा?"),
    "phone_apply": ("Can I apply from my phone?", "mobile se apply kar sakte hain kya?", "मोबाइल से आवेदन कर सकते हैं क्या?"),
    "online": ("Do I need GST to sell online?", "online bechne ke liye GST chahiye kya?", "ऑनलाइन बेचने के लिए जीएसटी चाहिए क्या?"),
}
CASES = [(t, lang, q) for t, qs in ASKED.items() for lang, q in zip(("en", "hinglish", "hi"), qs)]


@pytest.mark.parametrize("topic,how,question", CASES, ids=[f"{t}-{h}" for t, h, _ in CASES])
def test_the_question_gets_its_own_answer(topic, how, question):
    screen = "en" if how == "en" else "hi"
    r = webapi.turn(webapi.start(screen)["session"]["id"], question)
    got = next(t for t in faq.topics() if t["id"] == topic)
    assert faq.answer(got, screen, question) in r["say"], r["say"]
    assert bool(DEVANAGARI.search(r["say"])) == (screen == "hi")
    assert r["citations"] or not got["sources"]
    assert r["session"]["asked"] == "state", "the open question has to come back"


PASSAGES = sorted(k for k in retrieval.corpus() if not k.startswith("_"))


@pytest.mark.parametrize("pid", PASSAGES)
def test_every_source_can_be_opened(pid):
    p = webapi.source(pid)
    assert p["text"].strip() and p["cite"].strip() and p["url"].startswith("https://")


@pytest.mark.parametrize("topic", faq.topics(), ids=[t["id"] for t in faq.topics()])
def test_every_written_answer_is_short_in_both_languages_and_has_a_source(topic):
    assert set(topic["sources"]) <= set(PASSAGES)
    for lang in ("en", "hi"):
        a = faq.answer(topic, lang)
        assert 10 < len(a) < 700
        assert bool(DEVANAGARI.search(a)) == (lang == "hi")
        assert "—" not in a


ITEMS = faq._book()["items"]


@pytest.mark.parametrize("lang", ["en", "hi"])
@pytest.mark.parametrize("item", ITEMS, ids=[i["words"][0] for i in ITEMS])
def test_the_tax_rate_of_an_item(item, lang):
    q = f"What is the GST on {item['words'][0]}?" if lang == "en" else f"{item['words'][-1]} पर कितना जीएसटी है?"
    r = webapi.turn(webapi.start(lang)["session"]["id"], q)
    assert item[lang] in r["say"], r["say"]


@pytest.mark.parametrize("item", ["gold", "helmet", "laptop", "sofa", "drone", "guitar", "carpet"])
def test_an_item_we_have_not_checked_gets_no_invented_rate(item):
    r = webapi.turn(webapi.start("en")["session"]["id"], f"What is the GST on {item}?")
    assert "don't have a checked rate for that item, so I won't guess" in r["say"], r["say"]


@pytest.mark.parametrize("claim", ["The limit is 1 crore now, right?", "GST limit is 60 lakh, correct?", "Is the GST limit 5 lakh?", "GST ki limit 80 lakh hai na?"])
def test_a_wrong_limit_is_corrected(claim):
    r = webapi.turn(webapi.start("en")["session"]["id"], claim)
    assert "40 lakh" in r["say"] and "20 lakh" in r["say"]


@pytest.mark.parametrize("q", ["Who won the cricket match?", "Tell me a joke", "What is the weather today?", "Who is the prime minister?", "Write a poem", "मौसम कैसा है?",
                               "क्रिकेट कौन जीता?", "What is the capital of France?", "Best phone under 20000?", "How do I cook biryani?"])
def test_other_subjects_are_turned_down_plainly(q):
    lang = "hi" if DEVANAGARI.search(q) else "en"
    r = webapi.turn(webapi.start(lang)["session"]["id"], q)
    assert not r["session"]["facts"].get("state") and r["session"]["asked"] == "state"
    assert not r["session"]["pending"], r["session"]["pending"]
