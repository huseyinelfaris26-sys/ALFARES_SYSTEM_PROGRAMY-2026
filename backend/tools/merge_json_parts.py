import json
from pathlib import Path

PARTS_DIR = Path("../models/json_parts")
OUTPUT_FILE = Path("../models/classes_ar.json")

merged = {}

for part_file in sorted(PARTS_DIR.glob("*.json")):

    print(f"Loading: {part_file.name}")

    with open(
        part_file,
        "r",
        encoding="utf-8"
    ) as f:

        data = json.load(f)

        merged.update(data)

with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        merged,
        f,
        ensure_ascii=False,
        indent=2
    )

print(
    f"Done. {len(merged)} entries merged."
)
