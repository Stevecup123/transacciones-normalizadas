"""
Skill que exporta transacciones a diferentes formatos.
"""

from typing import List, Dict, Any
from src.skills.base_skill import BaseSkill
import json
import csv
import os
from datetime import datetime

class ExportadorSkill(BaseSkill):
    """Exporta transacciones a JSON, CSV o TXT."""
    
    def __init__(self):
        super().__init__("ExportadorSkill")
        self.carpeta_salida = "exports"
        os.makedirs(self.carpeta_salida, exist_ok=True)
    
    def ejecutar(self, entrada: Dict[str, Any]) -> str:
        """
        Exporta transacciones al formato especificado.
        
        Args:
            entrada: Diccionario con 'transacciones' y 'formato'
            
        Returns:
            Ruta del archivo exportado
        """
        transacciones = entrada.get('transacciones', [])
        formato = entrada.get('formato', 'json')
        nombre_base = entrada.get('nombre', 'export')
        
        if not transacciones:
            print("No hay transacciones para exportar")
            return ""
        
        if formato == 'json':
            return self._exportar_json(transacciones, nombre_base)
        elif formato == 'csv':
            return self._exportar_csv(transacciones, nombre_base)
        elif formato == 'txt':
            return self._exportar_txt(transacciones, nombre_base)
        else:
            raise ValueError(f"Formato '{formato}' no soportado")
    
    def _exportar_json(self, transacciones: List[Dict[str, Any]], nombre: str) -> str:
        """Exporta a JSON."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archivo = f"{self.carpeta_salida}/{nombre}_{timestamp}.json"
        
        with open(archivo, 'w', encoding='utf-8') as f:
            json.dump({
                "metadata": {
                    "exportado": datetime.now().isoformat(),
                    "total": len(transacciones)
                },
                "transacciones": transacciones
            }, f, indent=2, ensure_ascii=False)
        
        print(f"Exportado a JSON: {archivo}")
        return archivo
    
    def _exportar_csv(self, transacciones: List[Dict[str, Any]], nombre: str) -> str:
        """Exporta a CSV."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archivo = f"{self.carpeta_salida}/{nombre}_{timestamp}.csv"
        
        columnas = list(transacciones[0].keys())
        
        with open(archivo, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=columnas, delimiter=',', quoting=csv.QUOTE_MINIMAL)
            writer.writeheader()
            writer.writerows(transacciones)
        
        print(f"Exportado a CSV: {archivo}")
        return archivo
    
    def _exportar_txt(self, transacciones: List[Dict[str, Any]], nombre: str) -> str:
        """Exporta a TXT (formato legible)."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archivo = f"{self.carpeta_salida}/{nombre}_{timestamp}.txt"
        
        with open(archivo, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write(f"EXPORTACION DE TRANSACCIONES\n")
            f.write(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total: {len(transacciones)}\n")
            f.write("=" * 80 + "\n\n")
            
            for i, tx in enumerate(transacciones, 1):
                f.write(f"--- Transaccion #{i} ---\n")
                for key, value in tx.items():
                    f.write(f"  {key}: {value}\n")
                f.write("\n")
        
        print(f"Exportado a TXT: {archivo}")
        return archivo