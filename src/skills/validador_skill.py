"""
Skill que valida transacciones usando el validator.py original.
"""

from typing import List, Dict, Any, Tuple
from src.skills.base_skill import BaseSkill
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class ValidadorSkill(BaseSkill):
    """Encapsula la logica de TransactionValidator."""
    
    def __init__(self):
        super().__init__("ValidadorSkill")
        try:
            from src.validator import TransactionValidator
            self.validator = TransactionValidator()
        except ImportError:
            self.validator = None
            print("TransactionValidator no encontrado")
    
    def ejecutar(self, entrada: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Valida una lista de transacciones.
        
        Args:
            entrada: Lista de transacciones normalizadas
            
        Returns:
            (transacciones_validas, transacciones_invalidas)
        """
        if not self.validator:
            print("Validador no disponible")
            return entrada, []
        
        try:
            return self.validator.validate_transactions(entrada)
        except Exception as e:
            print(f"Error al validar: {e}")
            return entrada, []