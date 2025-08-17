from endpoint import get_cart_items as get_cart_items_endpoint, get_user_locations as get_user_locations_endpoint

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

        return {
            "text": response,
            "locations": locations,
            "items": cart
        }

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
    
    return {
        "text": response,
        "locations": locations,
        "items": cart
    }
