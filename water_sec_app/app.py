from flask import Flask, request, send_file
from PIL import Image
import io
import os
from watermark_add import add_watermark
from watermark_remove import remove_watermark

app = Flask(__name__)
UPLOAD_FOLDER = 'temp'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route('/')
def index():
    return app.send_static_file('index.html')


# Универсальный маршрут для статики только с GET
@app.route('/<path:filename>', methods=['GET'])
def serve_static(filename):
    return app.send_static_file(filename)


@app.route('/add', methods=['POST'])
def add():
    if 'image' not in request.files:
        return 'No image uploaded', 400

    image_file = request.files['image']

    # Безопасное определение формата
    if image_file.content_type:
        original_format = image_file.content_type.split('/')[-1].upper()
    else:
        # Если нет content_type, пробуем угадать по расширению имени файла
        filename = image_file.filename or ''
        if filename.lower().endswith('.jpg') or filename.lower().endswith('.jpeg'):
            original_format = 'JPEG'
        elif filename.lower().endswith('.png'):
            original_format = 'PNG'
        else:
            original_format = 'PNG'  # fallback

    if original_format not in ['JPEG', 'PNG', 'JPG']:
        original_format = 'PNG'

    text = request.form.get('text', 'Sample')
    color = request.form.get('color', '#ffffff')
    font_size = int(request.form.get('font_size', 30))
    opacity = float(request.form.get('opacity', 0.5))
    position = request.form.get('position', 'center')
    rotation = float(request.form.get('rotation', 0))
    pos_x = float(request.form.get('pos_x', 50)) if position == 'custom' else None
    pos_y = float(request.form.get('pos_y', 50)) if position == 'custom' else None

    try:
        img = Image.open(image_file.stream).convert('RGBA')
    except Exception as e:
        return f'Ошибка открытия изображения: {str(e)}', 400

    result_img = add_watermark(
        img, text, color, font_size, opacity, position, rotation, pos_x, pos_y
    )

    if original_format in ['JPEG', 'JPG']:
        result_img = result_img.convert('RGB')
        img_format = 'JPEG'
        mimetype = 'image/jpeg'
        extension = 'jpg'
    else:
        img_format = 'PNG'
        mimetype = 'image/png'
        extension = 'png'

    img_io = io.BytesIO()
    try:
        if img_format == 'JPEG':
            result_img.save(img_io, format='JPEG', quality=95, optimize=True)
        else:
            result_img.save(img_io, format='PNG', optimize=True)
    except Exception as e:
        return f'Ошибка сохранения: {str(e)}', 500

    img_io.seek(0)
    return send_file(
        img_io,
        mimetype=mimetype,
        as_attachment=True,
        download_name=f'watermarked.{extension}'
    )


@app.route('/remove', methods=['POST'])
def remove():
    if 'image' not in request.files:
        return 'No image uploaded', 400

    image_file = request.files['image']

    if image_file.content_type:
        original_format = image_file.content_type.split('/')[-1].upper()
    else:
        filename = image_file.filename or ''
        if filename.lower().endswith('.jpg') or filename.lower().endswith('.jpeg'):
            original_format = 'JPEG'
        elif filename.lower().endswith('.png'):
            original_format = 'PNG'
        else:
            original_format = 'PNG'

    if original_format not in ['JPEG', 'PNG', 'JPG']:
        original_format = 'PNG'

    try:
        img = Image.open(image_file.stream).convert('RGB')
    except Exception as e:
        return f'Ошибка открытия изображения: {str(e)}', 400

    result_img = remove_watermark(img)

    if original_format in ['JPEG', 'JPG']:
        img_format = 'JPEG'
        mimetype = 'image/jpeg'
        extension = 'jpg'
    else:
        img_format = 'PNG'
        mimetype = 'image/png'
        extension = 'png'

    img_io = io.BytesIO()
    try:
        if img_format == 'JPEG':
            result_img.save(img_io, format='JPEG', quality=95, optimize=True)
        else:
            result_img.save(img_io, format='PNG', optimize=True)
    except Exception as e:
        return f'Ошибка сохранения: {str(e)}', 500

    img_io.seek(0)
    return send_file(
        img_io,
        mimetype=mimetype,
        as_attachment=True,
        download_name=f'cleaned.{extension}'
    )


if __name__ == '__main__':
    app.run(debug=True, port=5000)