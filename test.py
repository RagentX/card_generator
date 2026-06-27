import extracted_img

img = "https://static.avto-ms.ru/images_768x1024/MZD-TRBR.jpg"

transparent_percent = extracted_img.make_only_white(
    img,
    white_threshold=253,
    save_extracted="test.png",
    padding=0
)