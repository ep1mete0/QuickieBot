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
    Agrega productos al carrito despues de confirmar la disponibilidad en el catalogo.
    Usa esta herramienta solo cuando el usuario ha especificado el nombre de un producto y la cantidad deseada.
    Requiere los parámetros 'product_name' (str) y 'quantity' (int).
    """
    try:
        user_id = config["metadata"]["user_id"]
        
        added_products = []
        failed_products = []
        not_found_products = []

        for product in products:
            # Buscar el producto en el vector store
            results = vector_store.similarity_search(product.name, k=1)
            
            if not results:
                not_found_products.append({
                    "name": product.name,
                    "quantity": product.quantity,
                    "reason": "Producto no encontrado en el catálogo"
                })
                continue
            
            # Intentar agregar el producto al carrito
            success = add_product_to_cart(
                product_id=int(results[0].metadata["id"]),
                quantity=product.quantity,
                user_id=user_id
            )
            
            if success:
                added_products.append({
                    "name": results[0].metadata["name"],
                    "quantity": product.quantity,
                    "price": results[0].metadata["price"],
                    "brand": results[0].metadata["brand"]
                })
            else:
                failed_products.append({
                    "name": results[0].metadata["name"],
                    "quantity": product.quantity,
                    "reason": "Error al agregar al carrito"
                })

        # Construir respuesta detallada para el LLM
        response_parts = []
        
        if added_products:
            response_parts.append("✅ Productos agregados exitosamente:")
            for product in added_products:
                response_parts.append(f"  • {product['name']} ({product['brand']}) - {product['quantity']} unidades - RD${product['price']}")
        
        if failed_products:
            response_parts.append("❌ Productos que no se pudieron agregar:")
            for product in failed_products:
                response_parts.append(f"  • {product['name']} - {product['reason']}")
        
        if not_found_products:
            response_parts.append("🔍 Productos no encontrados en el catálogo:")
            for product in not_found_products:
                response_parts.append(f"  • {product['name']} - {product['reason']}")
        
        if not added_products and not failed_products and not not_found_products:
            return "No se encontraron productos para agregar al carrito."
        
        return "\n".join(response_parts)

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
