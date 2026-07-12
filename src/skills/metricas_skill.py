"""
Skill que calcula metricas usando el metrics.py original.
"""

from typing import List, Dict, Any
from src.skills.base_skill import BaseSkill
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class MetricasSkill(BaseSkill):
    """Encapsula la logica de MetricsCalculator."""
    
    def __init__(self):
        super().__init__("MetricasSkill")
        try:
            from src.metrics import MetricsCalculator
            self.metrics = MetricsCalculator()
        except ImportError:
            self.metrics = None
            print("MetricsCalculator no encontrado")
    
    def ejecutar(self, entrada: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calcula metricas de una lista de transacciones.
        
        Args:
            entrada: Lista de transacciones validas
            
        Returns:
            Diccionario con las metricas calculadas
        """
        if not self.metrics:
            print("Calculadora de metricas no disponible")
            return {}
        
        try:
            return self.metrics.calculate_metrics(entrada)
        except Exception as e:
            print(f"Error al calcular metricas: {e}")
            return {}
    
    def obtener_resumen(self, validas: List[Dict[str, Any]], invalidas: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Obtiene un resumen rapido."""
        if not self.metrics:
            return {}
        
        try:
            return self.metrics.get_summary(validas, invalidas)
        except Exception as e:
            print(f"Error al obtener resumen: {e}")
            return {}