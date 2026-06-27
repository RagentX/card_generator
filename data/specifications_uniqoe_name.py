import json
from pathlib import Path

import ijson

INPUT_DIR = Path("specifications")
OUTPUT_FILE = Path("specifications.json")
FILTER_FILE = Path("specifications_parsing_name.json")


def normalize_name(value: str) -> str:
    """Нормализация нужна, чтобы не зависеть от регистра и лишних пробелов."""
    return " ".join(str(value).strip().lower().split())


def load_spec_rules(path: Path) -> dict[str, dict]:
    """
    Поддерживаемая структура specifications_parsing_name.json:

    {
      "исходное название характеристики": {
        "name": "Название для вывода",
        "enabled": true,
        "order": 10
      }
    }

    Минимальный вариант:

    {
      "диаметр [мм]": "ДИАМЕТР, ММ",
      "длина [мм]": "ДЛИНА, ММ"
    }

    Для совместимости старый формат-список тоже работает:

    ["диаметр [мм]", "длина [мм]"]
    """
    with open(path, "r", encoding="utf-8") as f:
        raw_rules = json.load(f)

    rules = {}

    if isinstance(raw_rules, list):
        for source_name in raw_rules:
            rules[normalize_name(source_name)] = {
                "source_name": source_name,
                "output_name": source_name,
                "enabled": True,
                "order": 10_000,
            }
        return rules

    if not isinstance(raw_rules, dict):
        raise ValueError(
            "specifications_parsing_name.json должен быть списком или объектом"
        )

    for source_name, rule in raw_rules.items():
        if isinstance(rule, str):
            output_name = rule
            enabled = True
            order = 10_000
        elif isinstance(rule, dict):
            output_name = rule.get("name") or rule.get("output_name") or source_name
            enabled = rule.get("enabled", True)
            order = rule.get("order", 10_000)
        else:
            raise ValueError(
                f"Неверное правило для характеристики {source_name!r}: {rule!r}"
            )

        if not enabled:
            continue

        rules[normalize_name(source_name)] = {
            "source_name": source_name,
            "output_name": output_name,
            "enabled": True,
            "order": order,
        }

    return rules


def convert_characteristic(characteristic: dict, rules: dict[str, dict]) -> dict | None:
    source_name = characteristic.get("название")

    if not source_name:
        return None

    rule = rules.get(normalize_name(source_name))

    if not rule:
        return None

    converted = dict(characteristic)
    converted["название"] = rule["output_name"]
    converted["_order"] = rule["order"]

    return converted


def main() -> None:
    spec_rules = load_spec_rules(FILTER_FILE)
    files = sorted(INPUT_DIR.glob("*.json"))

    with open(OUTPUT_FILE, "w", encoding="utf-8") as fout:
        fout.write("[\n")
        first = True

        for file in files:
            print(f"Обрабатывается {file.name}")

            with open(file, "rb") as fin:
                for item in ijson.items(fin, "item"):
                    characteristics = []

                    for characteristic in item.get("характеристики", []):
                        converted = convert_characteristic(characteristic, spec_rules)

                        if converted is not None:
                            characteristics.append(converted)

                    if not characteristics:
                        continue

                    characteristics.sort(key=lambda c: c.get("_order", 10_000))

                    for characteristic in characteristics:
                        characteristic.pop("_order", None)

                    result = {
                        "артикул": item["артикул"],
                        "характеристики": characteristics,
                    }

                    if not first:
                        fout.write(",\n")

                    json.dump(result, fout, ensure_ascii=False, indent=2)
                    first = False

        fout.write("\n]")

    print("Готово.")


if __name__ == "__main__":
    main()
