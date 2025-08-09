import asyncio
import os
import json
import uuid
import base64
from fastapi import APIRouter, Request, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from db import get_db_connection
from whatsapp_service import whatsapp_service


# Router
router = APIRouter(prefix="/api/chatbot", tags=["Chatbot"])

def get_chatbot_status():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT name, phone, chatbot_enabled as enabled FROM users  WHERE phone IS NOT NULL")
        clients = cursor.fetchall()
        cursor.close()
        conn.close()
        return [
            {
                "name": client.get("name"),
                "phone": client.get("phone"),
                "enabled": bool(client.get("enabled"))
            } for client in clients
        ]
    except Exception as e:
        print("Error save campagin:", e)
        return []

# CONFIG AGENT
@router.post("/get")
async def get_chatbot():
    with open("system_prompt.txt", "r", encoding="utf-8") as file:
        system_prompt = file.read()

    clients = get_chatbot_status()

    try:
        return {
            "system_prompt": system_prompt,
            "clients": clients
        }
    except Exception as e:
        print("Error Config:", e)
        return {
            "system_prompt": "",
            "clients": []
        }
    

def update_status(new_phones: list[str]):
    try:
        placeholders = ','.join(['%s'] * len(new_phones))
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(f"UPDATE users SET chatbot_enabled = 0 WHERE phone NOT IN ({placeholders})", new_phones)
        cursor.execute(f"UPDATE users SET chatbot_enabled = 1 WHERE phone IN ({placeholders})", new_phones)
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print("Error", e)
        return False  

# Update chatbot config
@router.post("/update")
async def update_chatbot(request: Request):
    try:
        data = await request.json()
        new_prompt = data.get("system_prompt")
        new_phones = data.get("phones")

        if new_prompt is None:
            return {"status": "error", "message": "No se recibió system_prompt"}
        
        try:
            with open("system_prompt.txt", "w", encoding="utf-8") as file:
                file.write(new_prompt)

        except Exception as e:
            return {"status": "error", "message": f"No se pudo guardar el prompt: {str(e)}"}
        
        update_status(new_phones=new_phones)

        # clients = get_chatbot_status()

        return {
            "status": "ok",
            "message": "system_prompt actualizado correctamente",
            "system_prompt": new_prompt,
            "clients": []
        }
    except Exception as e:
        print(e)
        return {"status": "error", "message": str(e)}
    
# Get chatbot user
@router.post("/get_user")
def get_chatbot_user():
    try:
        return {
            "status": "ok",
            "message": "Chatbot usuario obtenido correctamente",
            "data": {}
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


# Enable chatbot user
@router.post("/enable_user")
def enable_chatbot_user(wa_id: str):
    try:

        return {
            "status": "ok",
            "message": "Chatbot activado correctamente",
            "data": {}
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

# Disable chatbot user
@router.post("/disable_user")
def disable_chatbot_user(wa_id: str):
    try:

        return {
            "status": "ok",
            "message": "Chatbot desactivado correctamente",
            "data": {}
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}
    
# CAMPAIGNS
@router.get("/campaign-users")
async def campaign_users():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT id, name, phone FROM users WHERE phone IS NOT NULL")
        result = cursor.fetchall()

        cursor.close()
        conn.close()

        return result
    except Exception as e:
        print("Error:", e)
        return []

async def send_whatsapp_promotion_message(phone: str, image: str, message: str, button: str):
    """Envía un mensaje de WhatsApp"""
    try:
        print("image", len(image))
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": phone,
            "type": "template",
            "template": {
                "name": "campaign_main",
                "language": {"policy": "deterministic", "code": "es"},
                "components": [
                    {
                        "type": "header",
                        "parameters": [{"type": "image", "image": {"link": image}}]
                    },
                    {
                        "type": "body", 
                        "parameters": [{"type": "text", "text": message}]
                    },
                    {
                        "type": "button",
                        "sub_type": "url",
                        "index": "0",
                        "parameters": [
                            {
                            "type": "text",
                            "text": button
                            }
                        ]                        
                    }
                ]
            }
        }
        
        # Tu servicio de WhatsApp aquí
        await whatsapp_service.send_template(payload)
        
        return True
    except Exception as e:
        print("Error", e)
        return False
    
async def send_survey_message(phone: str):
    """Envía un mensaje de WhatsApp"""
    try:
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": phone,
            "type": "template",
            "template": {
                "name": "survey",
                "language": {
                    "code": "es"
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
                                        "id": "1100325498663750",
                                    }
                                }
                            }
                        ]
                    }
                ]
            }
        }
        
        # print("payload", payload)
        
        # Tu servicio de WhatsApp aquí
        await whatsapp_service.send_template(payload)
        
        return True
    except Exception as e:
        return False


async def batch_messages(phones: list, image: str, message: str, campaign_type: str, button: str):
    """
    Enviar en lotes de 5 con pausa
    """
    # Enviar lote
    for phone in phones:
        if campaign_type == "promotion":
            await send_whatsapp_promotion_message(phone, image, message, button)
        else:
            await send_survey_message(phone)
        
        await asyncio.sleep(1)

    return True
        
        
def save_campaign(name: str, phones: list):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO campaigns (name, phones) VALUES (%s, %s)", (name, json.dumps(phones)))
        conn.commit()
        cursor.close()
        conn.close()   
        return True
    except Exception as e:
        print("Error save campagin:", e)
        return False

@router.post("/campaign")
async def campaign_users(request: Request, background_tasks: BackgroundTasks):
    """Envía campaña completa"""

    try:
        data = await request.json()
        name = data.get("name")
        message = data.get("message")
        image = data.get("image")
        button = data.get("button")
        campaign_type = data.get("campaign_type")
        phones = data.get("phones")
        
        save_campaign(name, phones)

        background_tasks.add_task(
            batch_messages,
            phones=phones,
            image=image,
            message=message,
            campaign_type=campaign_type,
            button=button
        )

        # await asyncio.sleep(1)
        
        return "Campaña lanzada con éxito"
    except Exception as e:
        print("Error:", e)
        return "Ha ocurrido un error!"


# Save Imge File
@router.post("/upload-base64-image/")
async def upload_base64_image(request: Request):
    try:
        data = await request.json()
        base64_string = data.get("image_base64")

        if not base64_string:
            raise HTTPException(status_code=400, detail="No se encontró imagen_base64")

        # Detectar si incluye el encabezado data:image/png;base64,...
        if "," in base64_string:
            base64_string = base64_string.split(",")[1]

        # Decodificar el base64
        imagen_bytes = base64.b64decode(base64_string)

        # Generar nombre único
        nombre_archivo = f"{uuid.uuid4()}.png"  # puedes detectar MIME si lo necesitas
        ruta_archivo = os.path.join("static/images", nombre_archivo)

        # Guardar el archivo
        with open(ruta_archivo, "wb") as f:
            f.write(imagen_bytes)

        url = f"/static/images/{nombre_archivo}"
        return JSONResponse(content={"url": url})

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error procesando imagen: {str(e)}")
    
@router.get("/campaigns")
async def test_get_campaigns():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM campaigns ORDER BY id DESC")
        campaigns = cursor.fetchall()
        cursor.close()
        conn.close()
        return campaigns
    except Exception as e:
        return {"status": "error", "message": str(e)}