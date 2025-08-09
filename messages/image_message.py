import re
from whatsapp_service import whatsapp_service

def extraer_url(texto: str) -> str:
    match = re.search(r'(https?://[^\s]+(?:\s[^\s]+)*)', texto)
    if match:
        url = match.group(0)
        # Reemplazar espacios con %20
        return url.replace(" ", "%20")
    return ""

async def image_message(wa_id: str, media_url: str, caption: str):
    try:
        path_url = extraer_url(media_url)
        print("path_url:", path_url)

        await whatsapp_service.send_media_message(wa_id, media_url=path_url, media_type="image", caption=caption)
        return True
    except Exception as e:
        print("Error Show Image:", e)
        return False