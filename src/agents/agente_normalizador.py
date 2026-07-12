"""
Agente principal con mecanismo de decision independiente.
"""

from typing import List, Dict, Any, Optional
import json
from datetime import datetime

from src.agents.agent_config import AgentConfig
from src.skills.normalizador_skill import NormalizadorSkill
from src.skills.validador_skill import ValidadorSkill
from src.skills.metricas_skill import MetricasSkill
from src.skills.exportador_skill import ExportadorSkill

class AgenteNormalizador:
    """
    Agente con capacidad de decision independiente.
    Decide que skill usar segun el estado de los datos.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Inicializa el agente con configuracion."""
        self.config = AgentConfig()
        
        # Registrar skills disponibles
        self.skills = {
            "normalizador": NormalizadorSkill(),
            "validador": ValidadorSkill(),
            "metricas": MetricasSkill(),
            "exportador": ExportadorSkill()
        }
        
        # Estado interno del agente
        self.historial = []
        self.transacciones_actuales = []
        self.transacciones_normalizadas = []
        self.transacciones_validas = []
        self.transacciones_invalidas = []
        self.metricas = {}
        
        # Ultima decision tomada
        self.ultima_decision = None
    
    # ============================================================
    # 1. MECANISMO DE DECISION INDEPENDIENTE
    # ============================================================
    
    def decidir_siguiente_accion(self, estado: Dict[str, Any]) -> str:
        """
        Evalua el estado actual y decide que accion tomar.
        
        Args:
            estado: Diccionario con el estado actual del agente
            
        Returns:
            Nombre de la accion a ejecutar (normalizar, validar, metricas, exportar)
        """
        # Hay transacciones sin procesar?
        if estado.get('hay_transacciones_sin_procesar', False):
            self.ultima_decision = "normalizar"
            print("Decision: Normalizar transacciones")
            return "normalizar"
        
        # Hay transacciones normalizadas sin validar?
        if estado.get('hay_transacciones_normalizadas', False):
            self.ultima_decision = "validar"
            print("Decision: Validar transacciones")
            return "validar"
        
        # Hay transacciones validas para metricas?
        if estado.get('hay_transacciones_validas', False):
            self.ultima_decision = "metricas"
            print("Decision: Calcular metricas")
            return "metricas"
        
        # Hay resultados para exportar?
        if estado.get('hay_resultados_para_exportar', False):
            self.ultima_decision = "exportar"
            print("Decision: Exportar resultados")
            return "exportar"
        
        # Estado por defecto: no hay nada que hacer
        self.ultima_decision = None
        print("Decision: No hay acciones pendientes")
        return None
    
    def _evaluar_estado(self) -> Dict[str, Any]:
        """
        Evalua el estado actual del agente.
        
        Returns:
            Diccionario con el estado para la toma de decisiones
        """
        return {
            "hay_transacciones_sin_procesar": len(self.transacciones_actuales) > 0 and len(self.transacciones_normalizadas) == 0,
            "hay_transacciones_normalizadas": len(self.transacciones_normalizadas) > 0 and len(self.transacciones_validas) == 0,
            "hay_transacciones_validas": len(self.transacciones_validas) > 0,
            "hay_resultados_para_exportar": len(self.transacciones_validas) > 0 or len(self.transacciones_invalidas) > 0
        }
    
    # ============================================================
    # 2. SELECCION Y EJECUCION DE SKILLS
    # ============================================================
    
    def seleccionar_skill(self, accion: str):
        """
        Selecciona la skill adecuada para la accion solicitada.
        
        Args:
            accion: Nombre de la accion (normalizar, validar, metricas, exportar)
            
        Returns:
            Skill seleccionada
        """
        skill_map = {
            "normalizar": self.skills["normalizador"],
            "validar": self.skills["validador"],
            "metricas": self.skills["metricas"],
            "exportar": self.skills["exportador"]
        }
        
        skill = skill_map.get(accion)
        if not skill:
            raise ValueError(f"Accion '{accion}' no soportada")
        
        print(f"Seleccionada: {skill.obtener_nombre()}")
        return skill
    
    def ejecutar_skill(self, accion: str, datos: Any) -> Any:
        """
        Ejecuta una skill especifica.
        
        Args:
            accion: Nombre de la accion a ejecutar
            datos: Datos de entrada para la skill
            
        Returns:
            Resultado de la skill
        """
        skill = self.seleccionar_skill(accion)
        print(f"Ejecutando: {skill.obtener_nombre()}")
        
        try:
            resultado = skill.ejecutar(datos)
            # Registrar en historial
            self.historial.append({
                "timestamp": datetime.now().isoformat(),
                "accion": accion,
                "skill": skill.obtener_nombre(),
                "estado": "completado"
            })
            return resultado
        except Exception as e:
            print(f"Error en {accion}: {e}")
            self.historial.append({
                "timestamp": datetime.now().isoformat(),
                "accion": accion,
                "skill": skill.obtener_nombre(),
                "estado": "error",
                "error": str(e)
            })
            raise
    
    def ejecutar_accion(self, accion: str, datos: Optional[Any] = None) -> Any:
        """
        Ejecuta una accion especifica (publico).
        
        Args:
            accion: normalizar, validar, metricas, exportar
            datos: Datos para procesar (opcional)
            
        Returns:
            Resultado de la accion
        """
        if accion == "normalizar":
            if datos is None:
                datos = self.transacciones_actuales
            resultado = self.ejecutar_skill("normalizar", datos)
            self.transacciones_normalizadas = resultado
            return resultado
            
        elif accion == "validar":
            if datos is None:
                datos = self.transacciones_normalizadas
            validas, invalidas = self.ejecutar_skill("validar", datos)
            self.transacciones_validas = validas
            self.transacciones_invalidas = invalidas
            return validas, invalidas
            
        elif accion == "metricas":
            if datos is None:
                datos = self.transacciones_validas
            resultado = self.ejecutar_skill("metricas", datos)
            self.metricas = resultado
            return resultado
            
        elif accion == "exportar":
            if datos is None:
                datos = self.transacciones_validas
            return self.ejecutar_skill("exportar", datos)
            
        else:
            raise ValueError(f"Accion '{accion}' no soportada")
    
    # ============================================================
    # 3. PROCESAMIENTO CON DECISIONES
    # ============================================================
    
    def procesar(self, transacciones: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Procesa transacciones con un flujo dinamico basado en decisiones.
        
        El agente evalua el estado y decide que hacer paso a paso.
        """
        # Limpiar estado anterior
        self.transacciones_actuales = transacciones
        self.transacciones_normalizadas = []
        self.transacciones_validas = []
        self.transacciones_invalidas = []
        self.metricas = {}
        self.ultima_decision = None
        
        print(f"{self.config.get('nombre')} iniciando procesamiento...")
        print(f"{len(transacciones)} transacciones recibidas")
        
        resultado = {
            "timestamp": datetime.now().isoformat(),
            "total_recibidas": len(transacciones),
            "decisiones": []
        }
        
        # ============================================================
        # CICLO DE DECISIONES
        # ============================================================
        
        while True:
            # 1. Evaluar estado actual
            estado = self._evaluar_estado()
            
            # 2. Decidir que hacer
            accion = self.decidir_siguiente_accion(estado)
            
            # 3. Si no hay accion, terminar
            if accion is None:
                print("Procesamiento completado")
                break
            
            # 4. Ejecutar la accion decidida
            try:
                if accion == "normalizar":
                    resultado["normalizadas"] = self.ejecutar_accion("normalizar", transacciones)
                    print(f"   Normalizadas: {len(resultado['normalizadas'])}")
                    
                elif accion == "validar":
                    validas, invalidas = self.ejecutar_accion("validar")
                    resultado["validas"] = len(validas)
                    resultado["invalidas"] = len(invalidas)
                    print(f"   Validas: {len(validas)} | Invalidas: {len(invalidas)}")
                    
                elif accion == "metricas":
                    metricas = self.ejecutar_accion("metricas")
                    resultado["metricas"] = metricas
                    print(f"   Metricas calculadas")
                    
                elif accion == "exportar":
                    archivo = self.ejecutar_accion("exportar", {
                        "transacciones": self.transacciones_validas,
                        "formato": "json",
                        "nombre": "resultado"
                    })
                    resultado["exportado"] = archivo
                    print(f"   Exportado: {archivo}")
                
                # Registrar decision
                resultado["decisiones"].append({
                    "accion": accion,
                    "timestamp": datetime.now().isoformat()
                })
                
            except Exception as e:
                print(f"Error en accion '{accion}': {e}")
                resultado["error"] = str(e)
                break
        
        return resultado
    
    # ============================================================
    # 4. METODOS DE ACCESO DIRECTO (PARA PRUEBAS)
    # ============================================================
    
    def normalizar(self, transacciones: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Acceso directo a NormalizeSkill."""
        return self.ejecutar_accion("normalizar", transacciones)
    
    def validar(self, transacciones: List[Dict[str, Any]]) -> tuple:
        """Acceso directo a ValidateSkill."""
        return self.ejecutar_accion("validar", transacciones)
    
    def calcular_metricas(self, transacciones: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Acceso directo a MetricsSkill."""
        return self.ejecutar_accion("metricas", transacciones)
    
    def exportar(self, transacciones: List[Dict[str, Any]], formato: str = "json") -> str:
        """Acceso directo a ExportSkill."""
        return self.ejecutar_accion("exportar", {
            "transacciones": transacciones,
            "formato": formato,
            "nombre": "export"
        })
    
    def obtener_resumen(self) -> Dict[str, Any]:
        """Obtiene un resumen del estado actual."""
        return {
            "total_procesadas": len(self.transacciones_actuales),
            "normalizadas": len(self.transacciones_normalizadas),
            "validas": len(self.transacciones_validas),
            "invalidas": len(self.transacciones_invalidas),
            "ultima_decision": self.ultima_decision,
            "metricas": self.metricas,
            "historial": self.historial
        }
    
    def guardar_resultados(self, archivo: str = "resultados.json"):
        """Guarda todos los resultados en un archivo."""
        data = {
            "metadata": {
                "timestamp": datetime.now().isoformat(),
                "agente": self.config.get("nombre"),
                "version": self.config.get("version")
            },
            "resumen": self.obtener_resumen(),
            "transacciones_validas": self.transacciones_validas,
            "transacciones_invalidas": self.transacciones_invalidas,
            "metricas": self.metricas,
            "historial": self.historial
        }
        
        with open(archivo, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"Resultados guardados en {archivo}")
        return archivo