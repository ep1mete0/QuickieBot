# QuickieBot 😎 - Chatbot Dominicano

Un chatbot inteligente diseñado para resolver rápidamente las necesidades de los clientes con un estilo dominicano directo y eficiente.

## 🚀 Características

- **Chatbot Inteligente**: Basado en LangChain y Google GenAI
- **Integración con WhatsApp**: Conexión directa con WhatsApp Business API
- **Búsqueda de Productos**: Sistema de búsqueda vectorial para productos
- **Gestión de Carritos**: Manejo completo de carritos de compra
- **WebSocket en Tiempo Real**: Comunicación en tiempo real
- **Panel de Administración**: Interfaz web para gestión
- **Campañas de Marketing**: Sistema de envío masivo de mensajes
- **Base de Datos MySQL**: Almacenamiento persistente de datos

## 🛠️ Tecnologías Utilizadas

- **Backend**: FastAPI (Python)
- **LLM**: Google GenAI (LangChain)
- **Base de Datos**: MySQL
- **WebSocket**: FastAPI WebSocket
- **Frontend**: HTML, CSS, JavaScript
- **Despliegue**: Railway
- **Web Scraping**: Selenium

## 📋 Requisitos Previos

- Python 3.8+
- MySQL Server
- Cuenta de WhatsApp Business API
- Cuenta de Google Cloud (para GenAI)

## 🔧 Instalación

1. **Clonar el repositorio**
```bash
git clone <tu-repositorio>
cd Quickie
```

2. **Crear entorno virtual**
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

4. **Configurar variables de entorno**
Crear un archivo `.env` con las siguientes variables:
```env
DATABASE_URL=mysql://usuario:password@localhost/quickie_db
GOOGLE_API_KEY=tu_api_key_de_google
WHATSAPP_TOKEN=tu_token_de_whatsapp
WHATSAPP_PHONE_ID=tu_phone_id
```

5. **Configurar base de datos**
```sql
CREATE DATABASE quickie_db;
```

6. **Ejecutar la aplicación**
```bash
python main.py
```

## 🏗️ Estructura del Proyecto

```
Quickie/
├── main.py                 # Aplicación principal FastAPI
├── agent.py               # Lógica del chatbot
├── llm.py                 # Configuración del LLM
├── tools.py               # Herramientas del chatbot
├── endpoint.py            # Endpoints de productos
├── whatsapp_service.py    # Servicio de WhatsApp
├── connection_manager.py  # Gestión de WebSocket
├── scrapping.py          # Web scraping
├── db.py                 # Conexión a base de datos
├── system_prompt.txt     # Prompt del sistema
├── requirements.txt      # Dependencias
├── routes/              # Rutas de la API
│   ├── chatbot.py       # Rutas del chatbot
│   ├── users.py         # Gestión de usuarios
│   ├── sql.py           # Consultas SQL
│   └── webhooks.py      # Webhooks
├── static/              # Archivos estáticos
├── templates/           # Plantillas HTML
├── tools_functions/     # Funciones de herramientas
├── chains/              # Cadenas de LangChain
└── messages/            # Gestión de mensajes
```

## 🔌 API Endpoints

### Chatbot
- `GET /agent` - Probar el chatbot
- `POST /api/chatbot/get` - Obtener configuración del chatbot
- `POST /api/chatbot/update` - Actualizar configuración
- `POST /api/chatbot/enable_user` - Habilitar usuario
- `POST /api/chatbot/disable_user` - Deshabilitar usuario

### Productos
- `GET /load_verctor` - Cargar productos al vector store
- `GET /search_product_vector` - Buscar productos
- `GET /register_products` - Registrar productos

### WebSocket
- `WS /ws` - Conexión WebSocket
- `GET /ws/status` - Estado de WebSocket
- `POST /ws/broadcast` - Enviar mensaje broadcast

### Campañas
- `POST /api/chatbot/campaign` - Crear campaña
- `GET /api/chatbot/campaigns` - Obtener campañas
- `POST /api/chatbot/upload-base64-image/` - Subir imagen

## 🤖 Funcionalidades del Chatbot

### Personalidad Dominicana
- Lenguaje casual y directo
- Uso de tuteo
- Expresiones dominicanas
- Eficiencia en la resolución

### Gestión de Productos
- Búsqueda inteligente de productos
- Verificación de disponibilidad
- Sugerencia de alternativas
- Gestión de inventario

### Carrito de Compras
- Agregar productos
- Ver carrito actual
- Modificar cantidades
- Finalizar compra

### Campañas de Marketing
- Envío masivo de mensajes
- Imágenes promocionales
- Botones de acción
- Seguimiento de campañas

## 📱 Integración con WhatsApp

El chatbot se integra con WhatsApp Business API para:
- Recibir mensajes de clientes
- Enviar respuestas automáticas
- Gestionar campañas promocionales
- Enviar notificaciones de carrito abandonado

## 🔄 Cron Jobs

- **Carrito Abandonado**: Ejecuta cada 30 minutos
- Verifica carritos sin completar
- Envía recordatorios automáticos

## 🚀 Despliegue

### Railway
El proyecto incluye configuración para Railway:

```json
{
  "build": {
    "builder": "nixpacks"
  },
  "deploy": {
    "startCommand": "python main.py",
    "healthcheckPath": "/",
    "healthcheckTimeout": 300,
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

## 🛡️ Seguridad

- Validación de entrada
- Manejo de errores robusto
- CORS configurado
- Middleware de logging

## 📊 Monitoreo

- Logs de requests HTTP
- Estado de WebSocket
- Métricas de campañas
- Errores de base de datos

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 📞 Soporte

Para soporte técnico o preguntas sobre el proyecto, contacta al equipo de desarrollo.

---

**QuickieBot** - ¡Al grano! 🍺🛒🔥
