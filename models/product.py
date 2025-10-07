"""
Modelo de Producto
Definición de la estructura de datos para productos
"""

from pydantic import BaseModel, validator
from typing import Optional, Dict, Any
from decimal import Decimal
from datetime import datetime

class Product(BaseModel):
    """Modelo de producto de la carnicería"""
    
    id: int
    categoria: str
    producto: str
    descripcion: Optional[str] = ""
    precio: float
    stock: int
    unidad: str = "Kg"
    activo: bool = True
    fecha_actualizacion: Optional[datetime] = None
    
    @validator('precio')
    def validate_precio(cls, v):
        if v <= 0:
            raise ValueError('El precio debe ser mayor a 0')
        return v
    
    @validator('stock')
    def validate_stock(cls, v):
        if v < 0:
            raise ValueError('El stock no puede ser negativo')
        return v
    
    @validator('categoria')
    def validate_categoria(cls, v):
        categorias_validas = ['Pollo', 'Cerdo', 'Novillo', 'Cordero', 'Embutidos', 'Otros']
        if v not in categorias_validas:
            # Permitir categorías no validadas pero registrar
            pass
        return v
    
    def get_precio_formateado(self) -> str:
        """Obtener precio formateado"""
        return f"${self.precio:,.2f}"
    
    def is_stock_bajo(self, umbral: int = 10) -> bool:
        """Verificar si el stock está bajo"""
        return self.stock < umbral
    
    def is_stock_alto(self, umbral: int = 30) -> bool:
        """Verificar si el stock está alto"""
        return self.stock > umbral
    
    def to_dict(self) -> Dict[str, Any]:
        """Convertir a diccionario"""
        return {
            "id": self.id,
            "categoria": self.categoria,
            "producto": self.producto,
            "descripcion": self.descripcion,
            "precio": self.precio,
            "stock": self.stock,
            "unidad": self.unidad,
            "activo": self.activo,
            "precio_formateado": self.get_precio_formateado(),
            "stock_status": self.get_stock_status()
        }
    
    def get_stock_status(self) -> str:
        """Obtener estado del stock"""
        if self.is_stock_bajo():
            return "bajo"
        elif self.is_stock_alto():
            return "alto"
        else:
            return "normal"
    
    def calculate_total(self, cantidad: float) -> float:
        """Calcular total para una cantidad"""
        return self.precio * cantidad
    
    def update_stock(self, nueva_cantidad: int):
        """Actualizar stock"""
        self.stock = nueva_cantidad
        self.fecha_actualizacion = datetime.now()
    
    def reduce_stock(self, cantidad: int):
        """Reducir stock"""
        if cantidad > self.stock:
            raise ValueError(f"Stock insuficiente. Disponible: {self.stock}, Solicitado: {cantidad}")
        self.stock -= cantidad
        self.fecha_actualizacion = datetime.now()
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
