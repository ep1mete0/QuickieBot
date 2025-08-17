from pydantic import BaseModel
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from endpoint import add_product_to_cart, clear_cart
from messages.cart_list import return_cart_items
from chains.chain_inmemory_store import vector_store

class Product(BaseModel):
    name: str
    quantity: int


@tool
def tool_add_cart(products: list[Product], config: RunnableConfig) -> str:
    """
    Usa esta herramienta solo cuando el usuario ha especificado el nombre de un producto y la cantidad deseada.
    Requiere los parámetros 'product_name' (str) y 'quantity' (int).
    Pregunta el nombre exacto del producto como esta en el catalogo antes de agregar al carrito.
    """
    try:
        user_id = config["metadata"]["user_id"]

        for product in products:
            results = vector_store.similarity_search(product.name, k=1)

            add_product_to_cart(
                product_id=int(results[0].id),
                quantity=product.quantity,
                user_id=user_id
            )

        return f"Producto *{product.name}* agregado al carrito"
    except Exception as e:
        print("Error add cart:", e)
        return "Tuve un pequeño problema con eso, pero no te apures, que pa' ayudarte con otra vaina siempre estoy ready 💪😉."


@tool
def tool_clear_cart(config: RunnableConfig) -> str:
    """
    Vacía completamente el carrito de compras del cliente.
    Útil cuando el usuario quiere eliminar todos los artículos de su carrito y empezar de nuevo.
    """
    try:
        user_id = config["metadata"]["user_id"]
        
        clear_cart(user_id=user_id)
        
        return "Carrito vaciado."
    except Exception as e:
        print(f"Error limpiando carrito: {e}")
        return "Tuve un pequeño problema con eso, pero no te apures, que pa' ayudarte con otra vaina siempre estoy ready 💪😉."
