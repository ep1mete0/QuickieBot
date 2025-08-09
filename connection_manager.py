import asyncio
import logging
from typing import Dict, Set, Optional
from fastapi import WebSocket, WebSocketDisconnect
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

# # Configurar logging
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

class UserConnection:
    def __init__(self, user_id: str, websocket: WebSocket):
        self.user_id = user_id
        self.websocket = websocket
        self.connected_at = datetime.now()
        self.last_activity = datetime.now()
        self.is_active = True

    def update_activity(self):
        """Actualizar timestamp de última actividad"""
        self.last_activity = datetime.now()

    def __repr__(self):
        return f"UserConnection(user_id={self.user_id}, connected_at={self.connected_at})"

class ConnectionManager:
    def __init__(self):
        # Diccionario con WebSocket como clave y UserConnection como valor
        self.user_connections: Dict[WebSocket, UserConnection] = {}
        # Set para tracking rápido de conexiones activas
        self.active_connections: Set[WebSocket] = set()
        # Lock para operaciones thread-safe
        self._lock = asyncio.Lock()
        # Contador para generar IDs únicos
        self._connection_counter = 0

    async def connect_user(self, websocket: WebSocket, user_id: Optional[str] = None):
        """Conectar un usuario de forma segura"""
        try:
            await websocket.accept()
            
            # Generar ID único si no se proporciona
            if user_id is None:
                self._connection_counter += 1
                user_id = f"user_{self._connection_counter}_{id(websocket)}"
            
            async with self._lock:
                user_connection = UserConnection(user_id, websocket)
                self.user_connections[websocket] = user_connection
                self.active_connections.add(websocket)
                
            # logger.info(f"Usuario conectado: {user_id} - Total conexiones: {len(self.active_connections)}")
            
            # Enviar mensaje de bienvenida
            await self._send_safe(websocket, {
                "type": "connection_established",
                "user_id": user_id,
                "timestamp": datetime.now().isoformat()
            })
            
            return user_connection
            
        except Exception as e:
            # logger.error(f"Error conectando usuario: {e}")
            raise

    def disconnect_user(self, websocket: WebSocket):
        """Desconectar un usuario de forma segura"""
        try:
            user_connection = self.user_connections.get(websocket)
            if user_connection:
                user_id = user_connection.user_id
                # logger.info(f"Usuario desconectado: {user_id}")
            
            # Remover de ambas estructuras
            self.user_connections.pop(websocket, None)
            self.active_connections.discard(websocket)
            
            # logger.info(f"Total conexiones activas: {len(self.active_connections)}")
            
        except Exception as e:
            # logger.error(f"Error desconectando usuario: {e}")
            print(f"Error desconectando usuario: {e}")

    async def send_message_to_all_users(self, message: dict):
        """Enviar mensaje a todos los usuarios de forma no bloqueante"""
        if not self.active_connections:
            # logger.warning("No hay conexiones activas para enviar mensaje")
            return
        
        # Crear lista de tareas para envío concurrente
        tasks = []
        connections_to_check = list(self.active_connections)
        
        for websocket in connections_to_check:
            task = asyncio.create_task(
                self._send_safe(websocket, message)
            )
            tasks.append(task)
        
        # Ejecutar todas las tareas de forma concurrente
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Contar éxitos y errores
        success_count = sum(1 for result in results if result is True)
        error_count = len(results) - success_count
        
        # logger.info(f"Mensaje enviado - Éxitos: {success_count}, Errores: {error_count}")
        
        return {
            "success_count": success_count,
            "error_count": error_count,
            "total_connections": len(connections_to_check)
        }

    async def send_message_to_user(self, user_id: str, message: dict):
        """Enviar mensaje a un usuario específico"""
        websocket = self._find_websocket_by_user_id(user_id)
        if websocket:
            message_with_timestamp = {
                **message,
                "timestamp": datetime.now().isoformat(),
                "recipient": user_id
            }
            return await self._send_safe(websocket, message_with_timestamp)
        else:
            # logger.warning(f"Usuario no encontrado: {user_id}")
            return False

    async def _send_safe(self, websocket: WebSocket, message: dict):
        """Enviar mensaje de forma segura con manejo de errores"""
        try:
            # Verificar si la conexión está activa
            if websocket not in self.active_connections:
                return False
            
            print("SAFE MESSAGE", message)
            # Actualizar actividad del usuario
            user_connection = self.user_connections.get(websocket)
            if user_connection:
                user_connection.update_activity()
            
            # Enviar mensaje
            await websocket.send_json(message)
            return True
            
        except WebSocketDisconnect:
            # logger.info("WebSocket desconectado durante envío")
            self.disconnect_user(websocket)
            return False
            
        except Exception as e:
            # logger.error(f"Error enviando mensaje: {e}")
            # Marcar conexión como inactiva y limpiar
            self.disconnect_user(websocket)
            return False

    def _find_websocket_by_user_id(self, user_id: str) -> Optional[WebSocket]:
        """Encontrar WebSocket por user_id"""
        for websocket, user_connection in self.user_connections.items():
            if user_connection.user_id == user_id:
                return websocket
        return None

    def get_user_connections(self) -> Dict[WebSocket, UserConnection]:
        """Obtener todas las conexiones de usuarios"""
        return self.user_connections.copy()

    def get_active_users(self) -> list:
        """Obtener lista de usuarios activos"""
        return [
            {
                "user_id": conn.user_id,
                "connected_at": conn.connected_at.isoformat(),
                "last_activity": conn.last_activity.isoformat()
            }
            for conn in self.user_connections.values()
        ]

    def get_connection_stats(self) -> dict:
        """Obtener estadísticas de conexiones"""
        total_connections = len(self.active_connections)
        active_users = len(self.user_connections)
        
        return {
            "total_connections": total_connections,
            "active_users": active_users,
            "connections_match": total_connections == active_users,
            "timestamp": datetime.now().isoformat()
        }

    async def cleanup_inactive_connections(self):
        """Limpiar conexiones inactivas (ejecutar periódicamente)"""
        inactive_connections = []
        current_time = datetime.now()
        
        for websocket, user_connection in self.user_connections.items():
            # Conexiones inactivas por más de 5 minutos
            if (current_time - user_connection.last_activity).seconds > 300:
                inactive_connections.append(websocket)
        
        for websocket in inactive_connections:
            # logger.info(f"Limpiando conexión inactiva: {self.user_connections[websocket].user_id}")
            self.disconnect_user(websocket)
        
        return len(inactive_connections)

    async def ping_all_connections(self):
        """Enviar ping a todas las conexiones para mantenerlas vivas"""
        ping_message = {
            "type": "ping",
            "timestamp": datetime.now().isoformat()
        }
        
        result = await self.send_message_to_all_users(ping_message)
        # logger.info(f"Ping enviado a {result['success_count']} conexiones")
        return result

# Instancia global del connection manager
connection_manager = ConnectionManager()

# Función para iniciar tareas de mantenimiento
async def start_maintenance_tasks():
    """Iniciar tareas de mantenimiento en background"""
    async def maintenance_loop():
        while True:
            try:
                # Limpiar conexiones inactivas cada 5 minutos
                await asyncio.sleep(300)  # 5 minutos
                await connection_manager.cleanup_inactive_connections()
                
                # Ping cada 30 segundos
                await asyncio.sleep(30)
                await connection_manager.ping_all_connections()
                
            except Exception as e:
                # logger.error(f"Error en maintenance loop: {e}")
                await asyncio.sleep(60)  # Esperar 1 minuto antes de reintentar
    
    # Ejecutar en background
    asyncio.create_task(maintenance_loop())