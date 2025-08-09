import asyncio
from langchain_core.tools import tool
from pydantic import BaseModel
from endpoint import add_product_to_cart, clear_cart
from messages.cart_list import return_cart_items
from chains.chain_inmemory_store import vector_store

class Product(BaseModel):
    name: str
    quantity: int

@tool
def tool_add_cart(products: list[Product], user_id: int) -> str:
    """Agrega productos del catalogo al carrito con el nombre y cantidad."""
    try:

        for product in products:
            try:
                result = vector_store.similarity_search(product.name, k=1)
                add_product_to_cart(
                    product_id=int(result[0].id),
                    quantity=product.quantity,
                    user_id=int(user_id)
                )
            except Exception as e:
                print("Error to add cart:", e)
            
        return return_cart_items(user_id=user_id)
    except Exception as e:
        return "Tuve un pequeño problema con eso, pero no te apures, que pa' ayudarte con otra vaina siempre estoy ready 💪😉."

@tool
def tool_display_cart(user_id: int) -> str:
    """Devuelve los productos en el carrito del usuario usando su ID."""
    try:
        return return_cart_items(user_id)
    except Exception as e:
        print(f"Error recuperando carrito: {e}")
        return "Tuve un pequeño problema con eso, pero no te apures, que pa' ayudarte con otra vaina siempre estoy ready 💪😉."

@tool
def tool_clear_cart(user_id: int) -> str:
    """Limpia el carrito de compras del cliente."""
    try:
        clear_cart(user_id)
        return return_cart_items(user_id)
    except Exception as e:
        print(f"Error limpiando carrito: {e}")
        return "Tuve un pequeño problema con eso, pero no te apures, que pa' ayudarte con otra vaina siempre estoy ready 💪😉."
