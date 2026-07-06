# Взаимодействие с данными

## Предобработка файлов характеристик

### specifications_uniqoe_name.py

Открываем все доступные файлы и парсим их в наш новый файл.

**Структура нового json:**
```json
{
  "артикул": "2581-BOXIII",
  "характеристики": [
    {
      "название": "диаметр, мм",
      "значение": "16"
    }
  ]
}
```

Подменяем названия на новые, в соответствии с правилами, которые прописаны в файле `specifications_parsing_name.json`.

**Структура файла:**
```json
{
  "ø фаски [мм]": {
    "name": "диаметр фаски , мм",
    "enabled": true,
    "order": 1
  }
}
```

В новый файл переносим только те характеристики, у которых:
- `enabled = True`;

Также заменяем название на `"name"`.

---

## Функция для чтения отформатированного JSON из основной программы

### specifications_data_reader

Эта функция нужна для чтения данных. Пока что JSON файл открывается при каждом новом чтении.

```python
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
```

---

## Чтение данных по применимости к автомобилям

Выполняются следующие шаги:

1) Открытие файла и вычитывание всех данных по артикулу;
2) Высчитывание сумарных продаж по каждой марке;
3) Сортировка по убыванию брендов и обрезка массива до 3 элемента;
4) Сортировка по убыванию моделей и обрезка массива до 3 элементов;
5) Полученный массив передаётся напрямую в HTML шаблон для краткости.

```python
def get_brand_models_by_article(df, article):
    TOP_MODELS = 3

    rows = df[df["Artnr"].astype(str).str.strip() == str(article).strip()]

    brands = {}

    for _, row in rows.iterrows():
        brand = str(row["MakeName"]).strip()

        if brand not in brands:
            brands[brand] = {
                "total_sales": 0,
                "models": {}
            }

        models = row["Model_vio"]

        if isinstance(models, str):
            models = json.loads(models)

        for model, count in models.items():
            count = int(count)

            brands[brand]["models"][model] = (
                    brands[brand]["models"].get(model, 0) + count
            )

            brands[brand]["total_sales"] += count

    # сортировка моделей внутри марки
    for brand in brands:
        brands[brand]["models"] = dict(
            list(
                sorted(
                    brands[brand]["models"].items(),
                    key=lambda x: x[1],
                    reverse=True
                )
            )[:TOP_MODELS]
        )

    # сортировка марок по total_sales
    brands = dict(
        sorted(
            brands.items(),
            key=lambda x: x[1]["total_sales"],
            reverse=True
        )
    )

    result = []

    for brand, brand_data in brands.items():
        result.append({
            "brand": brand,
            "models": list(brand_data["models"].keys())
        })

    return result
```

---

## Данные из Excel таблицы не подвергаются никакому преобразованию

```python
df = pd.read_excel("data/data.xlsx")

...

for i in range(start_index, finished_index):

    row = df.iloc[i]

    art = row['Артикул']
    img = row["СсылкаФото"]
    img_scheme = row["СсылкаСхема"]
    group = row["Группа"]
    name = row["Название"]
    type = row["Тип"]
...

# генерация карточек
```

---
