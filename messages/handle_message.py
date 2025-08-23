import re
import json
import asyncio
from messages.handle_message_type import handle_message_type
from endpoint import (
    check_user_registered,
    add_address,
    get_user_locations,
    update_house_address,
    update_apartment_address,
    set_default_address,
    register_user
)
from agent import agent
from whatsapp_service import whatsapp_service
from langchain_core.messages import HumanMessage, AIMessage
from messages.signup_complete import signup_complete
from messages.background import background
from messages.resume import show_resume
from scrapping import register_simple_user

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

            if message_type != "interactive":
                # Message
                await signup_complete(wa_id=wa_id)
                
                # Database & Socket
                await background(wa_id, [
                    HumanMessage(content=message.get("text", {}).get("body", ""))
                ])

                return {
                    "status": "ok"
                }

                
            
        
        # User Disabled
        if user and user.get("enabled") is False:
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


            #Unregistered products            
            frases_activadoras = [
                "no tenemos", "no lo tenemos", "no me salió", "no me sale",
                "no vendemos", "no tengo", "no me aparece"
            ]

            if any(re.search(frase, ai_messages[1].content.lower()) for frase in frases_activadoras):
                asyncio.create_task(register_simple_user(
                    producto=re.sub(r'[^\x00-\x7F]+', '', message_text[:80]),
                    usuario=user.get("name", ""),
                    telefono=wa_id
                ))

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
        

                # Locations Form
                type_location = response.get("type_location", None)
                
                if type_location == "house" or type_location == "business":
                    tag_location = response.get("tag_location", "Nueva dirección")
                    house_number = response.get("house_number", None)
                    house_references = response.get("house_references", None)
                    
                    update_house_address(
                        user.get("id"),
                        tag_location,
                        type_location,
                        house_number,
                        house_references
                    )
  
                    await show_resume(user_id=user.get("id"), wa_id=wa_id)

                elif type_location == "apartment":
                    tag_location = response.get("tag_location", None)
                    apartment_name = response.get("apartment_name", None)
                    apartment_number = response.get("apartment_number", None)
                    apartment_references = response.get("apartment_references", None)
                    
                    update_apartment_address(
                        user.get("id"),
                        tag_location,
                        type_location,
                        apartment_name,
                        apartment_number,
                        apartment_references
                    )
                    
                    await show_resume(user_id=user.get("id"), wa_id=wa_id)

                # Feedback Form
                feedback = response.get("improvement_feedback", None)        

                if feedback:
                    try:
                        print("[Feedback]:", feedback)
                        await whatsapp_service.send_message(wa_id, "Tu opinión no es solo un número, es una guía para seguir cocinando experiencias de otro nivel. 🍽️🔥 Si te gustó, genial. Si no tanto, estamos aquí para mejorar. ¡Vamos con toda!", message_id)
                    except Exception as e:
                        print("[Error improvement_feedback]:", e)

                # Register Form
                name = response.get("name", None)

                if name:
                    email = response.get("email", "")
                    password = response.get("password", "")
                    date_of_birth = response.get("date_of_birth", "")
                    preferences = response.get("preferences", [])

                    register_user(name, email, password, wa_id, date_of_birth, preferences)
                    
                    await whatsapp_service.send_message(
                        to=wa_id,
                        body="¡Bienvenido al corillo, mi rey! 🎉 Ya estás dentro.\n\n👉 Descarga la app y llévate el sazón pa' donde vayas.\n\n*Android:* https://play.google.com/store/apps/details?id=com.quickstoreandroid\n\n*iOS:* https://apps.apple.com/do/app/quickie/id1610885692",
                        message_id=message_id
                    )
                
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