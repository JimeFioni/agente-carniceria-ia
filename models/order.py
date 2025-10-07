"""
Modelo de Pedido
Definición de la estructura de datos para pedidos
"""

from pydantic import BaseModel, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class OrderStatus(str, Enum):
    """Estados posibles del pedido"""
    PENDIENTE = "pendiente"
    CONFIRMADO = "confirmado"
    PREPARANDO = "preparando"
    LISTO = "listo"
    ENTREGADO = "entregado"
    CANCELADO = "cancelado"
    PAGADO = "pagado"

class OrderItem(BaseModel):
    """Item del pedido"""
    producto_id: int
    producto_nombre: str
    cantidad: float
    precio_unitario: float
    subtotal: float
    unidad: str = "Kg"
    
    def calculate_subtotal(self) -> float:
        """Calcular subtotal del item"""
        return self.cantidad * self.precio_unitario

class Order(BaseModel):
    """Modelo de pedido"""
    
    id: str
    cliente_telefono: str
    cliente_nombre: Optional[str] = ""
    items: List[OrderItem] = []
    subtotal: float = 0.0
    descuento: float = 0.0
    envio: float = 0.0
    total: float = 0.0
    estado: OrderStatus = OrderStatus.PENDIENTE
    fecha_creacion: datetime = datetime.now()
    fecha_actualizacion: Optional[datetime] = None
    notas: Optional[str] = ""
    direccion_entrega: Optional[str] = ""
    metodo_pago: Optional[str] = ""
    payment_intent_id: Optional[str] = ""
    
    def add_item(self, item: OrderItem):
        """Agregar item al pedido"""
        # Verificar si el producto ya existe
        existing_item = next(
            (i for i in self.items if i.producto_id == item.producto_id), 
            None
        )
        
        if existing_item:
            # Actualizar cantidad del item existente
            existing_item.cantidad += item.cantidad
            existing_item.subtotal = existing_item.calculate_subtotal()
        else:
            # Agregar nuevo item
            item.subtotal = item.calculate_subtotal()
            self.items.append(item)
        
        self.calculate_totals()
    
    def remove_item(self, producto_id: int):
        """Remover item del pedido"""
        self.items = [item for item in self.items if item.producto_id != producto_id]
        self.calculate_totals()
    
    def update_item_quantity(self, producto_id: int, nueva_cantidad: float):
        """Actualizar cantidad de un item"""
        item = next(
            (i for i in self.items if i.producto_id == producto_id), 
            None
        )
        
        if item:
            if nueva_cantidad <= 0:
                self.remove_item(producto_id)
            else:
                item.cantidad = nueva_cantidad
                item.subtotal = item.calculate_subtotal()
                self.calculate_totals()
    
    def calculate_totals(self):
        """Calcular totales del pedido"""
        self.subtotal = sum(item.subtotal for item in self.items)
        
        # Aplicar descuento
        subtotal_con_descuento = self.subtotal - self.descuento
        
        # Calcular envío (gratis si supera mínimo)
        from config import settings
        if subtotal_con_descuento >= settings.free_shipping_minimum:
            self.envio = 0.0
        else:
            self.envio = 500.0  # Costo fijo de envío
        
        self.total = subtotal_con_descuento + self.envio
        self.fecha_actualizacion = datetime.now()
    
    def apply_discount(self, descuento: float, tipo: str = "monto"):
        """Aplicar descuento al pedido"""
        if tipo == "porcentaje":
            self.descuento = self.subtotal * (descuento / 100)
        else:
            self.descuento = descuento
        
        self.calculate_totals()
    
    def get_items_count(self) -> int:
        """Obtener cantidad total de items"""
        return len(self.items)
    
    def get_total_quantity(self) -> float:
        """Obtener cantidad total de productos"""
        return sum(item.cantidad for item in self.items)
    
    def is_empty(self) -> bool:
        """Verificar si el pedido está vacío"""
        return len(self.items) == 0
    
    def update_status(self, nuevo_estado: OrderStatus):
        """Actualizar estado del pedido"""
        self.estado = nuevo_estado
        self.fecha_actualizacion = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convertir a diccionario"""
        return {
            "id": self.id,
            "cliente_telefono": self.cliente_telefono,
            "cliente_nombre": self.cliente_nombre,
            "items": [item.dict() for item in self.items],
            "subtotal": self.subtotal,
            "descuento": self.descuento,
            "envio": self.envio,
            "total": self.total,
            "estado": self.estado.value,
            "fecha_creacion": self.fecha_creacion.isoformat(),
            "fecha_actualizacion": self.fecha_actualizacion.isoformat() if self.fecha_actualizacion else None,
            "notas": self.notas,
            "direccion_entrega": self.direccion_entrega,
            "metodo_pago": self.metodo_pago,
            "items_count": self.get_items_count(),
            "total_quantity": self.get_total_quantity()
        }
    
    def get_summary(self) -> str:
        """Obtener resumen del pedido para WhatsApp"""
        summary = f"📋 *Resumen del Pedido #{self.id}*\n\n"
        
        for item in self.items:
            summary += f"🥩 {item.producto_nombre}\n"
            summary += f"   {item.cantidad} {item.unidad} × ${item.precio_unitario:,.2f} = ${item.subtotal:,.2f}\n\n"
        
        summary += f"💰 *Subtotal:* ${self.subtotal:,.2f}\n"
        
        if self.descuento > 0:
            summary += f"🎯 *Descuento:* -${self.descuento:,.2f}\n"
        
        summary += f"🚚 *Envío:* ${self.envio:,.2f}\n"
        summary += f"💳 *TOTAL:* ${self.total:,.2f}\n"
        
        return summary
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
