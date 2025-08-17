from PIL import Image
import os
import requests
import io
from urllib.parse import urlparse, quote

def convertir_webp_a_jpg(url: str):
    """
    Convierte una imagen WebP a JPG si es necesario, o retorna directamente
    si ya es JPG, PNG o JPEG.
    
    Args:
        url (str): URL o ruta de la imagen
        
    Returns:
        str: Ruta de la imagen convertida o la original
    """
    try:
        # Extraer la extensión del archivo
        parsed_url = urlparse(url)
        file_path = parsed_url.path if parsed_url.scheme else url
        file_name = os.path.basename(file_path)
        name, ext = os.path.splitext(file_name)
        ext = ext.lower()
        
        # Si ya es JPG, PNG o JPEG, retornar directamente
        if ext in ['.jpg', '.jpeg', '.png']:
            return url
        
        # Si es WebP, convertir a JPG
        if ext == '.webp':
            # Crear directorio static/conversions si no existe
            conversions_dir = "static/conversions"
            os.makedirs(conversions_dir, exist_ok=True)
            
            # Crear nombre del archivo JPG en static/conversions
            jpg_path = os.path.join(conversions_dir, f"{name}.jpg")
            
            # Verificar si la imagen ya existe en static/conversions
            if os.path.exists(jpg_path):
                # Codificar el path para la URL
                encoded_path = quote(jpg_path.replace('\\', '/'))
                return f"https://quickiebot-production.up.railway.app/{encoded_path}"
            
            # Si no existe, descargar y convertir
            response = requests.get(url)
            response.raise_for_status()
            
            # Abrir la imagen WebP desde los datos descargados
            with Image.open(io.BytesIO(response.content)) as img:
                # Convertir a RGB si es necesario (WebP puede tener transparencia)
                if img.mode in ('RGBA', 'LA', 'P'):
                    # Crear fondo blanco para transparencia
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                    img = background
                elif img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Guardar como JPG con alta calidad
                img.save(jpg_path, 'JPEG', quality=95, optimize=True)
                
                # Codificar el path para la URL
                encoded_path = quote(jpg_path.replace('\\', '/'))
                return f"https://quickiebot-production.up.railway.app/{encoded_path}"
        
        # Para otros formatos, retornar la URL original
        return url
        
    except Exception as e:
        print(f"Error al procesar la imagen {url}: {str(e)}")
        return url

buttons = [
    {
        "type": "reply",
        "reply": {"id": "confirm_payment", "title": "💵 Continuar al pago"}
    },
    {
        "type": "reply",
        "reply": {"id": "add_new_location", "title": "➕ Nueva dirección"}
    },
    {
        "type": "reply",
        "reply": {"id": "change_location", "title": "🔄 Cambiar dirección"}
    }
]

# def return_cart_items(user_id: int, title: str | None = None) -> str:
#     cart_items = get_cart_items_endpoint(user_id)
#     cart_response = cart_items.get("cart")
#     cart = cart_response.get("items")

#     locations = get_user_locations_endpoint(user_id, json_format=True)

#     default_location = next((loc for loc in locations if loc.get("is_default")), None)

#     # Si el carrito esta vacio
#     if not cart:
#         response = "*Tu carrito está vacío*\n"
#         response += "Puedes pedirme algo como:\n\n"
#         response += "- *\"Una fría\"*\n"
#         response += "- *\"Algo pa' beber?\"*\n"
#         response += "- *\"Algo pa' picar\"*\n\n"
#         response += "Estare encantado de ayudarte 😊\n\n"

#         return response

#     # Si el carrito no esta vacio
#     response = title if title else "*Asi va tu carrito: 🛒*\n\n"

#     cart.reverse()
    
#     for item in cart:
#         response += f"- {item.get('name', '')}: {item.get('quantity', '')}U. / RD${item.get('price', '')} = RD${item.get('subtotal', '')}\n"

#     # Total del carrito
#     total_items = cart_response.get('total_items', '0')
#     amount_subtotal = cart_response.get('subtotal', '0')
#     amount_delivery = default_location.get("delivery_fee", 0) if default_location else 0
#     amount_impuesto = cart_response.get('impuesto', '0')
#     amount_total = cart_response.get('total', '0')

#     response += f"\n*Subtotal:* {amount_subtotal}\n"
    
#     response += f"*Impuesto:* RD${amount_impuesto} \n"

#     # Default Location
#     if default_location and total_items > 0:
#         response += f"*Entrega en:* {default_location["label"]} \n"
#         response += f"*Costo de Entrega:* RD${amount_delivery} \n"
#         response += f"*Total:* RD${float(amount_total) + amount_delivery}"
#     else:
#         response += f"*Total:* RD${float(amount_total)}"
    
#     return {
#         "text": response,
#         "locations": locations,
#         "items": cart
#     }
