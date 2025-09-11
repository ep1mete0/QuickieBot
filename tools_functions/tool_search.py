from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from chains.chain_inmemory_store import vector_store
from whatsapp_service import whatsapp_service
from utilities import convertir_webp_a_jpg
from endpoint import get_product_by_id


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
            results = vector_store.similarity_search(product, k=250)
            docs.extend(results)

        # formatted_docs = []
        # for doc in docs:
        #     meta = doc.metadata  # asumiendo que guardas name, price, stock
        #     formatted_docs.append(
        #         f"*{meta['name']}:* {meta['stock']} und = RD${meta['price']} ID: {meta['id']}"
        #     )

        # return "\n".join(formatted_docs)
        return docs
    except Exception as e:
        print(f"Error Tool 'show_products': {e}")
        return []


@tool
async def show_product_image(product_id: str, config: RunnableConfig) -> str:
    """
    Envía por WhatsApp la imagen y el precio de un producto específico del catálogo de QuickieBot🛒
    al cliente, para que pueda visualizarlo.

    Parámetros:
    - product_id: id del producto en el catálogo.

    Retorna:
    - Un mensaje confirmando que la imagen fue enviada.
    - O un mensaje de error si no se encontró el producto.
    """
    try:
        wa_id = config["metadata"]["wa_id"]

        product = get_product_by_id(product_id)

        image_path = convertir_webp_a_jpg(product.get("image_path"))

        await whatsapp_service.send_media_message(
            to=wa_id,
            media_type="image",
            media_url=image_path,
            caption=f"*{product.get('name')}:* {product.get('price')}",
        )

        return f"Imagen de la prenda enviada: ![Imagen]({product.get('image_path')}) **{product.get('name')}:** {product.get('price')}"
    except Exception as e:
        print(f"Error mostrando imágenes: {e}")
        return "Tuve un pequeño problema con eso, pero no te apures, que pa' ayudarte con otra vaina siempre estoy ready 💪😉."
