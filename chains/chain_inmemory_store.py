import time
import math
import asyncio
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_core.documents import Document
from llm import embeddings
from db import get_db_connection

# Create vector store with proper async support
vector_store = InMemoryVectorStore(embedding=embeddings)

def load_products_from_sql() -> list[tuple[str, str, str, float]]:
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT id, stock_quantity AS stock, name, description, brand, volume, price, alcohol_percentage, image_path FROM products")
    products = cursor.fetchall()
    cursor.close()
    db.close()
    return products

def load_products_to_vector_store():
    products = load_products_from_sql()
    
    total_products = len(products)
    num_batches = 5  # Número de lotes
    batch_size = math.ceil(total_products / num_batches)
    
    print(f"Cargando {total_products} productos en {num_batches} lotes de aproximadamente {batch_size} productos cada uno...")
    
    for batch_num in range(num_batches):
        start_idx = batch_num * batch_size
        end_idx = min((batch_num + 1) * batch_size, total_products)
        
        batch_products = products[start_idx:end_idx]
        
        print(f"\n--- Lote {batch_num + 1}/{num_batches} ---")
        print(f"Cargando productos {start_idx + 1} al {end_idx} ({len(batch_products)} productos)")
        
        # Cargar productos del lote actual
        documents_batch = []
        for product in batch_products:
            documents_batch.append(
                Document(
                id=product["id"],
                page_content=f"*{product['name']}:* Marca: {product['brand']}, Precio: RD${product['price']}, Volumen: {product['volume']}, Porcentaje de alcohol: {product['alcohol_percentage']}%, Resumen: {product['description']}.",
                metadata={
                    "id": product['id'],
                    "name": product['name'],
                    "price": product['price'],
                    "stock": product['stock'],
                    "brand": product['brand'],
                    "volume": product['volume'],
                    "description": product['description'],
                    "image_path": f"https://quickie.com.do/{product['image_path']}",
                    "alcohol_percentage": product['alcohol_percentage']
                }
            ))
        
        # Agregar todo el lote de una vez (más eficiente)
        print(f"  Agregando {len(documents_batch)} documentos al vector store...")
        vector_store.add_documents(documents_batch)
        
        print(f"  ✓ Lote {batch_num + 1} completado")
        
        # Esperar 10 segundos antes del siguiente lote (excepto en el último)
        if batch_num < num_batches - 1:
            print("  Esperando 10 segundos antes del siguiente lote...")
            time.sleep(10)
    
    print(f"\n✓ Carga completa: {total_products} productos cargados exitosamente")
