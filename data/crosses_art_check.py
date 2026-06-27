import pandas as pd

DATA_FILE = "data.xlsx"
CROSSES_FILE = "crosses.xlsx"

DATA_ARTICLE_COL = "Артикул"
CROSSES_ARTICLE_COL = "Artnr"

OUTPUT_FILE = "data_check_crosses.xlsx"


def normalize_article(value):
    if pd.isna(value):
        return ""

    return str(value).strip().upper()


data_df = pd.read_excel(DATA_FILE)
crosses_df = pd.read_excel(CROSSES_FILE)

crosses_articles = set(
    crosses_df[CROSSES_ARTICLE_COL]
    .map(normalize_article)
)

data_df["Артикул_нормализованный"] = data_df[DATA_ARTICLE_COL].map(normalize_article)

data_df["Есть в crosses"] = data_df["Артикул_нормализованный"].apply(
    lambda article: article in crosses_articles
)

missing_df = data_df[data_df["Есть в crosses"] == False]

print(f"Всего артикулов в data: {len(data_df)}")
print(f"Найдено в crosses: {data_df['Есть в crosses'].sum()}")
print(f"Не найдено в crosses: {len(missing_df)}")

with pd.ExcelWriter(OUTPUT_FILE) as writer:
    data_df.to_excel(writer, sheet_name="Проверка", index=False)
    missing_df.to_excel(writer, sheet_name="Не найдено", index=False)

print(f"Готово: {OUTPUT_FILE}")