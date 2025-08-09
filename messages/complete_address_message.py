from whatsapp_service import whatsapp_service

async def complete_address_message(wa_id: str):
    try:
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
    except Exception as e:
        print(e)
        return {
            "status": "error",
            "message": "Upps, ha ocurrido un error, por favor intenta nuevamente",
            "error": str(e)
        }

    return {
        "status": "success",
        "message": "Listo, hemos enviado el mensaje de completación de dirección"
    }