import asyncio
from langchain_core.tools import tool
from chains.chain_inmemory_store import vector_store

@tool
def tool_search(products: list[str]) -> str:
    """
    Busca productos en el catálogo de la tienda para saber si están disponibles.
    Presenta los productos con el siguiente formato siempre: '*Nombre producto:* x und = RD$10'.
    No enseñes imagenes en esta herramienta.
    """
    try:
        docs = []

        for product in products:
            results = vector_store.similarity_search(product, k=20)
            if len(results) > 0:
                docs.extend(results)

        return results
    except Exception as e:
        print(f"Error buscando producto '{product}': {e}")
        return []