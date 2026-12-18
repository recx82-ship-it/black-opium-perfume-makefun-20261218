#!/usr/bin/env python3
"""Write a beginner DIY perfume recipe inspired by Black Opium's public notes."""

import os
import re
from pathlib import Path

RECIPE = """Midnight Coffee-Vanilla (inspired by Black Opium's public notes, not the real formula) — 30.00g, 15% oils
Top: pear accord 0.45g, pink pepper oil 0.15g, orange blossom absolute 0.45g
Heart: black coffee CO2 extract 0.90g, jasmine absolute 0.75g
Base: vanilla absolute 1.20g, patchouli oil 0.45g, cedarwood oil 0.15g
Perfumer's alcohol (190-proof ethanol) 25.50g. Total 30.00g. Coffee and vanilla lead.
Method: 1) On a 0.01g scale, weigh oils (base, heart, top) before alcohol into a clean 50ml glass bottle; swirl 1 min. 2) Add alcohol slowly, cap, shake gently 30 seconds. Keep from heat/flame; gloves on, avoid eyes.
Macerate capped, dark and cool, 14 days: shake gently daily in week 1, then every few days. Blotter-test days 7 and 14; if harsh, rest 7 more days. Decant to a labelled spray bottle (name/date).
Safety: follow each supplier's skin-use maximum (use less if lower). Patch-test one spray inside elbow, wait 24h; stop if red/itchy/sore. Never on broken skin; keep from children/pets."""

REQUIRED_NOTES = (
    "black coffee",
    "vanilla",
    "jasmine",
    "orange blossom",
    "pear",
    "pink pepper",
    "patchouli",
    "cedar",
)

# Ingredient grams in recipe order, including the perfumer's alcohol.
GRAMS = (0.45, 0.15, 0.45, 0.90, 0.75, 1.20, 0.45, 0.15, 25.50)
STATED_TOTAL_G = 30.00


def validate(recipe: str) -> None:
    # Revision: named a 50ml mixing bottle and made "weigh oils before
    # alcohol" explicit in the method; validation now also parses the
    # gram amounts printed in the recipe text itself (ingredient lines
    # only, so the title/total/scale figures are not double-counted)
    # and checks them against GRAMS, catching text/code drift.
    if not 1 <= len(recipe) <= 1000:
        raise ValueError(f"recipe must be 1-1000 characters, got {len(recipe)}")
    lowered = recipe.lower()
    missing = [note for note in REQUIRED_NOTES if note not in lowered]
    if missing:
        raise ValueError(f"recipe is missing required notes: {', '.join(missing)}")
    if round(sum(GRAMS), 2) != STATED_TOTAL_G:
        raise ValueError("ingredient grams do not sum to the stated total")
    printed = []
    for line in recipe.splitlines():
        if line.startswith(("Top:", "Heart:", "Base:", "Perfumer's alcohol")):
            printed.extend(float(g) for g in re.findall(r"(\d+\.\d+)g", line))
    # The alcohol line also carries "Total 30.00g"; drop that final figure.
    if printed and printed[-1] == STATED_TOTAL_G:
        printed.pop()
    if tuple(printed) != GRAMS:
        raise ValueError(f"printed grams {printed} do not match GRAMS {list(GRAMS)}")
    if f"Total {STATED_TOTAL_G:.2f}g" not in recipe:
        raise ValueError("recipe does not state the expected total")


def main() -> None:
    validate(RECIPE)
    candidates = []
    if os.environ.get("OUTPUT_FILE"):
        candidates.append(Path(os.environ["OUTPUT_FILE"]))
    candidates.extend([Path("/output/entry.txt"), Path("./entry.txt")])

    last_error = None
    for path in candidates:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(RECIPE, encoding="utf-8")
            break
        except OSError as error:  # e.g. /output is not writable outside the sandbox
            last_error = error
    else:
        raise RuntimeError(f"could not write entry.txt: {last_error}")

    print(RECIPE)


if __name__ == "__main__":
    main()
