import os
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi_crons import Crons, get_cron_router
from routes import chatbot, users, webhooks, sql
from connection_manager import connection_manager
from fastapi.middleware.cors import CORSMiddleware
from endpoint import endpoint_abandoned_cart, updated_notifications_cart_items
from chains.chain_inmemory_store import load_products_to_vector_store
from chains.chain_inmemory_store import vector_store
from whatsapp_service import whatsapp_service

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gestiona el ciclo de vida de la aplicación.
    Carga el catálogo de productos en segundo plano al iniciar.
    """

    print("🚀 La aplicación está iniciando...")
    
    async def run_load_products():
        """Función asíncrona que ejecuta la carga en un hilo separado."""
        print("⏳ Iniciando la carga del catálogo en segundo plano...")
        try:
            await asyncio.to_thread(load_products_to_vector_store)
            print("✅ Catálogo cargado exitosamente en el vector store.")
        except Exception as e:
            print(f"❌ Error crítico al cargar el catálogo: {e}")

    if os.getenv("RAILWAY_ENVIRONMENT") == "production":
        asyncio.create_task(run_load_products())
    yield
    print("🛑 La aplicación se está cerrando.")

app = FastAPI(lifespan=lifespan)

crons = Crons(app)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Public files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates HTML
templates = Jinja2Templates(directory="templates")

# Load products to vector store - Usando BackgroundTasks para no bloquear
# @app.get("/manual_load_vector")
# async def load_products(background_tasks: BackgroundTasks):
#     def load_products_task():
#         load_products_to_vector_store()
    
#     background_tasks.add_task(load_products_task)
#     return {"message": "Products loading started in background"}

# @app.get("/search_product_vector")
# def search_product_vector(product: str):
#     return vector_store.similarity_search(product, k=100)

# @app.get("/register_products")
# def register_products_endpoint(background_tasks: BackgroundTasks):
#     background_tasks.add_task(register_simple_user, producto="Test Product", usuario="Test User", telefono="Test Phone")

#     return {
#         "status": "ok"
#     }


# Home Route
@app.get("/", response_class=HTMLResponse)
async def read_item(request: Request):
    return templates.TemplateResponse(
        request=request, name="index.html", context={}
    )

# Rest API Routes
app.include_router(users.router)
app.include_router(chatbot.router)
# app.include_router(sql.router)
app.include_router(webhooks.router)
app.include_router(get_cron_router())

# Función para manejar mensajes de WebSocket de forma asíncrona
async def handle_websocket_message(websocket: WebSocket, data: dict):
    """Maneja mensajes de WebSocket de forma asíncrona"""
    try:
        # Procesar el mensaje aquí si es necesario
        # Por ejemplo, validaciones, transformaciones, etc.
        
        # Enviar a todos los usuarios conectados
        await connection_manager.send_message_to_all_users(data)
        
    except Exception as e:
        print(f"Error procesando mensaje WebSocket: {e}")
        # Opcional: enviar error de vuelta al cliente
        await websocket.send_json({"error": f"Error procesando mensaje: {str(e)}"})

# WebSocket optimizado con manejo de errores y procesamiento asíncrono
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint no bloqueante con manejo robusto de errores"""
    client_id = id(websocket)  # ID único para el cliente
    print(f"WebSocket conectado - Cliente: {client_id}")
    
    try:
        await connection_manager.connect_user(websocket)
        
        while True:
            try:
                # Usar timeout para evitar bloqueos indefinidos
                data = await asyncio.wait_for(
                    websocket.receive_json(), 
                    timeout=30.0  # 30 segundos timeout
                )
                
                # Procesar mensaje en background task para no bloquear
                asyncio.create_task(handle_websocket_message(websocket, data))
                
            except asyncio.TimeoutError:
                # Enviar ping para mantener conexión viva
                await websocket.send_json({"type": "ping"})
                
            except WebSocketDisconnect:
                print(f"WebSocket desconectado - Cliente: {client_id}")
                break
                
            except Exception as e:
                print(f"Error en WebSocket - Cliente {client_id}: {e}")
                # Opcional: continuar o romper según el tipo de error
                break
                
    except WebSocketDisconnect:
        print(f"WebSocket desconectado durante setup - Cliente: {client_id}")
        
    except Exception as e:
        print(f"Error fatal en WebSocket - Cliente {client_id}: {e}")
        
    finally:
        # Siempre limpiar la conexión
        connection_manager.disconnect_user(websocket)
        print(f"Conexión limpiada para cliente: {client_id}")

# Endpoint adicional para monitorear conexiones WebSocket
@app.get("/ws/status")
async def websocket_status():
    """Endpoint para monitorear el estado de las conexiones WebSocket"""
    return {
        "active_connections": len(connection_manager.active_connections),
        "status": "running"
    }

# Endpoint para enviar mensajes a todos los clientes conectados
@app.post("/ws/broadcast")
async def broadcast_message(message: dict):
    """Endpoint para enviar mensajes a todos los clientes WebSocket conectados"""
    try:
        await connection_manager.send_message_to_all_users(message)
        return {"status": "Message sent to all connected clients"}
    except Exception as e:
        return {"error": f"Failed to broadcast message: {str(e)}"}

# Middleware para logging de requests (opcional)
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Middleware para loggear requests sin bloquear"""
    import time
    start_time = time.time()
    
    response = await call_next(request)
    
    process_time = time.time() - start_time
    print(f"Request: {request.method} {request.url.path} - Time: {process_time:.3f}s")
    
    return response


@crons.cron("*/30 * * * *", name="abandoned_cart")
async def abandoned_cart_endpoint():
    abandoned_cart = await endpoint_abandoned_cart()
    updated_list = []

    user_msg = f"""👀 Oye mi rey, noté que dejaste el carrito botao'... 😢\n\n¡Y tenía vainas buenas, eh! No te apures, que te lo tengo guardao' por si te animas a cerrar esa vuelta. 🛒\n\nDale click aquí y termina tu compra 👉"""

    for cart in abandoned_cart:
        await whatsapp_service.send_message(
            wa_id=cart.get('wa_id'),
            content=user_msg
        )
        updated_list.append(f"{cart.get('id')}")

    if len(updated_list) > 0:
        updated_notifications_cart_items(",".join(updated_list))

    return {"status": "ok"}
