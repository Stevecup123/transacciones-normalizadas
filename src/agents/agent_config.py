"""
Configuración simple del agente.
"""

from typing import Dict, Any

class AgentConfig:
    """Configuración del agente normalizador."""
    
    def __init__(self):
        self.config = self._cargar_config()
    
    def _cargar_config(self) -> Dict[str, Any]:
        """Carga la configuración del agente."""
        return {
            "nombre": "AgenteNormalizador",
            "version": "1.0.0",
            "modo_verboso": True,
            "max_retries": 3
        }
    
    def get(self, key: str, default=None):
        """Obtiene un valor de configuración."""
        return self.config.get(key, default)