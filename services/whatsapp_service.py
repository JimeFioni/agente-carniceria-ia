"""
Servicio de WhatsApp Business API
Manejo de mensajes, webhooks y comunicación con clientes
"""

import requests
import json
import logging
from typing import Optional, Dict, List, Any
from config import settings

logger = logging.getLogger(__name__)

class WhatsAppService:
    """Servicio para integración con WhatsApp Business API"""
    
    def __init__(self):
        self.access_token = settings.whatsapp_access_token
        self.phone_number_id = settings.whatsapp_phone_number_id
        self.business_account_id = settings.whatsapp_business_account_id
        self.verify_token = settings.whatsapp_webhook_verify_token
        self.api_version = settings.whatsapp_api_version
        self.base_url = f"https://graph.facebook.com/{self.api_version}"
        
        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
    
    async def verify_webhook(self, request) -> Dict[str, Any]:
        """Verificar webhook de WhatsApp"""
        try:
            mode = request.query_params.get("hub.mode")
            token = request.query_params.get("hub.verify_token")
            challenge = request.query_params.get("hub.challenge")
            
            if mode == "subscribe" and token == self.verify_token:
                logger.info("Webhook verificado exitosamente")
                return {"hub.challenge": challenge}
            else:
                logger.warning("Token de verificación inválido")
                return {"error": "Token inválido"}
                
        except Exception as e:
            logger.error(f"Error verificando webhook: {e}")
            return {"error": str(e)}
    
    def parse_webhook_data(self, body: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parsear datos del webhook"""
        try:
            entry = body.get("entry", [])
            if not entry:
                return None
            
            changes = entry[0].get("changes", [])
            if not changes:
                return None
            
            value = changes[0].get("value", {})
            messages = value.get("messages", [])
            
            if not messages:
                return None
            
            message = messages[0]
            
            return {
                "from": message.get("from"),
                "id": message.get("id"),
                "timestamp": message.get("timestamp"),
                "type": message.get("type"),
                "text": message.get("text", {}).get("body", ""),
                "voice": message.get("voice"),
                "image": message.get("image"),
                "document": message.get("document"),
                "interactive": message.get("interactive")
            }
            
        except Exception as e:
            logger.error(f"Error parseando webhook: {e}")
            return None
    
    async def send_message(
        self, 
        to: str, 
        message: str, 
        buttons: Optional[List[Dict[str, str]]] = None,
        list_items: Optional[List[Dict[str, Any]]] = None
    ) -> bool:
        """Enviar mensaje de texto"""
        try:
            url = f"{self.base_url}/{self.phone_number_id}/messages"
            
            payload = {
                "messaging_product": "whatsapp",
                "to": to,
                "type": "text",
                "text": {"body": message}
            }
            
            # Si hay botones, usar template interactivo
            if buttons:
                payload = self._create_button_message(to, message, buttons)
            elif list_items:
                payload = self._create_list_message(to, message, list_items)
            
            response = requests.post(url, json=payload, headers=self.headers)
            
            if response.status_code == 200:
                logger.info(f"Mensaje enviado a {to}")
                return True
            else:
                logger.error(f"Error enviando mensaje: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error en send_message: {e}")
            return False
    
    def _create_button_message(self, to: str, message: str, buttons: List[Dict[str, str]]) -> Dict[str, Any]:
        """Crear mensaje con botones interactivos"""
        button_components = []
        for i, button in enumerate(buttons[:3]):  # WhatsApp permite máximo 3 botones
            button_components.append({
                "type": "reply",
                "reply": {
                    "id": f"btn_{i}",
                    "title": button.get("title", "")[:20]  # Máximo 20 caracteres
                }
            })
        
        return {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "interactive",
            "interactive": {
                "type": "button",
                "body": {"text": message},
                "action": {
                    "buttons": button_components
                }
            }
        }
    
    def _create_list_message(self, to: str, message: str, list_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Crear mensaje con lista interactiva"""
        sections = [{
            "title": "Productos",
            "rows": []
        }]
        
        for i, item in enumerate(list_items[:10]):  # WhatsApp permite máximo 10 items
            sections[0]["rows"].append({
                "id": f"item_{i}",
                "title": item.get("title", "")[:24],  # Máximo 24 caracteres
                "description": item.get("description", "")[:72]  # Máximo 72 caracteres
            })
        
        return {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "interactive",
            "interactive": {
                "type": "list",
                "body": {"text": message},
                "action": {
                    "button": "Ver opciones",
                    "sections": sections
                }
            }
        }
    
    async def send_image(self, to: str, image_url: str, caption: str = "") -> bool:
        """Enviar imagen"""
        try:
            url = f"{self.base_url}/{self.phone_number_id}/messages"
            
            payload = {
                "messaging_product": "whatsapp",
                "to": to,
                "type": "image",
                "image": {
                    "link": image_url,
                    "caption": caption
                }
            }
            
            response = requests.post(url, json=payload, headers=self.headers)
            
            if response.status_code == 200:
                logger.info(f"Imagen enviada a {to}")
                return True
            else:
                logger.error(f"Error enviando imagen: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error en send_image: {e}")
            return False
    
    async def send_product_list(self, to: str, products: List[Dict[str, Any]]) -> bool:
        """Enviar lista de productos"""
        try:
            message = "🥩 Productos disponibles:\n\n"
            
            list_items = []
            for product in products[:10]:  # Límite de WhatsApp
                title = f"{product['producto']}"
                description = f"${product['precio']:,.2f} por {product['unidad']} - Stock: {product['stock']}"
                
                list_items.append({
                    "title": title,
                    "description": description,
                    "id": str(product['id'])
                })
                
                message += f"• {title}\n  {description}\n\n"
            
            # Enviar como lista interactiva si hay pocos productos
            if len(products) <= 5:
                return await self.send_message(to, message, list_items=list_items)
            else:
                return await self.send_message(to, message)
                
        except Exception as e:
            logger.error(f"Error enviando lista de productos: {e}")
            return False
    
    async def send_order_summary(self, to: str, order: Dict[str, Any]) -> bool:
        """Enviar resumen de pedido"""
        try:
            from models.order import Order
            
            # Si order es un dict, convertir a objeto Order
            if isinstance(order, dict):
                order_obj = Order(**order)
            else:
                order_obj = order
            
            message = order_obj.get_summary()
            
            # Agregar botones de acción
            buttons = [
                {"title": "✅ Confirmar"},
                {"title": "✏️ Modificar"},
                {"title": "❌ Cancelar"}
            ]
            
            return await self.send_message(to, message, buttons=buttons)
            
        except Exception as e:
            logger.error(f"Error enviando resumen de pedido: {e}")
            return False
    
    async def send_payment_link(self, to: str, payment_url: str, total: float) -> bool:
        """Enviar link de pago"""
        try:
            message = f"""
💳 *Link de Pago Seguro*

Total a pagar: ${total:,.2f}

Haz clic en el siguiente enlace para completar tu pago de forma segura:

{payment_url}

⚡ Pago procesado por Stripe
🔒 Transacción 100% segura
            """
            
            return await self.send_message(to, message)
            
        except Exception as e:
            logger.error(f"Error enviando link de pago: {e}")
            return False
    
    async def send_offer(self, to: str, offer: Dict[str, Any]) -> bool:
        """Enviar oferta especial"""
        try:
            message = f"""
🎯 *OFERTA ESPECIAL*

{offer.get('title', 'Oferta del día')}

{offer.get('description', '')}

💰 Descuento: {offer.get('discount', '10')}%
⏰ Válido hasta: {offer.get('valid_until', 'hoy')}

¿Te interesa? ¡Responde para hacer tu pedido!
            """
            
            buttons = [
                {"title": "😍 Me interesa"},
                {"title": "📱 Ver catálogo"},
                {"title": "❌ No, gracias"}
            ]
            
            return await self.send_message(to, message, buttons=buttons)
            
        except Exception as e:
            logger.error(f"Error enviando oferta: {e}")
            return False
    
    async def get_profile_info(self, phone_number: str) -> Optional[Dict[str, Any]]:
        """Obtener información del perfil del usuario"""
        try:
            url = f"{self.base_url}/{phone_number}"
            
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "name": data.get("name", ""),
                    "profile_pic": data.get("profile_pic", "")
                }
            else:
                logger.warning(f"No se pudo obtener perfil de {phone_number}")
                return None
                
        except Exception as e:
            logger.error(f"Error obteniendo perfil: {e}")
            return None
    
    def format_phone_number(self, phone: str) -> str:
        """Formatear número de teléfono para WhatsApp"""
        # Remover caracteres no numéricos
        cleaned = ''.join(filter(str.isdigit, phone))
        
        # Agregar código de país si no lo tiene
        if not cleaned.startswith('54'):
            cleaned = '549' + cleaned
        
        return cleaned
    
    async def mark_as_read(self, message_id: str) -> bool:
        """Marcar mensaje como leído"""
        try:
            url = f"{self.base_url}/{self.phone_number_id}/messages"
            
            payload = {
                "messaging_product": "whatsapp",
                "status": "read",
                "message_id": message_id
            }
            
            response = requests.post(url, json=payload, headers=self.headers)
            return response.status_code == 200
            
        except Exception as e:
            logger.error(f"Error marcando como leído: {e}")
            return False