"""
Pruebas unitarias para las skills.
"""

import unittest
import json
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class TestSkills(unittest.TestCase):
    """Pruebas para las skills del agente."""
    
    @classmethod
    def setUpClass(cls):
        with open('data/transactions.json', 'r', encoding='utf-8') as f:
            cls.transacciones = json.load(f)
    
    def test_normalizador_skill(self):
        from src.skills.normalizador_skill import NormalizadorSkill
        skill = NormalizadorSkill()
        resultado = skill.ejecutar(self.transacciones)
        
        self.assertIsInstance(resultado, list)
        self.assertEqual(len(resultado), len(self.transacciones))
        
        for tx in resultado:
            self.assertIn('id', tx)
            self.assertIn('amount', tx)
            self.assertIn('currency', tx)
    
    def test_validador_skill(self):
        from src.skills.normalizador_skill import NormalizadorSkill
        from src.skills.validador_skill import ValidadorSkill
        
        normalizador = NormalizadorSkill()
        normalizadas = normalizador.ejecutar(self.transacciones)
        
        validador = ValidadorSkill()
        validas, invalidas = validador.ejecutar(normalizadas)
        
        self.assertIsInstance(validas, list)
        self.assertIsInstance(invalidas, list)
        self.assertEqual(len(validas) + len(invalidas), len(normalizadas))
    
    def test_metricas_skill(self):
        from src.skills.normalizador_skill import NormalizadorSkill
        from src.skills.validador_skill import ValidadorSkill
        from src.skills.metricas_skill import MetricasSkill
        
        normalizador = NormalizadorSkill()
        normalizadas = normalizador.ejecutar(self.transacciones)
        
        validador = ValidadorSkill()
        validas, _ = validador.ejecutar(normalizadas)
        
        metricas = MetricasSkill()
        resultado = metricas.ejecutar(validas)
        
        self.assertIsInstance(resultado, dict)
        self.assertIn('total', resultado)
    
    def test_exportador_skill(self):
        from src.skills.exportador_skill import ExportadorSkill
        exportador = ExportadorSkill()
        
        resultado = exportador.ejecutar({
            "transacciones": self.transacciones[:2],
            "formato": "json",
            "nombre": "test"
        })
        
        self.assertIsInstance(resultado, str)
        self.assertTrue(resultado.endswith('.json'))

if __name__ == '__main__':
    unittest.main()