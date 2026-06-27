import generate_card
import extracted_img
import pandas as pd
from datetime import datetime

start_time = datetime.now()

df = pd.read_excel("data.xlsx")

start_index= 0
finished_index = len(df)

erros_art = []
erros_art_sheme = []
try:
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
        print(f"{i+1}/{finished_index} {art}")

        # Создание пнг из изображения
        transparent_percent = extracted_img.make_only_white(
            img,
            white_threshold=250,
            save_extracted=f"img/{group}/{type}/{art}.png",
            padding=0
        )
        if(transparent_percent):
            if (transparent_percent < 5):
                erros_art.append(art)
                print(f"Ошибка обработки {img}")

        if not(transparent_percent):
            erros_art.append(art)
            print(f"Ошибка обработки {img}")

        # Обрезка схемы
        transparent_percent = extracted_img.make_only_white(
            img_scheme,
            white_threshold=250,
            crop_output_path=f"img/{group}/{type}/{art}_DRW.png",
            padding=0
        )
        if not(transparent_percent):
            erros_art_sheme.append(art)
            print(f"Ошибка обработки {img_scheme}")
except Exception as e:
    print(e)
finally:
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