from PIL import Image, ImageDraw, ImageFont
import os

def _load_font(size):
    """Загружает шрифт из static/fonts/arial.ttf или системный Arial, либо DejaVu Sans"""
    # 1. Попытка из папки static
    base_dir = os.path.dirname(os.path.abspath(__file__))
    static_font_path = os.path.join(base_dir, 'static', 'fonts', 'arial.ttf')
    if os.path.exists(static_font_path):
        return ImageFont.truetype(static_font_path, size)

    # 2. Системные пути (для разных ОС)
    system_paths = [
        '/System/Library/Fonts/Supplemental/Arial.ttf',  # macOS
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',  # Linux
        'C:/Windows/Fonts/arial.ttf',  # Windows
        '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',  # Linux alt
    ]
    for path in system_paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)

    # 3. Если совсем ничего нет — default (но тогда размер не сработает)
    print("WARNING: Не найден ни один шрифт, используется дефолтный (без масштабирования)")
    return ImageFont.load_default()

def add_watermark(
    img: Image.Image,
    text: str,
    color: str,
    font_size: int,
    opacity: float,
    position: str,
    rotation: float,
    pos_x: float | None = None,
    pos_y: float | None = None
) -> Image.Image:
    """Накладывает текстовый водяной знак на изображение."""
    img = img.copy()
    width, height = img.size

    watermark_layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(watermark_layer)

    font = _load_font(font_size)

    # Вычисляем размер текста
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    # Определяем базовую позицию
    if position == 'custom' and pos_x is not None and pos_y is not None:
        center_x = width * pos_x / 100
        center_y = height * pos_y / 100
        base_x = center_x - text_width / 2
        base_y = center_y - text_height / 2
    elif position == 'center':
        base_x = (width - text_width) / 2
        base_y = (height - text_height) / 2
    elif position == 'top-left':
        base_x, base_y = 10, 10
    elif position == 'top-right':
        base_x = width - text_width - 10
        base_y = 10
    elif position == 'bottom-left':
        base_x = 10
        base_y = height - text_height - 10
    elif position == 'bottom-right':
        base_x = width - text_width - 10
        base_y = height - text_height - 10
    elif position == 'tile':
        step_x = text_width + 80
        step_y = text_height + 80
        for x in range(0, width, step_x):
            for y in range(0, height, step_y):
                draw.text((x, y), text, fill=color, font=font)
        if rotation != 0:
            watermark_layer = watermark_layer.rotate(rotation, expand=0, center=(width//2, height//2))
        watermark_layer.putalpha(int(255 * opacity))
        return Image.alpha_composite(img, watermark_layer)
    else:
        base_x = (width - text_width) / 2
        base_y = (height - text_height) / 2

    draw.text((base_x, base_y), text, fill=color, font=font)

    if rotation != 0:
        watermark_layer = watermark_layer.rotate(rotation, expand=0, center=(width//2, height//2))

    # Прозрачность
    r, g, b, a = watermark_layer.split()
    a = a.point(lambda p: min(255, p * opacity) if p > 0 else 0)
    watermark_layer = Image.merge('RGBA', (r, g, b, a))

    return Image.alpha_composite(img, watermark_layer)