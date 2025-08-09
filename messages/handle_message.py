import re
import json
import asyncio
from whatsapp_service import whatsapp_service
from langchain_core.messages import HumanMessage, AIMessage
from endpoint import (
    check_user_registered,
    get_user_messages,
    get_user_locations,
    save_message_to_db,
    add_address,
    set_default_address
)
from messages.handle_message_type import handle_message_type
from messages.text_message import text_message
from messages.location_request_message import location_request_message
from messages.location_list import location_list_message
from messages.complete_address_message import complete_address_message
from messages.nfm_reply_message import nfm_reply_message
from messages.signup_complete import signup_complete
from messages.cart_list import return_cart_items
from agent import agent
from connection_manager import connection_manager
from scrapping import register_simple_user

# Save list messages
async def save_list_messages(wa_id: str, ai_messages: list):
    for ai_message in ai_messages:
        try:
            if ai_message.type == "human":
                loop = asyncio.get_event_loop()
                new_message = await loop.run_in_executor(None, save_message_to_db, (wa_id, None, ai_message.content, False, None, None, None, None))
                
                await connection_manager.send_message_to_all_users({
                    "type": "message",
                    **new_message,
                    "created_at": str(new_message["created_at"])
                })

            elif ai_message.type == "ai":
                loop = asyncio.get_event_loop()
                new_message = await loop.run_in_executor(None, save_message_to_db, (wa_id, wa_id, ai_message.content, True, None, None, None, json.dumps(ai_message.tool_calls)))

                await connection_manager.send_message_to_all_users({
                    "type": "message",
                    **new_message,
                    "created_at": str(new_message["created_at"])
                })
                        
            else:
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, save_message_to_db, (wa_id, wa_id, ai_message.content, True, ai_message.name, ai_message.tool_call_id, json.dumps(ai_message.args), None))

        except Exception as e:
            print("Error on message:", e)
    

async def handle_message(wa_id: str, message: dict):
    try:        
        message_id = message.get("id", None)
        message_type = message.get("type", None)
        
        loop = asyncio.get_event_loop()
        user = await loop.run_in_executor(None, check_user_registered, wa_id)

        # User No Exist
        if not user:
            await signup_complete(wa_id, message_id)
            return {"status": "ok"}

        user_id = user.get("id", None)
        user_name = user.get("name", None)


        # Chatbot Disabled
        if user.get("enabled") is False:
            message_text = await handle_message_type(message)

            await save_list_messages(wa_id, [
                HumanMessage(content=message_text)
            ])
            
            return {"status": "ok"}


        if message_type in {"text", "audio", "reaction"}:
            loop = asyncio.get_event_loop()
            user_messages = await loop.run_in_executor(None, get_user_messages, wa_id)
        
            message_text = await handle_message_type(message)

            #Read
            await whatsapp_service.mark_as_read(message["id"])


            #LLM
            ai_messages = await agent(user_id, user_name, wa_id, user_messages, message_text)
            
            
            #Indicator
            await whatsapp_service.send_typing_indicator(message["id"])
            
            #Wpp
            await text_message(wa_id, ai_messages[-1].content, message_id)

            #Save
            await save_list_messages(wa_id, ai_messages)

            #Unregistered products
            frases_activadoras = [
                "no tenemos", "no lo tenemos", "no me salió", "no me sale",
                "no vendemos", "no tengo", "no me aparece"
            ]

            if any(re.search(frase, ai_messages[-1].content.lower()) for frase in frases_activadoras):
                asyncio.create_task(register_simple_user(
                    producto=re.sub(r'[^\x00-\x7F]+', '', message_text[:80]),
                    usuario=user_name,
                    telefono=wa_id
                ))
                
        #Handle Button Message
        elif message_type == "interactive" and message.get("interactive", {}).get("type", "") == "button_reply":
            interactive_message = message.get("interactive", {})
            button_reply = interactive_message.get("button_reply", {})
            button_id = button_reply.get("id", "")
            button_title = button_reply.get("title", "")

            if button_id == "continue_to_payment" or button_id == "change_location":
                loop = asyncio.get_event_loop()
                locations = await loop.run_in_executor(None, get_user_locations, user_id, True)
                
                if len(locations) == 0:
                    # Save Messages
                    await save_list_messages(wa_id, [
                        HumanMessage(content=button_title),
                        AIMessage(content="No tienes ubicaciones guardadas, mi rey 📍. ¿Quieres agregar una ahora?")
                    ])

                    # Send Message  
                    await text_message(wa_id, "No tienes ubicaciones guardadas, mi rey 📍. ¿Quieres agregar una ahora?", message_id)
                else:
                    # Save Messages
                    await save_list_messages(wa_id, [
                        HumanMessage(content=button_title),
                        AIMessage(content="¿A cuál de tus direcciones quieres que te llegue el corito hoy? 🔥")
                    ])

                    # Send Message
                    await location_list_message(wa_id, locations)

            elif button_id == "add_new_location":
                # Save Message
                await save_list_messages(wa_id, [
                    HumanMessage(content=button_title),
                    AIMessage(content="Tírame tu ubicación pa' mandártelo sin perder tiempo 📍😉")
                ])
                
                # Send Message
                await location_request_message(wa_id, "Tírame tu ubicación pa' mandártelo sin perder tiempo 📍😉")

        #Handle Location Message
        elif message_type == "location":
            location = message.get("location", {})
            address = location.get("address", "Pendiente")
            latitude = location.get("latitude", None)
            longitude = location.get("longitude", None)
            name = location.get("name", "Nueva dirección")
            
            # 1. Save Location
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, add_address, user_id, name, address, latitude, longitude)

            # 2. Save Messages
            await save_list_messages(wa_id, [
                HumanMessage(content="Ubicación compartida: " + name + " " + address),
                AIMessage(content="*¡Ubicación recibida!* Ahora danos un par de pistas para evitar jugar escondidas 😉.")
            ])

            # 3. Complete Locations
            await complete_address_message(wa_id)

        #Forms Message
        elif message_type == "interactive" and message.get("interactive", {}).get("type", "") == "nfm_reply":
            interactive_message = message.get("interactive", {})
            nfm_reply = interactive_message.get("nfm_reply", {})
            response_json = nfm_reply.get("response_json", {})
            response_json = json.loads(response_json)
            print("response_json", response_json)
            nfm_response = await nfm_reply_message(wa_id, response_json, user_id)

            if nfm_response.get("type_location", "") == "house" or nfm_response.get("type_location", "") == "business" or nfm_response.get("type_location") == "apartment":
                loop = asyncio.get_event_loop()
                cart_str = await loop.run_in_executor(None, return_cart_items, user_id, f"¡Ubicación *{nfm_response['label']}* guardada con éxito, mi rey! 🏡 \n\n")
                
                # Save Messages
                await save_list_messages(wa_id, [
                    HumanMessage(content=f"He completado los detalles de la dirección *{nfm_response['label']}*"),
                    AIMessage(content=f"¡Ubicación *{nfm_response['label']}* guardada con éxito, mi rey! 🏡")
                ])
                
                # Send Message
                await whatsapp_service.send_cta_url(
                    to=wa_id,
                    body_text=cart_str,
                    button_label="Comprar ya",
                    button_url="https://quickie.com.do/checkout.php",
                    header_type="text"
                )
            
            elif nfm_response.get("improvement_feedback", None):
                await save_list_messages(wa_id, [
                    HumanMessage(content=f"Calificación: {nfm_response.get("improvement_feedback", "")}"),
                    AIMessage(content="Tu opinión no es solo un número, es una guía para seguir cocinando experiencias de otro nivel. 🍽️🔥 Si te gustó, genial. Si no tanto, estamos aquí para mejorar. ¡Vamos con toda!")
                ])

                # Send Message
                await text_message(wa_id, "Tu opinión no es solo un número, es una guía para seguir cocinando experiencias de otro nivel. 🍽️🔥 Si te gustó, genial. Si no tanto, estamos aquí para mejorar. ¡Vamos con toda!", message_id)

            else:
                # Save Messages
                await save_list_messages(wa_id, [
                    HumanMessage(content="He completado el registro en la plataforma de *Quickie.com.do* con éxito!"),
                    AIMessage(content="¡Bienvenido al corillo, mi rey! 🎉 Ya estás dentro. Ponte cómodo que lo que viene está sabrosón.\n\n¿Quieres la experiencia nivel leyenda?\n👉 Descarga la app en Android y llévate el sazón pa' donde vayas.\n(Descargar App Android)[https://play.google.com/store/apps/details?id=com.quickstoreandroid]")
                ])

                # Send Message
                await text_message(wa_id, "¡Bienvenido al corillo, mi rey! 🎉 Ya estás dentro. Ponte cómodo que lo que viene está sabrosón.\n\n¿Quieres la experiencia nivel leyenda?\n👉 Descarga la app en Android y llévate el sazón pa' donde vayas.", message_id)

        #List Reply Messages
        elif message_type == "interactive" and message.get("interactive", {}).get("type", "") == "list_reply":
            interactive_message = message.get("interactive", {})
            list_reply = interactive_message.get("list_reply", {})
            id = list_reply.get("id", None)
            title = list_reply.get("title", None)
            description = list_reply.get("description", None)

            if id is not None:
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, set_default_address, user_id, id)
            

            loop = asyncio.get_event_loop()
            cart_str = await loop.run_in_executor(None, return_cart_items, user_id, f"Ubicación actualizada con éxito, mi rey 👑. Ya sabemos que ahora el flow se entrega en *{title}* 🗺️.\n\n")

            # Save Messages
            await save_list_messages(wa_id, [
                HumanMessage(content="Ubicación seleccionada: " + title + " " + description),
                AIMessage(content=f"Ubicación actualizada con éxito, mi rey 👑. Ya sabemos que ahora el flow se entrega en *{title}* 🗺️.")
            ])
            
            # Send Message
            await whatsapp_service.send_cta_url(
                to=wa_id,
                body_text=cart_str,
                button_label="Pagar",
                button_url="https://quickie.com.do/checkout.php",
                header_type="text"
            )


        return {"status": "ok"}
    except Exception as e:
        print("Error Handle Message:", e)
        return {"status": "error"}