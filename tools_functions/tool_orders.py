from langchain_core.tools import tool
from endpoint import get_user_locations, get_user_orders as get_user_orders_endpoint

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
def tool_checkout(user_id: int) -> str:
    """
    Termina la orden del usuario cuando este listo para realizar el pago.
    """
    try:
        locations = get_user_locations(user_id)

        if len(locations) == 0:
            return "Pa' llevarte eso al tiro, mándame la ubicación desde WhatsApp mismo 🔥"
        
        return "¿A cuál de tus direcciones quieres que te llegue el corito hoy?"
    except Exception as e:
        print(f"Error Tool 'tool_checkout': {e}")
        return "Tuve un pequeño problema con eso, pero no te apures, que pa' ayudarte con otra vaina siempre estoy ready 💪😉."