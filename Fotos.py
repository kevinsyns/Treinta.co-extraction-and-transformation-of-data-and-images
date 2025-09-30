import requests
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import os

# --- Configuración del Producto de Prueba ---
product_data = {
    'Nombre del Producto': 'A - DERMA EXOMEGA CONTROL',
    'Precio': '$50',
    'URL de la Imagen': 'https://us-east-1-prod-treinta-assets-bucket.s3.amazonaws.com/D6495DF0-E1B8-43D0-AECE-80C1D49C1D92.jpg.jpeg',
    'Descripción': 'Aceite de ducha emoliente limpia, nutre y calma la piel seca y con tendencia atópica, reduciendo la sensación de picor.',
    'Contenido':'25 ml'
}

# Directorio de salida
output_folder = 'productos_finales'
if not os.path.exists(output_folder):
    os.makedirs(output_folder)

# Ruta de la fuente (puedes cambiarla por la que uses, por ejemplo 'arial.ttf')
font_path = "arial.ttf"

# --- Funciones de ayuda ---
def get_wrapped_text_size(text, font, max_width):
    """Calcula el tamaño del texto envuelto."""
    lines = []
    if not text: return (0, 0)
    words = text.split()
    current_line = words[0]
    for word in words[1:]:
        if font.getbbox(current_line + ' ' + word)[2] <= max_width:
            current_line += ' ' + word
        else:
            lines.append(current_line)
            current_line = word
    lines.append(current_line)
    
    total_height = sum(font.getbbox(line)[3] for line in lines) + 5 * (len(lines) - 1)
    max_line_width = max(font.getbbox(line)[2] for line in lines) if lines else 0
    return max_line_width, total_height, lines

def get_fitted_font(text, max_width, initial_size=40):
    """Ajusta el tamaño de la fuente para que el texto quepa en un área dada."""
    font_size = initial_size
    while font_size > 10:
        font = ImageFont.truetype(font_path, font_size)
        text_width, _ = font.getbbox(text)[2], font.getbbox(text)[3]
        if text_width <= max_width:
            return font
        font_size -= 1
    return ImageFont.truetype(font_path, 10) # Retorna la fuente más pequeña si no cabe

# --- Proceso Principal ---
try:
    # 1. Descargar la imagen
    response = requests.get(product_data['URL de la Imagen'])
    image = Image.open(BytesIO(response.content)).convert("RGB")
    img_width, img_height = image.size
    
    # 2. Configurar dimensiones para la imagen final
    desc_padding = 20
    desc_height = 200  # Espacio para la descripción
    new_img_height = img_height + desc_height

    # 3. Crear una nueva imagen con la franja blanca
    final_image = Image.new("RGB", (img_width, new_img_height), "white")
    final_image.paste(image, (0, 0))
    
    draw = ImageDraw.Draw(final_image)
    
    # 4. Superponer texto en la imagen (parte superior)
    name = product_data['Nombre del Producto']
    price = product_data['Precio']
    content = product_data['Contenido']

    # Posición para el texto
    text_x, text_y = 10, 10
    text_padding = 10
    
    # Dibuja el nombre
    name_font = get_fitted_font(name, img_width * 0.9)
    name_text_width, name_text_height = name_font.getbbox(name)[2], name_font.getbbox(name)[3]
    draw.rectangle([text_x - 5, text_y - 5, text_x + name_text_width + 5, text_y + name_text_height + 5], fill="white")
    draw.text((text_x, text_y), name, font=name_font, fill="black")
    text_y += name_text_height + 10

    # Dibuja el precio y el contenido
    price_content_text = f"{price} - {content}"
    price_content_font = ImageFont.truetype(font_path, 25)
    price_content_width, price_content_height = price_content_font.getbbox(price_content_text)[2], price_content_font.getbbox(price_content_text)[3]
    draw.rectangle([text_x - 5, text_y - 5, text_x + price_content_width + 5, text_y + price_content_height + 5], fill="white")
    draw.text((text_x, text_y), price_content_text, font=price_content_font, fill="black")
    
    # 5. Colocar la descripción en el espacio blanco
    description = product_data['Descripción']
    desc_font = ImageFont.truetype(font_path, 18)
    
    wrapped_desc_width, _, wrapped_desc_lines = get_wrapped_text_size(description, desc_font, img_width - 2 * desc_padding)
    
    desc_y_start = img_height + desc_padding
    
    for line in wrapped_desc_lines:
        draw.text((desc_padding, desc_y_start), line, font=desc_font, fill="black")
        desc_y_start += desc_font.getbbox(line)[3] + 5
    
    # 6. Guardar la imagen final
    output_path = os.path.join(output_folder, f"test_{name.replace('/', '_')}.png")
    final_image.save(output_path)
    print(f"Imagen de prueba para '{name}' guardada en {output_path}")

except Exception as e:
    print(f"Error al procesar el producto de prueba. Error: {e}")