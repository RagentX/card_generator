import extracted_img
import pandas as pd
import os
import cv2
from pathlib import Path


df = pd.read_excel("data/data.xlsx")

start_index = 15790
finished_index = 15800


for i in range(start_index, finished_index):

    row = df.iloc[i]

    art = row['Артикул']
    group = row["Группа"]
    type = row["Тип"]

    img_path = f"img/{group}/{type}/{art}.png"
    img_with_shadow_path = f"img_with_shadow/{group}/{type}/{art}.png"

    if (os.path.isfile(img_path)):
        print(f"Обработка {img_path}...")
        img_with_shadow = extracted_img.add_shadow_to_ready_png(img_path)

        if img_with_shadow is None:
            print(f"Ошибка: не удалось добавить тень к {img_path}")
            continue
        if os.path.dirname(img_with_shadow_path) != '':
            os.makedirs(os.path.dirname(img_with_shadow_path), exist_ok=True)
        print(img_with_shadow_path)
        # Сохраняем с поддержкой кириллицы
        is_success, buffer = cv2.imencode(".png", img_with_shadow)
        if is_success:
            buffer.tofile(img_with_shadow_path)
            print("Сохранение: True")
        else:
            print("Сохранение: False")
