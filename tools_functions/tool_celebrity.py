from langchain_core.tools import tool

@tool
async def tool_celebrity(product: str, celebrity: str) -> str:
    """Lanza una recomendación personalizada como si viniera de una celebridad.
    Ideal para sorprender al usuario con un consejo, producto o sugerencia con el estilo y voz de una figura famosa.
    
    Args:
        product: Ron, Tequila, Bebida o productos que el usuario menciona
        celebrity: Nombre del famoso que el usuario esta nombrando

    Return:
        Recomendation: Que Opción elegiría esa celebridad
    """

    try:
        # Diccionario de celebridades con sus preferencias y estilos
        celebrity_preferences = {
            "james bond": {
                "style": "sofisticado y elegante",
                "preferences": ["Martini", "Vodka", "Whisky", "Champagne"],
                "tone": "refinado y misterioso",
                "signature_phrase": "Shaken, not stirred"
            },
            "antonio banderas": {
                "style": "pasional y mediterráneo",
                "preferences": ["Sangría", "Tinto de verano", "Jerez", "Vino tinto español"],
                "tone": "cálido y carismático",
                "signature_phrase": "¡Olé! La vida es para disfrutarla"
            },
            "don draper": {
                "style": "clásico y masculino",
                "preferences": ["Old Fashioned", "Manhattan", "Whisky", "Bourbon"],
                "tone": "confiado y nostálgico",
                "signature_phrase": "La publicidad se basa en una cosa: felicidad"
            },
            "james dean": {
                "style": "rebelde y cool",
                "preferences": ["Whisky", "Bourbon", "Cerveza", "Cocktails clásicos"],
                "tone": "desafiante y misterioso",
                "signature_phrase": "Soñar como si fueras a vivir para siempre"
            },
            "marilyn monroe": {
                "style": "glamoroso y sensual",
                "preferences": ["Champagne", "Cocktails", "Vino blanco", "Martini"],
                "tone": "seductor y elegante",
                "signature_phrase": "Los diamantes son los mejores amigos de una chica"
            },
            "ernest hemingway": {
                "style": "aventurero y robusto",
                "preferences": ["Mojito", "Daiquiri", "Whisky", "Absenta"],
                "tone": "directo y aventurero",
                "signature_phrase": "El mundo es un buen lugar por el que vale la pena luchar"
            },
            "frank sinatra": {
                "style": "clásico y suave",
                "preferences": ["Jack Daniels", "Martini", "Whisky", "Cocktails clásicos"],
                "tone": "smooth y carismático",
                "signature_phrase": "I did it my way"
            },
            "audrey hepburn": {
                "style": "elegante y sofisticado",
                "preferences": ["Champagne", "Vino blanco", "Cocktails elegantes", "Té"],
                "tone": "refinado y encantador",
                "signature_phrase": "La elegancia es la única belleza que nunca se desvanece"
            }
        }
        
        # Normalizar el nombre de la celebridad
        celebrity_lower = celebrity.lower().strip()
        
        # Buscar la celebridad en el diccionario
        if celebrity_lower in celebrity_preferences:
            celeb = celebrity_preferences[celebrity_lower]
            
            # Generar recomendación basada en el estilo y preferencias
            if product.lower() in ["ron", "whisky", "tequila", "vodka", "champagne", "vino", "cerveza"]:
                if product.lower() in celeb["preferences"]:
                    recommendation = f"¡{celebrity.title()} definitivamente elegiría {product}! Con su estilo {celeb['style']}, diría algo como: '{celeb['signature_phrase']}'. Para {celebrity}, {product} representa la elegancia y el carácter que siempre busca en una bebida."
                else:
                    # Recomendar algo de sus preferencias
                    recommended = celeb["preferences"][0]
                    recommendation = f"Interesante pregunta sobre {product}, pero {celebrity.title()} con su estilo {celeb['style']} preferiría {recommended}. Como diría: '{celeb['signature_phrase']}'. La elegancia está en elegir lo que realmente te representa."
            else:
                # Para otros productos
                recommended = celeb["preferences"][0]
                recommendation = f"Para {celebrity.title()}, con su estilo {celeb['style']}, la elección sería {recommended}. Su filosofía: '{celeb['signature_phrase']}'. Cuando se trata de disfrutar, {celebrity} siempre elige lo que refleja su personalidad única."
            
            return recommendation
        else:
            # Para celebridades no específicas
            general_recommendations = [
                "Un clásico Martini, porque la elegancia nunca pasa de moda",
                "Un Whisky añejo, para los que aprecian la sofisticación",
                "Champagne, porque cada momento especial merece algo extraordinario",
                "Un cocktail personalizado, porque la originalidad siempre destaca"
            ]
            
            import random
            recommendation = f"Para {celebrity.title()}, con su estilo único, recomendaría {random.choice(general_recommendations)}. Cada celebridad tiene su sello personal, y {celebrity} definitivamente elegiría algo que refleje su carácter distintivo."
            
            return recommendation
            
    except Exception as e:
        print(f"Error generando recomendación de celebridad: {e}")
        return "Tuve un pequeño problema con eso, pero no te apures, que pa' ayudarte con otra vaina siempre estoy ready 💪😉."