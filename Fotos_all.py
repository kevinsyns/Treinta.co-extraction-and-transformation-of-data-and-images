import requests
import csv
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import os

# --- Configuración ---
csv_file = 'ScrapRAW.csv'
output_folder = 'productos_finales'
font_path = "arial.ttf"

# Crear la carpeta de salida si no existe
if not os.path.exists(output_folder):
    os.makedirs(output_folder)

# --- Funciones de ayuda ---
def get_wrapped_text_size(text, font, max_width):
    lines = []
    if not text:
        return 0, 0, []
    words = text.split()
    current_line = ""
    for word in words:
        test_line = current_line + " " + word if current_line else word
        test_width, _ = font.getbbox(test_line)[2], font.getbbox(test_line)[3]
        if test_width <= max_width:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = word
    lines.append(current_line)

    line_height = font.getbbox("T")[3]
    total_height = len(lines) * line_height + 5 * (len(lines) - 1)
    return 0, total_height, lines

def get_fitted_font(text, max_width, initial_size=40):
    font_size = initial_size
    while font_size > 10:
        font = ImageFont.truetype(font_path, font_size)
        text_width, _ = font.getbbox(text)[2], font.getbbox(text)[3]
        if text_width <= max_width:
            return font
        font_size -= 1
    return ImageFont.truetype(font_path, 10)

def sanitize_filename(filename):
    invalid_chars = '/\\?%*:|"<>'
    for char in invalid_chars:
        filename = filename.replace(char, '')
    return filename

# --- Proceso Principal ---
try:
    with open(csv_file, 'r', encoding='latin-1') as file:
        reader = csv.DictReader(file)
        
        for row in reader:
            try:
                name = row.get('Nombre del Producto', 'Producto sin nombre').strip()
                price = row.get('Precio de Venta', 'N/A').strip()
                image_url = row.get('URL de la Imagen', '').strip()
                description = row.get('Descripción', '').strip()
                content = row.get('Contenido', 'N/A').strip()

                if not image_url or image_url.lower() == 'n/a':
                    print(f"⚠️ Saltando '{name}' - No se encontró URL de imagen. ⚠️")
                    continue

                response = requests.get(image_url)
                if response.status_code != 200:
                    print(f"❌ Error al descargar la imagen para '{name}'. Código de estado: {response.status_code} ❌")
                    continue

                image = Image.open(BytesIO(response.content)).convert("RGB")
                img_width, img_height = image.size
                
                # Calcular las líneas de texto para la descripción, aunque el espacio sea fijo
                desc_padding = 20
                desc_font = ImageFont.truetype(font_path, 18)
                _, _, wrapped_desc_lines = get_wrapped_text_size(description, desc_font, img_width - 2 * desc_padding)

                # Usar una altura fija para la franja blanca
                desc_height = 150
                new_img_height = img_height + desc_height

                final_image = Image.new("RGB", (img_width, new_img_height), "white")
                final_image.paste(image, (0, 0))
                draw = ImageDraw.Draw(final_image)
                
                text_x, text_y = 10, 10
                
                name_font = get_fitted_font(name, img_width * 0.9)
                name_text_width, name_text_height = name_font.getbbox(name)[2], name_font.getbbox(name)[3]
                draw.rectangle([text_x - 5, text_y - 5, text_x + name_text_width + 5, text_y + name_text_height + 5], fill="white")
                draw.text((text_x, text_y), name, font=name_font, fill="black")
                text_y += name_text_height + 10

                price_content_text = f"${price} - {content}"
                price_content_font = ImageFont.truetype(font_path, 25)
                price_content_width, price_content_height = price_content_font.getbbox(price_content_text)[2], price_content_font.getbbox(price_content_text)[3]
                draw.rectangle([text_x - 5, text_y - 5, text_x + price_content_width + 5, text_y + price_content_height + 5], fill="white")
                draw.text((text_x, text_y), price_content_text, font=price_content_font, fill="black")
                
                desc_y_start = img_height + desc_padding
                for line in wrapped_desc_lines:
                    draw.text((desc_padding, desc_y_start), line, font=desc_font, fill="black")
                    desc_y_start += desc_font.getbbox(line)[3] + 5

                safe_filename = sanitize_filename(name)
                output_path = os.path.join(output_folder, f"{safe_filename}.png")
                final_image.save(output_path)
                print(f"✅ Imagen para '{name}' guardada en {output_path} ✅")

            except Exception as e:
                print(f"❌ Error al procesar el producto: {name}. Error: {e} ❌")

except FileNotFoundError:
    print(f"❌ Error: El archivo '{csv_file}' no fue encontrado. Asegúrate de que está en la misma carpeta que el script. ❌")
except Exception as e:
    print(f"❌ Ocurrió un error inesperado. Error: {e} ❌")