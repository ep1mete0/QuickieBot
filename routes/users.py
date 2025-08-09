import asyncio
from fastapi import APIRouter, Request
from db import get_db_connection
from endpoint import save_message_to_db
from whatsapp_service import whatsapp_service

router = APIRouter(prefix="/api/users", tags=["Users"])

def get_user(wa_id: str):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, name, email, phone, chatbot_enabled FROM users WHERE phone = %s", (wa_id,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if user is None:
        return None
    
    user["chatbot_enabled"] = bool(user["chatbot_enabled"])
    return user

def get_messages(wa_id: str):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, wa_id, sender_wa_id, message, is_bot, created_at FROM chatbot_messages WHERE wa_id = %s ORDER BY created_at ASC", (wa_id,))
    messages = cursor.fetchall()
    cursor.close()
    conn.close()
    return messages


@router.get("/conversations")
async def get_conversations():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Get user with last message
    query = """
        SELECT 
            u.id,
            u.name,
            u.phone,
            cm.message AS last_message,
            cm.created_at AS last_message_date
        FROM users u
        LEFT JOIN chatbot_messages cm ON cm.id = (
            SELECT id
            FROM chatbot_messages
            WHERE wa_id = u.phone AND is_bot = 0
            ORDER BY created_at DESC, id DESC
            LIMIT 1
        )
        ORDER BY 
            cm.created_at IS NULL,
            cm.created_at DESC,
            cm.id DESC        
    """

    cursor.execute(query)
    conversations = cursor.fetchall()

    cursor.close()
    conn.close()
    
    return {"status": "ok", "conversations": conversations}

@router.post("/id/{wa_id}")
async def get_user_endpoint(request: Request):
    body = await request.json()
    wa_id = body["wa_id"]

    return {"status": "ok", "user": get_user(wa_id), "messages": get_messages(wa_id)}

@router.post("/chat")
async def send_message_endpoint(request: Request):
    body = await request.json()
    
    # Run sync function in thread pool to avoid blocking event loop
    loop = asyncio.get_event_loop()
    new_message = await loop.run_in_executor(None, save_message_to_db, (body["wa_id"], body["wa_id"], body["message"], body["is_bot"], None, None, None, None))

    # Send message to user
    await whatsapp_service.send_message(
        to=body["wa_id"],
        body=body["message"]
    )

    return {
        "status": "ok",
        "message": new_message
    }
    
@router.post("/chatbot/status")
async def update_bot_status(request: Request):
    body = await request.json()
    wa_id = body["wa_id"]
    status = body["status"]

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("UPDATE users SET chatbot_enabled = %s WHERE phone = %s", (status, wa_id))
    conn.commit()
    cursor.close()
    conn.close()

    return {"status": "ok", "wa_id": wa_id, "status": status}

