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
async def tool_add_cart(products: list[Product], config: RunnableConfig) -> str:
    """
    Agrega un artículo específico al carrito de compras.
    Úsala cuando el usuario quiera añadir un producto y ya se tenga el nombre del producto exacto (product_name) y la cantidad (quantity).
    Busca el producto más similar por su nombre en el catálogo.
    """
    try:
        user_id = config["metadata"]["user_id"]

        for product in products:
            results = await vector_store.asimilarity_search(product.name, k=1)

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
def tool_clear_cart(user_id: int) -> str:
    """
    Vacía completamente el carrito de compras del cliente.
    Útil cuando el usuario quiere eliminar todos los artículos de su carrito y empezar de nuevo.
    """
    try:
        clear_cart(user_id=user_id)
        
        return "Carrito vaciado."
    except Exception as e:
        print(f"Error limpiando carrito: {e}")
        return "Tuve un pequeño problema con eso, pero no te apures, que pa' ayudarte con otra vaina siempre estoy ready 💪😉."
