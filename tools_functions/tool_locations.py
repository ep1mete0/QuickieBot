from langchain_core.tools import tool
from endpoint import get_user_locations as get_user_locations_endpoint

@tool(return_direct=True)
def tool_display_locations(user_id: int) -> str:
    """Trae las direcciones guardadas de un cliente por el 'user_id'."""
    try:
        locations = get_user_locations_endpoint(user_id)
        
        if not locations:
            return "No tienes ubicaciones guardadas, mi rey 📍. ¿Quieres agregar una ahora?"
        
        response = "📍 **Tus ubicaciones guardadas, mi rey:**\n\n"
        
        for i, location in enumerate(locations, 1):
            response += f"{i}. {location}\n"
        
        return response
        
    except Exception as e:
        print("Error Tool: 'tool_display_locations'", tool_display_locations)
        return "😕 No pude cargar tus ubicaciones ahora mismo."

@tool(return_direct=True)
def tool_add_location() -> str:
    """Crea una nueva dirección en la plataforma para recibir las ordenes."""
    try:
        return "📍 Mándame la ubicación desde WhatsApp mismo, mi rey. 😉"
    except Exception as e:
        print("Error Tool New Location:", e)
        return "😕 No pude agregar la nueva ubicación. Intenta otra vez, por fa."

# @tool(return_direct=True)
# def tool_change_location() -> str:
#     """
#     Usa esta herramienta cuando el cliente quiera **cambiar la dirección de entrega** pa’ otra que ya tiene guardada. 🔄🏠

#     Escenarios comunes:
#       - "Mándamelo a casa de mi mamá"
#       - "Estoy en el trabajo ahora"
#       - "Quiero enviarlo a otra dirección"

#     Esta herramienta no cambia directamente la dirección, sino que **le pregunta al cliente cuál de sus ubicaciones registradas quiere usar** hoy.

#     Ideal para seguir el flow conversacional tipo:
#         "¿A cuál de tus direcciones quieres que te llegue el corito hoy? 🔥"

#     Args:
#         user_id (int): El ID único del cliente actual.

#     Returns:
#         str: Pregunta para que el cliente elija una dirección, o mensaje de error si algo falla.
#     """
#     try:
#         return "¿A cuál de tus direcciones quieres que te llegue el corito hoy? 🔥"
#     except Exception as e:
#         return "😕 No pude solicitar el cambio de ubicación. Intenta otra vez, por fa."