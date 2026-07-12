"""
Pruebas del agente con decisiones.
"""

import json
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agents.agente_normalizador import AgenteNormalizador

def test_agente_con_decisiones():
    """Prueba el flujo completo del agente con decisiones."""
    print("TEST: AGENTE CON DECISIONES")
    print("=" * 60)
    
    agente = AgenteNormalizador()
    
    # Cargar datos
    with open('data/transactions.json', 'r', encoding='utf-8') as f:
        transacciones = json.load(f)
    print(f"Cargadas {len(transacciones)} transacciones")
    
    # Procesar con decisiones automáticas
    print("\nProcesamiento con decisiones...")
    resultado = agente.procesar(transacciones)
    
    print("\nRESULTADO FINAL:")
    print(f"  Total: {resultado['total_recibidas']}")
    print(f"  Normalizadas: {resultado.get('normalizadas', 0)}")
    print(f"  Validas: {resultado.get('validas', 0)}")
    print(f"  Invalidas: {resultado.get('invalidas', 0)}")
    
    print("\nDECISIONES TOMADAS:")
    for i, decision in enumerate(resultado.get('decisiones', []), 1):
        print(f"  {i}. {decision['accion']}")

def test_agente_acciones_directas():
    """Prueba ejecución de acciones individuales."""
    print("\nTEST: ACCIONES DIRECTAS")
    print("=" * 60)
    
    agente = AgenteNormalizador()
    
    with open('data/transactions.json', 'r', encoding='utf-8') as f:
        transacciones = json.load(f)
    
    print("\n1. Normalizar (accion directa)")
    normalizadas = agente.normalizar(transacciones)
    print(f"   {len(normalizadas)} normalizadas")
    
    print("\n2. Validar (accion directa)")
    validas, invalidas = agente.validar(normalizadas)
    print(f"   Validas: {len(validas)}")
    print(f"   Invalidas: {len(invalidas)}")
    
    print("\n3. Metricas (accion directa)")
    metricas = agente.calcular_metricas(validas)
    print(f"   Total: ${metricas.get('total_amount', 0):,.2f}")
    
    print("\n4. Exportar (accion directa)")
    archivo = agente.exportar(validas, "json")
    print(f"   Exportado: {archivo}")

def test_agente_decision_manual():
    """Prueba la decisión manual del agente."""
    print("\nTEST: DECISIONES MANUALES")
    print("=" * 60)
    
    agente = AgenteNormalizador()
    
    with open('data/transactions.json', 'r', encoding='utf-8') as f:
        transacciones = json.load(f)
    
    # Decision 1: Normalizar
    print("\nDecision 1: Normalizar")
    normalizadas = agente.ejecutar_accion("normalizar", transacciones)
    print(f"   {len(normalizadas)} transacciones normalizadas")
    
    # Decision 2: Validar
    print("\nDecision 2: Validar")
    validas, invalidas = agente.ejecutar_accion("validar", normalizadas)
    print(f"   {len(validas)} validas, {len(invalidas)} invalidas")
    
    # Decision 3: Metricas
    print("\nDecision 3: Metricas")
    metricas = agente.ejecutar_accion("metricas", validas)
    print(f"   ${metricas.get('total_amount', 0):,.2f}")
    
    print("\nTodas las decisiones ejecutadas correctamente")

if __name__ == "__main__":
    test_agente_con_decisiones()
    test_agente_acciones_directas()
    test_agente_decision_manual()