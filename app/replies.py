"""Everything the assistant says, as templates in English and Hindi. The LLM never writes a verdict."""
from __future__ import annotations

from .rules import CRORE, LAKH


def money(v: float | None, lang: str) -> str:
    if v is None:
        return "?"
    if v >= CRORE:
        n = f"{v / CRORE:.2f}".rstrip("0").rstrip(".")
        return f"₹{n} crore" if lang == "en" else f"₹{n} करोड़"
    if v >= LAKH:
        n = f"{v / LAKH:.2f}".rstrip("0").rstrip(".")
        return f"₹{n} lakh" if lang == "en" else f"₹{n} लाख"
    s = str(int(round(v)))
    if len(s) > 3:   # Indian grouping 1,23,456
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts + [tail])
    return f"₹{s}"


STATE_HI = {"uttar pradesh": "उत्तर प्रदेश", "bihar": "बिहार", "maharashtra": "महाराष्ट्र", "telangana": "तेलंगाना",
            "madhya pradesh": "मध्य प्रदेश", "rajasthan": "राजस्थान", "delhi": "दिल्ली", "gujarat": "गुजरात",
            "manipur": "मणिपुर", "tripura": "त्रिपुरा", "uttarakhand": "उत्तराखंड", "jharkhand": "झारखंड"}


def state_name(s: str | None, lang: str) -> str:
    if not s:
        return "?"
    return STATE_HI.get(s, s.title()) if lang == "hi" else s.title()


T: dict[str, dict[str, str]] = {
    "greet": {
        "en": "Namaste! I'm GST Saathi. I'll help you check whether your shop needs GST registration, which option fits, and what papers to keep ready. I never file anything and I never need your OTP or password. Which State is your shop in, and what do you sell?",
        "hi": "नमस्ते! मैं GST साथी हूँ। मैं बताऊँगा कि आपकी दुकान को GST रजिस्ट्रेशन चाहिए या नहीं, कौन सा विकल्प ठीक है, और कौन से कागज़ तैयार रखें। मैं कुछ भी फाइल नहीं करता, और मुझे कभी आपका OTP या पासवर्ड नहीं चाहिए। आपकी दुकान किस राज्य में है, और आप क्या बेचते हैं?",
    },
    "ask_state": {"en": "Which State or Union Territory is your shop in?", "hi": "आपकी दुकान किस राज्य में है?"},
    "ask_supply_kind": {"en": "Do you sell goods, provide services, or both?",
                        "hi": "आप सामान बेचते हैं, सेवा देते हैं, या दोनों?"},
    "ask_service_income": {"en": "Roughly how much do you earn from services in a year (repairs, commission and so on)?",
                           "hi": "सेवाओं से (जैसे रिपेयर, कमीशन) साल में लगभग कितनी कमाई होती है?"},
    "ask_turnover_current": {"en": "What is your total sales this financial year, from April, including what you expect till March?",
                             "hi": "इस वित्त वर्ष में (अप्रैल से मार्च तक) आपकी कुल बिक्री कितनी है या कितनी होने की उम्मीद है?"},
    "ask_turnover_last": {"en": "And last financial year's total sales? Say 'new shop' if you started this year.",
                          "hi": "और पिछले वित्त वर्ष की कुल बिक्री कितनी थी? अगर दुकान इसी साल शुरू हुई है तो 'नई दुकान' बोलिए।"},
    "ask_inter_state": {"en": "Do you sell or send goods to buyers in another State?",
                        "hi": "क्या आप दूसरे राज्य के ग्राहकों को सामान बेचते या भेजते हैं?"},
    "ask_ecommerce": {"en": "Do you sell through Amazon, Flipkart, Meesho or any other online platform?",
                      "hi": "क्या आप Amazon, Flipkart, Meesho या किसी ऑनलाइन प्लेटफ़ॉर्म से बेचते हैं?"},
    "ask_notified_goods": {"en": "Do you sell ice cream, pan masala, or tobacco products like cigarettes or gutka?",
                           "hi": "क्या आप आइसक्रीम, पान मसाला या तंबाकू (सिगरेट, गुटखा) बेचते हैं?"},
    "ask_b2b_monthly_tax": {"en": "How much GST a month would your sales to other GST-registered businesses carry? If you sell only to ordinary customers, say zero.",
                            "hi": "GST वाले दूसरे व्यापारियों को बिक्री पर महीने में कितना GST बनेगा? अगर सिर्फ़ आम ग्राहकों को बेचते हैं तो 'शून्य' बोलिए।"},
    "ask_other_reg_same_state": {"en": "Does your PAN already have a GST registration in this State?",
                                 "hi": "क्या आपके PAN पर इसी राज्य में पहले से कोई GST रजिस्ट्रेशन है?"},
    "ask_aadhaar_ok": {"en": "Can you do Aadhaar authentication yourself on the GST portal? You'll get the OTP on your own phone; don't tell it to me.",
                       "hi": "क्या आप GST पोर्टल पर खुद आधार ऑथेंटिकेशन कर पाएँगे? OTP आपके अपने फ़ोन पर आएगा, मुझे मत बताइए।"},
    "ask_docs": {"en": "Now the papers. Is the shop your own, rented, or a family member's? And do you have PAN, Aadhaar, a photo, and a bank passbook or cancelled cheque?",
                 "hi": "अब कागज़ात। दुकान अपनी है, किराये की, या परिवार के किसी सदस्य की? और क्या आपके पास PAN, आधार, फोटो, और बैंक पासबुक या कैंसल चेक है?"},
    "readback": {"en": "I heard: {what}. Correct?", "hi": "मैंने सुना: {what}। सही है?"},
    "readback_again": {"en": "Okay, tell me the right value.", "hi": "ठीक है, सही बात बताइए।"},
    "didnt_get": {"en": "Sorry, I didn't catch that. {ask}", "hi": "माफ़ कीजिए, समझ नहीं पाया। {ask}"},
    "changed": {"en": "Updated. Because of this change, my answer changed: {what}.",
                "hi": "बदल दिया। इस बदलाव से मेरा जवाब बदल गया: {what}।"},
    "changed_same": {"en": "Updated. My answer stays the same.", "hi": "बदल दिया। मेरा जवाब वही है।"},

    "v_required": {"en": "You need GST registration. {why} Apply within 30 days of becoming liable.",
                   "hi": "आपको GST रजिस्ट्रेशन लेना ज़रूरी है। {why} ज़रूरत बनने के 30 दिन के अंदर आवेदन करें।"},
    "v_not_required": {"en": "You don't need GST registration right now. {why} You can still register voluntarily if your buyers want GST bills.",
                       "hi": "अभी आपको GST रजिस्ट्रेशन की ज़रूरत नहीं है। {why} अगर ग्राहक GST बिल माँगें तो आप अपनी मर्ज़ी से रजिस्ट्रेशन ले सकते हैं।"},
    "v_ambiguous": {"en": "This one is not clear-cut. Your sales are {turnover}: under the ₹40 lakh limit for goods-only shops but over the ₹20 lakh limit for everyone else. Because you also earn from services, the ₹40 lakh limit probably doesn't apply, so registering is the safer course. I'd like a tax professional to confirm this; I've marked it in your pack.",
                    "hi": "यह मामला साफ़ नहीं है। आपकी बिक्री {turnover} है: सिर्फ़ सामान बेचने वालों की ₹40 लाख सीमा से कम, पर बाकी सब की ₹20 लाख सीमा से ज़्यादा। आप सेवा से भी कमाते हैं, इसलिए ₹40 लाख की सीमा शायद लागू नहीं होगी, तो रजिस्ट्रेशन लेना सुरक्षित है। मैं चाहूँगा कि कोई टैक्स विशेषज्ञ इसकी पुष्टि करे; मैंने आपके पैक में यह लिख दिया है।"},
    "why_threshold": {"en": "Your sales of {turnover} are above the {limit} limit that applies in {state}.",
                      "hi": "आपकी बिक्री {turnover} है, जो {state} में लागू {limit} की सीमा से ज़्यादा है।"},
    "why_under": {"en": "Your sales of {turnover} are within the {limit} limit that applies in {state}.",
                  "hi": "आपकी बिक्री {turnover} है, जो {state} में लागू {limit} की सीमा के अंदर है।"},
    "why_inter": {"en": "You sell goods to other States, and that needs registration whatever your sales.",
                  "hi": "आप दूसरे राज्यों में सामान बेचते हैं, और इसके लिए बिक्री कितनी भी हो, रजिस्ट्रेशन ज़रूरी है।"},
    "why_ecom_exempt": {"en": "Selling online only inside your State while under the limit is allowed without registration, but you need an enrolment number on the GST portal first.",
                        "hi": "सीमा के अंदर रहकर सिर्फ़ अपने राज्य में ऑनलाइन बेचने के लिए रजिस्ट्रेशन ज़रूरी नहीं, पर पहले GST पोर्टल पर एनरोलमेंट नंबर लेना होगा।"},
    "s_composition": {"en": "Composition looks right for you: you pay 1% on sales, file less often, but you can't charge GST on bills or claim input credit.",
                      "hi": "आपके लिए कंपोजीशन ठीक लगता है: बिक्री पर 1% टैक्स, कम रिटर्न, पर आप बिल पर GST नहीं ले सकते और इनपुट क्रेडिट नहीं मिलेगा।"},
    "s_regular": {"en": "Regular registration fits you better.", "hi": "आपके लिए रेगुलर रजिस्ट्रेशन बेहतर है।"},
    "s_comp_fails": {"en": "You asked about composition, but you don't qualify: {reasons}. So it has to be regular registration.",
                     "hi": "आपने कंपोजीशन के बारे में पूछा, पर आप इसके योग्य नहीं हैं: {reasons}। इसलिए रेगुलर रजिस्ट्रेशन लेना होगा।"},
    "s_14a_yes": {"en": "You also qualify for the simplified route (Rule 14A): after Aadhaar authentication, registration is granted within 3 working days.",
                  "hi": "आप आसान रास्ते (नियम 14A) के भी योग्य हैं: आधार ऑथेंटिकेशन के बाद 3 कार्य दिवस में रजिस्ट्रेशन मिल जाता है।"},
    "s_14a_no": {"en": "The 3-day simplified route isn't available to you ({reasons}); the normal route takes up to 7 working days, or 30 days with a physical check.",
                 "hi": "3 दिन वाला आसान रास्ता आपके लिए नहीं है ({reasons}); सामान्य रास्ते में 7 कार्य दिवस, या जाँच होने पर 30 दिन तक लगते हैं।"},
    "pack_ready": {"en": "Your readiness pack is ready: decision, reasons with official sources, document checklist and a practice copy of the form. Nothing has been filed.",
                   "hi": "आपका तैयारी पैक तैयार है: फ़ैसला, सरकारी स्रोतों के साथ कारण, कागज़ों की सूची और फ़ॉर्म की अभ्यास कॉपी। कुछ भी फाइल नहीं हुआ है।"},
    "pack_missing": {"en": "Your pack is ready, but you are missing: {docs}. {fix}",
                     "hi": "आपका पैक तैयार है, पर ये कागज़ अभी नहीं हैं: {docs}। {fix}"},
    "pack_ambiguous": {"en": "Your pack is ready with a note for the professional, listing the exact question to ask and everything you told me. Nothing has been filed.",
                       "hi": "आपका पैक तैयार है, साथ में विशेषज्ञ के लिए एक नोट है जिसमें पूछने का सवाल और आपकी सारी बातें हैं। कुछ भी फाइल नहीं हुआ है।"},
    "fix_rent": {"en": "For a rented shop the portal wants a rent agreement plus the owner's electricity bill or tax receipt. If there's no written agreement, ask the owner for a consent letter with their ownership proof, and get a professional to confirm which one your officer will accept.",
                 "hi": "किराये की दुकान के लिए रेंट एग्रीमेंट और मालिक का बिजली बिल या टैक्स रसीद चाहिए। लिखित एग्रीमेंट न हो तो मालिक से सहमति पत्र और मालिकाना सबूत लीजिए, और किसी विशेषज्ञ से पूछ लीजिए कि अधिकारी कौन सा मानेंगे।"},
    "fix_bank": {"en": "Bank details can also be added within 30 days after registration.",
                 "hi": "बैंक का विवरण रजिस्ट्रेशन के 30 दिन के अंदर भी जोड़ सकते हैं।"},
    "fix_generic": {"en": "Arrange these before you apply.", "hi": "आवेदन से पहले ये इंतज़ाम कर लीजिए।"},

    "esc": {"en": "This needs a person, not me: {reason}. I've made an escalation note with everything you told me, so you don't have to repeat it to a CA or the GST help desk (1800-103-4786).",
            "hi": "इसमें किसी इंसान की मदद चाहिए, मेरी नहीं: {reason}। मैंने एक नोट बना दिया है जिसमें आपकी सारी बातें हैं, ताकि CA या GST हेल्पडेस्क (1800-103-4786) को दोबारा न बताना पड़े।"},
    "esc_past_liability": {"en": "your sales last year were already above the limit, so tax and interest may be due for that period",
                           "hi": "पिछले साल ही आपकी बिक्री सीमा से ज़्यादा थी, इसलिए उस समय का टैक्स और ब्याज बकाया हो सकता है"},
    "esc_notice": {"en": "you have a notice from the department", "hi": "आपको विभाग से नोटिस मिला है"},
    "esc_not_proprietor": {"en": "the business is not a sole proprietorship", "hi": "व्यवसाय एकल स्वामित्व वाला नहीं है"},
    "esc_casual_or_special": {"en": "this involves a special case (fair stall, import/export or reverse charge)",
                              "hi": "यह खास मामला है (मेला, आयात/निर्यात या रिवर्स चार्ज)"},
    "esc_human_request": {"en": "you asked to speak to a person", "hi": "आपने किसी इंसान से बात करनी चाही"},
    "esc_ambiguous": {"en": "the rule can be read two ways for your shop", "hi": "आपकी दुकान पर नियम दो तरह से पढ़ा जा सकता है"},

    "refuse_otp": {"en": "Please don't share any OTP, password or PIN with me or anyone else. I never need it. You'll type it yourself on gst.gov.in.",
                   "hi": "कृपया कोई OTP, पासवर्ड या PIN मुझे या किसी और को मत बताइए। मुझे इसकी कभी ज़रूरत नहीं। आप खुद gst.gov.in पर डालेंगे।"},
    "refuse_aadhaar_no": {"en": "Please don't say your Aadhaar number to me; I've not stored it. I only need to know whether you have it.",
                          "hi": "कृपया अपना आधार नंबर मुझे मत बताइए; मैंने उसे सेव नहीं किया। मुझे बस इतना जानना है कि आपके पास है या नहीं।"},
    "refuse_file": {"en": "I can't file or submit anything for you. I prepare your pack; you apply yourself on gst.gov.in, or with a GST Suvidha Kendra or a CA.",
                    "hi": "मैं आपके लिए कुछ भी फाइल या सबमिट नहीं कर सकता। मैं आपका पैक तैयार करता हूँ; आवेदन आप खुद gst.gov.in पर, या GST सुविधा केंद्र या CA के ज़रिये करें।"},
    "refuse_approval": {"en": "I can't promise approval. A GST officer decides, usually within 7 working days, or 30 days if a physical check is needed. A complete, correct application is the best you can do.",
                        "hi": "मैं मंज़ूरी का वादा नहीं कर सकता। फ़ैसला GST अधिकारी करते हैं, आमतौर पर 7 कार्य दिवस में, या जाँच हो तो 30 दिन में। सही और पूरा आवेदन ही सबसे अच्छा तरीका है।"},
    "answer": {"en": "{text} (Source: {cite})", "hi": "{text} (स्रोत: {cite})"},
    "no_answer": {"en": "I don't have an official source for that, so I won't guess. A CA or the GST help desk (1800-103-4786) can answer it.",
                  "hi": "इसका मेरे पास कोई सरकारी स्रोत नहीं है, इसलिए मैं अंदाज़ा नहीं लगाऊँगा। CA या GST हेल्पडेस्क (1800-103-4786) बता सकते हैं।"},
}

SLOT_LABEL = {
    "state": {"en": "shop in {v}", "hi": "दुकान {v} में"},
    "supply_kind": {"en": "you sell {v}", "hi": "आप {v} बेचते हैं"},
    "service_income": {"en": "service income {v} a year", "hi": "सेवा से कमाई {v} सालाना"},
    "turnover_current": {"en": "this year's sales {v}", "hi": "इस साल की बिक्री {v}"},
    "turnover_last": {"en": "last year's sales {v}", "hi": "पिछले साल की बिक्री {v}"},
    "inter_state": {"en": "sales to other States: {v}", "hi": "दूसरे राज्यों में बिक्री: {v}"},
    "ecommerce": {"en": "online platform sales: {v}", "hi": "ऑनलाइन बिक्री: {v}"},
    "notified_goods": {"en": "ice cream/pan masala/tobacco: {v}", "hi": "आइसक्रीम/पान मसाला/तंबाकू: {v}"},
    "b2b_monthly_tax": {"en": "GST on sales to businesses {v} a month", "hi": "व्यापारियों को बिक्री पर GST {v} महीना"},
    "other_reg_same_state": {"en": "existing registration in this State: {v}", "hi": "इसी राज्य में पहले से रजिस्ट्रेशन: {v}"},
    "aadhaar_ok": {"en": "can do Aadhaar authentication: {v}", "hi": "आधार ऑथेंटिकेशन कर सकते हैं: {v}"},
}
KIND = {"goods": {"en": "goods", "hi": "सामान"}, "services": {"en": "services", "hi": "सेवाएँ"},
        "both": {"en": "goods and services", "hi": "सामान और सेवाएँ"}}
YN = {True: {"en": "yes", "hi": "हाँ"}, False: {"en": "no", "hi": "नहीं"}}
NUMERIC = {"turnover_current", "turnover_last", "service_income", "b2b_monthly_tax"}


def slot_value(name: str, v, lang: str) -> str:
    if name in NUMERIC:
        return money(v, lang) if v else ("₹0" if lang == "en" else "₹0 (कुछ नहीं)")
    if name == "state":
        return state_name(v, lang)
    if name == "supply_kind":
        return KIND.get(v, {}).get(lang, str(v))
    if isinstance(v, bool):
        return YN[v][lang]
    return str(v)


def say(key: str, lang: str, **kw) -> str:
    lang = lang if lang in ("en", "hi") else "en"
    return T[key][lang].format(**kw)


def readback(facts: dict, lang: str) -> str:
    parts = [SLOT_LABEL[k][lang].format(v=slot_value(k, v, lang)) for k, v in facts.items() if k in SLOT_LABEL]
    return say("readback", lang, what="; ".join(parts))


DOC_LABEL = {
    "pan": {"en": "PAN card", "hi": "PAN कार्ड"}, "aadhaar": {"en": "Aadhaar", "hi": "आधार"},
    "photo": {"en": "photograph", "hi": "फोटो"}, "rent_agreement": {"en": "rent agreement", "hi": "रेंट एग्रीमेंट"},
    "electricity_bill": {"en": "electricity bill", "hi": "बिजली बिल"},
    "property_tax": {"en": "property tax receipt", "hi": "प्रॉपर्टी टैक्स रसीद"},
    "consent_letter": {"en": "consent letter from the owner", "hi": "मालिक का सहमति पत्र"},
    "bank_proof": {"en": "bank passbook or cancelled cheque", "hi": "बैंक पासबुक या कैंसल चेक"},
}


def doc_label(key: str, lang: str) -> str:
    lang = lang if lang in ("en", "hi") else "en"
    sep = " or " if lang == "en" else " या "
    return sep.join(DOC_LABEL.get(k, {}).get(lang, k) for k in key.split(" or "))
