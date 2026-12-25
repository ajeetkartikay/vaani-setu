"""Hindi for the text on the Rules screen, which the rules engine writes in English.

The English sentence stays the one source: this file only maps it. A test runs every scenario and fails if one is missing.
"""
from __future__ import annotations

import re

TITLE_HI = {
    "R1": "सामान बेचने की बिक्री सीमा", "R2": "सेवा या मिले-जुले काम की बिक्री सीमा", "R3": "कुल बिक्री में क्या गिना जाता है",
    "R4": "सिर्फ़ टैक्स-मुक्त सामान", "R5": "दूसरे राज्यों में बिक्री", "R6": "ऑनलाइन प्लेटफ़ॉर्म पर बिक्री", "R7": "कंपोजीशन योजना",
    "R8": "तीन दिन वाला आसान रास्ता (नियम 14A)", "R9": "दुकान के पते का सबूत", "R10": "दुकानदार के अपने कागज़", "R11": "आवेदन की समय सीमा",
    "R12": "अपनी मर्ज़ी से रजिस्ट्रेशन", "R13": "इस PAN पर पुराना GST नंबर", "R14": "दूसरे राज्य में ऑनलाइन गोदाम (नियम 14B)",
}
NAME_HI = {
    "state": "राज्य", "supply_kind": "दुकान क्या बेचती है", "service_income": "सेवा से सालाना कमाई", "turnover_current": "इस साल की बिक्री",
    "turnover_last": "पिछले साल की बिक्री", "inter_state": "दूसरे राज्यों में बिक्री", "ecommerce": "ऑनलाइन बिक्री",
    "ecom_intra_only": "ऑनलाइन ऑर्डर सिर्फ़ राज्य के अंदर", "notified_goods": "आइसक्रीम, पान मसाला या तंबाकू", "previous_gstin": "इस PAN पर पुराना GST नंबर",
    "b2b_monthly_tax": "व्यापारियों को बिक्री पर महीने का GST", "other_reg_same_state": "इसी राज्य में मौजूदा रजिस्ट्रेशन", "aadhaar_ok": "आधार ऑथेंटिकेशन",
    "sells_exempt": "दूध या सब्ज़ी भी बेचते हैं", "exempt_only": "सिर्फ़ टैक्स-मुक्त सामान", "wants_scheme": "पसंद की योजना",
    "other_state_warehouse": "दूसरे राज्य के गोदाम में सामान", "premises": "दुकान की जगह", "agreement_registered": "रेंट एग्रीमेंट रजिस्टर्ड",
}
WHY_HI = {
    "Only tax-free goods are sold.": "सिर्फ़ टैक्स-मुक्त सामान बिकता है।",
    "Not yet known what the shop sells.": "अभी पता नहीं कि दुकान क्या बेचती है।",
    "The shop's supplies fall under the other turnover limit.": "इस दुकान पर दूसरी बिक्री सीमा लागू होती है।",
    "Sales are between ₹20 lakh and ₹40 lakh with some service income. A professional must confirm which limit applies.":
        "बिक्री ₹20 लाख और ₹40 लाख के बीच है और सेवा से भी कमाई है। कौन सी सीमा लगेगी, यह विशेषज्ञ से पूछना होगा।",
    "The limit falls inside the range given.": "सीमा आपकी बताई रकम के दायरे के बीच में आती है।",
    "More facts are needed.": "अभी और जानकारी चाहिए।",
    "Milk, vegetables and other tax-free sales are included in the total.": "दूध, सब्ज़ी जैसी टैक्स-मुक्त बिक्री भी कुल में गिनी गई है।",
    "Applies to any tax-free sales the shop also makes.": "दुकान टैक्स-मुक्त सामान भी बेचे तो यह लागू होगा।",
    "Only tax-free goods are sold, so there is no liability to register.": "सिर्फ़ टैक्स-मुक्त सामान बिकता है, इसलिए रजिस्ट्रेशन ज़रूरी नहीं।",
    "The shop also sells taxable goods.": "दुकान टैक्स वाला सामान भी बेचती है।",
    "Not yet known whether goods go to other States.": "अभी पता नहीं कि सामान दूसरे राज्यों में जाता है या नहीं।",
    "Goods are sold to buyers in other States.": "सामान दूसरे राज्यों के ग्राहकों को बिकता है।",
    "All sales are inside the State.": "सारी बिक्री राज्य के अंदर है।",
    "Not yet known whether the shop sells online.": "अभी पता नहीं कि दुकान ऑनलाइन बेचती है या नहीं।",
    "The shop does not sell through an online platform.": "दुकान किसी ऑनलाइन प्लेटफ़ॉर्म से नहीं बेचती।",
    "Online orders go to other States, so the small-seller exemption is not available.": "ऑनलाइन ऑर्डर दूसरे राज्यों में जाते हैं, इसलिए छोटे विक्रेता वाली छूट नहीं मिलेगी।",
    "Delivery States of the online orders must be checked in the seller dashboard.": "सेलर डैशबोर्ड में देखना होगा कि ऑनलाइन ऑर्डर किन राज्यों में जाते हैं।",
    "Depends on the turnover limit.": "यह बिक्री की सीमा पर निर्भर है।",
    "Sells online and turnover is above the limit.": "ऑनलाइन बिक्री है और कुल बिक्री सीमा से ज़्यादा है।",
    "Exempt only if an enrolment number is taken on the GST portal before selling, with orders in one State.":
        "छूट तभी है जब बेचने से पहले GST पोर्टल से एनरोलमेंट नंबर लिया हो और ऑर्डर एक ही राज्य में हों।",
    "Open to this shop if the owner chooses it: 1% of turnover, no GST on bills, no input tax credit.":
        "मालिक चाहे तो ले सकता है: बिक्री का 1% टैक्स, बिल पर GST नहीं, इनपुट क्रेडिट नहीं।",
    "Only matters if the shop registers.": "यह तभी मायने रखता है जब दुकान रजिस्ट्रेशन ले।",
    "Open to this shop if the owner opts for it and completes Aadhaar authentication.": "मालिक इसे चुने और आधार ऑथेंटिकेशन पूरा करे तो मिल सकता है।",
    "Not yet known whether the shop is owned, rented or used with consent.": "अभी पता नहीं कि दुकान अपनी है, किराये की है या सहमति से इस्तेमाल होती है।",
    "Not yet known whether the rent agreement is registered.": "अभी पता नहीं कि रेंट एग्रीमेंट रजिस्टर्ड है या नहीं।",
    "Own premises: one ownership document in the owner-applicant's name.": "अपनी दुकान: आवेदक के नाम का एक मालिकाना कागज़।",
    "Rented: the registered agreement.": "किराये की: रजिस्टर्ड एग्रीमेंट।",
    "Rented on an unregistered agreement: the agreement and one ownership document of the landlord.":
        "किराये की, एग्रीमेंट रजिस्टर्ड नहीं: एग्रीमेंट और मकान मालिक का एक मालिकाना कागज़।",
    "Used without an agreement: an undertaking (Annexure V) and a bill in the applicant's name.": "बिना एग्रीमेंट: घोषणा पत्र (Annexure V) और आवेदक के नाम का बिल।",
    "Used with the owner's consent: consent letter (Annexure VI) and one ownership document of the owner.":
        "मालिक की सहमति से: सहमति पत्र (Annexure VI) और मालिक का एक मालिकाना कागज़।",
    "Inherited: death certificate, affidavit (Annexure IV) and one ownership document.": "विरासत में मिली: मृत्यु प्रमाण पत्र, शपथ पत्र (Annexure IV) और एक मालिकाना कागज़।",
    "Depends on whether registration is required.": "यह इस पर निर्भर है कि रजिस्ट्रेशन ज़रूरी है या नहीं।",
    "PAN, Aadhaar and photograph now; bank details can follow.": "अभी PAN, आधार और फोटो; बैंक का विवरण बाद में दे सकते हैं।",
    "The 30 days run from the day the shop became liable.": "30 दिन उस दिन से गिने जाते हैं जब रजिस्ट्रेशन ज़रूरी हुआ।",
    "Registration is not required now. The owner may still choose it.": "अभी रजिस्ट्रेशन ज़रूरी नहीं है। मालिक चाहे तो ले सकता है।",
    "Registration is compulsory, so the voluntary route does not arise.": "रजिस्ट्रेशन ज़रूरी है, इसलिए मर्ज़ी वाली बात नहीं रहती।",
    "Not yet known whether this PAN had a GST number before.": "अभी पता नहीं कि इस PAN पर पहले GST नंबर था या नहीं।",
    "This PAN had, or may have had, a GST number. An officer or a professional must decide.": "इस PAN पर पहले GST नंबर था या हो सकता है। अधिकारी या विशेषज्ञ को तय करना होगा।",
    "No earlier GST number on this PAN.": "इस PAN पर पहले कोई GST नंबर नहीं था।",
    "Stock is kept in a marketplace warehouse in another State. A professional must advise.": "सामान दूसरे राज्य के ऑनलाइन गोदाम में रखा है। विशेषज्ञ से पूछना होगा।",
    "No stock in a marketplace warehouse in another State was mentioned.": "दूसरे राज्य के ऑनलाइन गोदाम में सामान की बात नहीं आई।",
    "Decided after a person has reviewed the case.": "किसी इंसान के मामला देखने के बाद तय होगा।",
}


def why_hi(text: str, reasons) -> str:
    """`reasons` turns the scheme reasons, which come joined by semicolons, into Hindi."""
    if text in WHY_HI:
        return WHY_HI[text]
    m = re.fullmatch(r"Turnover is (not )?above the ₹([\d.]+) lakh limit\.", text)
    if m:
        return f"बिक्री ₹{m[2]} लाख की सीमा से {'ज़्यादा नहीं' if m[1] else 'ज़्यादा'} है।"
    parts = text.rstrip(".").split("; ")
    return "; ".join(reasons([p if p[:2].isupper() else p[0].lower() + p[1:]])  for p in parts) + "।"
