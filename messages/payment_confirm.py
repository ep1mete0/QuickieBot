from whatsapp_service import whatsapp_service

async def payment_confirm(wa_id: str):
    try:
        await whatsapp_service.send_message(wa_id, "Completa el pago en el siguiente enlace: https://quickie.com.do/checkout.php")
    except Exception as e:
        print(e)
        return {
            "status": "error",
            "message": "Upps, ha ocurrido un error, por favor intenta nuevamente",
            "error": str(e)
        }
    
    return {
        "status": "success",
        "message": "Listo, hemos enviado el mensaje de pago completado"
    }