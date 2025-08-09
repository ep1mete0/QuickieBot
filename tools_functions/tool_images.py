from langchain_core.tools import tool
from chains.chain_inmemory_store import vector_store
from whatsapp_service import whatsapp_service
from endpoint import get_user_phone_by_user_id
from utilities import convertir_webp_a_jpg

@tool
async def tool_display_image(product_name: str, whatsapp_id: str) -> str:
    """
    Muestra una imagen del producto solicitado del catálogo al usuario, con una breve descripción.
    Args:
        whatsapp_id: Whatsapp ID del usuario
    """
    try:
        print("whatsapp_id:", whatsapp_id)
        
        # Buscar el producto en el vector store
        docs = vector_store.similarity_search(product_name, k=1)
        
        if not docs or len(docs) == 0:
            return "No encontré ese producto en el catálogo, pero no te apures, tenemos muchas otras opciones 🔍"
        
        try:
            print("before:", docs[0].metadata.get('image_path'))
            image_path = convertir_webp_a_jpg(docs[0].metadata.get('image_path'))
            
            print("image_path:", image_path)

            await whatsapp_service.send_media_message(whatsapp_id, media_url=image_path, media_type="image", caption=docs[0].metadata.get('name'))
        except Exception as e:
            print("Error al enviar imagen:", e)

        return f"Imagen de *{product_name}* enviada."
    except Exception as e:
        print(f"Error mostrando imágenes: {e}")
        return "Tuve un pequeño problema con eso, pero no te apures, que pa' ayudarte con otra vaina siempre estoy ready 💪😉."