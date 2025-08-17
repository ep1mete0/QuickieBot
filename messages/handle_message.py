import json
import asyncio
from endpoint import (
    check_user_registered,
    get_user_locations,
    add_address,
    set_default_address,
    update_apartment_address,
    update_house_address,
    register_user
)
from langchain_core.messages import HumanMessage, AIMessage
from messages.handle_message_type import handle_message_type
from messages.cart_list import return_cart_items
from messages.background import background
from agent import agent
from utilities import buttons
from whatsapp_service import whatsapp_service

async def handle_message(wa_id: str, message: dict):
    try:
        loop = asyncio.get_event_loop()
        user = await loop.run_in_executor(None, check_user_registered, wa_id)

        # Chatbot Disabled
        if user.get("enabled") is False:
            message_text = await handle_message_type(message)
            await background(wa_id, ai_messages=[])
            return
        
        message_id = message.get("id", None)
        message_type = message.get("type", None)

        if message_type in {"text", "audio", "reaction"}:
            # Message Text
            message_text = await handle_message_type(message)

            await whatsapp_service.mark_as_read(message["id"])
            await whatsapp_service.send_typing_indicator(message["id"])

            #LLM
            ai_messages = await agent(wa_id, user.get("id"), user.get("name"), message_text)

            await whatsapp_service.send_message(
                to=wa_id,
                body=ai_messages[1].content,
                message_id=message_id
            )

            # Save Messages
            await background(wa_id, [
                HumanMessage(content=ai_messages[0].content),
                AIMessage(content=ai_messages[1].content)
            ])

        elif message_type == "location":
            location = message.get("location", {})
            address = location.get("address", "Pendiente")
            latitude = location.get("latitude", None)
            longitude = location.get("longitude", None)
            name = location.get("name", "Nueva dirección")

            await whatsapp_service.mark_as_read(message_id)
            await whatsapp_service.send_typing_indicator(message_id=message_id)

            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, add_address, user.get("id"), name, address, latitude, longitude)


            await background(wa_id, [
                HumanMessage(content=name + " " + address)
            ])

            await whatsapp_service.send_template({
                "messaging_product": "whatsapp",
                "recipient_type": "individual",
                "to": wa_id,
                "type": "template",
                "template": {
                    "name": "complete_address_production",
                    "language": {
                        "code": "en"
                    },
                    "components": [
                        {
                            "type": "button",
                            "sub_type": "flow",
                            "index": "0",
                            "parameters": [
                                {
                                    "type": "action",
                                    "action": {
                                        "flow_token": "token_1234567890",
                                        "flow_action_data": {
                                            "id": "1264305595402837",
                                        }
                                    }
                                }
                            ]
                        }
                    ]
                }
            })

        elif message_type == "interactive" and message.get("interactive", {}).get("type", "") == "button_reply":
            interactive_message = message.get("interactive", {})
            button_reply = interactive_message.get("button_reply", {})
            button_id = button_reply.get("id", "")
            
            await whatsapp_service.mark_as_read(message_id)
            await whatsapp_service.send_typing_indicator(message_id=message_id)
            
            if button_id == "confirm_payment":
                await whatsapp_service.send_cta_url(
                    to=wa_id,
                    body_text="Haz clic aquí y resuelve de una vez 💵👇",
                    button_label="Pagar ahora",
                    button_url="https://quickie.com.do/checkout.php",
                    header_type="text"
                )
            
            elif button_id == "add_new_location":
                await whatsapp_service.send_location_request(
                    to=wa_id,
                    body_text="📍 Mándame la ubicación",
                )
            
            elif button_id == "change_location":
                locations = get_user_locations(user.get("id"), json_format=True)

                sections = [
                    {
                    "title": "Ubicaciones de entrega",
                    "rows": [{"id": str(location["id"]), "title": location["label"][:24], "description": location["address_line"][:72] if location["address_line"] else location["address_details"][:72]} for location in locations]
                    }
                ]

                await whatsapp_service.send_interactive_list(
                    to=wa_id,
                    header_text="📦 Cambiar dirección",
                    body_text="Selecciona una de tus direcciones guardadas.",
                    footer_text="Toca 'Escoger' para continuar 🚀",
                    button_text="Escoger",
                    sections=sections
                )

        elif message_type == "interactive" and message.get("interactive", {}).get("type", "") == "nfm_reply":
            interactive_message = message.get("interactive", {})
            nfm_reply = interactive_message.get("nfm_reply", {})
            response = nfm_reply.get("response_json", {})
            response = json.loads(response)

            await whatsapp_service.mark_as_read(message["id"])
            await whatsapp_service.send_typing_indicator(message["id"])

            type_location = response.get("type_location", None)



            if type_location == "house" or type_location == "business":
                tag_location = response.get("tag_location", "Nueva dirección")
                house_number = response.get("house_number", None)
                house_references = response.get("house_references", None)
                
                response_address = update_house_address(
                    user.get("id"),
                    tag_location,
                    type_location,
                    house_number,
                    house_references
                )
                print("response_address:", response_address)

            elif type_location == "apartment":
                tag_location = response.get("tag_location", None)
                apartment_name = response.get("apartment_name", None)
                apartment_number = response.get("apartment_number", None)
                apartment_references = response.get("apartment_references", None)
                
                response_address = update_apartment_address(
                    user.get("id"),
                    tag_location,
                    type_location,
                    apartment_name,
                    apartment_number,
                    apartment_references
                )
                print("response_address:", response_address)
            
            elif response.get("improvement_feedback", None):
                print("Response FeedBack:", response)
                await whatsapp_service.send_message(wa_id, "Tu opinión no es solo un número, es una guía para seguir cocinando experiencias de otro nivel. 🍽️🔥 Si te gustó, genial. Si no tanto, estamos aquí para mejorar. ¡Vamos con toda!", message_id)

            else:
                name = response.get("name", "")
                email = response.get("email", "")
                password = response.get("password", "")
                date_of_birth = response.get("date_of_birth", "")
                preferences = response.get("preferences", [])

                response_user = register_user(name, email, password, wa_id, date_of_birth, preferences)
                print("response_user:", response_user)


        #List Reply Messages
        elif message_type == "interactive" and message.get("interactive", {}).get("type", "") == "list_reply":
            interactive_message = message.get("interactive", {})
            list_reply = interactive_message.get("list_reply", {})
            id = list_reply.get("id", None)

            await whatsapp_service.mark_as_read(message["id"])
            await whatsapp_service.send_typing_indicator(message["id"])


            if id is not None:
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, set_default_address, user.get("id"), id)
            
            response_cart = return_cart_items(user_id=user.get("id"))

            if len(response_cart.get("items")) == 0:
                return response_cart.get("text")

            await whatsapp_service.send_interactive_buttons(
                to=wa_id,
                body_text=response_cart.get("text"),
                buttons=[buttons[1]] if len(response_cart.get("locations")) == 0 else buttons
            )

    except Exception as e:
        print("Error in handle_message:", e)