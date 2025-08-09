import asyncio
from pydantic import BaseModel
from langchain_core.tools import tool
from chains.chain_inmemory_store import vector_store
from decimal import Decimal
from concurrent.futures import ThreadPoolExecutor
from functools import partial

class Product(BaseModel):
    nombre_producto: str
    cantidad: int

def process_single_product(product: Product) -> dict:
    """Procesa un solo producto de forma asíncrona"""
    try:

        result_docs = vector_store.similarity_search(product.nombre_producto, k=1)
        
        if len(result_docs) > 0:
            doc = result_docs[0]
            
            price_value = doc.metadata.get("price", "0")
            
            # Convertir precio a float de manera segura
            try:
                if isinstance(price_value, Decimal):
                    price_per_unit = float(price_value)
                elif isinstance(price_value, str):
                    price_str_clean = price_value.replace("RD$", "").replace(",", "").strip()
                    price_per_unit = float(price_str_clean)
                else:
                    price_per_unit = float(price_value)
            except (ValueError, TypeError) as e:
                price_per_unit = 0
                print(f"Error converting price '{price_value}' to float: {e}")
            
            total_producto = price_per_unit * product.cantidad
            
            return {
                'found': True,
                'nombre': doc.metadata.get('name', product.nombre_producto),
                'cantidad': product.cantidad,
                'precio_unitario': price_per_unit,
                'total': total_producto
            }
        else:
            return {
                'found': False,
                'nombre': product.nombre_producto,
                'cantidad': product.cantidad
            }
            
    except Exception as e:
        print(f"Error processing product {product.nombre_producto}: {e}")
        return {
            'found': False,
            'nombre': product.nombre_producto,
            'cantidad': product.cantidad,
            'error': str(e)
        }

@tool(return_direct=True)
def tool_quote(products: list[Product]) -> str:
    """
    Cotiza productos con el nombre especifico y cantidad.
    Devuelve un resumen corto de los productos que si tenemos dispibles, los que no tenemos dispibles y el total de la cotización.
    """
    try:
        results = [process_single_product(product) for product in products]
        
        print("results quote:", len(results))

        # Organizar resultados
        productos_encontrados = []
        productos_no_encontrados = []
        total_general = 0
        
        for result in results:
            if isinstance(result, Exception):
                print(f"Error in product processing: {result}")
                continue
                
            if result['found']:
                productos_encontrados.append(result)
                total_general += result['total']
            else:
                productos_no_encontrados.append(result)
        
        # Construir respuesta clara y concisa
        cotization_text = "📋 **COTIZACIÓN**\n\n"
        
        # Productos disponibles
        if productos_encontrados:
            for producto in productos_encontrados:
                cotization_text += f"✅ x{producto['cantidad']} {producto['nombre']} - RD${producto['total']:,.2f}\n"
            cotization_text += f"\n💰 **VALOR: RD${total_general:,.2f}**\n"
        
        # Productos no encontrados
        if productos_no_encontrados:
            cotization_text += "\n❌ **No disponibles:**\n"
            for producto in productos_no_encontrados:
                cotization_text += f"• {producto['nombre']} (x{producto['cantidad']})\n"
        
        return cotization_text
        
    except Exception as e:
        print("Error Cotization:", e)
        return f"❌ **Error al generar la cotización:** {str(e)}\n\nPor favor, intenta nuevamente o contacta al soporte técnico."