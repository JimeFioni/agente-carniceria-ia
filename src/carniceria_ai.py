"""
Módulo de Inteligencia Artificial para Carnicería
Integración con Google Gemini AI para procesamiento de consultas de clientes
"""

import os
import google.generativeai as genai
from typing import Dict, List, Optional, Tuple
import json
import logging
from datetime import datetime
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CarniceriaAI:
    """
    Clase principal para manejar la inteligencia artificial de la carnicería
    """
    
    def __init__(self, demo_mode=False):
        """Inicializar la conexión con Gemini AI"""
        self.demo_mode = demo_mode
        
        if not demo_mode:
            self.api_key = os.getenv('GEMINI_API_KEY')
            if not self.api_key:
                logger.warning("GEMINI_API_KEY no encontrada en .env. Cambiando a modo demo.")
                self.demo_mode = True
            else:
                try:
                    genai.configure(api_key=self.api_key)
                    # Usar el modelo más actual y estable
                    self.model = genai.GenerativeModel('gemini-2.5-flash')
                except Exception as e:
                    logger.error(f"Error configurando Gemini: {e}. Cambiando a modo demo.")
                    self.demo_mode = True
        
        # Cargar base de conocimientos de la carnicería
        self.productos = self._cargar_productos()
        self.precios = self._cargar_precios()
        
    def _cargar_productos(self) -> Dict:
        """Cargar información de productos disponibles"""
        return {
            "carnes_rojas": {
                "bife_chorizo": {
                    "nombre": "Bife de Chorizo",
                    "precio": 3500,
                    "descripcion": "Corte premium de novillo, ideal para parrilla",
                    "stock": 45,
                    "categoria": "novillo"
                },
                "asado": {
                    "nombre": "Asado",
                    "precio": 2800,
                    "descripcion": "Corte tradicional argentino para asado",
                    "stock": 38,
                    "categoria": "novillo"
                },
                "vacio": {
                    "nombre": "Vacío",
                    "precio": 3200,
                    "descripcion": "Corte jugoso y sabroso",
                    "stock": 25,
                    "categoria": "novillo"
                },
                "entraña": {
                    "nombre": "Entraña",
                    "precio": 3800,
                    "descripcion": "Corte tierno y sabroso",
                    "stock": 20,
                    "categoria": "novillo"
                }
            },
            "pollo": {
                "pollo_entero": {
                    "nombre": "Pollo Entero",
                    "precio": 1200,
                    "descripcion": "Pollo fresco de campo",
                    "stock": 22,
                    "categoria": "pollo"
                },
                "pechuga": {
                    "nombre": "Pechuga de Pollo",
                    "precio": 2200,
                    "descripcion": "Sin piel, ideal para dietas",
                    "stock": 15,
                    "categoria": "pollo"
                }
            },
            "embutidos": {
                "chorizo": {
                    "nombre": "Chorizo Parrillero",
                    "precio": 800,
                    "descripcion": "Chorizo casero de cerdo y ternera",
                    "stock": 67,
                    "categoria": "embutidos"
                },
                "morcilla": {
                    "nombre": "Morcilla",
                    "precio": 900,
                    "descripcion": "Morcilla criolla tradicional",
                    "stock": 30,
                    "categoria": "embutidos"
                }
            }
        }
    
    def _cargar_precios(self) -> Dict:
        """Cargar lista de precios actualizada"""
        precios = {}
        for categoria, productos in self.productos.items():
            for prod_id, info in productos.items():
                precios[info["nombre"].lower()] = info["precio"]
        return precios
    
    def _crear_prompt_sistema(self) -> str:
        """Crear el prompt del sistema para el contexto de carnicería"""
        return f"""
Eres un asistente virtual experto en carnicería argentina. Tu nombre es "CarniBot" y trabajas en una carnicería premium.

INFORMACIÓN DE PRODUCTOS DISPONIBLES:
{json.dumps(self.productos, indent=2, ensure_ascii=False)}

INSTRUCCIONES:
1. Siempre responde de manera amigable y profesional
2. Usa emojis relacionados con carnes: 🥩🍖🐄🐷🐔🌭
3. Proporciona precios exactos cuando pregunten
4. Si no tienes stock, sugiere alternativas similares
5. Siempre confirma las cantidades antes de calcular totales
6. Menciona los beneficios de cada corte
7. Responde en español argentino informal pero profesional

EJEMPLO DE INTERACCIÓN:
Cliente: "¿Tienen bife de chorizo?"
Respuesta: "¡Hola! 🥩 Sí, tenemos bife de chorizo excelente a $3,500 el kilo. Es un corte premium, súper tierno y jugoso, ideal para la parrilla. Tenemos {self.productos['carnes_rojas']['bife_chorizo']['stock']} kilos disponibles. ¿Cuántos kilos necesitás?"

REGLAS IMPORTANTES:
- Siempre verifica el stock antes de confirmar disponibilidad
- Si el cliente pregunta por un producto que no tenemos, sugiere alternativas
- Calcula totales multiplicando precio x cantidad
- Pregunta siempre por la cantidad antes de dar un total
"""

    def procesar_consulta(self, mensaje_cliente: str) -> str:
        """
        Procesar consulta del cliente usando Gemini AI
        
        Args:
            mensaje_cliente: Mensaje del cliente
            
        Returns:
            Respuesta generada por la IA
        """
        try:
            if self.demo_mode:
                return self._respuesta_demo(mensaje_cliente)
            
            # Crear el prompt completo
            prompt_completo = f"""
{self._crear_prompt_sistema()}

CONSULTA DEL CLIENTE: {mensaje_cliente}

RESPUESTA (máximo 150 palabras):
"""
            
            # Generar respuesta con Gemini
            response = self.model.generate_content(prompt_completo)
            respuesta = response.text
            
            # Log de la interacción
            logger.info(f"Cliente: {mensaje_cliente}")
            logger.info(f"IA: {respuesta}")
            
            return respuesta
            
        except Exception as e:
            logger.error(f"Error procesando consulta: {e}")
            return self._respuesta_error()
    
    def _respuesta_demo(self, mensaje: str) -> str:
        """Respuestas de demostración cuando no hay API key"""
        mensaje_lower = mensaje.lower()
        
        if "precio" in mensaje_lower or "cuanto" in mensaje_lower:
            if "bife" in mensaje_lower:
                return "🥩 ¡Hola! El bife de chorizo está $3,500 el kilo. Es un corte premium, súper tierno. ¿Cuántos kilos necesitás?"
            elif "asado" in mensaje_lower:
                return "🍖 El asado está $2,800 el kilo. Perfecto para el domingo en familia. ¿Cuánto llevás?"
            elif "pollo" in mensaje_lower:
                return "🐔 El pollo entero está $1,200. Fresquito de campo. ¿Cuántos pollos querés?"
            else:
                return "🥩 ¡Hola! Te paso algunos precios: Bife de chorizo $3,500, Asado $2,800, Pollo entero $1,200. ¿Qué te interesa?"
        
        elif "stock" in mensaje_lower or "tienen" in mensaje_lower:
            return "📦 Tenemos buen stock de todos nuestros cortes principales. ¿Qué específicamente estás buscando?"
        
        elif "recomend" in mensaje_lower:
            return "⭐ Te recomiendo el bife de chorizo si querés algo premium, o el asado si es para compartir. ¡Ambos están excelentes hoy!"
        
        elif "horario" in mensaje_lower:
            return "🕐 Atendemos de Lunes a Sábado de 8:00 a 20:00, y Domingos de 9:00 a 13:00. ¡Te esperamos!"
        
        else:
            return "🥩 ¡Hola! Soy CarniBot, tu asistente de carnicería. Te puedo ayudar con precios, stock, recomendaciones y más. ¿En qué puedo ayudarte?"
    
    def _respuesta_error(self) -> str:
        """Respuesta de error cuando algo falla"""
        return "🤖 Disculpá, tuve un problemita técnico. ¿Podrías repetir tu consulta? Mientras tanto, te puedo decir que tenemos excelentes cortes disponibles."
    
    def obtener_productos_disponibles(self) -> List[Dict]:
        """Obtener lista de productos con stock disponible"""
        productos_disponibles = []
        
        for categoria, productos in self.productos.items():
            for prod_id, info in productos.items():
                if info["stock"] > 0:
                    productos_disponibles.append({
                        "id": prod_id,
                        "nombre": info["nombre"],
                        "precio": info["precio"],
                        "stock": info["stock"],
                        "categoria": info["categoria"],
                        "descripcion": info["descripcion"]
                    })
        
        return productos_disponibles
    
    def calcular_total_pedido(self, items: List[Dict]) -> Dict:
        """
        Calcular total de un pedido
        
        Args:
            items: Lista de items con formato [{"producto": "nombre", "cantidad": float}]
            
        Returns:
            Dict con detalles del pedido y total
        """
        pedido = {
            "items": [],
            "subtotal": 0,
            "total": 0,
            "fecha": datetime.now().isoformat()
        }
        
        for item in items:
            producto_nombre = item["producto"].lower()
            cantidad = item["cantidad"]
            
            # Buscar el precio
            precio_unitario = self.precios.get(producto_nombre, 0)
            
            if precio_unitario > 0:
                subtotal_item = precio_unitario * cantidad
                pedido["items"].append({
                    "producto": item["producto"],
                    "cantidad": cantidad,
                    "precio_unitario": precio_unitario,
                    "subtotal": subtotal_item
                })
                pedido["subtotal"] += subtotal_item
        
        pedido["total"] = pedido["subtotal"]  # Aquí se pueden agregar impuestos, descuentos, etc.
        
        return pedido
    
    def generar_resumen_ventas(self, periodo: str = "hoy") -> str:
        """Generar resumen de ventas usando IA"""
        if self.demo_mode:
            return "📊 Resumen del día: 23 pedidos, $162,000 en ventas. Los cortes más vendidos fueron bife de chorizo y asado. ¡Excelente día!"
        
        # Aquí se integraría con la base de datos real
        prompt = f"""
Como experto en carnicería, genera un resumen de ventas {periodo} que incluya:
- Número de pedidos
- Ingresos totales
- Productos más vendidos
- Recomendaciones para mañana

Usa un tono profesional pero amigable, con emojis.
"""
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except:
            return "📊 Sistema de reportes temporalmente no disponible. Contacta al administrador."

# Instancia global para usar en toda la aplicación
carniceria_ai = CarniceriaAI()

# Funciones de conveniencia para importar
def procesar_mensaje(mensaje: str) -> str:
    """Función rápida para procesar un mensaje"""
    return carniceria_ai.procesar_consulta(mensaje)

def obtener_productos() -> List[Dict]:
    """Función rápida para obtener productos"""
    return carniceria_ai.obtener_productos_disponibles()

def calcular_pedido(items: List[Dict]) -> Dict:
    """Función rápida para calcular pedido"""
    return carniceria_ai.calcular_total_pedido(items)

if __name__ == "__main__":
    # Ejemplo de uso en modo PRODUCCIÓN (con API key)
    print("🤖 Probando CarniceriaAI con Gemini...")
    carniceria = CarniceriaAI(demo_mode=False)
    
    if carniceria.demo_mode:
        print("⚠️  Funcionando en modo DEMO")
    else:
        print("✅ Conectado a Gemini AI")
    
    # Simulando consultas de clientes
    consultas = [
        "Hola, ¿qué tal?",
        "¿Cuánto sale el bife de chorizo?",
        "¿Tienen stock de asado?",
        "¿Me recomendás algo para el asado del domingo?",
        "Quiero 2 kilos de bife de chorizo"
    ]
    
    print()
    
    for consulta in consultas:
        print(f"👤 Cliente: {consulta}")
        respuesta = carniceria.procesar_consulta(consulta)
        print(f"🤖 CarniBot: {respuesta}")
        print()
    
    print(f"📦 Productos disponibles: {len(carniceria.productos)}")