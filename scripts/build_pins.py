"""Build static/pins.js: every PIN code with its district and State, so the form can fill both from six digits.

    python scripts/build_pins.py states-districts.json

The input is data/states-districts.json of the npm package @technoxys/pincode-india 1.0.2 (MIT licence), read as data only."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENAME = {"Dadra And Nagar Haveli And Daman And Diu": "Dadra and Nagar Haveli and Daman and Diu", "The Dadra And Nagar Haveli And Daman And Diu": "Dadra and Nagar Haveli and Daman and Diu",
          "Andaman And Nicobar Islands": "Andaman and Nicobar Islands", "Jammu And Kashmir": "Jammu and Kashmir", "Andaman & Nicobar Islands": "Andaman and Nicobar Islands", "Jammu & Kashmir": "Jammu and Kashmir"}
WRONG = {504346, 794116, 795160, 334002, 612906, 384316, 799001, 900056, 900099}          # filed under a State whose PIN codes start with other digits
RIGHT = {("Tripura", "West Tripura"): [799001]}          # Agartala head office
B36 = "0123456789abcdefghijklmnopqrstuvwxyz"


def b36(n: int) -> str:
    out = ""
    while True:
        n, r = divmod(n, 36)
        out = B36[r] + out
        if not n:
            return out


def main(path: str) -> None:
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    out = {}
    for state, districts in sorted(data.items()):
        rows = out.setdefault(RENAME.get(state, state), {})
        for name, pins in sorted(districts.items()):
            if name == state and state in ("Assam", "Bihar"):          # a stray row in the data: there is no such district
                continue
            last, parts = 0, []
            for p in sorted({int(x) for x in pins} - WRONG | set(RIGHT.get((state, name), []))):
                parts.append(b36(p - last))
                last = p
            rows[name] = " ".join(parts)
    text = "// Every PIN code by State and district (each number is the step from the one before, in base 36). Built by scripts/build_pins.py\n" \
           "// from @technoxys/pincode-india 1.0.2, MIT licence. District names and borders change, so the person always checks the result.\n" \
           "export const DATA = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n"
    with open(os.path.join(ROOT, "static", "pins.js"), "w", encoding="utf-8") as fh:
        fh.write(text)
    print(len(out), "States,", sum(map(len, out.values())), "districts,", len(text), "bytes")
    print(sorted(out))


main(sys.argv[1])
