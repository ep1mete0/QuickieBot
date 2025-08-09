import os
from fastapi import APIRouter, Request, HTTPException, Query, Response, BackgroundTasks
from messages.handle_message import handle_message

router = APIRouter(prefix="", tags=["Webhooks"])

@router.get("/webhook")
async def webhook(
    mode: str = Query(None, alias="hub.mode"),
    token: str = Query(None, alias="hub.verify_token"),
    challenge: str = Query(None, alias="hub.challenge")
):
    try:
        verification_token = os.getenv("WEBHOOK_VERIFY_TOKEN")

        if mode == "subscribe" and token == verification_token:
            return Response(content=challenge, status_code=200)
        else:
            return Response(status_code=403)        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/webhook")
async def webhook(request: Request, background_tasks: BackgroundTasks):
    try:
        body = await request.json()

        entry = body.get("entry", [{}])[0]
        
        changes = entry.get("changes", [{}])[0]
        
        value = changes.get("value", {})
        
        messages = value.get("messages", [])
        
        if len(messages) == 0:
            return {"status": "ok"}
        
        message = messages[0]
        
        contacts = value.get("contacts", [])

        if len(contacts) == 0:
            return {"status": "ok"}

        sender_info = contacts[0]

        wa_id = sender_info.get("wa_id")

        if not wa_id:
            return {"status": "ok"}

        background_tasks.add_task(
            handle_message,
            wa_id,
            message
        )

        return {"status": "ok"}
    except Exception as e:
        print("Error Webhook:", e)
        raise HTTPException(status_code=500, detail=str(e))
