import json
from datetime import datetime
from langchain_core.messages import AIMessage, ToolMessage, HumanMessage
from db import get_db_connection
import requests
import bcrypt


def format_messages(messages: list):
    history_messages = []

    for message in messages:
        if message["is_bot"] == 0:
            history_messages.append(HumanMessage(content=message["message"]))
        elif message["is_bot"] == 1 and message["tool_id"] is None:
            history_messages.append(AIMessage(content=message["message"], tool_calls=json.loads(message["tool_calls"]) if message["tool_calls"] else []))
        else:
            history_messages.append(ToolMessage(content=message["message"], name=message["tool_name"], tool_call_id=message["tool_id"]))

    return history_messages


def get_user_phone_by_user_id(user_id: int):
    """
    Obtiene el perfil del usuario desde la base de datos
    
    Args:
        user_id: ID del cliente
        
    Returns:
        dict: Perfil del usuario o None si no existe
    """
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, phone FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        
        if user is None:
            return None
        
        user_profile = {
            "id": user["id"],
            "phone": user["phone"]
        }
        
        return user_profile
        
    except Exception as e:
        print("Error:", e)
        return None
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def get_user_profile(wa_id: str) -> dict:
    """
    Obtiene el perfil del usuario desde la base de datos
    
    Args:
        wa_id: ID de WhatsApp del usuario
        
    Returns:
        dict: Perfil del usuario o None si no existe
    """
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name, date_of_birth FROM users WHERE phone = %s", (wa_id,))
        user = cursor.fetchone()
        
        if user is None:
            return None
        
        user_profile = {
            "id": user["id"],
            "name": user["name"],
            "date_of_birth": user["date_of_birth"]
        }
        
        return user_profile
        
    except Exception as e:
        return None
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def check_user_registered(wa_id: str) -> dict:
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name, date_of_birth, chatbot_enabled as enabled FROM users WHERE phone = %s", (wa_id,))
        user = cursor.fetchone()
        
        if user is None:
            return None
        
        return {
            "id": user["id"],
            "name": user["name"],
            "date_of_birth": user["date_of_birth"],
            "enabled": bool(user["enabled"])
        }
    except Exception as e:
        return None
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def register_user(name: str, email: str, password: str, phone: str, date_of_birth: str, categories: list) -> dict:
    conn = None
    cursor = None
    try:
        if check_user_registered(phone):
            return {
                "message": "Este usuario ya está registrado",
                "status": "error"
            }
                
        encrypted_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("INSERT INTO users (role_id, name, email, password, phone, date_of_birth, phone_verified) VALUES (4, %s, %s, %s, %s, %s, %s)", (name, email, encrypted_password, phone, date_of_birth, 1))
        user_id = cursor.lastrowid

        # update user_categories
        for category in categories:
            cursor.execute("INSERT INTO preferences (user_id, category) VALUES (%s, %s)", (user_id, category))
        
        conn.commit()
        
        return {
            "message": "Usuario registrado correctamente",
            "status": "success"
        }
    except Exception as e:
        print("[Error Register]:", e)
        return {
            "message": "No se pudo registrar el usuario",
            "status": "error"
        }
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def get_product_by_name(product_name: str) -> list:
    url = f"https://quickie.com.do/api/chatbot/product_search.php"
    params = {
        "q": product_name
    }
    
    response = requests.get(url, params=params)
    response = response.json()
    products = response.get('products', [])

    if products:
        return products
    else:
        return []


def get_all_products() -> list:
    url = f"https://quickie.com.do/api/chatbot/products.php"
    response = requests.get(url)
    response = response.json()
    products = response.get('products', [])
    return products

def get_categories() -> dict:
    url = f"https://quickie.com.do/api/chatbot/categories.php"
    response = requests.get(url)
    response = response.json()
    categories = response.get('categories', [])
    return categories

def get_products_by_category(category_name: str) -> dict:
    url = f"https://quickie.com.do/api/chatbot/products.php?search_category={category_name}"
    response = requests.get(url)
    response = response.json()
    products = response.get('products', [])
    return products
    

def add_product_to_cart(product_id: int, quantity: int, user_id: int) -> str:
    """
    Agrega un producto al carrito de compras.
    Args:
        product_name (str): El nombre del producto a agregar.
        quantity (int): La cantidad del producto a agregar.
        user_id (int): El ID del usuario.
    Returns:
        str: El mensaje de éxito o error.
    """
    try:
        
        if product_id:
            url = "https://quickie.com.do/api/chatbot/cart.php"
            params = {
                "action": "add",
                "user_id": user_id,
                "product_id": product_id,
                "quantity": int(quantity)
            }
            
            response = requests.get(url, params=params)
            response = response.json()
            
            print("response cart:", response)
            return True
    except Exception as e:
        print("Endpoint Add Cart:", e)
        return False
    
def add_remove_to_cart(product_name: str, quantity: int, user_id: int) -> str:
    """
    Elimina un producto al carrito de compras.
    Args:
        product_name (str): El nombre del producto a agregar.
        quantity (int): La cantidad del producto a eliminar.
        user_id (int): El ID del usuario.
    Returns:
        str: El mensaje de éxito o error.
    """
    try:
        print("product_name:", product_name)
        print("quantity:", quantity)
        print("user_id:", user_id)

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id FROM products WHERE name = %s", (product_name,))
        product = cursor.fetchone()
        cursor.close()
        conn.close()
        
        # print("product", product)

        if product.get("id"):
            url = "https://quickie.com.do/api/chatbot/cart.php"
            params = {
                "action": "reduce",
                "user_id": user_id,
                "product_id": product.get("id"),
                "quantity": quantity
            }
            
            response = requests.get(url, params=params)
            response = response.json()
            
            print("response cart:", response)
            return True
    except Exception as e:
        print("Endpoint Add Cart:", e)
        return False


def get_user_orders(user_id: int) -> dict:
    """
    Obtiene todas las órdenes del usuario.
    Args:
        user_id (int): El ID del usuario.
    Returns:
        dict: Información de las órdenes del usuario.
    """
    try:
        url = "https://quickie.com.do/api/chatbot/orders.php"
        params = {
            "action": "list",
            "user_id": int(user_id)
        }
        
        response = requests.get(url, params=params)
        response_json = response.json()

        orders = response_json.get('orders', [])
        
        return orders
    except Exception as e:
        print("Error getting orders->", e)
        return {
            "status": "error",
            "message": "No se pudieron obtener las órdenes",
            "orders": []
        }

def get_order_status(order_id: int) -> dict:
    """
    Obtiene el estado de una orden específica.
    Args:
        order_id (int): El ID de la orden.
    Returns:
        dict: Información del estado de la orden.
    """
    try:
        url = "https://quickie.com.do/api/chatbot/orders.php"
        params = {
            "action": "get_order_status",
            "order_id": int(order_id)
        }
        
        response = requests.get(url, params=params)
        response_json = response.json()
        
        return response_json
    except Exception as e:
        print("Error getting order status->", e)
        return {
            "status": "error",
            "message": "No se pudo obtener el estado de la orden",
            "order": None
        }

def get_cart_items(user_id: int) -> dict:
    """
    Obtiene los items en el carrito del usuario.
    Args:
        user_id (int): El ID del usuario.
    Returns:
        dict: Información de los items en el carrito.
    """
    try:
        url = "https://quickie.com.do/api/chatbot/cart.php"
        params = {
            "action": "get",
            "user_id": int(user_id)
        }
        
        response = requests.get(url, params=params)
        response_json = response.json()
        
        return response_json
    except Exception as e:
        print("Error getting cart->", e)
        return {
            "status": "error",
            "message": "No se pudo obtener el carrito",
            "items": []
        }


def clear_cart(user_id: int) -> str:
    """
    Elimina todos los items del carrito del usuario.
    Args:
        user_id (int): El ID del usuario.
    Returns:
        str: El mensaje de éxito o error.
    """
    url = "https://quickie.com.do/api/chatbot/cart.php"
    params = {
        "action": "clear",
        "user_id": user_id
    }
    response = requests.get(url, params=params)
    response_json = response.json()
    return response_json


def get_user_locations(user_id: int, json_format: bool = False) -> str:
    url = "https://quickie.com.do/api/chatbot/addresses.php"
    params = {
        "action": "list",
        "user_id": user_id
    }
    
    locations = []

    response = requests.get(url, params=params)
    response = response.json()

    if response.get("success"):
        if json_format:
            return response.get("addresses")
        else:
            for location in response.get("addresses"):
                locations.append(f"*{location['label']}:* {location['address_line'] if location['address_line'] else location['address_details']}")

    return locations


def set_default_address(user_id: int, address_id: int) -> str:
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("UPDATE user_addresses SET is_default = 0 WHERE user_id = %s", (user_id,))
        cursor.execute("UPDATE user_addresses SET is_default = 1 WHERE id = %s", (address_id,))
        conn.commit()
        cursor.close()
        conn.close()
        return {
            "status": "success",
            "message": "Dirección establecida como predeterminada",
            "address": {
                "id": address_id,
            }
        }
    except Exception as e:
        print("Error setting default address->", e)
        return {
            "status": "error",
            "message": "No se pudo establecer la dirección como predeterminada",
            "address": None
        }

# Add new address to database
def add_address(user_id: int, name: str, address: str, latitude: float, longitude: float) -> str:
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("INSERT INTO user_addresses (user_id, label, address_line, latitude, longitude, is_default) VALUES (%s, %s, %s, %s, %s, %s)", (user_id, name, address, latitude, longitude, 1))
        conn.commit()
        cursor.close()
        conn.close()

        set_default_address(user_id, cursor.lastrowid)

        return {
            "status": "success",
            "message": "Dirección agregada correctamente",
            "address": {
                "id": cursor.lastrowid,
                "name": name,
                "address": address,
                "latitude": latitude,
                "longitude": longitude
            }
        }
    except Exception as e:
        print("Error adding address->", e)
        return {
            "status": "error",
            "message": "No se pudo agregar la dirección",
            "address": None
        }
    
def get_last_address_added(user_id: int) -> int:
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id FROM user_addresses WHERE user_id = %s ORDER BY id DESC LIMIT 1", (user_id,))
    address = cursor.fetchone()
    cursor.close()
    conn.close()
    return address["id"]

# Update address in database
def update_house_address(user_id: int, tag_location: str, type_location: str, house_number: str, house_references: str) -> str:
    try:
        address_id = get_last_address_added(user_id)

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("UPDATE user_addresses SET label = %s, dwelling_type = %s, house_number = %s, address_details = %s WHERE id = %s", (tag_location, type_location, house_number, house_references, address_id))
        conn.commit()
        
        # retrieve address added
        cursor.execute("SELECT label, address_line, address_details, dwelling_type, house_number FROM user_addresses WHERE id = %s", (address_id,))
        address = cursor.fetchone()
        cursor.close()
        conn.close()

        return {
            "status": "success",
            "message": "Dirección actualizada correctamente",
            "address": {
                "id": address_id,
                "type_location": address["dwelling_type"],
                "label": address["label"],
                "address_line": address["address_line"],
                "address_details": address["address_details"],
                "house_number": address["house_number"]
            }
        }
    except Exception as e:
        print("Error updating address->", e)
        return {
            "status": "error",
            "message": "No se pudo actualizar la dirección",
            "address": None
        }
    

def update_apartment_address(user_id: int, tag_location: str, type_location: str, apartment_name: str, apartment_number: str, apartment_references: str) -> str:
    try:
        address_id = get_last_address_added(user_id)

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("UPDATE user_addresses SET label = %s, dwelling_type = %s, apartment_name = %s, apartment_number = %s, address_details = %s WHERE id = %s", (tag_location, type_location, apartment_name, apartment_number, apartment_references, address_id))
        conn.commit()
        
        # retrieve address added
        cursor.execute("SELECT label, address_line, address_details, dwelling_type, apartment_name, apartment_number FROM user_addresses WHERE id = %s", (address_id,))
        address = cursor.fetchone()
        cursor.close()
        conn.close()

        set_default_address(user_id, address_id)

        return {
            "status": "success",
            "message": "Dirección actualizada correctamente",
            "address": {
                "id": address_id,
                "type_location": address["dwelling_type"],
                "label": address["label"],
                "address_line": address["address_line"],
                "address_details": address["address_details"],
                "apartment_name": address["apartment_name"],
                "apartment_number": address["apartment_number"]
            }
        }
    except Exception as e:
        print("Error updating address->", e)
        return {
            "status": "error",
            "message": "No se pudo actualizar la dirección",
            "address": None
        }

def get_user_messages(wa_id: str):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM chatbot_messages WHERE wa_id = %s AND created_at >= NOW() - INTERVAL 1 DAY ORDER BY created_at ASC", (wa_id,))
        
        messages = cursor.fetchall()

        cursor.close()
        conn.close()

        return messages
    except Exception as e:
        print("Error Get User Messages")
        return []

def get_chatbot_enabled(wa_id: str):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT chatbot_enabled, id, date_of_birth FROM users WHERE phone = %s", (wa_id,))
        user = cursor.fetchone()

        cursor.close()
        conn.close()

        return user
    except Exception as e:
        return None

def save_message_to_db(message: tuple[str, str, str, bool, str, str, dict, dict]):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute(
            "INSERT INTO chatbot_messages (wa_id, sender_wa_id, message, is_bot, tool_name, tool_id, tool_args, tool_calls) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)", 
            message
        )

        last_insert_id = cursor.lastrowid
        cursor.execute("SELECT * FROM chatbot_messages WHERE id = %s", (last_insert_id,))
        new_message = cursor.fetchone()

        conn.commit()
        cursor.close()
        conn.close()

        return new_message
    except Exception as e:
        return None
    
def calculate_time_difference(date1, date2):
    formato = "%Y-%m-%dT%H:%M:%S"

    # Convertir solo si es string
    if isinstance(date1, str):
        date1 = datetime.strptime(date1, formato)
    if isinstance(date2, str):
        date2 = datetime.strptime(date2, formato)

    diferencia_min = abs((date2 - date1).total_seconds()) / 60
    return int(diferencia_min)

def get_active_cart_items():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT
                MAX(cart_items.id) as id,
                cart_items.cart_id,
                MAX(cart_items.notification_sent) as notification_sent,
                MAX(cart_items.created_at) as created_at,
                cart.user_id,
                users.name,
                users.phone as wa_id,
                MAX(chatbot_messages.created_at) as created_at_message
            FROM
                cart_items
            JOIN cart ON cart_items.cart_id = cart.id
            LEFT JOIN users ON cart.user_id = users.id
            LEFT JOIN chatbot_messages ON users.phone = chatbot_messages.wa_id
            WHERE cart_items.created_at >= NOW() - INTERVAL 30 MINUTE
            GROUP BY cart_items.cart_id
            ORDER BY cart_items.created_at DESC
        """

        cursor.execute(query)
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        return results
    except Exception as e:
        print("Error Endpoint: [get_active_cart_items]", e)
        return []

def updated_notifications_cart_items(cart_items_str: str):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(f"UPDATE cart_items SET notification_sent = 1 WHERE id IN ({cart_items_str})")
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print("Error Endpoint: [handled_abandoned_cart]", e)
        return False

async def endpoint_abandoned_cart() -> list:
    
    try:
        cart_items = get_active_cart_items()
        cart_items_updated = []
        today = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        # today = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        
        for cart in cart_items:
            if cart.get("created_at_message"):
                
                message_carrito_minutes = calculate_time_difference(today, cart.get("created_at_message"))
                # item_carrito_minutes = calculate_time_difference(today, cart.get("created_at"))                    
                
                if cart.get("notification_sent") == 0 and message_carrito_minutes >= 10:
                    cart_items_updated.append(cart)

        return cart_items_updated
    except Exception as e:
        print("Error", e)
        return []
    
def get_product_by_id(id: int):
    """
    Obtiene un producto del catálogo por su ID usando la base de datos.
    Args:
        id (int): El ID del producto a buscar.
    Returns:
        dict: Información del producto si se encuentra, de lo contrario None.
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT id, name, description, brand, volume, price, alcohol_percentage, image_path
            FROM products
            WHERE id = %s
            LIMIT 1
        """
        cursor.execute(query, (id,))
        product = cursor.fetchone()
        cursor.close()
        conn.close()
        if product:
            # Asegurarse de que la ruta de la imagen sea completa
            if product.get("image_path") and not product["image_path"].startswith("http"):
                product["image_path"] = f"https://quickie.com.do/{product['image_path']}"
            return product
        else:
            return None
    except Exception as e:
        print(f"Error en get_product_by_id({id}): {e}")
        return None