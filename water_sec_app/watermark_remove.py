from PIL import Image

def remove_watermark(img: Image.Image) -> Image.Image:
    """
    Удаление водяного знака.
    Внимание: сейчас реализована заглушка, возвращающая оригинал.
    Для реального удаления необходимо подключить предобученную CNN модель.
    Пример того, как это будет выглядеть:

    model = load_model('weights.pth')
    tensor = preprocess(img)
    result_tensor = model(tensor)
    result_img = postprocess(result_tensor)
    return result_img

    Пока просто возвращаем копию.
    """
    # Заглушка: возвращаем то же изображение
    return img.copy()