from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from endpoint import get_user_orders as get_user_orders_endpoint
from utilities import buttons
from messages.cart_list import return_cart_items
from whatsapp_service import whatsapp_service

@tool(return_direct=True)
def tool_display_orders(user_id: int) -> str:
    """Enseña las ordenes pendientes o en progreso a un usuario."""
    try:
        orders = get_user_orders_endpoint(user_id)

        # Si no hay órdenes o hay un error
        if not orders or len(orders) == 0:
            return "No tienes ninguna orden pendiente 😉\n\n¿Te gustaría que te ayude a buscar algo pa' llevarte? 🛒"
        
        # Si hay órdenes, las listamos de manera amigable
        response = "📋 **Tus órdenes, mi rey:**\n\n"
        
        for i, order in enumerate(orders, 1):
            # Extraer información de la orden usando los campos correctos
            order_id = order.get('id', 'N/A')
            order_number = order.get('order_number', 'N/A')
            order_status = order.get('status_display', order.get('status', 'Pendiente'))
            order_total = order.get('total_amount', '0')
            order_items = order.get('total_items', 0)
            order_date = order.get('created_at', 'N/A')
            estimated_delivery = order.get('estimated_delivery', 'No especificado')
            is_delivered = order.get('is_delivered', False)
            is_active = order.get('is_active', False)
            
            # Formatear la fecha si existe
            if order_date != 'N/A':
                try:
                    # La fecha viene en formato "2025-07-09 14:11:43"
                    from datetime import datetime
                    date_obj = datetime.strptime(order_date, "%Y-%m-%d %H:%M:%S")
                    formatted_date = date_obj.strftime("%d/%m/%Y %H:%M")
                except:
                    formatted_date = order_date
            else:
                formatted_date = "Fecha no disponible"
            
            # Determinar el emoji del estado
            status_emoji = "📦"
            if "ready" in order_status.lower():
                status_emoji = "✅"
            elif "delivered" in order_status.lower():
                status_emoji = "🎉"
            elif "pending" in order_status.lower():
                status_emoji = "⏳"
            elif "cancelled" in order_status.lower():
                status_emoji = "❌"
            
            # Agregar la orden al mensaje
            response += f"**{i}. Orden #{order_number}** {status_emoji}\n"
            response += f"📅 *Fecha:* {formatted_date}\n"
            response += f"💰 *Total:* ${order_total}\n"
            response += f"📊 *Estado:* {order_status}\n"
            response += f"📦 *Productos:* {order_items} items\n"
            
            # Agregar información de entrega si está disponible
            if estimated_delivery and estimated_delivery != "No especificado":
                response += f"🚚 *Entrega estimada:* {estimated_delivery}\n"
            
            # Indicar si ya fue entregada
            if is_delivered:
                response += f"✅ *Entregada:* Sí\n"
            elif not is_active:
                response += f"⏸️ *Activa:* No\n"
            
            response += "\n" + "─" * 30 + "\n\n"
        
        response += "¿Te gustaría que te ayude con algo más? 😊"
        
        return response
        
    except Exception as e:
        print(f"Error consultando órdenes: {e}")
        return "Tuve un pequeño problema consultando tus órdenes, pero no te preocupes, puedo ayudarte con algo más 😉"

@tool(return_direct=True)
async def show_resume(config: RunnableConfig) -> str:
    """
    Muestra el resumen FINAL del pedido e inicia el último paso del proceso de checkout.

    Esta herramienta es CRÍTICA y solo debe usarse cuando el cliente ha confirmado que está 100% listo para pagar.
    
    Envía al cliente un mensaje con el desglose del total (subtotal, envío, etc.) y presenta tres botones interactivos para la acción final:
    1. '💵 Continuar al pago'
    2. '➕ Nueva dirección'
    3. '🔄 Cambiar dirección'
    """
    try:
        wa_id = config["metadata"]["wa_id"]
        user_id = config["metadata"]["user_id"]

        response_cart = return_cart_items(user_id)
        
        print("response_cart:", response_cart)

        if len(response_cart.get("items")) == 0:
            return response_cart.get("text")

        await whatsapp_service.send_interactive_buttons(
            to=wa_id,
            body_text=response_cart.get("text"),
            buttons=[buttons[1]] if len(response_cart.get("locations")) == 0 else buttons
        )
        
        return response_cart.get("text")
    except Exception as e:
        print(f"Error en la herramienta show_resume: {e}")
        return "Error al mostrar el resumen final."