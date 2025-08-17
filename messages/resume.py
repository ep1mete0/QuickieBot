from utilities import buttons
from messages.cart_list import return_cart_items
from whatsapp_service import whatsapp_service

async def show_resume(user_id: int, wa_id: str):
    try:
        response_cart = return_cart_items(user_id=user_id)

        if len(response_cart.get("items")) == 0:
            return response_cart.get("text")

        await whatsapp_service.send_interactive_buttons(
            to=wa_id,
            body_text=response_cart.get("text"),
            buttons=[buttons[1]] if len(response_cart.get("locations")) == 0 else buttons
        )

        return response_cart.get("text")
    except Exception as e:
        print("Error show resume:", e)
        return "Ha ocurrido un error."