from whatsapp_service import whatsapp_service
from chains.transcribe import transcribe
import json

async def handle_message_type(message: dict):
    message_type = message.get("type", "text")

    if message_type == "text":
        return message.get("text", {}).get("body", "")

    elif message_type == "reaction":
        return message.get("reaction", {}).get("emoji", "👍")

    elif message_type == "audio":
        audio_id = message.get("audio", {}).get("id", "")
        audio_url = await whatsapp_service.download_whatsapp_audio(audio_id)
        audio_path = await whatsapp_service.save_audio_file(audio_url, audio_id)
        return await transcribe(audio_path)

    elif message_type == "interactive" and message.get("interactive", {}).get("type", "") == "button_reply":
        interactive_message = message.get("interactive", {})
        button_reply = interactive_message.get("button_reply", {})
        button_id = button_reply.get("id", "")
        button_title = button_reply.get("title", "")
        return { "button_id": button_id, "button_title": button_title }
    
    elif message_type == "location":
        location = message.get("location", {})
        address = location.get("address", "Sin detalles")
        latitude = location.get("latitude", None)
        longitude = location.get("longitude", None)
        name = location.get("name", "Nueva dirección")
        return { "address":address, "latitude":latitude, "longitude": longitude, "name": name }
    
    elif message_type == "interactive" and message.get("interactive", {}).get("type", "") == "nfm_reply":
        interactive_message = message.get("interactive", {})
        nfm_reply = interactive_message.get("nfm_reply", {})
        return json.loads(nfm_reply.get("response_json", {}))

    elif message_type == "interactive" and message.get("interactive", {}).get("type", "") == "list_reply":
        interactive_message = message.get("interactive", {})
        list_reply = interactive_message.get("list_reply", {})
        id = list_reply.get("id", None)
        title = list_reply.get("title", "")
        description = list_reply.get("description", "")
        return { "id": id, "title": title, "description": description }

    return None