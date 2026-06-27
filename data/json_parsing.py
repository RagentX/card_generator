import json
import ijson
from pathlib import Path

INPUT_DIR = Path("specifications")
OUTPUT_FILE = "specifications.json"

# Файл со списком разрешённых названий характеристик
FILTER_FILE = "specifications_parsing_name.json"

# Загружаем список разрешённых названий
with open(FILTER_FILE, "r", encoding="utf-8") as f:
    allowed_names = set(json.load(f))

files = sorted(INPUT_DIR.glob("*.json"))

with open(OUTPUT_FILE, "w", encoding="utf-8") as fout:

    fout.write("[\n")
    first = True

    for file in files:
        print(f"Обрабатывается {file.name}")

        with open(file, "rb") as fin:

            for item in ijson.items(fin, "item"):

                # Оставляем только нужные характеристики
                characteristics = [
                    c
                    for c in item.get("характеристики", [])
                    if c.get("название") in allowed_names
                ]

                # Если после фильтрации ничего не осталось — пропускаем товар
                if not characteristics:
                    continue

                result = {
                    "артикул": item["артикул"],
                    "характеристики": characteristics
                }

                if not first:
                    fout.write(",\n")

                json.dump(
                    result,
                    fout,
                    ensure_ascii=False,
                    indent=2
                )

                first = False

    fout.write("\n]")

print("Готово.")