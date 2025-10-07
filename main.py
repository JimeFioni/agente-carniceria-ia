"""
Aplicación principal FastAPI
Servidor backend del Agente de Ventas IA
"""

from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from contextlib import asynccontextmanager
import logging
from datetime import datetime

# Importar configuración y servicios
from config import settings, get_message
from services.whatsapp_service import WhatsAppService
from services.ai_service import AIService
from services.sheets_service import SheetsService
from services.cart_service import CartService
from services.payment_service import PaymentService
from services.offers_service import OffersService
from models.product import Product
from models.order import Order
from models.customer import Customer

# Configurar logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Inicializar servicios
whatsapp_service = WhatsAppService()
ai_service = AIService()
sheets_service = SheetsService()
cart_service = CartService()
payment_service = PaymentService()
offers_service = OffersService()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestión del ciclo de vida de la aplicación"""
    logger.info("🚀 Iniciando Agente de Ventas IA")
    
    # Inicializar servicios
    try:
        await sheets_service.initialize()
        logger.info("✅ Google Sheets inicializado")
        
        await ai_service.initialize()
        logger.info("✅ Gemini AI inicializado")
        
        logger.info("✅ Todos los servicios inicializados correctamente")
    except Exception as e:
        logger.error(f"❌ Error inicializando servicios: {e}")
    
    yield
    
    logger.info("🛑 Cerrando Agente de Ventas IA")

# Crear aplicación FastAPI
app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="API del Agente de Ventas IA para Carnicería Premium",
    lifespan=lifespan
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Endpoint raíz"""
    return {
        "message": f"Bienvenido al {settings.app_name}",
        "version": settings.version,
        "status": "active",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Health check del sistema"""
    return {
        "status": "healthy",
        "services": {
            "whatsapp": "active",
            "ai": "active", 
            "sheets": "active",
            "payments": "active"
        },
        "timestamp": datetime.now().isoformat()
    }

@app.post("/webhooks/whatsapp")
async def whatsapp_webhook(request: Request, background_tasks: BackgroundTasks):
    """Webhook para recibir mensajes de WhatsApp"""
    try:
        # Verificar token de verificación
        if request.method == "GET":
            return await whatsapp_service.verify_webhook(request)
        
        # Procesar mensaje entrante
        body = await request.json()
        logger.info(f"Mensaje WhatsApp recibido: {body}")
        
        # Procesar en background para respuesta rápida
        background_tasks.add_task(process_whatsapp_message, body)
        
        return {"status": "received"}
        
    except Exception as e:
        logger.error(f"Error en webhook WhatsApp: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def process_whatsapp_message(body: dict):
    """Procesar mensaje de WhatsApp en background"""
    try:
        # Extraer información del mensaje
        message_data = whatsapp_service.parse_webhook_data(body)
        
        if not message_data:
            return
        
        phone_number = message_data.get("from")
        message_text = message_data.get("text")
        message_type = message_data.get("type")
        
        if not phone_number or not message_text:
            return
        
        # Obtener o crear cliente
        customer = await sheets_service.get_or_create_customer(phone_number)
        
        # Procesar con IA
        ai_response = await ai_service.process_message(
            message_text, 
            phone_number, 
            customer
        )
        
        # Enviar respuesta
        await whatsapp_service.send_message(
            phone_number, 
            ai_response["message"],
            ai_response.get("buttons"),
            ai_response.get("list_items")
        )
        
        # Guardar interacción
        await sheets_service.log_interaction(
            phone_number, 
            message_text, 
            ai_response["message"]
        )
        
    except Exception as e:
        logger.error(f"Error procesando mensaje: {e}")

@app.post("/webhooks/stripe")
async def stripe_webhook(request: Request):
    """Webhook para eventos de Stripe"""
    try:
        body = await request.body()
        signature = request.headers.get("stripe-signature")
        
        event = payment_service.verify_webhook(body, signature)
        
        if event["type"] == "payment_intent.succeeded":
            # Procesar pago exitoso
            payment_intent = event["data"]["object"]
            await handle_successful_payment(payment_intent)
        
        elif event["type"] == "payment_intent.payment_failed":
            # Procesar pago fallido
            payment_intent = event["data"]["object"]
            await handle_failed_payment(payment_intent)
        
        return {"status": "processed"}
        
    except Exception as e:
        logger.error(f"Error en webhook Stripe: {e}")
        raise HTTPException(status_code=400, detail=str(e))

async def handle_successful_payment(payment_intent: dict):
    """Manejar pago exitoso"""
    try:
        # Obtener información del pedido
        order_id = payment_intent.get("metadata", {}).get("order_id")
        phone_number = payment_intent.get("metadata", {}).get("phone_number")
        
        if order_id and phone_number:
            # Actualizar estado del pedido
            await sheets_service.update_order_status(order_id, "pagado")
            
            # Enviar confirmación por WhatsApp
            message = get_message("ORDER_CONFIRMED")
            await whatsapp_service.send_message(phone_number, message)
            
    except Exception as e:
        logger.error(f"Error manejando pago exitoso: {e}")

async def handle_failed_payment(payment_intent: dict):
    """Manejar pago fallido"""
    try:
        phone_number = payment_intent.get("metadata", {}).get("phone_number")
        
        if phone_number:
            message = "❌ Tu pago no pudo procesarse. ¿Te gustaría intentar nuevamente?"
            await whatsapp_service.send_message(phone_number, message)
            
    except Exception as e:
        logger.error(f"Error manejando pago fallido: {e}")

# Endpoints de API REST

@app.get("/api/products")
async def get_products():
    """Obtener todos los productos"""
    try:
        products = await sheets_service.get_products()
        return {"products": products}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/products/{category}")
async def get_products_by_category(category: str):
    """Obtener productos por categoría"""
    try:
        products = await sheets_service.get_products_by_category(category)
        return {"products": products, "category": category}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/cart/{phone_number}")
async def get_cart(phone_number: str):
    """Obtener carrito de un cliente"""
    try:
        cart = cart_service.get_cart(phone_number)
        return {"cart": cart}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/cart/{phone_number}/add")
async def add_to_cart(phone_number: str, item: dict):
    """Agregar item al carrito"""
    try:
        cart = cart_service.add_item(
            phone_number, 
            item["product_id"], 
            item["quantity"]
        )
        return {"cart": cart, "message": "Producto agregado al carrito"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/orders")
async def create_order(order_data: dict):
    """Crear nuevo pedido"""
    try:
        order = await sheets_service.create_order(order_data)
        return {"order": order, "message": "Pedido creado exitosamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/payments/create-intent")
async def create_payment_intent(payment_data: dict):
    """Crear intención de pago"""
    try:
        payment_intent = payment_service.create_payment_intent(
            amount=payment_data["amount"],
            currency=payment_data.get("currency", "ars"),
            metadata=payment_data.get("metadata", {})
        )
        return {"payment_intent": payment_intent}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/offers/send")
async def send_offers(offer_data: dict):
    """Enviar ofertas a clientes"""
    try:
        result = await offers_service.send_offers(
            offer_type=offer_data.get("type", "general"),
            target_customers=offer_data.get("customers", "all")
        )
        return {"result": result, "message": "Ofertas enviadas"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analytics/metrics")
async def get_analytics():
    """Obtener métricas de analytics"""
    try:
        metrics = await sheets_service.get_analytics_metrics()
        return {"metrics": metrics}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Endpoints para testing y desarrollo
@app.post("/api/test/message")
async def test_message(data: dict):
    """Endpoint para testing de mensajes"""
    try:
        phone_number = data["phone_number"]
        message = data["message"]
        
        # Procesar con IA
        ai_response = await ai_service.process_message(message, phone_number)
        
        return {
            "input": message,
            "response": ai_response,
            "phone_number": phone_number
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )