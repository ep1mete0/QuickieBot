from whatsapp_service import whatsapp_service
from endpoint import get_cart_items as get_cart_items_endpoint, get_user_locations as get_user_locations_endpoint

# Retorna el carrito de compras
def return_cart_items(user_id: int, title: str | None = None) -> str:
    cart_items = get_cart_items_endpoint(user_id)
    cart_response = cart_items.get("cart")
    cart = cart_response.get("items")

    locations = get_user_locations_endpoint(user_id, json_format=True)

    default_location = next((loc for loc in locations if loc.get("is_default")), None)

    # Si el carrito esta vacio
    if not cart:
        response = "*Tu carrito está vacío*\n"
        response += "Puedes pedirme algo como:\n\n"
        response += "- *\"Una fría\"*\n"
        response += "- *\"Algo pa' beber?\"*\n"
        response += "- *\"Algo pa' picar\"*\n\n"
        response += "Estare encantado de ayudarte 😊\n\n"

        return response

    # Si el carrito no esta vacio
    response = title if title else "*Asi va tu carrito: 🛒*\n\n"

    cart.reverse()
    
    for item in cart:
        response += f"- {item.get('name', '')}: {item.get('quantity', '')}U. / RD${item.get('price', '')} = RD${item.get('subtotal', '')}\n"

    # Total del carrito
    total_items = cart_response.get('total_items', '0')
    amount_subtotal = cart_response.get('subtotal', '0')
    amount_delivery = default_location.get("delivery_fee", 0) if default_location else 0
    amount_impuesto = cart_response.get('impuesto', '0')
    amount_total = cart_response.get('total', '0')

    response += f"\n*Subtotal:* {amount_subtotal}\n"
    
    response += f"*Impuesto:* RD${amount_impuesto} \n"

    # Default Location
    if default_location and total_items > 0:
        response += f"*Entrega en:* {default_location["label"]} \n"
        response += f"*Costo de Entrega:* RD${amount_delivery} \n"
        response += f"*Total:* RD${float(amount_total) + amount_delivery}"
    else:
        response += f"*Total:* RD${float(amount_total)}"
    
    return response


async def cart_list_message(wa_id: str, user_id: int, name, description, message_id):
    try:
        cart_str = return_cart_items(user_id)
        
        await whatsapp_service.send_message(wa_id, cart_str, message_id)
    except Exception as e:
        print(e)
        return {
            "status": "error",
            "message": "Upps, ha ocurrido un error, por favor intenta nuevamente",
            "error": str(e)
        }
    
    return {
        "status": "success",
        "message": "Listo, hemos enviado la lista de productos"
    }