"""Amounts of money as people say them: every number up to 99 in Hindi and English, written in letters or digits."""
import pytest

from app import replies, webapi
from app.understand import hear

HINDI = """एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस
सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस
सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ
उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी
अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे""".split()
ONES = "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
ENGLISH = ONES + [t + (f" {o}" if o else "") for t in TENS for o in [""] + ONES[:9]]
LAKH, CRORE = 100_000, 10_000_000


def said(line):
    return hear(line, "turnover_current").facts.get("turnover_current")


def test_the_lists_are_complete():
    assert len(HINDI) == len(ENGLISH) == 99


@pytest.mark.parametrize("n", range(1, 100))
def test_hindi_number_words(n):
    assert said(f"{HINDI[n - 1]} लाख") == n * LAKH


@pytest.mark.parametrize("n", range(1, 100))
def test_english_number_words(n):
    assert said(f"about our sales are {ENGLISH[n - 1]} lakh".replace("about ", "")) == n * LAKH


@pytest.mark.parametrize("line,rupees", [
    ("35 lakh", 35 * LAKH), ("35 लाख", 35 * LAKH), ("३५ लाख", 35 * LAKH), ("35,00,000", 35 * LAKH), ("3500000", 35 * LAKH),
    ("₹35,00,000", 35 * LAKH), ("Rs 35 lakh", 35 * LAKH), ("Rs. 3500000", 35 * LAKH), ("35 lakhs", 35 * LAKH), ("35 lac", 35 * LAKH),
    ("35 L", 35 * LAKH), ("3.5 lakh", 3.5 * LAKH), ("12.75 lakh", 12.75 * LAKH), ("1 crore", CRORE), ("1.2 crore", 1.2 * CRORE), ("एक करोड़", CRORE),
    ("डेढ़ लाख", 1.5 * LAKH), ("ढाई लाख", 2.5 * LAKH), ("dhai lakh", 2.5 * LAKH), ("dedh lakh", 1.5 * LAKH), ("साढ़े तीन लाख", 3.5 * LAKH),
    ("saadhe teen lakh", 3.5 * LAKH), ("सवा दो लाख", 2.25 * LAKH), ("sava do lakh", 2.25 * LAKH), ("पौने चार लाख", 3.75 * LAKH),
    ("paune char lakh", 3.75 * LAKH), ("डेढ़ करोड़", 1.5 * CRORE), ("dedh crore", 1.5 * CRORE), ("ढाई करोड़", 2.5 * CRORE),
    ("50 hazaar", 50_000), ("पचास हज़ार", 50_000), ("fifty thousand", 50_000), ("80 thousand", 80_000), ("12 लाख 50 हज़ार", 12.5 * LAKH),
    ("12 lakh 50 thousand", 12.5 * LAKH), ("एक करोड़ बीस लाख", 1.2 * CRORE), ("1 crore 20 lakh", 1.2 * CRORE), ("chaalis lakh", 40 * LAKH),
    ("pachaas lakh", 50 * LAKH), ("pachees lakh", 25 * LAKH), ("tees lakh", 30 * LAKH), ("bees lakh", 20 * LAKH), ("das lakh", 10 * LAKH),
    ("paintaalis lakh", 45 * LAKH), ("pandrah lakh", 15 * LAKH), ("baarah lakh", 12 * LAKH), ("saath lakh", 60 * LAKH), ("assi lakh", 80 * LAKH),
    ("nabbe lakh", 90 * LAKH), ("sattar lakh", 70 * LAKH), ("half a crore", 50 * LAKH), ("आधा करोड़", 50 * LAKH), ("zero", 0), ("शून्य", 0),
])
def test_ways_to_say_an_amount(line, rupees):
    assert said(line) == rupees


@pytest.mark.parametrize("line,rupees", [
    ("3 lakh a month", 36 * LAKH), ("महीने का तीन लाख", 36 * LAKH), ("mahine ka 2 lakh", 24 * LAKH), ("har mahine 4 lakh", 48 * LAKH),
    ("हर महीने पचास हज़ार", 6 * LAKH), ("2.5 lakh per month", 30 * LAKH), ("monthly 1 lakh", 12 * LAKH), ("10 thousand a day", None), ("रोज़ का दस हज़ार", None),
])
def test_monthly_sales_become_a_year(line, rupees):
    got = said(line)
    if rupees is None:                      # a day's sales must not be written as a year's
        assert got != 10_000
    else:
        assert got == rupees


@pytest.mark.parametrize("n", [1, 2.5, 9, 10, 12.75, 19, 20, 21, 39, 40, 41, 75, 99])
@pytest.mark.parametrize("lang", ["en", "hi"])
def test_every_amount_is_read_back_and_waits_for_a_yes(n, lang):
    sid = webapi.start(lang)["session"]["id"]
    for x in ("Bihar", "yes", "goods"):
        webapi.turn(sid, x)
    r = webapi.turn(sid, "yes")
    r = webapi.turn(sid, f"{n} lakh")
    assert r["session"]["pending"] == {"turnover_current": n * LAKH}
    assert replies.money(n * LAKH, lang) in r["say"]


@pytest.mark.parametrize("wrong,right", [("34 lakh", "43 lakh"), ("19 lakh", "90 lakh"), ("15 lakh", "50 lakh"), ("13 lakh", "30 lakh"), ("दो लाख", "दस लाख"), ("45 lakh", "43 lakh")])
def test_a_misheard_amount_can_be_corrected_before_it_counts(wrong, right):
    sid = webapi.start("en")["session"]["id"]
    for x in ("Bihar", "yes", "goods", "yes", wrong):
        r = webapi.turn(sid, x)
    r = webapi.turn(sid, f"no, {right}")
    assert r["session"]["pending"] == {"turnover_current": said(right)}
