from whatsapp_service import whatsapp_service

async def location_request_message(wa_id: str, llm_response_str: str):
    try:
        await whatsapp_service.send_location_request(wa_id, llm_response_str)
    except Exception as e:
        print(e)
        return {
            "status": "error",
            "message": "Upps, ha ocurrido un error, por favor intenta nuevamente",
            "error": str(e)
        }
    
    return {
        "status": "success",
        "message": "Listo, hemos enviado la solicitud de ubicación"
    }