# whatsapp_service.py
import os
import httpx
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

class WhatsAppService:
    def __init__(self):
        self.api_version = os.getenv("API_VERSION")
        self.business_phone = os.getenv("BUSINESS_PHONE")
        self.api_token = os.getenv("WHATSAPP_ACCESS_TOKEN")
        self.base_url = f"https://graph.facebook.com/{self.api_version}/{self.business_phone}/messages"
        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }
        # Timeout para peticiones HTTP (30 segundos)
        self.timeout = httpx.Timeout(30.0)

    async def send_reaction(self, to: str, message_id: str, emoji: str):
        """
        Envía una reacción (emoji) a un mensaje de WhatsApp
            
        Args:
            to: Número de teléfono del usuario
            message_id: ID del mensaje al que reaccionar
            emoji: Emoji para la reacción (ej: "👍", "❤️", "😊")
        """
        data = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to,
            "type": "reaction",
            "reaction": {
                "message_id": message_id,
                "emoji": emoji
            }
        }
        
        await self._make_request("POST", data)

    async def mark_as_read(self, message_id: str):
        """
        Marca un mensaje como leído en WhatsApp
        
        Args:
            message_id: ID del mensaje a marcar como leído
        """
        data = {
            "messaging_product": "whatsapp",
            "status": "read",
            "message_id": message_id,
        }
        await self._make_request("POST", data)

    async def send_typing_indicator(self, message_id: str, indicator_type: str = "text"):
        """
        Envía un indicador de escritura (typing indicator) a WhatsApp
        
        Args:
            message_id: ID del mensaje al que responder
            indicator_type: Tipo de indicador ("text" por defecto)
        """
        data = {
            "messaging_product": "whatsapp",
            "status": "read",
            "message_id": message_id,
            "typing_indicator": {
                "type": indicator_type
            }
        }
        
        await self._make_request("POST", data)

    async def send_message(self, to: str, body: str, message_id: str = None):
        """
        Envía un mensaje de texto a WhatsApp
        
        Args:
            to: Número de teléfono del destinatario
            body: Contenido del mensaje
            message_id: ID del mensaje al que responder (opcional)
        """
        data = {
            "messaging_product": "whatsapp",
            "to": to,
            "text": {"body": body},
        }

        if message_id:
            data["context"] = {"message_id": message_id}

        await self._make_request("POST", data)

    async def send_interactive_buttons(self, to: str, body_text: str, buttons: list):
        """
        Envía botones interactivos a WhatsApp
        
        Args:
            to: Número de teléfono del destinatario
            body_text: Texto del mensaje
            buttons: Lista de botones
        """
        data = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "interactive",
            "interactive": {
                "type": "button",
                "body": {"text": body_text},
                "action": {"buttons": buttons},
            },
        }
        await self._make_request("POST", data)

    async def send_location_request(self, to: str, body_text: str):
        """
        Envía una solicitud de ubicación al usuario de WhatsApp
        
        Args:
            to: Número de teléfono del usuario
            body_text: Texto del mensaje que acompaña la solicitud de ubicación
        """
        data = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "type": "interactive",
            "to": to,
            "interactive": {
                "type": "location_request_message",
                "body": {
                    "text": body_text
                },
                "action": {
                    "name": "send_location"
                }
            }
        }
        await self._make_request("POST", data)

    async def send_interactive_list(self, to: str, header_text: str, body_text: str, footer_text: str, button_text: str, sections: list):
        """
        Envía un mensaje interactivo de tipo lista al usuario de WhatsApp
        
        Args:
            to: Número de teléfono del usuario
            header_text: Texto del encabezado del mensaje
            body_text: Texto del cuerpo del mensaje
            footer_text: Texto del pie del mensaje
            button_text: Texto del botón principal
            sections: Lista de secciones con sus filas correspondientes
                     Formato esperado: [
                         {
                             "title": "Título de la sección",
                             "rows": [
                                 {
                                     "id": "id_fila",
                                     "title": "Título de la fila",
                                     "description": "Descripción de la fila"
                                 }
                             ]
                         }
                     ]
        """
        data = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to,
            "type": "interactive",
            "interactive": {
                "type": "list",
                "header": {
                    "type": "text",
                    "text": header_text
                },
                "body": {
                    "text": body_text
                },
                "footer": {
                    "text": footer_text
                },
                "action": {
                    "button": button_text,
                    "sections": sections
                }
            }
        }
        await self._make_request("POST", data)

    async def send_template(self, data: dict):
        """
        Envía un template de WhatsApp
        
        Args:
            data: Datos del template
        """
        await self._make_request("POST", data)

    async def send_media_message(self, to: str, media_type: str, media_url: str, caption: str = None):
        """
        Envía un mensaje multimedia a WhatsApp
        
        Args:
            to: Número de teléfono del destinatario
            media_type: Tipo de medio (image, video, audio, document)
            media_url: URL del archivo multimedia
            caption: Pie de foto (opcional)
        """
        media_object = {}

        if media_type == "image":
            media_object["image"] = {"link": media_url, "caption": caption}
        elif media_type == "video":
            media_object["video"] = {"link": media_url, "caption": caption}
        elif media_type == "audio":
            media_object["audio"] = {"link": media_url}
        elif media_type == "document":
            media_object["document"] = {
                "link": media_url,
                "caption": caption,
                "filename": "document.pdf",
            }
        else:
            raise ValueError("Invalid media type")

        data = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": media_type,
            **media_object,
        }
        await self._make_request("POST", data)

    async def send_cta_url(
        self,
        to: str,
        body_text: str,
        button_label: str,
        button_url: str,
        header_type: str = None,
        header_value: str = None,
        footer_text: str = None,
    ):
        """
        Envía un mensaje interactivo de tipo cta_url a WhatsApp
        
        Args:
            to: Número de teléfono del destinatario
            body_text: Texto del cuerpo del mensaje
            button_label: Texto del botón
            button_url: URL a la que apunta el botón
            header_type: Tipo de header ('text', 'image', 'video', 'document') (opcional)
            header_value: Valor del header (texto o URL del asset) (opcional)
            footer_text: Texto del pie del mensaje (opcional)
        """
        interactive = {
            "type": "cta_url",
            "body": {"text": body_text},
            "action": {
                "name": "cta_url",
                "parameters": {
                    "display_text": button_label,
                    "url": button_url,
                },
            },
        }
        if header_type and header_value:
            if header_type == "text":
                interactive["header"] = {"type": "text", "text": header_value}
            elif header_type == "image":
                interactive["header"] = {"type": "image", "image": {"link": header_value}}
            elif header_type == "video":
                interactive["header"] = {"type": "video", "video": {"link": header_value}}
            elif header_type == "document":
                interactive["header"] = {"type": "document", "document": {"link": header_value}}
        if footer_text:
            interactive["footer"] = {"text": footer_text}
        data = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to,
            "type": "interactive",
            "interactive": interactive,
        }
        await self._make_request("POST", data)

    async def download_whatsapp_audio(self, audio_id: str) -> bytes:
        """
        Descarga el archivo de audio de WhatsApp usando su ID
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                # Obtener info del archivo
                media_url = f"https://graph.facebook.com/{self.api_version}/{audio_id}"
                headers = {"Authorization": f"Bearer {self.api_token}"}
                
                response = await client.get(media_url, headers=headers)
                response.raise_for_status()
                
                file_data = response.json()
                download_url = file_data.get("url")
                
                if not download_url:
                    raise Exception("No se pudo obtener la URL de descarga")
                
                # Descargar el archivo
                download_response = await client.get(download_url, headers=headers)
                download_response.raise_for_status()
                return download_response.content
            except Exception as e:
                # logger.error(f"Error downloading audio {audio_id}: {e}")
                raise

    async def save_audio_file(self, audio_data: bytes, audio_id: str) -> str:
        """
        Guarda el archivo de audio en la carpeta 'audios' del proyecto
        """
        try:
            # Crear carpeta audios si no existe
            audios_dir = Path("audios")
            audios_dir.mkdir(exist_ok=True)
            
            # Generar nombre de archivo con timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{audio_id}_{timestamp}.ogg"
            file_path = audios_dir / filename
            
            # Guardar archivo
            with open(file_path, "wb") as f:
                f.write(audio_data)
            
            return str(file_path)
        except Exception as e:
            # logger.error(f"Error saving audio file {audio_id}: {e}")
            raise
    
    async def remove_audio_file(self, audio_id: str):
        """
        Elimina el archivo de audio de la carpeta 'audios' del proyecto
        """
        try:
            audios_dir = Path("audios")
            file_path = audios_dir / f"{audio_id}.ogg"
            file_path.unlink(missing_ok=True)
        except Exception as e:
            # logger.error(f"Error al eliminar el archivo de audio {audio_id}: {e}")
            print(f"Error al eliminar el archivo de audio {audio_id}: {e}")

    async def _make_request(self, method: str, data: dict):
        """
        Realiza una petición HTTP a la API de WhatsApp
        
        Args:
            method: Método HTTP (GET, POST, etc.)
            data: Datos a enviar en la petición
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                # logger.debug(f"Making {method} request to WhatsApp API: {data}")
                response = await client.request(
                    method, self.base_url, headers=self.headers, json=data
                )
                response.raise_for_status()
                result = response.json()
                # logger.debug(f"WhatsApp API response: {result}")
                return result
            except httpx.HTTPStatusError as e:
                # logger.error(f"HTTP error in WhatsApp API request: {e.response.status_code} - {e.response.text}")
                raise
            except httpx.TimeoutException as e:
                # logger.error(f"Timeout error in WhatsApp API request: {e}")
                raise
            except Exception as e:
                # logger.error(f"Unexpected error in WhatsApp API request: {e}")
                raise


# Instancia de la clase para uso global
whatsapp_service = WhatsAppService()
