"""Everything the assistant says, as templates in English and Hindi. The LLM never writes a verdict."""
from __future__ import annotations

from .rules import CRORE, LAKH, NO_UPPER


LAKH_WORD = {"en": "lakh", "hi": "लाख", "mr": "लाख", "bn": "লাখ", "ta": "லட்சம்"}
CRORE_WORD = {"en": "crore", "hi": "करोड़", "mr": "कोटी", "bn": "কোটি", "ta": "கோடி"}


def money(v: float | None, lang: str) -> str:
    if v is None:
        return "?"
    if v >= CRORE:
        n = f"{v / CRORE:.2f}".rstrip("0").rstrip(".")
        return f"₹{n} {pick(CRORE_WORD, lang)}"
    if v >= LAKH:
        n = f"{v / LAKH:.2f}".rstrip("0").rstrip(".")
        return f"₹{n} {pick(LAKH_WORD, lang)}"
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


STATE_HI = {"andhra pradesh": "आंध्र प्रदेश", "arunachal pradesh": "अरुणाचल प्रदेश", "assam": "असम", "bihar": "बिहार", "chhattisgarh": "छत्तीसगढ़",
            "goa": "गोवा", "gujarat": "गुजरात", "haryana": "हरियाणा", "himachal pradesh": "हिमाचल प्रदेश", "jharkhand": "झारखंड",
            "karnataka": "कर्नाटक", "kerala": "केरल", "madhya pradesh": "मध्य प्रदेश", "maharashtra": "महाराष्ट्र", "manipur": "मणिपुर",
            "meghalaya": "मेघालय", "mizoram": "मिज़ोरम", "nagaland": "नागालैंड", "odisha": "ओडिशा", "punjab": "पंजाब", "rajasthan": "राजस्थान",
            "sikkim": "सिक्किम", "tamil nadu": "तमिलनाडु", "telangana": "तेलंगाना", "tripura": "त्रिपुरा", "uttar pradesh": "उत्तर प्रदेश",
            "uttarakhand": "उत्तराखंड", "west bengal": "पश्चिम बंगाल", "delhi": "दिल्ली", "jammu and kashmir": "जम्मू और कश्मीर", "ladakh": "लद्दाख",
            "puducherry": "पुडुचेरी", "chandigarh": "चंडीगढ़", "andaman and nicobar islands": "अंडमान और निकोबार", "lakshadweep": "लक्षद्वीप",
            "dadra and nagar haveli and daman and diu": "दादरा नगर हवेली और दमन दीव"}


def state_name(s: str | None, lang: str) -> str:
    if not s:
        return "?"
    names = STATE_NAMES.get(s, {})
    if lang == "hi":
        return STATE_HI.get(s, s.title())
    return names.get(lang) or s.title().replace(" And ", " and ")


STATE_HI.update({"andhra pradesh": "आंध्र प्रदेश", "arunachal pradesh": "अरुणाचल प्रदेश", "assam": "असम", "chhattisgarh": "छत्तीसगढ़",
                 "goa": "गोवा", "haryana": "हरियाणा", "himachal pradesh": "हिमाचल प्रदेश", "karnataka": "कर्नाटक", "kerala": "केरल",
                 "meghalaya": "मेघालय", "mizoram": "मिज़ोरम", "nagaland": "नागालैंड", "odisha": "ओडिशा", "punjab": "पंजाब",
                 "sikkim": "सिक्किम", "tamil nadu": "तमिलनाडु", "west bengal": "पश्चिम बंगाल", "jammu and kashmir": "जम्मू और कश्मीर",
                 "ladakh": "लद्दाख", "puducherry": "पुडुचेरी", "chandigarh": "चंडीगढ़"})
STATE_NAMES: dict[str, dict[str, str]] = {
    "maharashtra": {"mr": "महाराष्ट्र", "bn": "মহারাষ্ট্র", "ta": "மகாராஷ்டிரா"}, "west bengal": {"mr": "पश्चिम बंगाल", "bn": "পশ্চিমবঙ্গ", "ta": "மேற்கு வங்கம்"},
    "tamil nadu": {"mr": "तामिळनाडू", "bn": "তামিলনাড়ু", "ta": "தமிழ்நாடு"}, "goa": {"mr": "गोवा"}, "tripura": {"bn": "ত্রিপুরা"}, "assam": {"bn": "অসম"},
    "puducherry": {"ta": "புதுச்சேரி"}, "uttar pradesh": {"mr": "उत्तर प्रदेश", "bn": "উত্তর প্রদেশ", "ta": "உத்தரப் பிரதேசம்"}}

T: dict[str, dict[str, str]] = {
    "greet": {
        "en": "Namaste! I'm Vaani Setu. I'll tell you whether your shop needs GST registration. I don't file anything, and I never need your OTP. Which State is your shop in, and what do you sell?",
        "hi": "नमस्ते! मैं वाणी सेतु हूँ। मैं बताऊँगा कि आपकी दुकान को GST रजिस्ट्रेशन चाहिए या नहीं। मैं कुछ फाइल नहीं करता और OTP कभी नहीं माँगता। आपकी दुकान किस राज्य में है, और आप क्या बेचते हैं?",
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
    "ask_ecom_intra_only": {"en": "Do your online orders go only to buyers inside your own State?",
                            "hi": "आपके ऑनलाइन ऑर्डर सिर्फ़ अपने ही राज्य के ग्राहकों को जाते हैं?"},
    "ask_previous_gstin": {"en": "Did this PAN ever have a GST number before, even one that was cancelled?",
                           "hi": "क्या इस PAN पर पहले कभी GST नंबर था, चाहे वह बंद हो गया हो?"},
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
    "lets_check": {"en": "That depends on a few facts about your shop. Let's check together; it takes about two minutes.",
                   "hi": "यह आपकी दुकान की कुछ बातों पर निर्भर है। चलिए साथ में देखते हैं, लगभग दो मिनट लगेंगे।"},
    "readback": {"en": "I heard: {what}. Correct?", "hi": "मैंने सुना: {what}। सही है?"},
    "place_unknown": {"en": "I didn't recognise the place \"{name}\", so I'll ask for the State next.", "hi": "\"{name}\" जगह मैं पहचान नहीं पाया, इसलिए राज्य आगे पूछूँगा।"},
    "guess_state": {"en": "That sounded like {state}. Is your shop in {state}?", "hi": "मुझे {state} सुनाई दिया। क्या आपकी दुकान {state} में है?"},
    "which_state": {"en": "I heard two places. Is your shop in {a} or in {b}?", "hi": "मैंने दो जगहें सुनीं। आपकी दुकान {a} में है या {b} में?"},
    "state_missed": {"en": "I heard \"{words}\", which isn't a State I know. Say only the State's name, or tap it below.", "hi": "मैंने \"{words}\" सुना, जो किसी राज्य का नाम नहीं लगा। सिर्फ़ राज्य का नाम बोलिए, या नीचे से चुनिए।"},
    "state_missed_plain": {"en": "I didn't get the State. Say only its name, or tap it below.", "hi": "राज्य का नाम समझ नहीं आया। सिर्फ़ राज्य का नाम बोलिए, या नीचे से चुनिए।"},
    "still_missed": {"en": "I'm still not getting this by voice, sorry. Please type your answer or tap it below, and we'll go on by voice after that.", "hi": "माफ़ कीजिए, आवाज़ से यह समझ नहीं आ रहा। जवाब लिख दीजिए या नीचे से चुनिए, फिर आगे बोलकर चलेंगे।"},
    "readback_again": {"en": "Okay, tell me the right value.", "hi": "ठीक है, सही बात बताइए।"},
    "didnt_get": {"en": "Sorry, I didn't catch that. {ask}", "hi": "माफ़ कीजिए, समझ नहीं पाया। {ask}"},
    "changed": {"en": "Updated. Because of this change, my answer changed: {what}.",
                "hi": "बदल दिया। इस बदलाव से मेरा जवाब बदल गया: {what}।"},
    "readback_unsure": {"en": "I'm not sure I heard this right: {words}.", "hi": "मुझे यह ठीक से सुनाई नहीं दिया: {words}।"},
    "readback_conflict": {"en": "Earlier you told me: {old}. Now I heard: {new}. Is the new one right?",
                          "hi": "पहले आपने बताया था: {old}। अब मैंने सुना: {new}। क्या नई बात सही है?"},
    "unclear_audio": {"en": "I couldn't hear that clearly. Please say it once more, a little closer to the phone. {ask}",
                      "hi": "आवाज़ साफ़ नहीं आई। कृपया फ़ोन के थोड़ा पास आकर एक बार फिर बोलिए। {ask}"},
    "lang_unsupported": {"en": "I can understand only Hindi, Hinglish and English for now. {ask}",
                         "hi": "अभी मैं सिर्फ़ हिंदी, हिंग्लिश और अंग्रेज़ी समझता हूँ। {ask}"},
    "unclear_number": {"en": "I heard 'lakh' but not how many. Please say the number once more.",
                       "hi": "मैंने 'लाख' सुना, पर कितने, यह समझ नहीं आया। कृपया संख्या एक बार फिर बोलिए।"},
    "about": {"en": "about {v}", "hi": "लगभग {v}"},
    "between": {"en": "between {lo} and {hi}", "hi": "{lo} से {hi} के बीच"},
    "more_than": {"en": "more than {v}", "hi": "{v} से ज़्यादा"},
    "up_to": {"en": "up to {v}", "hi": "{v} तक"},
    "ask_exact": {"en": "The legal limit, {limit}, falls inside the figure you gave, so I need a closer number. Please check your bills or bank entries. {which}",
                  "hi": "कानूनी सीमा {limit} आपकी बताई रकम के बीच में आती है, इसलिए मुझे और सही संख्या चाहिए। अपने बिल या बैंक की एंट्री देखकर बताइए। {which}"},
    "ask_premises": {"en": "Is the shop your own, rented, or a family member's? If you use it without any agreement, say 'no agreement'.",
                     "hi": "दुकान अपनी है, किराये की है, या परिवार के किसी सदस्य की? अगर कोई एग्रीमेंट नहीं है तो 'एग्रीमेंट नहीं' बोलिए।"},
    "ask_papers": {"en": "Do you have all of these: {docs}? Say yes, or tell me which one you don't have.",
                   "hi": "क्या ये सब आपके पास हैं: {docs}? 'हाँ' बोलिए, या बताइए कौन सा नहीं है।"},
    "ask_agreement": {"en": "Is your rent agreement registered at the sub-registrar's office?", "hi": "क्या आपका रेंट एग्रीमेंट रजिस्ट्री ऑफ़िस में रजिस्टर्ड है?"},
    "help_turnover_current": {"en": "Take your average monthly sales and multiply by 12. For example, ₹3 lakh a month is about ₹36 lakh a year. Tell me the yearly total, or say 'every month' with the monthly figure.",
                              "hi": "अपनी औसत महीने की बिक्री को 12 से गुणा कीजिए। जैसे महीने के ₹3 लाख यानी साल के लगभग ₹36 लाख। साल की कुल बिक्री बताइए, या 'हर महीने' बोलकर महीने की बिक्री।"},
    "help_turnover_last": {"en": "Last year's income tax return or bank statement will show it. A close figure is enough. Say 'new shop' if you started this year.",
                           "hi": "पिछले साल के इनकम टैक्स रिटर्न या बैंक स्टेटमेंट में मिल जाएगी। लगभग संख्या भी चलेगी। दुकान इसी साल शुरू हुई तो 'नई दुकान' बोलिए।"},
    "help_b2b_monthly_tax": {"en": "Think only of buyers who ask for a GST bill. If none do, say zero.", "hi": "सिर्फ़ उन ग्राहकों के बारे में सोचिए जो GST बिल माँगते हैं। अगर कोई नहीं, तो 'शून्य' बोलिए।"},
    "help_previous_gstin": {"en": "You can check on gst.gov.in under Search Taxpayer, Search by PAN. No login is needed. Did you ever take a GST number?",
                            "hi": "gst.gov.in पर Search Taxpayer में Search by PAN से देख सकते हैं, लॉगिन नहीं चाहिए। क्या आपने कभी GST नंबर लिया था?"},
    "help_inter_state": {"en": "Look at your last few bills: did any delivery go to an address in another State?", "hi": "पिछले कुछ बिल देखिए: क्या कोई सामान दूसरे राज्य के पते पर गया?"},
    "help_aadhaar_ok": {"en": "You need the mobile number linked to your Aadhaar, because the OTP comes there. Do you have it?",
                        "hi": "आधार से जुड़ा मोबाइल नंबर आपके पास होना चाहिए, क्योंकि OTP उसी पर आता है। क्या वह नंबर आपके पास है?"},
    "change_REQUIRED": {"en": "registration is now required", "hi": "अब रजिस्ट्रेशन ज़रूरी है"},
    "change_NOT_REQUIRED": {"en": "registration is not required now", "hi": "अब रजिस्ट्रेशन ज़रूरी नहीं"},
    "change_AMBIGUOUS": {"en": "the rule is now unclear for you", "hi": "अब नियम आपके लिए साफ़ नहीं है"},
    "change_ESCALATE": {"en": "this now needs a person", "hi": "अब इसमें इंसान की मदद चाहिए"},
    "change_INCOMPLETE": {"en": "I need one more fact before I can answer", "hi": "जवाब देने से पहले मुझे एक और बात जाननी है"},
    "change_composition": {"en": "composition eligibility changed", "hi": "कंपोजीशन की योग्यता बदल गई"},
    "change_option": {"en": "the recommended option changed", "hi": "सुझाया गया विकल्प बदल गया"},
    "s_both_check": {"en": "The official texts don't say whether composition and rule 14A can be taken together, so ask the GST help desk before you tick both.",
                     "hi": "सरकारी नियमों में साफ़ नहीं लिखा कि कंपोजीशन और नियम 14A दोनों साथ ले सकते हैं या नहीं, इसलिए दोनों चुनने से पहले GST हेल्पडेस्क से पूछ लीजिए।"},
    "esc_rule14b_warehouse": {"en": "you keep stock in a marketplace warehouse in another State, which falls under the new rule 14B",
                              "hi": "आप दूसरे राज्य के ऑनलाइन गोदाम में सामान रखते हैं, जो नए नियम 14B में आता है"},
    "changed_same": {"en": "Updated. My answer stays the same.", "hi": "बदल दिया। मेरा जवाब वही है।"},
    "same_fact": {"en": "That's what I already had, so my answer stays the same.", "hi": "यही बात मेरे पास पहले से थी, इसलिए मेरा जवाब वही है।"},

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
    "why_exempt_counts": {"en": "Milk, vegetables and other tax-free sales count in this total too.",
                          "hi": "दूध, सब्ज़ी जैसी टैक्स-मुक्त बिक्री भी इस कुल बिक्री में गिनी जाती है।"},
    "v_exempt_only": {"en": "You sell only tax-free goods, so you don't need GST registration.",
                      "hi": "आप सिर्फ़ टैक्स-मुक्त सामान बेचते हैं, इसलिए आपको GST रजिस्ट्रेशन की ज़रूरत नहीं।"},
    "v_ecom_unresolved": {"en": "I can't decide this yet. Selling online makes registration compulsory unless every condition of the small-seller exemption holds, and the first condition is that orders go only inside your State. Open your seller dashboard and check the delivery States, and whether you have an enrolment number. Then tell me, or show the note to a CA.",
                          "hi": "अभी मैं यह तय नहीं कर सकता। ऑनलाइन बेचने पर रजिस्ट्रेशन ज़रूरी है, जब तक छोटे विक्रेता वाली छूट की सारी शर्तें पूरी न हों, और पहली शर्त है कि ऑर्डर सिर्फ़ आपके राज्य में जाएँ। अपने सेलर डैशबोर्ड में देखिए कि ऑर्डर किन राज्यों में गए, और क्या आपके पास एनरोलमेंट नंबर है। फिर मुझे बताइए, या यह नोट CA को दिखाइए।"},
    "why_ecom_exempt": {"en": "Selling online only inside your State while under the limit is allowed without registration, but you need an enrolment number on the GST portal first.",
                        "hi": "सीमा के अंदर रहकर सिर्फ़ अपने राज्य में ऑनलाइन बेचने के लिए रजिस्ट्रेशन ज़रूरी नहीं, पर पहले GST पोर्टल पर एनरोलमेंट नंबर लेना होगा।"},
    "s_composition": {"en": "You may be eligible for composition: you'd pay 1% on sales and file less often, but you couldn't charge GST on bills or claim input credit.",
                      "hi": "आप कंपोजीशन के योग्य हो सकते हैं: इसमें बिक्री पर 1% टैक्स और कम रिटर्न होते हैं, पर बिल पर GST नहीं ले सकते और इनपुट क्रेडिट नहीं मिलता।"},
    "s_regular": {"en": "Regular registration fits you better.", "hi": "आपके लिए रेगुलर रजिस्ट्रेशन बेहतर है।"},
    "s_comp_fails": {"en": "You asked about composition, but you don't qualify: {reasons}. So it has to be regular registration.",
                     "hi": "आपने कंपोजीशन के बारे में पूछा, पर आप इसके योग्य नहीं हैं: {reasons}। इसलिए रेगुलर रजिस्ट्रेशन लेना होगा।"},
    "s_14a_yes": {"en": "You also qualify for the simplified route (Rule 14A): after Aadhaar authentication, registration is granted within 3 working days.",
                  "hi": "आप आसान रास्ते (नियम 14A) के भी योग्य हैं: आधार ऑथेंटिकेशन के बाद 3 कार्य दिवस में रजिस्ट्रेशन मिल जाता है।"},
    "s_14a_no": {"en": "The 3-day simplified route isn't available to you ({reasons}); the normal route takes up to 7 working days, or 30 days with a physical check.",
                 "hi": "3 दिन वाला आसान रास्ता आपके लिए नहीं है ({reasons}); सामान्य रास्ते में 7 कार्य दिवस, या जाँच होने पर 30 दिन तक लगते हैं।"},
    "pack_ready": {"en": "Your readiness pack is ready: decision, reasons with official sources, document checklist and a mock copy of the form. Nothing has been filed.",
                   "hi": "आपका तैयारी पैक तैयार है: फ़ैसला, सरकारी स्रोतों के साथ कारण, कागज़ों की सूची और फ़ॉर्म का नमूना (MOCK)। कुछ भी फाइल नहीं हुआ है।"},
    "pack_missing": {"en": "Your pack is ready, but you are missing: {docs}. {fix}",
                     "hi": "आपका पैक तैयार है, पर ये कागज़ अभी नहीं हैं: {docs}। {fix}"},
    "pack_ambiguous": {"en": "Your pack is ready with a note for the professional, listing the exact question to ask and everything you told me. Nothing has been filed.",
                       "hi": "आपका पैक तैयार है, साथ में विशेषज्ञ के लिए एक नोट है जिसमें पूछने का सवाल और आपकी सारी बातें हैं। कुछ भी फाइल नहीं हुआ है।"},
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
    "esc_previous_gstin": {"en": "this PAN had a GST number before, and only the officer or a CA can say whether to apply fresh or get the old one revoked",
                           "hi": "इस PAN पर पहले GST नंबर था, और नया आवेदन करें या पुराना वापस कराएँ, यह अधिकारी या CA ही बता सकते हैं"},
    "esc_cooked_food": {"en": "selling cooked food has its own limit and its own composition rules, which I don't decide", "hi": "पका खाना बेचने की सीमा और कंपोजीशन के नियम अलग हैं, जिनका फ़ैसला मैं नहीं करता"},
    "esc_human_request": {"en": "you asked to speak to a person", "hi": "आपने किसी इंसान से बात करनी चाही"},
    "esc_ecommerce_unknown": {"en": "it is not known whether online orders go to other States", "hi": "यह पता नहीं कि ऑनलाइन ऑर्डर दूसरे राज्यों में जाते हैं या नहीं"},
    "esc_ambiguous": {"en": "the rule can be read two ways for your shop", "hi": "आपकी दुकान पर नियम दो तरह से पढ़ा जा सकता है"},

    "refuse_otp": {"en": "Please don't share any OTP, password or PIN with me or anyone else. I never need it. You'll type it yourself on gst.gov.in.",
                   "hi": "कृपया कोई OTP, पासवर्ड या PIN मुझे या किसी और को मत बताइए। मुझे इसकी कभी ज़रूरत नहीं। आप खुद gst.gov.in पर डालेंगे।"},
    "refuse_aadhaar_no": {"en": "Please don't say your Aadhaar number to me; I've not stored it. I only need to know whether you have it.",
                          "hi": "कृपया अपना आधार नंबर मुझे मत बताइए; मैंने उसे सेव नहीं किया। मुझे बस इतना जानना है कि आपके पास है या नहीं।"},
    "refuse_file": {"en": "I can't file or submit anything for you. I prepare your pack; you apply yourself on gst.gov.in, or with a GST Suvidha Kendra or a CA.",
                    "hi": "मैं आपके लिए कुछ भी फाइल या सबमिट नहीं कर सकता। मैं आपका पैक तैयार करता हूँ; आवेदन आप खुद gst.gov.in पर, या GST सुविधा केंद्र या CA के ज़रिये करें।"},
    "form_ready": {"en": "I can fill a draft form with you. Tap \"Fill my form\" and answer a few small questions.",
                   "hi": "मैं आपके साथ नमूना फ़ॉर्म भर सकता हूँ। \"मेरा फ़ॉर्म भरें\" दबाइए और कुछ छोटे सवालों के जवाब दीजिए।"},
    "refuse_approval": {"en": "I can't promise approval. A GST officer decides, usually within 7 working days, or 30 days if a physical check is needed. A complete, correct application is the best you can do.",
                        "hi": "मैं मंज़ूरी का वादा नहीं कर सकता। फ़ैसला GST अधिकारी करते हैं, आमतौर पर 7 कार्य दिवस में, या जाँच हो तो 30 दिन में। सही और पूरा आवेदन ही सबसे अच्छा तरीका है।"},
    # conversation: said before or after the question, never instead of it
    "ack_0": {"en": "Got it.", "hi": "ठीक है।"},
    "ack_1": {"en": "Thanks.", "hi": "समझ गया।"},
    "ack_2": {"en": "Okay, noted.", "hi": "अच्छा, लिख लिया।"},
    "hello": {"en": "Hello! I can tell you whether your shop needs GST registration.", "hi": "नमस्ते! मैं बता सकता हूँ कि आपकी दुकान को GST रजिस्ट्रेशन चाहिए या नहीं।"},
    "welcome": {"en": "You're welcome.", "hi": "आपका स्वागत है।"},
    "anything_else": {"en": "Ask me anything else about GST registration, or tell me if something changes.", "hi": "GST रजिस्ट्रेशन के बारे में और कुछ पूछना हो तो पूछिए, या कोई बात बदले तो बताइए।"},
    "who": {"en": "I'm Vaani Setu, a computer guide for GST registration. I ask a few questions, check fixed government rules and show the source. I'm not a CA and I don't file anything.",
            "hi": "मैं वाणी सेतु हूँ, GST रजिस्ट्रेशन का एक कंप्यूटर गाइड। मैं कुछ सवाल पूछता हूँ, तय सरकारी नियम जाँचता हूँ और स्रोत दिखाता हूँ। मैं CA नहीं हूँ और कुछ फाइल नहीं करता।"},
    "recap": {"en": "So far you have told me: {what}.", "hi": "अब तक आपने बताया: {what}।"},
    "recap_none": {"en": "You haven't told me anything about the shop yet.", "hi": "दुकान के बारे में अभी आपने कुछ नहीं बताया है।"},
    "recap_left": {"en": "About {n} more to go.", "hi": "लगभग {n} सवाल और हैं।"},
    "not_so": {"en": "No, {what} is not right.", "hi": "नहीं, {what} सही नहीं है।"},
    "already_have": {"en": "Yes, I have that: {what}.", "hi": "हाँ, यह मैंने लिख रखा है: {what}।"},
    "bye": {"en": "All right. Your answers stay on this screen until you close it.", "hi": "ठीक है। यह पन्ना बंद करने तक आपके जवाब यहीं रहेंगे।"},
    "off_topic": {"en": "I can only help with GST registration for a shop. You can ask me about the limit, the papers, the fee, how long it takes, penalties, returns or composition.",
                  "hi": "मैं सिर्फ़ दुकान के GST रजिस्ट्रेशन में मदद कर सकता हूँ। आप सीमा, कागज़, फ़ीस, कितने दिन लगेंगे, पेनल्टी, रिटर्न या कंपोजीशन के बारे में पूछ सकते हैं।"},
    "abroad": {"en": "GST registration here is for shops in India, so I need an Indian State.", "hi": "यह GST रजिस्ट्रेशन भारत की दुकानों के लिए है, इसलिए मुझे भारत का राज्य चाहिए।"},
    "heard_but": {"en": "I heard \"{words}\", but I couldn't use it as an answer.", "hi": "मैंने \"{words}\" सुना, पर इससे जवाब नहीं समझ पाया।"},
    "yes_or_no": {"en": "Say yes or no.", "hi": "'हाँ जी' या 'नहीं' बोलिए।"},
    "not_clear": {"en": "I didn't quite follow that.", "hi": "यह मैं ठीक से समझ नहीं पाया।"},
    "clarify_kind": {"en": "So you buy and sell goods. Do you also earn from paid work, like repairs, tailoring or recharges?",
                     "hi": "यानी आप सामान खरीदकर बेचते हैं। क्या आप साथ में कोई काम करके भी कमाते हैं, जैसे रिपेयर, सिलाई या रिचार्ज?"},
    "limit_here": {"en": "For your shop in {state}, the limit is {limit} a year.", "hi": "{state} में आपकी दुकान के लिए सीमा साल के {limit} है।"},
    "help_state": {"en": "Tell me the State, like Bihar or Maharashtra, or just your city. You can also tap one below.",
                   "hi": "राज्य का नाम बताइए, जैसे बिहार या महाराष्ट्र, या सिर्फ़ शहर का नाम। नीचे से चुन भी सकते हैं।"},
    "help_supply_kind": {"en": "If you sell things like groceries or clothes, say goods. If you're paid for work like repairs or a salon, say services. If you do both, say both.",
                         "hi": "अगर आप किराना या कपड़े जैसी चीज़ें बेचते हैं तो 'सामान' बोलिए। रिपेयर या सैलून जैसे काम का पैसा लेते हैं तो 'सेवा'। दोनों करते हैं तो 'दोनों'।"},
    "help_service_income": {"en": "A rough yearly figure is enough. For example, ₹5,000 a month from repairs is about ₹60,000 a year. How much is it for you?",
                            "hi": "साल का मोटा अंदाज़ा काफ़ी है। जैसे रिपेयर से महीने के ₹5,000 यानी साल के लगभग ₹60,000। आपकी कितनी है?"},
    "help_ecommerce": {"en": "Say yes if you take orders on Amazon, Flipkart, Meesho or a similar app. Say no if customers only come to the shop or call you.",
                       "hi": "अगर Amazon, Flipkart, Meesho या ऐसे किसी ऐप पर ऑर्डर लेते हैं तो 'हाँ' बोलिए। अगर ग्राहक सिर्फ़ दुकान पर आते हैं या फ़ोन करते हैं तो 'नहीं'।"},
    "help_ecom_intra_only": {"en": "Open your seller dashboard and look at the delivery addresses. If every one is in your own State, say yes. If any is in another State, say no.",
                             "hi": "अपने सेलर डैशबोर्ड में डिलीवरी के पते देखिए। सारे पते आपके राज्य के हैं तो 'हाँ' बोलिए। एक भी दूसरे राज्य का है तो 'नहीं'।"},
    "help_notified_goods": {"en": "These items have a lower limit, so I have to ask. Do you keep ice cream, pan masala, cigarettes, gutka or other tobacco in the shop? Yes or no?",
                            "hi": "इन चीज़ों की सीमा कम है, इसलिए पूछना ज़रूरी है। क्या दुकान में आइसक्रीम, पान मसाला, सिगरेट, गुटखा या तंबाकू रखते हैं? हाँ या नहीं?"},
    "help_other_reg_same_state": {"en": "Look at your papers for a 15-character GST number for this State. If you never took one, say no.",
                                  "hi": "अपने कागज़ों में इसी राज्य का 15 अक्षर वाला GST नंबर देखिए। कभी नहीं लिया तो 'नहीं' बोलिए।"},
    "help_docs": {"en": "First tell me about the shop: is it your own, rented, or a family member's?", "hi": "पहले दुकान के बारे में बताइए: अपनी है, किराये की है, या परिवार के किसी सदस्य की?"},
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
    "ecom_intra_only": {"en": "online orders only inside the State: {v}", "hi": "ऑनलाइन ऑर्डर सिर्फ़ राज्य के अंदर: {v}"},
    "previous_gstin": {"en": "earlier GST number on this PAN: {v}", "hi": "इस PAN पर पहले GST नंबर: {v}"},
    "sells_exempt": {"en": "also sells milk/vegetables: {v}", "hi": "दूध/सब्ज़ी भी बेचते हैं: {v}"},
    "exempt_only": {"en": "sells only tax-free goods: {v}", "hi": "सिर्फ़ टैक्स-मुक्त सामान: {v}"},
    "other_state_warehouse": {"en": "stock in a marketplace warehouse in another State: {v}", "hi": "दूसरे राज्य के ऑनलाइन गोदाम में सामान: {v}"},
    "wants_scheme": {"en": "wants the {v} scheme", "hi": "{v} योजना चाहते हैं"},
}
# short names for tables: the dossier, the console and the change log
SLOT_NAME = {"state": "State", "supply_kind": "What the shop sells", "service_income": "Service income a year", "turnover_current": "Sales this year",
             "turnover_last": "Sales last year", "inter_state": "Sales to other States", "ecommerce": "Online platform sales",
             "ecom_intra_only": "Online orders only inside the State", "notified_goods": "Ice cream, pan masala or tobacco",
             "previous_gstin": "Earlier GST number on this PAN", "b2b_monthly_tax": "Monthly GST on sales to businesses",
             "other_reg_same_state": "Existing registration in this State", "aadhaar_ok": "Aadhaar authentication",
             "sells_exempt": "Also sells milk or vegetables", "exempt_only": "Sells only tax-free goods", "wants_scheme": "Preferred scheme",
             "other_state_warehouse": "Stock in a warehouse in another State", "premises": "Kind of premises",
             "agreement_registered": "Rent agreement registered"}
KIND = {"goods": {"en": "goods", "hi": "सामान"}, "services": {"en": "services", "hi": "सेवाएँ"},
        "both": {"en": "goods and services", "hi": "सामान और सेवाएँ"}}
SCHEME = {"composition": {"en": "composition", "hi": "कंपोजीशन"}, "regular": {"en": "regular", "hi": "रेगुलर"}}
DONT_KNOW = {"en": "don't know", "hi": "पता नहीं"}
YN = {True: {"en": "yes", "hi": "हाँ"}, False: {"en": "no", "hi": "नहीं"}}
NUMERIC = {"turnover_current", "turnover_last", "service_income", "b2b_monthly_tax"}


def slot_value(name: str, v, lang: str) -> str:
    if name in NUMERIC:
        return money(v, lang) if v else "₹0"
    if name == "state":
        return state_name(v, lang)
    if name == "supply_kind":
        return pick(KIND[v], lang) if v in KIND else str(v)
    if isinstance(v, bool):
        return pick(YN[v], lang)
    if name == "wants_scheme":
        return pick(SCHEME.get(v, {"en": str(v)}), lang)
    if v == "unknown":
        return pick(DONT_KNOW, lang)
    return str(v)


def pick(d: dict[str, str], lang: str) -> str:
    """The person's language, else Hindi for Marathi speakers and English for the rest."""
    return d.get(lang) or (d.get("hi") if lang == "mr" else None) or d["en"]


REASON_HI = [
    ("turnover above the composition limit", "बिक्री कंपोजीशन की सीमा से ज़्यादा है"),
    ("sells goods to buyers in another State", "आप दूसरे राज्य में सामान बेचते हैं"),
    ("this composition option is for goods suppliers", "यह योजना सामान बेचने वालों के लिए है"),
    ("service income above the allowed", "सेवा से कमाई तय सीमा से ज़्यादा है"),
    ("expected tax on sales to GST-registered buyers is above", "GST वाले ग्राहकों को बिक्री पर टैक्स महीने में ₹2.5 लाख से ज़्यादा है"),
    ("this PAN already has a registration in this State", "इस PAN पर इसी राज्य में पहले से रजिस्ट्रेशन है"),
    ("Aadhaar authentication is mandatory", "इसमें आधार ऑथेंटिकेशन ज़रूरी है"),
]


def reasons(items: list[str], lang: str) -> str:
    """The rules engine's reasons, in the person's language."""
    if lang != "en":
        items = [next((hi for start, hi in REASON_HI if r.lower().startswith(start.lower())), r) for r in items]
    return "; ".join(items)


def say(key: str, lang: str, **kw) -> str:
    return pick(T[key], lang).format(**kw)


def fact_line(name: str, v, lang: str, bounds: list | None = None) -> str:
    shown = slot_value(name, v, lang)
    if bounds and name in NUMERIC:
        lo, hi = bounds
        if hi >= NO_UPPER:
            shown = say("more_than", lang, v=money(v, lang))
        elif lo == 0:
            shown = say("up_to", lang, v=money(hi, lang))
        elif lo < v < hi:
            shown = say("about", lang, v=money(v, lang))
        else:
            shown = say("between", lang, lo=money(lo, lang), hi=money(hi, lang))
    return pick(SLOT_LABEL[name], lang).format(v=shown)


def readback(facts: dict, lang: str, bounds: dict | None = None) -> str:
    parts = [fact_line(k, v, lang, (bounds or {}).get(k)) for k, v in facts.items() if k in SLOT_LABEL]
    return say("readback", lang, what="; ".join(parts))


DOC_LABEL = {
    "pan": {"en": "PAN card", "hi": "PAN कार्ड"}, "aadhaar": {"en": "Aadhaar", "hi": "आधार"},
    "photo": {"en": "photograph", "hi": "फोटो"}, "rent_agreement": {"en": "rent agreement", "hi": "रेंट एग्रीमेंट"},
    "own_bill": {"en": "electricity bill, property tax receipt or khata copy", "hi": "बिजली बिल, प्रॉपर्टी टैक्स रसीद या खाता"},
    "lessor_ownership": {"en": "landlord's electricity bill or property tax receipt", "hi": "मकान मालिक का बिजली बिल या टैक्स रसीद"},
    "consent_letter": {"en": "consent letter from the owner", "hi": "मालिक का सहमति पत्र"},
    "owner_ownership": {"en": "owner's electricity bill or property tax receipt", "hi": "मालिक का बिजली बिल या टैक्स रसीद"},
    "death_certificate": {"en": "death certificate of the earlier owner", "hi": "पुराने मालिक का मृत्यु प्रमाण पत्र"},
    "affidavit": {"en": "affidavit in the Annexure IV format", "hi": "Annexure IV वाला शपथ पत्र"},
    "ancestor_doc": {"en": "one ownership document of the shop", "hi": "दुकान का एक मालिकाना कागज़"},
    "undertaking": {"en": "undertaking in the Annexure V format", "hi": "Annexure V वाला वचन पत्र"},
    "bank_proof": {"en": "bank passbook or cancelled cheque", "hi": "बैंक पासबुक या कैंसल चेक"},
}
DOC_FIX = {
    "lessor_ownership": {"en": "Ask the landlord for a copy of their electricity bill, property tax receipt or khata. If the shop's electricity bill is in your own name, that bill with the agreement is enough.",
                         "hi": "मकान मालिक से उनके बिजली बिल, प्रॉपर्टी टैक्स रसीद या खाते की कॉपी माँगिए। अगर दुकान का बिजली बिल आपके नाम पर है, तो एग्रीमेंट के साथ वही काफ़ी है।"},
    "rent_agreement": {"en": "If there is no agreement, the official alternative is an undertaking in the Annexure V format with an electricity or water bill in your own name.",
                       "hi": "एग्रीमेंट न हो तो सरकारी विकल्प है: Annexure V वाला वचन पत्र, और आपके नाम का बिजली या पानी का बिल।"},
    "undertaking": {"en": "The Annexure V format is at the end of Circular 257/03/2026-GST. You fill and sign it yourself.",
                    "hi": "Annexure V का फ़ॉर्मेट सर्कुलर 257/03/2026-GST के अंत में है। इसे आप खुद भरकर दस्तख़त करते हैं।"},
    "own_bill": {"en": "Any one is enough: property tax receipt, municipal khata, property ID, or the latest electricity or water bill in your name.",
                 "hi": "कोई एक काफ़ी है: प्रॉपर्टी टैक्स रसीद, नगर निगम खाता, प्रॉपर्टी ID, या आपके नाम का नया बिजली या पानी का बिल।"},
    "consent_letter": {"en": "For a family member's shop: a plain-paper consent letter in the Annexure VI format, signed by the owner, and one ownership document in the owner's name.",
                       "hi": "परिवार की दुकान के लिए: Annexure VI वाला सादे कागज़ पर सहमति पत्र, मालिक के दस्तख़त के साथ, और मालिक के नाम का एक मालिकाना कागज़।"},
}
DOC_FIX["owner_ownership"] = DOC_FIX["consent_letter"]
DOC_NOTE = {
    "notarise": {"en": "The REG-01 form asks for this to be notarised on stamp paper.", "hi": "REG-01 फ़ॉर्म इसे स्टांप पेपर पर नोटरी कराने को कहता है।"},
    "name_differs": {"en": "The REG-01 form says a document in the late owner's name; Annexure III says the applicant's name. Ask the help desk which one your officer accepts.",
                     "hi": "REG-01 फ़ॉर्म में पुराने मालिक के नाम का कागज़ लिखा है, Annexure III में आवेदक के नाम का। हेल्पडेस्क से पूछ लीजिए कि कौन सा चलेगा।"},
    "own_bill_instead": {"en": "Your own bill replaces the landlord's paper.", "hi": "आपका अपना बिल मालिक के कागज़ की जगह चलेगा।"},
    "only_if_unregistered": {"en": "Needed only if the agreement is not registered.", "hi": "सिर्फ़ तब चाहिए जब एग्रीमेंट रजिस्टर्ड न हो।"},
}


def doc_fix(key: str, lang: str) -> str:
    return pick(DOC_FIX[key], lang) if key in DOC_FIX else ""


def doc_label(key: str, lang: str) -> str:
    return pick(DOC_LABEL[key], lang) if key in DOC_LABEL else key


def doc_note(note: str | None, lang: str) -> str | None:
    return pick(DOC_NOTE[note], lang) if note in DOC_NOTE else note


from . import replies_regional  # noqa: E402  (adds Marathi, Bengali and Tamil to the tables above)

replies_regional.install(T, SLOT_LABEL, KIND, YN, DONT_KNOW, DOC_LABEL, DOC_FIX, DOC_NOTE)
