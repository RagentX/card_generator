import ijson

FILE = "data/specifications.json"


def get_characteristics(article: str):
    with open(FILE, "rb") as f:
        for item in ijson.items(f, "item"):
            if item["артикул"] == article:
                return [
                    {
                        "value": characteristic["значение"],
                        "label": characteristic["название"]
                    }
                    for characteristic in item.get("характеристики", [])
                ]
    return []