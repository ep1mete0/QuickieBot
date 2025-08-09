import re
from whatsapp_service import whatsapp_service
from messages.location_list import location_list_message
from messages.image_message import image_message
from endpoint import get_user_profile, get_user_locations

options = [
    {
        "type": "reply",
        "reply": {
            "id": "continue_to_payment",
            "title": "Pagar 💳🔥"
        }
    },
    {
        "type": "reply",
        "reply": {
            "id": "add_new_location",
            "title": "Nueva dirección 📍"
        }
    },
    {
        "type": "reply",
        "reply": {
            "id": "change_location",
            "title": "Cambiar ubicación 🔄"
        }
    }
]

async def send_carrit_quickie(wa_id: str, content: str):
    try:
        user = get_user_profile(wa_id)
        locations = get_user_locations(user["id"], json_format=True)
            
        if len(locations) == 0:
            await whatsapp_service.send_interactive_buttons(wa_id, content, options[1:2])
        else:
            await whatsapp_service.send_cta_url(
                to=wa_id,
                body_text=content,
                button_label="Pagar",
                button_url="https://quickie.com.do/checkout.php",
                header_type="text"
            )
        
        return {"success": True}
    except Exception as e:
        return e

async def text_message(wa_id: str, content: str, message_id: str = None):
    try:
        if re.search(r"bienvenido al corillo", content.lower()):
            await whatsapp_service.send_cta_url(
                to=wa_id,
                body_text=content,
                button_label="Descargar App Android",
                button_url="https://play.google.com/store/apps/details?id=com.quickstoreandroid",
                header_type="text"
            )
        elif re.search(r"impuesto:", content.lower()):
            await send_carrit_quickie(wa_id, content)
        elif re.search(r"total:", content.lower()):
            await send_carrit_quickie(wa_id, content)
        elif re.search(r"carrito:", content.lower()):
            await send_carrit_quickie(wa_id, content)
        elif re.search(r"cerramos el pedido", content.lower()):
            await send_carrit_quickie(wa_id, content)
        elif re.search(r"👉", content.lower()):
            await send_carrit_quickie(wa_id, content)
        elif re.search(r"termina tu compra", content.lower()):
            await send_carrit_quickie(wa_id, content)
        elif re.search(r"pa' llevarte eso al tiro, mándame la ubicación desde whatsApp mismo", content.lower()):
            await whatsapp_service.send_location_request(wa_id, content)
        elif re.search(r"No tienes ubicaciones guardadas, mi rey", content.lower()) or re.search(r"quieres agregar una ahora", content.lower()):
            await whatsapp_service.send_interactive_buttons(wa_id, content, options[1:2])
        elif re.search(r"a cuál de tus direcciones quieres que te llegue el corito hoy?", content.lower()):
            user = get_user_profile(wa_id)
            locations = get_user_locations(user["id"], json_format=True)
            
            if len(locations) == 0:
                await whatsapp_service.send_location_request(wa_id, content)
            else:
                await location_list_message(wa_id, locations)

        elif re.search(r"te gustaría agregar una nueva ubicación", content.lower()):
            await whatsapp_service.send_interactive_buttons(wa_id, content, options[1:2])
        else:
            await whatsapp_service.send_message(to=wa_id, body=content, message_id=message_id)
        
        return True
    except Exception as e:
        print("Error Text Message:", e)
        return False