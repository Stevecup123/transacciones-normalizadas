import json
import re
from datetime import datetime
from typing import Dict, Any, List, Optional

class TransactionNormalizer:
    def __init__(self, rules_file: str = "data/rules.json"):
        """Inicializa el normalizador con las reglas definidas"""
        with open(rules_file, 'r', encoding='utf-8') as f:
            self.rules = json.load(f)
        self.field_mappings = self.rules['field_mappings']
        self.status_mapping = self.rules['status_mapping']
        self.currency_mapping = self.rules['currency_mapping']
        self.valid_currencies = self.rules['valid_currencies']
        self.valid_statuses = self.rules['valid_statuses']
        self.date_formats = self.rules['date_formats']

    def detect_source(self, transaction: Dict[str, Any]) -> str:
        """Detecta la fuente de la transacción basado en los campos presentes"""
        if 'id' in transaction and 'status' in transaction and 'currency' in transaction:
            return 'source_1'
        elif 'transaction_id' in transaction and 'state' in transaction and 'currency_code' in transaction:
            return 'source_2'
        elif 'ref' in transaction and 'result' in transaction:
            return 'source_3'
        return 'unknown'

    def parse_amount(self, amount: Any) -> float:
        """Parsea el monto desde diferentes formatos"""
        if isinstance(amount, (int, float)):
            return float(amount)
        if isinstance(amount, str):
            # Limpiar el string: remover €, $, etc.
            cleaned = re.sub(r'[^\d.,-]', '', amount)
            # Reemplazar coma por punto para decimales
            cleaned = cleaned.replace(',', '.')
            try:
                return float(cleaned)
            except ValueError:
                return 0.0
        return 0.0

    def parse_currency(self, currency: Any) -> str:
        """Normaliza el código de moneda"""
        if not currency:
            return 'UNKNOWN'
        
        currency_str = str(currency).strip().upper()
        
        # Mapear símbolos a códigos ISO
        symbol_mapping = {
            '$': 'USD',
            '€': 'EUR',
            '£': 'GBP',
            'MX$': 'MXN',
            'COP$': 'COP'
        }
        
        if currency_str in symbol_mapping:
            return symbol_mapping[currency_str]
        
        # Si está en el mapping de currency, devolver el valor mapeado
        if currency_str in self.currency_mapping:
            return self.currency_mapping[currency_str]
        
        # Verificar si es una moneda válida
        if currency_str in self.valid_currencies:
            return currency_str
        
        return 'UNKNOWN'

    def parse_timestamp(self, timestamp: Any) -> Optional[str]:
        """Parsea la fecha en diferentes formatos y la convierte a ISO 8601"""
        if not timestamp:
            return None
        
        timestamp_str = str(timestamp).strip()
        
        for fmt in self.date_formats:
            try:
                dt = datetime.strptime(timestamp_str, fmt)
                return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            except ValueError:
                continue
        
        # Intento de parseo con dateutil (si está disponible)
        try:
            from dateutil import parser
            dt = parser.parse(timestamp_str)
            return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        except:
            pass
        
        return None

    def parse_status(self, status: Any) -> str:
        """Normaliza el estado de la transacción"""
        if not status:
            return 'UNKNOWN'
        
        status_str = str(status).strip().upper()
        
        # Mapeo directo
        if status_str in self.status_mapping:
            return self.status_mapping[status_str]
        
        # Si es un estado válido, devolverlo
        if status_str in self.valid_statuses:
            return status_str
        
        return 'UNKNOWN'

    def normalize_transaction(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Normaliza una transacción a un formato estándar"""
        source = self.detect_source(transaction)
        
        if source == 'unknown':
            # Intentar normalizar directamente
            return self.create_normalized_transaction(transaction, 'unknown')
        
        mappings = self.field_mappings.get(source, {})
        
        # Extraer campos usando el mapeo
        normalized = {}
        for target_field, source_field in mappings.items():
            normalized[target_field] = transaction.get(source_field)
        
        # Si hay campos que no se mapearon, intentar obtenerlos directamente
        for field in ['customer_id', 'customer_name', 'merchant_id', 'merchant_name', 
                      'category', 'description', 'payment_method', 'fees', 'taxes']:
            if field not in normalized:
                normalized[field] = transaction.get(field)
        
        # Crear la transacción normalizada
        return self.create_normalized_transaction(normalized, source)

    def create_normalized_transaction(self, data: Dict[str, Any], source: str) -> Dict[str, Any]:
        """Crea un objeto transacción normalizado"""
        # Parsear monto
        amount = self.parse_amount(data.get('amount', 0))
        
        # Parsear moneda
        currency = self.parse_currency(data.get('currency'))
        
        # Parsear timestamp
        timestamp = self.parse_timestamp(data.get('timestamp'))
        
        # Parsear estado
        status = self.parse_status(data.get('status'))
        
        # Construir transacción normalizada
        normalized = {
            "id": str(data.get('id', '')),
            "amount": amount,
            "currency": currency,
            "timestamp": timestamp or '',
            "status": status,
            "source": source,
            "customer_id": str(data.get('customer_id', '')),
            "customer_name": str(data.get('customer_name', '')),
            "merchant_id": str(data.get('merchant_id', '')),
            "merchant_name": str(data.get('merchant_name', '')),
            "category": str(data.get('category', '')),
            "description": str(data.get('description', '')),
            "payment_method": str(data.get('payment_method', '')),
            "fees": float(data.get('fees', 0)) if data.get('fees') else 0.0,
            "taxes": float(data.get('taxes', 0)) if data.get('taxes') else 0.0
        }
        
        return normalized

    def normalize_transactions(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Normaliza una lista de transacciones"""
        return [self.normalize_transaction(tx) for tx in transactions]