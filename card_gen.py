import generate_card
import pandas as pd
from datetime import datetime
from pathlib import Path
import data.crosses_data_reader as rd
import data.specifications_data_reader as srd
BASE_DIR = Path(__file__).resolve().parent.as_posix()
BASE_DIR_IMG =f"{BASE_DIR}/img"
renderer = generate_card.CardRenderer()

start_time = datetime.now()

df = pd.read_excel("data/data.xlsx")

start_index = 0
finished_index = 1000# len(df)

first_card_error = []
second_cards_errors = []
third_cards_errors = []

df_rt = pd.read_excel("data/crosses.xlsx")

for i in range(start_index, finished_index):

    row = df.iloc[i]

    art = row['Артикул']
    img = row["СсылкаФото"]
    img_scheme = row["СсылкаСхема"]
    group = row["Группа"]
    name = row["Название"]
    type = row["Тип"]
    features = row["Особенности"]
    axel = row["Назначение"]
    side = row["Сторона"]
    inner_d = row["ВнутреннийДиаметр"]

    try:
        print(f"{i+1}/{finished_index} {art}")

        #Создание первой каточки

        products_img_path= f"{BASE_DIR_IMG}/{art}.png"

        print(products_img_path)

        if Path(products_img_path).is_file():
            renderer.generate_image_from_template(
                template_name="marketplace_template_1.html",
                js_params = {
                    "article": art,
                    "title": name,
                    "productImage": products_img_path,
                    "background": "images/bg1.png",
                    "compatibility": rd.get_brand_models_by_article(df_rt, art)[:3]
                },
                output_path=f"result/{art}_1.jpg"
            )
        else:
            first_card_error.append(art)

        # Создание второй карточки

        drw_img_path = f"{BASE_DIR}/img/{art}_DRW.png"

        if Path(drw_img_path).is_file():
            renderer.generate_image_from_template(
                template_name="marketplace_template_2.html",
                js_params = {
                    "article": art,
                    "title": "Схема детали",
                    "schemeImage": drw_img_path,
                    "background": "images/bg2.png"
                },
                output_path=f"result/{art}_2.jpg"
            )
        else:
            second_cards_errors.append(art)

        #генерация третьей карточки

        specs = srd.get_characteristics(art)

        if (len(specs) > 0):
            renderer.generate_image_from_template(
                template_name="marketplace_template_3.html",
                js_params = {
                    "article": art,
                    "title": "Характеристики",
                    "background": "images/bg3.png",
                    "specs": specs
                },
                output_path=f"result/{art}_3.jpg"
            )
        else:
            third_cards_errors.append(art)
    except Exception as exept:
        print(f"Всё сломалось на {art}: \n{exept}")
        renderer.close()

renderer.close()

print("Первые карточки с ошибками:")

for card in first_card_error:
    print(card)

with open('first_card_error.txt', 'w') as file:
    file.write(str(first_card_error))

print("Вторые карточки без схемы:")

for img in second_cards_errors:
    print(img)

with open('second_cards_errors.txt', 'w') as file:
    file.write(str(second_cards_errors))

print("Вторые карточки без характеристик:")

for img in third_cards_errors:
    print(img)

with open('third_cards_errors.txt', 'w') as file:
    file.write(str(third_cards_errors))

print(f"общее количество кароточек -:{str(finished_index - start_index)}")

print(f"количество карточек с ошибкой в первой карточке -:{str(len(first_card_error))}")

print(f"количество карточек без схемы -:{str(len(second_cards_errors))}")

print(f"количество карточек без характеристик -:{str(len(third_cards_errors))}")

print(f"start_time: {start_time}")
print(f"datetime.now: {datetime.now()}")

