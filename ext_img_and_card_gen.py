import generate_card
import extracted_img
import pandas as pd
from datetime import datetime

renderer = generate_card.CardRenderer()

start_time = datetime.now()

df = pd.read_excel("data/data.xlsx")

start_index= 3600
finished_index = 3700# len(df)

erros_art = []
erros_art_sheme = []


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
    try:
        print(f"{i+1}/{finished_index} {art}")

        # Создание первой карточки
        transparent_percent = extracted_img.make_only_white(
            img,
            white_threshold=250,
            save_extracted=f"templates/images_buff/product.png",
            padding=0
        )
        if(transparent_percent):
            if (transparent_percent < 5):
                erros_art.append(art)
                print(f"Ошибка обработки {img}")

        if not(transparent_percent):
            erros_art.append(art)
            print(f"Ошибка обработки {img}")

        renderer.generate_image_from_template(
            template_name="marketplace_template_1.html",
            js_params = {
                "article": art,
                "title": name,
                "productImage": "images_buff/product.png",
                "background": "images/bg1.png",
                "compatibility": [
                    {
                        "brand": "ТЕСТ",
                        "models": ["ГОВНОЛОМАЮЩЕЕШАБЛОНГОВНОЛОМАЮЩЕЕШАБЛОН", "C-MAX, FOCUS", "I/II/III"]
                    }
                ]
            },
            output_path=f"result/{art}/1.png"
        )

        # Создание второй карточки
        transparent_percent = extracted_img.make_only_white(
            img_scheme,
            white_threshold=250,
            crop_output_path="templates/images_buff/scheme.png",
            padding=0
        )

        if not(transparent_percent):
            erros_art_sheme.append(art)
            print(f"Ошибка обработки {img_scheme}")

        if (transparent_percent):
            renderer.generate_image_from_template(
                template_name="marketplace_template_2.html",
                js_params = {
                    "article": art,
                    "title": "Схема детали",
                    "schemeImage": "images_buff/scheme.png",
                    "background": "images/bg2.png"
                },
                output_path=f"result/{art}/2.png"
            )
        #генерация третьей карточки

        specs = []

        if (axel):
            if(isinstance(axel, str)):
                if(axel == "передний"):
                    specs.append({"value":"↕️","label":"Передняя ось"})
                elif(axel == "задний"):
                    specs.append({"value":"↕️","label":"Задняя ось"})

        if (side):
            if(isinstance(side, str)):
                if(side == "левая"):
                    specs.append({"value":"↔️","label":"Левая сторона"})
                elif(side == "правая"):
                    specs.append({"value":"↔️","label":"Правая сторона"})

        if (features):
            if(isinstance(features, str)):
                specs.append({"value":"📋","label":features})

        renderer.generate_image_from_template(
            template_name="marketplace_template_3.html",
            js_params = {
                "article": art,
                "title": "Характеристики",
                "schemeImage": "images_buff/scheme.png",
                "background": "images/bg3.png",
                "specs": specs
            },
            output_path=f"result/{art}/3.png"
        )
    except Exception as exept:
        print(f"Всё сломалось на {art}: \n{exept}")
        renderer.close()

renderer.close()

print("Карточки с ошибками:")

for img in erros_art:
    print(img)

with open('erros_art.txt', 'w') as file:
    file.write(str(erros_art))

print("Карточки без схемы:")

for img in erros_art_sheme:
    print(img)

with open('erros_art_sheme.txt', 'w') as file:
    file.write(str(erros_art_sheme))

print(start_time)
print(datetime.now())