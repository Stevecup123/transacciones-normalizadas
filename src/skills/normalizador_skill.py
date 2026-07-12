"""
Skill que normaliza transacciones usando el normalizer.py original.
"""

from typing import List, Dict, Any
from src.skills.base_skill import BaseSkill
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class NormalizadorSkill(BaseSkill):
    """Encapsula la logica de TransactionNormalizer."""
    
    def __init__(self):
        super().__init__("NormalizadorSkill")
        try:
            from src.normalizer import TransactionNormalizer
            self.normalizer = TransactionNormalizer()
        except ImportError:
            self.normalizer = None
            print("TransactionNormalizer no encontrado")
    
    def ejecutar(self, entrada: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Normaliza una lista de transacciones.
        
        Args:
            entrada: Lista de transacciones en diferentes formatos
            
        Returns:
            Lista de transacciones normalizadas
        """
        if not self.normalizer:
            print("Normalizador no disponible")
            return entrada
        
        try:
            return self.normalizer.normalize_transactions(entrada)
        except Exception as e:
            print(f"Error al normalizar: {e}")
            return entrada