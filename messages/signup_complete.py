from whatsapp_service import whatsapp_service

async def signup_complete(wa_id: str, message_id: str):
    try:
        await whatsapp_service.send_template({
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": wa_id,
            "type": "template",
            "template": {
                "name": "signup_v21",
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
                                    "flow_token": "",
                                    "flow_action_data": {
                                        "id": "1240879434076791",
                                        "name": "signup_v21",
                                        "phone": wa_id
                                    }
                                }
                            }
                        ]
                    }
                ]
            }
        })
                
        return {"message": "Signup template sent"}
    except Exception as e:
        print("Error sending signup complete", e)
        return {"message": "An ocurred error!"}