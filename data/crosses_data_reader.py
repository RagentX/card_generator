import json
import pandas as pd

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
