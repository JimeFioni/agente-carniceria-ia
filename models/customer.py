"""
Modelo de Cliente
Definición de la estructura de datos para clientes
"""

from pydantic import BaseModel, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class CustomerLevel(str, Enum):
    """Niveles de cliente"""
    NUEVO = "nuevo"
    REGULAR = "regular"
    PREMIUM = "premium"
    VIP = "vip"

class Customer(BaseModel):
    """Modelo de cliente"""
    
    telefono: str  # Primary key
    nombre: Optional[str] = ""
    email: Optional[str] = ""
    direccion: Optional[str] = ""
    fecha_registro: datetime = datetime.now()
    ultima_interaccion: Optional[datetime] = None
    total_pedidos: int = 0
    total_gastado: float = 0.0
    nivel: CustomerLevel = CustomerLevel.NUEVO
    activo: bool = True
    preferencias: Dict[str, Any] = {}
    notas: Optional[str] = ""
    
    @validator('telefono')
    def validate_telefono(cls, v):
        # Limpiar y validar formato de teléfono
        telefono_limpio = ''.join(filter(str.isdigit, v))
        
        if len(telefono_limpio) < 10:
            raise ValueError('Número de teléfono inválido')
        
        # Agregar código de país si no lo tiene
        if not telefono_limpio.startswith('54'):
            telefono_limpio = '549' + telefono_limpio
        
        return '+' + telefono_limpio
    
    def update_interaction(self):
        """Actualizar última interacción"""
        self.ultima_interaccion = datetime.now()
    
    def add_order(self, order_total: float):
        """Agregar pedido al historial del cliente"""
        self.total_pedidos += 1
        self.total_gastado += order_total
        self.update_interaction()
        self.update_level()
    
    def update_level(self):
        """Actualizar nivel del cliente basado en pedidos y gasto"""
        if self.total_pedidos >= 20 or self.total_gastado >= 100000:
            self.nivel = CustomerLevel.VIP
        elif self.total_pedidos >= 10 or self.total_gastado >= 50000:
            self.nivel = CustomerLevel.PREMIUM
        elif self.total_pedidos >= 3 or self.total_gastado >= 10000:
            self.nivel = CustomerLevel.REGULAR
        else:
            self.nivel = CustomerLevel.NUEVO
    
    def get_discount_percentage(self) -> float:
        """Obtener porcentaje de descuento basado en nivel"""
        discounts = {
            CustomerLevel.NUEVO: 0.0,
            CustomerLevel.REGULAR: 5.0,
            CustomerLevel.PREMIUM: 10.0,
            CustomerLevel.VIP: 15.0
        }
        return discounts.get(self.nivel, 0.0)
    
    def get_welcome_message(self) -> str:
        """Obtener mensaje de bienvenida personalizado"""
        if self.nombre:
            if self.nivel == CustomerLevel.VIP:
                return f"¡Hola {self.nombre}! 👑 Bienvenido/a, cliente VIP. ¿En qué puedo ayudarte hoy?"
            elif self.nivel == CustomerLevel.PREMIUM:
                return f"¡Hola {self.nombre}! 🌟 Bienvenido/a, cliente Premium. ¿Qué necesitas?"
            elif self.nivel == CustomerLevel.REGULAR:
                return f"¡Hola {self.nombre}! 😊 ¿En qué puedo ayudarte?"
            else:
                return f"¡Hola {self.nombre}! 👋 ¿En qué puedo ayudarte?"
        else:
            return "¡Hola! 👋 Bienvenido/a a nuestra carnicería. ¿En qué puedo ayudarte?"
    
    def set_preference(self, key: str, value: Any):
        """Establecer preferencia del cliente"""
        self.preferencias[key] = value
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        """Obtener preferencia del cliente"""
        return self.preferencias.get(key, default)
    
    def get_days_since_last_order(self) -> Optional[int]:
        """Obtener días desde último pedido"""
        if self.ultima_interaccion:
            delta = datetime.now() - self.ultima_interaccion
            return delta.days
        return None
    
    def is_returning_customer(self) -> bool:
        """Verificar si es cliente recurrente"""
        return self.total_pedidos > 0
    
    def needs_retention(self, days_threshold: int = 30) -> bool:
        """Verificar si necesita estrategia de retención"""
        days_since_last = self.get_days_since_last_order()
        return days_since_last is not None and days_since_last > days_threshold
    
    def get_stats(self) -> Dict[str, Any]:
        """Obtener estadísticas del cliente"""
        avg_order = self.total_gastado / self.total_pedidos if self.total_pedidos > 0 else 0
        
        return {
            "total_pedidos": self.total_pedidos,
            "total_gastado": self.total_gastado,
            "promedio_pedido": avg_order,
            "nivel": self.nivel.value,
            "descuento_disponible": self.get_discount_percentage(),
            "dias_desde_ultimo_pedido": self.get_days_since_last_order(),
            "cliente_recurrente": self.is_returning_customer(),
            "necesita_retencion": self.needs_retention()
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convertir a diccionario"""
        return {
            "telefono": self.telefono,
            "nombre": self.nombre,
            "email": self.email,
            "direccion": self.direccion,
            "fecha_registro": self.fecha_registro.isoformat(),
            "ultima_interaccion": self.ultima_interaccion.isoformat() if self.ultima_interaccion else None,
            "total_pedidos": self.total_pedidos,
            "total_gastado": self.total_gastado,
            "nivel": self.nivel.value,
            "activo": self.activo,
            "preferencias": self.preferencias,
            "notas": self.notas,
            "stats": self.get_stats()
        }
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
