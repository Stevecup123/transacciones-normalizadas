"""
Clase base para todas las skills.
"""

from abc import ABC, abstractmethod
from typing import Any

class BaseSkill(ABC):
    """
    Clase base abstracta para todas las skills.
    Todas las skills deben implementar ejecutar().
    """
    
    def __init__(self, nombre: str = "BaseSkill"):
        self.nombre = nombre
    
    @abstractmethod
    def ejecutar(self, entrada: Any) -> Any:
        """
        Ejecuta la skill.
        
        Args:
            entrada: Datos de entrada
            
        Returns:
            Resultado de la skill
        """
        pass
    
    def obtener_nombre(self) -> str:
        return self.nombre