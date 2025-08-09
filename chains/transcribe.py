import base64
from langchain_core.messages import HumanMessage
from llm import llm

async def transcribe(audio_file_path: str) -> str:
    """
    Transcribe audio usando LangChain con base64 encoding
    """
    try:
        # Leer y codificar el audio en base64
        with open(audio_file_path, "rb") as audio_file:
            encoded_audio = base64.b64encode(audio_file.read()).decode("utf-8")
        
        # Crear mensaje con audio
        audio_message = HumanMessage(
            content=[
                {
                    "type": "text", 
                    "text": "Por favor transcribe este mensaje de audio a texto en español. Solo devuelve el texto transcrito, sin comentarios adicionales."
                },
                {
                    "type": "media", 
                    "data": encoded_audio, 
                    "mime_type": "audio/ogg"  # WhatsApp suele usar OGG
                }
            ]
        )
        
        # Invocar el modelo
        response = llm.invoke([audio_message])
        
        return response.content.strip()
        
    except Exception as e:
        print(f"Error transcribiendo audio: {e}")
        return f"[Error al transcribir audio: {str(e)}]"