"""Public, independent example: download, map, validate and ZIP generated demo files.
Run from any directory: python portfolio-automation-demo.py
Only bundled fictional records / AI-generated example images are used.
No company data, systems, code or live AI model are involved.
"""
import csv
import re
import urllib.request
import zipfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "partner-demo-input.csv"
SOURCES = ROOT / "partner-demo-images"
OUTPUT = ROOT / "portfolio_demo_output"
OUTPUT.mkdir(exist_ok=True)

def read_source(filename):
    if not re.fullmatch(r"photo-\d{3}\.png", filename):
        raise ValueError(f"Unexpected example source: {filename}")
    # The file URI retrieves the bundled sample, without accessing a company service.
    with urllib.request.urlopen((SOURCES / filename).as_uri(), timeout=15) as response:
        data = response.read()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError(f"Not a valid PNG signature: {filename}")
    return filename, data

def main():
    with INPUT.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    names = [r["example_id"] for r in rows]
    if len(names) != len(set(names)) or not all(re.fullmatch(r"DEMO-\d{3}", n) for n in names):
        raise ValueError("Invalid or duplicate example identifiers")
    if not all(r["description"].strip() and r["portion"].strip() for r in rows):
        raise ValueError("Incomplete descriptions")
    # Retrieve each distinct sample only once, even when multiple item rows use it.
    unique = list(dict.fromkeys(r["source_file"] for r in rows))
    with ThreadPoolExecutor(max_workers=4) as pool:
        assets = dict(pool.map(read_source, unique))
    mapping = []
    for row in rows:
        name = row["example_id"] + ".png"
        (OUTPUT / name).write_bytes(assets[row["source_file"]])
        mapping.append((row["example_id"], row["description"], row["portion"], row["source_file"], name))
    mapping_path = OUTPUT / "synthetic-mapping.csv"
    with mapping_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["example_id", "description", "portion", "source_file", "output_file"])
        writer.writerows(mapping)
    archive = OUTPUT / "synthetic-renamed-images.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for _, _, _, _, name in mapping:
            z.write(OUTPUT / name, name)
        z.write(mapping_path, mapping_path.name)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and len(z.namelist()) == len(rows) + 1
    print(f"Retrieved {len(unique)} distinct sources; wrote {len(rows)} renamed files + mapping CSV.")
    print("ZIP:", archive)
    print("Visual QA remains a human task. No actual business records were used.")

if __name__ == "__main__":
    main()
