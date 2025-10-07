"""
Configuración principal del proyecto
Carga variables de entorno y configuraciones centralizadas
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

class Settings:
    """Configuración centralizada del proyecto"""
    
    def __init__(self):
        # Configuración básica
        self.app_name = "Agente de Ventas IA - Carnicería Premium"
        self.version = "1.0.0"
        self.debug = os.getenv("DEBUG", "False").lower() == "true"
        
        # Servidor
        self.host = os.getenv("HOST", "0.0.0.0")
        self.port = int(os.getenv("PORT", "8000"))
        
        # Streamlit
        self.streamlit_port = int(os.getenv("STREAMLIT_PORT", "8501"))
        
        # WhatsApp Business API
        self.whatsapp_access_token = os.getenv("WHATSAPP_ACCESS_TOKEN", "")
        self.whatsapp_phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")
        self.whatsapp_business_account_id = os.getenv("WHATSAPP_BUSINESS_ACCOUNT_ID", "")
        self.whatsapp_webhook_verify_token = os.getenv("WHATSAPP_WEBHOOK_VERIFY_TOKEN", "")
        self.whatsapp_api_version = os.getenv("WHATSAPP_API_VERSION", "v17.0")
        
        # Google Gemini AI
        self.gemini_api_key = os.getenv("GEMINI_API_KEY", "")
        self.vertex_ai_project_id = os.getenv("VERTEX_AI_PROJECT_ID", "")
        self.vertex_ai_location = os.getenv("VERTEX_AI_LOCATION", "us-central1")
        
        # Google Sheets
        self.google_sheets_id = os.getenv("GOOGLE_SHEETS_ID", "")
        self.google_service_account_file = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "config/service-account.json")
        self.products_sheet_name = os.getenv("PRODUCTS_SHEET_NAME", "Productos")
        self.orders_sheet_name = os.getenv("ORDERS_SHEET_NAME", "Pedidos")
        self.customers_sheet_name = os.getenv("CUSTOMERS_SHEET_NAME", "Clientes")
        
        # Stripe Payments
        self.stripe_secret_key = os.getenv("STRIPE_SECRET_KEY", "")
        self.stripe_publishable_key = os.getenv("STRIPE_PUBLISHABLE_KEY", "")
        self.stripe_webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET", "")
        
        # Configuración de negocio
        self.business_name = os.getenv("BUSINESS_NAME", "Carnicería Premium")
        self.business_phone = os.getenv("BUSINESS_PHONE", "+5491123456789")
        self.business_address = os.getenv("BUSINESS_ADDRESS", "Buenos Aires, Argentina")
        self.currency = os.getenv("CURRENCY", "ARS")
        self.timezone = os.getenv("TIMEZONE", "America/Argentina/Buenos_Aires")
        
        # Configuración de carrito
        self.max_cart_items = int(os.getenv("MAX_CART_ITEMS", "20"))
        self.cart_expiration_hours = int(os.getenv("CART_EXPIRATION_HOURS", "24"))
        self.free_shipping_minimum = float(os.getenv("FREE_SHIPPING_MINIMUM", "10000.0"))
        
        # Archivos locales
        self.products_csv_file = os.getenv("PRODUCTS_CSV_FILE", "carniceria_productos.csv")
        
        # Configuración de logs
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        self.log_file = os.getenv("LOG_FILE", "logs/app.log")

# Instancia global de configuración
settings = Settings()

def get_settings() -> Settings:
    """Obtener configuración singleton"""
    return settings

# Configuración de mensajes predefinidos
class Messages:
    """Mensajes predefinidos para el bot"""
    
    WELCOME = "¡Hola! 👋 Bienvenido a {business_name}. Soy tu asistente virtual. ¿En qué puedo ayudarte hoy?"
    
    HELP = """
🤖 Puedo ayudarte con:

🥩 Ver productos por categoría
💰 Consultar precios
🛒 Armar tu carrito
📦 Hacer pedidos
💳 Procesar pagos
🎯 Ver ofertas especiales

¿Qué necesitas?
    """
    
    PRODUCT_NOT_FOUND = "No encontré ese producto. ¿Podrías ser más específico o ver nuestro catálogo completo?"
    
    CART_EMPTY = "Tu carrito está vacío. ¿Te gustaría ver nuestros productos?"
    
    ORDER_CONFIRMED = "¡Pedido confirmado! 🎉 Te enviaremos los detalles por WhatsApp. Gracias por elegir {business_name}."
    
    PAYMENT_LINK = "💳 Aquí tienes tu link de pago seguro: {payment_url}"
    
    ERROR_GENERIC = "Disculpa, hubo un error. ¿Podrías intentar nuevamente?"
    
    GOODBYE = "¡Gracias por contactarnos! 🙏 Que tengas un excelente día."

# Función para obtener mensajes formateados
def get_message(key: str, **kwargs) -> str:
    """Obtener mensaje predefinido con formato"""
    message = getattr(Messages, key, Messages.ERROR_GENERIC)
    return message.format(
        business_name=settings.business_name,
        **kwargs
    )