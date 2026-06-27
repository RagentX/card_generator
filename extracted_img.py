import cv2
import numpy as np
import requests
import os
import time

def make_only_white(
        image_path,
        output_path=None,
        white_threshold=200,
        save_extracted=None,
        crop_output_path=None,
        padding=10
):
    if image_path.startswith("http"):
        img = load_image(image_path)
    else:
        img = cv2.imread(image_path)

    if img is None:
        print(f"Ошибка: не удалось загрузить изображение {image_path}")
        return None

    # ---------- 1. ИЩЕМ ГРАНИЦЫ ОБЪЕКТА НА ИСХОДНОМ ИЗОБРАЖЕНИИ ----------
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    _, binary_for_crop = cv2.threshold(
        gray,
        white_threshold,
        255,
        cv2.THRESH_BINARY
    )

    inverted_for_crop = cv2.bitwise_not(binary_for_crop)

    kernel = np.ones((3, 3), np.uint8)
    cleaned_for_crop = cv2.morphologyEx(
        inverted_for_crop,
        cv2.MORPH_OPEN,
        kernel
    )

    coords = cv2.findNonZero(cleaned_for_crop)

    if coords is None:
        print("Ошибка: не найдено полезного контента")
        return None

    x, y, w, h = cv2.boundingRect(coords)

    h_img, w_img = img.shape[:2]

    x1 = max(0, x - padding)
    y1 = max(0, y - padding)
    x2 = min(w_img, x + w + padding)
    y2 = min(h_img, y + h + padding)

    # ---------- 2. СНАЧАЛА ОБРЕЗАЕМ ОРИГИНАЛ ----------
    cropped = img[y1:y2, x1:x2]

    if crop_output_path is not None:
        if os.path.dirname(crop_output_path) != '':
            os.makedirs(os.path.dirname(crop_output_path), exist_ok=True)
        _, buffer = cv2.imencode(".png", cropped)

        with open(crop_output_path, "wb") as f:
            f.write(buffer)

    # ---------- 3. ТЕПЕРЬ УЖЕ НА ОБРЕЗАННОМ ИЗОБРАЖЕНИИ УДАЛЯЕМ ФОН ----------
    cropped_gray = cv2.cvtColor(cropped, cv2.COLOR_BGR2GRAY)

    _, cropped_binary = cv2.threshold(
        cropped_gray,
        white_threshold,
        255,
        cv2.THRESH_BINARY
    )

    # Белый фон станет прозрачным, объект останется видимым
    alpha = cv2.bitwise_not(cropped_binary)

    alpha = cv2.morphologyEx(alpha, cv2.MORPH_OPEN, kernel)

    if output_path:
        if os.path.dirname(output_path) != '':
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
        cv2.imwrite(output_path, cropped_binary)

    cropped_bgra = cv2.cvtColor(cropped, cv2.COLOR_BGR2BGRA)
    cropped_bgra[:, :, 3] = alpha

    if save_extracted:
        if os.path.dirname(save_extracted) != '':
            os.makedirs(os.path.dirname(save_extracted), exist_ok=True)
        _, buffer = cv2.imencode(".png", cropped_bgra)

        with open(save_extracted, "wb") as f:
            f.write(buffer)



    # Белый фон станет прозрачным
    alpha = cv2.bitwise_not(cropped_binary)

    alpha = cv2.morphologyEx(alpha, cv2.MORPH_OPEN, kernel)

    # Статистика прозрачности
    total_pixels = alpha.size
    transparent_pixels = np.count_nonzero(alpha == 0)

    transparent_percent = (transparent_pixels / total_pixels) * 100

    return transparent_percent

def load_image(url, retries=3, timeout=3):
    for attempt in range(retries):
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            img_array = np.frombuffer(response.content, np.uint8)
            img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

            return img

        except requests.exceptions.RequestException as e:
            print(f"Попытка {attempt + 1}/{retries} не удалась: {url}")
            print(e)

            time.sleep(2)

    return None

def add_shadow_to_cropped_v2(cropped_img, alpha_mask, gap=100, shadow_width_ratio=0.8, shadow_height=60,
        blur_kernel=25, shadow_color=(140, 140, 140), shadow_opacity=0.6
):
    """
    Добавляет тень к обрезанному изображению с уменьшенной по горизонтали тенью.

    shadow_width_ratio: доля от ширины изображения для ширины тени (например, 0.8 = 80% ширины)
    """
    h, w = cropped_img.shape[:2]

    # Создаем маску тени — ресайзим с учетом ширины
    shadow_w = int(w * shadow_width_ratio)
    shadow_h = shadow_height
    object_mask = alpha_mask.copy()

    # Ресайзим тень (только по вертикали и горизонтали)
    shadow_resized = cv2.resize(object_mask, (shadow_w, shadow_h), interpolation=cv2.INTER_AREA)

    # Размытие
    blur_padding = blur_kernel * 2

    padded_shadow = cv2.copyMakeBorder(
        shadow_resized,
        blur_padding,
        blur_padding,
        blur_padding,
        blur_padding,
        borderType=cv2.BORDER_CONSTANT,
        value=0
    )

    shadow_blurred = cv2.GaussianBlur(padded_shadow, (blur_kernel, blur_kernel), 0)

    # обрезаем обратно до размера тени
    shadow_blurred = cv2.resize(shadow_blurred, (shadow_w, shadow_h), interpolation=cv2.INTER_AREA)

    # Структура результирующего изображения
    final_h = h + gap + shadow_h + gap
    final = np.zeros((final_h, w, 4), dtype=np.uint8)

    # Вставляем оригинал
    final[:h, :w] = cropped_img

    # Центрируем тень по горизонтали
    x_offset = (w - shadow_w) // 2

    # Создаем цветную тень и вставляем с альфа-каналом
    shadow_y = h + gap
    shadow_bgra = np.zeros((shadow_h, shadow_w, 4), dtype=np.uint8)
    shadow_bgra[:, :, 0] = shadow_color[0]
    shadow_bgra[:, :, 1] = shadow_color[1]
    shadow_bgra[:, :, 2] = shadow_color[2]
    shadow_bgra[:, :, 3] = (shadow_blurred * shadow_opacity).astype(np.uint8)

    final[shadow_y:shadow_y + shadow_h, x_offset:x_offset + shadow_w] = shadow_bgra

    return final

def add_shadow_to_cropped(cropped_img, alpha_mask, gap=50):
    """
    Добавляет тень к обрезанному изображению с размытыми краями

    Args:
        cropped_img: Обрезанное изображение (BGRA)
        alpha_mask: Альфа-канал (где объект - белый, фон - черный)
        gap: Расстояние между объектом и тенью (по умолчанию 5 пикселей)

    Returns:
        Изображение с тенью в формате BGRA с прозрачным фоном
    """
    h, w = cropped_img.shape[:2]
    shadow_height = 100  # Фиксированная высота тени

    # Получаем маску объекта (белые пиксели)
    object_mask = alpha_mask.copy()

    # Уменьшаем тень в 2 раза по вертикали
    shadow_resized = cv2.resize(object_mask, (int(w*0.5), shadow_height), interpolation=cv2.INTER_AREA)

    # Применяем сильное размытие к тени для сглаживания краев
    shadow_blurred = cv2.GaussianBlur(shadow_resized, (21, 21), 0)

    # Создаем серую тень с полупрозрачностью и размытыми краями
    final_h = h + gap + shadow_height
    final = np.zeros((final_h, w, 4), dtype=np.uint8)

    # Вставляем обрезанное изображение вверху
    final[:h, :w] = cropped_img

    # Создаем тень с размытыми краями
    shadow_y = h + gap
    for i in range(shadow_blurred.shape[0]):
        for j in range(shadow_blurred.shape[1]):
            value = shadow_blurred[i, j]
            if value > 10:  # Если пиксель заметный
                # Используем размытое значение для альфа-канала
                alpha = int(value * 0.5)  # 50% яркости от оригинала
                final[shadow_y + i, j] = np.array([128, 128, 128, alpha], dtype=np.uint8)

    return final

def add_shadow_to_ready_png(
        img_path,
        gap=5,
        shadow_height=100,
        blur_kernel=21,
        shadow_opacity=0.5,
        shadow_color=(128, 128, 128)
):
    """
    Добавляет тень к готовому обрезанному PNG/BGRA.

    cropped_img — изображение BGRA
    """

    if img_path.startswith("http"):
        cropped_img = load_image(img_path)
    else:
        cropped_img = img = cv2.imdecode(
            np.fromfile(img_path, dtype=np.uint8),
            cv2.IMREAD_UNCHANGED
        )

    if cropped_img is None:
        print(f"Ошибка: не удалось загрузить изображение {img_path}")
        return None

    if len(cropped_img.shape) < 3 or cropped_img.shape[2] != 4:
        print(f"Ошибка: изображение не в формате BGRA (каналы: {len(cropped_img.shape) if len(cropped_img.shape) < 3 else cropped_img.shape[2]})")
        return None

    h, w = cropped_img.shape[:2]

    alpha_mask = cropped_img[:, :, 3]

    result = add_shadow_to_cropped_v2(cropped_img, alpha_mask)
    print(f"add_shadow_to_cropped вернул: shape={result.shape}, dtype={result.dtype}")
    
    # Проверка перед сохранением
    if result is None:
        print("Ошибка: add_shadow_to_cropped вернул None")
        return None
    if result.size == 0:
        print("Ошибка: результирующее изображение пустое")
        return None


    return result