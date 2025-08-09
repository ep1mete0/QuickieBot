from whatsapp_service import whatsapp_service

async def location_list_message(wa_id: str, locations: list):
    try:
        sections = [
            {
            "title": "Ubicaciones de entrega",
            "rows": [{"id": str(location["id"]), "title": location["label"][:24], "description": location["address_line"][:72] if location["address_line"] else location["address_details"][:72]} for location in locations]
            }
        ]
    
        if len(sections[0]["rows"]) == 0:
            return {
                "status": "error",
                "message": "Upps, no tienes ninguna dirección de entrega, por favor añade una"
            }

        await whatsapp_service.send_interactive_list(
            to=wa_id,
            header_text="¿A qué dirección quieres el corito hoy? 🔥",
            body_text="Selecciona una opción",
            footer_text="Haz clic en 'Escoger' pa' continuar",
            button_text="Escoger 📍",
            sections=sections
        )

        return {
            "status": "success",
            "message": "Listo, hemos enviado la lista de ubicaciones de entrega"
        }
    except Exception as e:
        print("ERROR LOCATION LIST", e)
        return {
            "status": "error",
            "message": "Upps, ha ocurrido un error, por favor intenta nuevamente",
            "error": str(e)
        }