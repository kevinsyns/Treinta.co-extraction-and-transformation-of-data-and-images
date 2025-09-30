import requests
import csv
import time

# 1. Definir la URL base de la API, los encabezados con el token y los parámetros iniciales
base_url = "https://api.prod.treinta.co/shop/products/list/"
store_id = "45a70fe1-9473-51c2-8941-452b7a9e3ab8"
page_number = 1
all_products = []

headers = {
    'x-api-key': '',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36'
}

print("Iniciando scraping de productos desde la API...")

# 2. Bucle para recorrer todas las páginas de la API
while True:
    params = {
        'limit': 15,
        'page': page_number,
        'storeId': store_id
    }

    try:
        response = requests.get(base_url, headers=headers, params=params)
        response.raise_for_status()
        products = response.json()
        
        if not products:
            print("No hay más páginas. Finalizando el bucle.")
            break
        
        all_products.extend(products)
        print(f"Página {page_number} extraída. Productos totales: {len(all_products)}")
        
        page_number += 1
        time.sleep(1) 

    except requests.exceptions.RequestException as e:
        print(f"Error al conectar con la API: {e}")
        break
    except Exception as e:
        print(f"Ocurrió un error al procesar la respuesta de la API: {e}")
        break

# 3. Preparar y escribir los datos en el archivo CSV
with open('productos_desc.csv', 'w', newline='', encoding='utf-8') as file:
    writer = csv.writer(file)
    # ¡Agrega la nueva columna para la descripción!
    writer.writerow(['Nombre del Producto', 'Precio', 'URL de la Imagen', 'Descripción'])
    
    if not all_products:
        print("No se encontraron productos para guardar.")
    else:
        for product in all_products:
            try:
                name = product.get('name', 'N/A')
                price = product.get('price', 'N/A')
                image_url = product.get('imageUrl', 'N/A')
                # ¡Extrae la descripción de la clave 'notes'!
                description = product.get('notes', 'N/A')

                price_str = f"${price}" if price != 'N/A' else 'N/A'
                
                # ¡Escribe la nueva columna!
                writer.writerow([name, price_str, image_url, description])

            except Exception as e:
                print(f"Error al escribir un producto en el CSV: {e}")

print("Scraping completado. Todos los datos se guardaron en 'productos_desc.csv'.")