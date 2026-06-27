import json
import ijson

INPUT_FILE = "specifications.json"
OUTPUT_FILE = "unique_characteristics.json"

unique = set()

with open(INPUT_FILE, "rb") as fin:
    for item in ijson.items(fin, "item"):
        for characteristic in item.get("характеристики", []):
            name = characteristic.get("название")
            if name:
                unique.add(name)

unique = sorted(unique)

with open(OUTPUT_FILE, "w", encoding="utf-8") as fout:
    json.dump(unique, fout, ensure_ascii=False, indent=2)

print(f"Найдено {len(unique)} уникальных характеристик.")