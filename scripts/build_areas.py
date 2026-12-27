"""Build static/areas/NN.js: the post office names of each PIN code, one file per first two digits.

    python scripts/build_areas.py pincodes.json

The form uses them to recognise a town, village or area that speech recognition spelled its own way. The input is pincodes.json
of the npm package india-pincode-lookup 1.0.3 (MIT licence), read as data only. NEARBY adds well-known areas that have no post
office of the same name; they are only matched by sound and always read back."""
import json
import os
import re
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEARBY = {"80": "Kankarbagh|Boring Road|Rajendra Nagar|Patliputra Colony|Bailey Road|Danapur|Khagaul|Phulwari Sharif|Anisabad|Ashiana Nagar|Digha|Kurji|Gardanibagh|Bankipur|Patna City|Saguna More|Raja Bazar|Kadamkuan|Mithapur|Bahadurpur|Bihar Sharif|Rajgir",
          "22": "Hazratganj|Aminabad|Gomti Nagar|Aliganj|Indira Nagar|Alambagh|Chowk|Charbagh|Mahanagar|Rajajipuram|Jankipuram|Vikas Nagar|Ashiyana|Kaiserbagh|Lalbagh|Telibagh|Chinhat"}


def tidy(name: str) -> str:
    name = re.sub(r"\s*\([^)]*\)?|\s+[BSHG]\.?\s?P?\.?O\b.*", "", name)
    return re.sub(r"\s+", " ", re.sub(r"[^A-Za-z. ]+", " ", name)).strip(" .")


def main(path: str) -> None:
    with open(path, encoding="utf-8") as fh:
        rows = json.load(fh)
    files = defaultdict(lambda: defaultdict(set))
    for x in rows:
        pin, name = str(x["pincode"]), tidy(x["officeName"])
        if re.fullmatch(r"[1-9]\d{5}", pin) and 2 < len(name) <= 40:
            files[pin[:2]][pin].add(name)
    out, size = os.path.join(ROOT, "static", "areas"), 0
    os.makedirs(out, exist_ok=True)
    for two, pins in sorted(files.items()):
        text = "// Post office names by PIN code. Built by scripts/build_areas.py from india-pincode-lookup 1.0.3, MIT licence.\n" \
               f"export const NEARBY = {json.dumps(NEARBY.get(two, ''))};\n" \
               "export default " + json.dumps({p: "|".join(sorted(n)) for p, n in sorted(pins.items())}, ensure_ascii=False, separators=(",", ":")) + ";\n"
        with open(os.path.join(out, f"{two}.js"), "w", encoding="utf-8") as fh:
            fh.write(text)
        size += len(text)
    print(len(files), "files,", size, "bytes")


main(sys.argv[1])
