from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from chains.chain_inmemory_store import vector_store
from whatsapp_service import whatsapp_service
from utilities import convertir_webp_a_jpg

@tool
def show_product(products: list[str]) -> str:
    """
    Busca productos en el catálogo de la tienda para verificar su disponibilidad, obtener información y precios.
    Esta herramienta puede ser usada para responder a preguntas sobre la existencia de productos específicos o para buscar productos en una categoría.
    Presenta los productos con el siguiente formato siempre: '*Nombre producto:* x und = RD$10'.
    No enseñes imagenes en esta herramienta.
    """
    try:
        docs = []

        for product in products:
            results = vector_store.similarity_search(product, k=20)
            docs.extend(results)

        # print("docs length:", len(docs))
        # print("docs:", docs)

        return docs
    except Exception as e:
        print(f"Error Tool 'show_products'({product}): {e}")
        return []

@tool
async def show_product_image(product_name: str, config: RunnableConfig) -> str:
    """
    Envía por WhatsApp la imagen y el precio de un producto específico del catálogo de QuickieBot🛒
    al cliente, para que pueda visualizarlo.
    
    Parámetros:
    - product_name: nombre del producto exacto o muy cercano a como aparece en el catálogo.

    Retorna:
    - Un mensaje confirmando que la imagen fue enviada.
    - O un mensaje de error si no se encontró el producto.
    """
    try:

        wa_id = config["metadata"]["wa_id"]
        docs = vector_store.similarity_search(product_name, k=10)
        
        if not docs or len(docs) == 0:
            return "No encontré ese producto en el catálogo, pero no te apures, tenemos muchas otras opciones 🔍"

        # Filtrar por el nombre exacto del producto
        matching_doc = None
        for doc in docs:
            doc_name = doc.metadata.get('name', '').lower().strip()
            search_name = product_name.lower().strip()
            
            # Buscar coincidencia exacta o muy cercana
            if doc_name == search_name or search_name in doc_name or doc_name in search_name:
                matching_doc = doc
                break
        
        if not matching_doc:
            # Si no hay coincidencia exacta, usar el primer resultado más similar
            matching_doc = docs[0]
        
        doc = matching_doc

        image_path = convertir_webp_a_jpg(doc.metadata.get('image_path'))
            
        await whatsapp_service.send_media_message(
            to=wa_id,
            media_type="image",
            media_url=image_path,
            caption=f"*{doc.metadata.get("name")}:* {doc.metadata.get("price")}"
        )
        
        return f"Imagen de la prenda enviada: ![Imagen]({doc.metadata.get('image_path')}) **{doc.metadata.get('name')}:** {doc.metadata.get('price')}"
    except Exception as e:
        print(f"Error mostrando imágenes: {e}")
        return "Tuve un pequeño problema con eso, pero no te apures, que pa' ayudarte con otra vaina siempre estoy ready 💪😉."