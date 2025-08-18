# from pydantic import BaseModel
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from endpoint import add_product_to_cart, clear_cart
# from messages.cart_list import return_cart_items
# from chains.chain_inmemory_store import vector_store

@tool
def tool_add_cart(product_id: int, quantity: int, config: RunnableConfig) -> str:
    """
    Agrega productos al carrito despues de confirmar la disponibilidad en el catalogo.
    Usa esta herramienta solo cuando el usuario ha especificado el nombre de un producto y la cantidad deseada.
    Requiere los parámetros 'product_id' (str) y 'quantity' (int).
    """
    try:
        user_id = config["metadata"]["user_id"]
        
        print("product_id:", product_id)
        print("quantity:", quantity)

        success = add_product_to_cart(
            product_id=product_id,
            quantity=quantity,
            user_id=user_id
        )

        if success:
            return "Producto agregado al carrito con éxito.";

        return "Parece que el producto se ha agotado."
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
