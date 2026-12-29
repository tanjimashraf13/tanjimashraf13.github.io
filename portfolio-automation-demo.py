"""Independent, synthetic portfolio demo. No employer data, code or systems.
Run: python portfolio-automation-demo.py
Produces a prompt manifest and QA report using fictional menu records.
No generative model is invoked; the manifest is ready for a separate authorized model.
"""
import csv
import re
from pathlib import Path

SAMPLE = [
    ("EX-01", "Vegetable bowl", "Regular", "missing"),
    ("EX-02", " vegetable bowl ", "Regular", "missing"),
    ("EX-03", "Vegetable bowl", "Large", "missing"),
    ("EX-04", "Fruit cup", "Regular", "missing"),
    ("EX-05", "fruit cup", "Regular", "missing"),
    ("EX-06", "Pasta", "Regular", "approved"),
    ("EX-07", "Pasta", "Regular", "missing"),
    ("EX-08", "Rice bowl", "Regular", "uncertain"),
    ("EX-09", "", "Regular", "missing"),
    ("EX-10", "Soup", "Regular", "missing"),
    ("EX-10", "Salad", "Regular", "missing"),
    ("EX-11", "Fruit cup", "Large", "missing"),
]

def normalize(value):
    return re.sub(r"\s+", " ", value.strip().lower())

def make_manifest(rows, style="plain white"):
    # Quarantine ambiguous descriptions and duplicate identifiers.
    counts = {}
    for id_, *_ in rows:
        counts[id_] = counts.get(id_, 0) + 1
    valid = [r for r in rows if r[1].strip() and counts[r[0]] == 1 and r[3] in ("missing", "approved")]
    groups = {}
    for r in valid:
        key = (normalize(r[1]), normalize(r[2]))
        groups.setdefault(key, []).append(r)
    mapping, prompts = [], []
    for i, (key, members) in enumerate(groups.items(), 1):
        asset = f"example-asset-{i:02}.png"
        approved = any(r[3] == "approved" for r in members)
        decision = "Reuse approved example source" if approved else "Queue AI prompt"
        if not approved:
            dish, variant = key
            prompts.append((asset, dish, variant, f"Create a realistic {dish}, {variant} portion, on a {style} background. Square composition; centered food; no logos, text or misleading ingredients. Human review required."))
        for r in members:
            mapping.append((r[0], asset, decision))
    for id_, dish, variant, status in rows:
        if counts[id_] > 1:
            mapping.append((id_, "", "Review: duplicate identifier"))
        elif not dish.strip():
            mapping.append((id_, "", "Review: missing description"))
        elif status not in ("missing", "approved"):
            mapping.append((id_, "", "Review: uncertain source"))
    return mapping, prompts

def write_csv(path, header, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f); writer.writerow(header); writer.writerows(rows)

if __name__ == "__main__":
    output = Path("portfolio_demo_output")
    output.mkdir(exist_ok=True)
    mapping, prompts = make_manifest(SAMPLE)
    write_csv(output/"sample_input.csv", ["example_id","description","portion","source_status"], SAMPLE)
    write_csv(output/"qa_mapping.csv", ["example_id","reference","decision"], mapping)
    write_csv(output/"prompt_manifest.csv", ["asset","dish","portion","prompt"], prompts)
    print(f"{len(SAMPLE)} input records; {len(prompts)} AI prompts; {sum('Review:' in row[2] for row in mapping)} review records.")
    print("No actual images were generated. Inspect the prompt manifest and QA mapping.")
