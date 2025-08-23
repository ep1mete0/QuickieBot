import json
import asyncio
from messages.handle_message_type import handle_message_type
from endpoint import (
    check_user_registered,
    add_address,
    get_user_locations,
    set_default_address
)
from agent import agent
from whatsapp_service import whatsapp_service
from langchain_core.messages import HumanMessage, AIMessage
from messages.signup_complete import signup_complete
from messages.background import background
from messages.resume import show_resume

async def handle_message(wa_id: str, message: dict):
    try:
        message_id = message.get("id", None)
        message_type = message.get("type", None)
        
        loop = asyncio.get_event_loop()
        user = await loop.run_in_executor(None, check_user_registered, wa_id)
        
        # User No exist
        if user is None:
            # UI
            await whatsapp_service.mark_as_read(message_id=message_id)
            await whatsapp_service.send_typing_indicator(message_id=message_id)

            # Message
            await signup_complete(wa_id=wa_id)

            # Database & Socket
            if message_type == "text":
                await background(wa_id, [
                    HumanMessage(content=message.get("text", {}).get("body", ""))
                ])

            return {
                "status": "ok"
            }
        
        # User Disabled
        if user.get("enabled") is False:
            # UI
            await whatsapp_service.mark_as_read(message_id=message_id)
            await whatsapp_service.send_typing_indicator(message_id=message_id)

            # Database & Socket
            await background(wa_id, [
                HumanMessage(content=message.get("text", {}).get("body", ""))
            ])

            return {
                "status": "ok"
            }

        if message_type in {"text", "audio", "reaction"}:
            # UI
            await whatsapp_service.mark_as_read(message_id=message_id)
            await whatsapp_service.send_typing_indicator(message_id=message_id)
            
            # Process Message
            message_text = await handle_message_type(message)
            
            # AI
            ai_messages = await agent(wa_id, user.get("id"), user.get("name"), message_text)
            
            # Send Response AI
            await whatsapp_service.send_message(
                to=wa_id,
                body=ai_messages[1].content,
                message_id=message_id
            )

            # Database & Socket
            await background(wa_id, [
                HumanMessage(content=ai_messages[0].content),
                AIMessage(content=ai_messages[1].content)
            ])

        elif message_type == "location":
            # UI
            await whatsapp_service.mark_as_read(message_id=message_id)
            await whatsapp_service.send_typing_indicator(message_id=message_id)
            
            # Process Message
            location = message.get("location", {})
            address = location.get("address", "Pendiente")
            latitude = location.get("latitude", None)
            longitude = location.get("longitude", None)
            name = location.get("name", "Nueva dirección")

            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, add_address, user.get("id"), name, address, latitude, longitude)

            # Send Template COmplete Location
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

            # Database & Socket
            await background(wa_id, [
                HumanMessage(content=name + " " + address)
            ])


        elif message_type == "interactive" and message.get("interactive", {}).get("type", "") == "button_reply":
            # UI
            await whatsapp_service.mark_as_read(message_id=message_id)
            await whatsapp_service.send_typing_indicator(message_id=message_id)
            
            # Process Message
            interactive_message = message.get("interactive", {})
            button_reply = interactive_message.get("button_reply", {})
            button_id = button_reply.get("id", "")
            
            if button_id == "confirm_payment":
                try:
                    await whatsapp_service.send_cta_url(
                        to=wa_id,
                        body_text="Haz clic aquí y resuelve de una vez 💵👇",
                        button_label="Pagar ahora",
                        button_url="https://quickie.com.do/checkout.php",
                        header_type="text"
                    )
                except Exception as e:
                    print("[Error confirm_payment]", e)

            elif button_id == "add_new_location":
                try:
                    # Send Location Request Message
                    await whatsapp_service.send_location_request(
                        to=wa_id,
                        body_text="📍 Mándame la ubicación",
                    )
                except Exception as e:
                    print("[Error add_new_location]:", e)
            
            elif button_id == "change_location":
                try:
                    locations = get_user_locations(user.get("id"), json_format=True)

                    sections = [
                        {
                        "title": "Ubicaciones de entrega",
                        "rows": [
                        {
                            "id": str(location["id"]),
                            "title": location["label"][:24],
                            "description": location["address_line"][:72] if location["address_line"] else "Sin detalles"
                        } for location in locations[:9]
                    ]}]

                    # Send Change Location Message
                    await whatsapp_service.send_interactive_list(
                        to=wa_id,
                        header_text="📦 Cambiar dirección",
                        body_text="Selecciona una de tus direcciones guardadas.",
                        footer_text="Toca 'Escoger' para continuar 🚀",
                        button_text="Escoger",
                        sections=sections
                    )
                except Exception as e:
                    print("[Error change_location]:", e)
            
            # Database & Socket
            await background(wa_id, [
                HumanMessage(content=button_id)
            ])


        elif message_type == "interactive" and message.get("interactive", {}).get("type", "") == "nfm_reply":
            # UI
            await whatsapp_service.mark_as_read(message_id=message_id)
            await whatsapp_service.send_typing_indicator(message_id=message_id)
                
            try:
                # Process Message 
                interactive_message = message.get("interactive", {})
                nfm_reply = interactive_message.get("nfm_reply", {})
                response = nfm_reply.get("response_json", {})
                response = json.loads(response)
        
                print("*"*20)
                print("[FLOW]:", response)
                print("*"*20)
                
            except Exception as e:
                print("[Error nfm_reply]:", e)
            

        elif message_type == "interactive" and message.get("interactive", {}).get("type", "") == "list_reply":
            # UI
            await whatsapp_service.mark_as_read(message_id=message_id)
            await whatsapp_service.send_typing_indicator(message_id=message_id)

            # Process Message
            interactive_message = message.get("interactive", {})
            list_reply = interactive_message.get("list_reply", {})
            id = list_reply.get("id", None)
            
            # Set Default Location By ID
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, set_default_address, user.get("id"), id)

            # Save Message
            await background(wa_id, [
                HumanMessage(content=button_id)
            ])

            # Show Resume Message
            await show_resume(user_id=user.get("id"), wa_id=wa_id)


        return {
            "status": "ok"
        }
    except Exception as e:
        print("[Error HandleMessage]:", e)
        return {
            "status": "error"
        }