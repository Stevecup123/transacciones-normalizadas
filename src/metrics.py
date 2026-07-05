from typing import List, Dict, Any
from collections import Counter
from datetime import datetime

class MetricsCalculator:
    def __init__(self):
        """Inicializa el calculador de métricas"""
        pass
    
    def calculate_metrics(self, transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calcula todas las métricas para las transacciones"""
        if not transactions:
            return {
                "total": 0,
                "valid": 0,
                "invalid": 0,
                "by_status": {},
                "by_currency": {},
                "total_by_currency": {},
                "by_category": {},
                "by_source": {},
                "date_range": {"start": None, "end": None}
            }
        
        # Métricas básicas
        total = len(transactions)
        
        # Conteo por estado
        status_count = Counter([tx.get('status', 'UNKNOWN') for tx in transactions])
        
        # Conteo por moneda
        currency_count = Counter([tx.get('currency', 'UNKNOWN') for tx in transactions])
        
        # Total por moneda
        total_by_currency = {}
        for tx in transactions:
            currency = tx.get('currency', 'UNKNOWN')
            amount = float(tx.get('amount', 0))
            total_by_currency[currency] = total_by_currency.get(currency, 0) + amount
        
        # Conteo por categoría
        category_count = Counter([tx.get('category', 'UNCATEGORIZED') for tx in transactions])
        
        # Conteo por fuente
        source_count = Counter([tx.get('source', 'UNKNOWN') for tx in transactions])
        
        # Rango de fechas
        dates = []
        for tx in transactions:
            try:
                ts = tx.get('timestamp', '')
                if ts:
                    dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
                    dates.append(dt)
            except:
                continue
        
        date_range = {"start": None, "end": None}
        if dates:
            date_range = {
                "start": min(dates).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "end": max(dates).strftime("%Y-%m-%dT%H:%M:%SZ")
            }
        
        # Calcular totales
        total_amount = sum([float(tx.get('amount', 0)) for tx in transactions])
        total_fees = sum([float(tx.get('fees', 0)) for tx in transactions])
        total_taxes = sum([float(tx.get('taxes', 0)) for tx in transactions])
        average_amount = total_amount / total if total > 0 else 0
        
        return {
            "total": total,
            "total_amount": total_amount,
            "total_fees": total_fees,
            "total_taxes": total_taxes,
            "average_amount": average_amount,
            "by_status": dict(status_count),
            "by_currency": dict(currency_count),
            "total_by_currency": total_by_currency,
            "by_category": dict(category_count),
            "by_source": dict(source_count),
            "date_range": date_range
        }
    
    def get_summary(self, valid: List[Dict[str, Any]], invalid: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Obtiene un resumen rápido de la validación"""
        return {
            "total_transactions": len(valid) + len(invalid),
            "valid_transactions": len(valid),
            "invalid_transactions": len(invalid),
            "valid_percentage": (len(valid) / (len(valid) + len(invalid)) * 100) if (len(valid) + len(invalid)) > 0 else 0,
            "invalid_percentage": (len(invalid) / (len(valid) + len(invalid)) * 100) if (len(valid) + len(invalid)) > 0 else 0
        }