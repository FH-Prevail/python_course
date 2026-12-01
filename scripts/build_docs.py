"""Write README.md and data/README.md from the templates in scripts/templates/.

    python3 scripts/build_docs.py

Placeholders «path.to.value» are filled from evidence/results.json, like the notebooks, so a
number in a README always matches the data. A few named placeholders (links, tables) are made here.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_notebooks import EVIDENCE, REPO, RULES, colab, fill  # noqa: E402

CHECKED_DATE = "1 December 2026"        # the day the tool names and offers were last checked (sources: 30 November)
TARGETS = {"README.md": "README.md", "data_README.md": "data/README.md"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
          "December"]


def long_date(iso: str) -> str:
    year, month, day = (int(x) for x in iso.split("-"))
    return f"{day} {MONTHS[month - 1]} {year}"


def segment_table() -> str:
    lines = ["| Group (the names are ours) | Customers | Orders, average | Revenue per order, average | Share of revenue |",
             "|---|---|---|---|---|"]
    for s in EVIDENCE["customers"]["segments"]:
        lines.append(f"| {s['segment']} | {s['customers']:,} | {s['orders_mean']:.1f} | {s['value_mean']:.1f} euro | "
                     f"{s['revenue_share']:.1f} % |")
    lines.append(f"| Guests without an account | | | | {EVIDENCE['customers']['guest_revenue_share']:.1f} % |")
    return "\n".join(lines)


def ai_facts() -> dict:
    """The day of the recordings and by how many units both recorded answers are above our result."""
    folder = ROOT / "evidence" / "ai_answers"
    answers = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("quick_*.json"))]
    if len(answers) != 2:
        raise SystemExit("build_docs.py expects two recorded answers to the quick question in evidence/ai_answers/")
    best = EVIDENCE["products"]["best"]["units"]
    surplus = set()
    for a in answers:
        m = re.search(r"Coffee Capsules 20 pcs[^\n]*?([\d,]{4,}) (?:net )?units", a["answer"])
        if not m:
            raise SystemExit(f"the recorded answer of {a['model']} no longer names the units")
        surplus.add(int(m.group(1).replace(",", "")) - best)
    if len(surplus) != 1 or min(surplus) <= 0:
        raise SystemExit("the recorded answers no longer share one surplus of units: reword the README template")
    return {"«AI_DATE»": long_date(answers[0]["recorded"]), "«AI_SURPLUS»": str(surplus.pop())}


def main() -> None:
    days = [long_date(d) for d in EVIDENCE["data"]["repeated_days"]]
    named = {"«CHECKED_DATE»": CHECKED_DATE, "«COLAB1»": colab(1), "«COLAB2»": colab(2), "«COLAB3»": colab(3),
             "«REPO»": REPO, "«SEGMENT_TABLE»": segment_table(),
             "«REPEATED_DAYS»": " and ".join(d.rsplit(" ", 1)[0] for d in days) + " " + days[0].rsplit(" ", 1)[1],
             **{f"«RULE{i}»": r for i, r in enumerate(RULES, 1)}, **ai_facts()}
    for template, target in TARGETS.items():
        text = (ROOT / "scripts" / "templates" / template).read_text(encoding="utf-8")
        for key, val in named.items():
            text = text.replace(key, val)
        text = fill(text)
        if "«" in text:
            raise SystemExit(f"unfilled placeholder in {target}: {re.findall(r'«[^»]+»', text)[:3]}")
        out = ROOT / target
        out.parent.mkdir(exist_ok=True)
        out.write_text(text, encoding="utf-8", newline="\n")       # LF on Windows too
        print("wrote", target)


if __name__ == "__main__":
    main()
