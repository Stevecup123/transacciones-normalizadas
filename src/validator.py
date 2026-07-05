import re
from typing import Dict, Any, Tuple, List
from datetime import datetime

class TransactionValidator:
    def __init__(self):
        """Inicializa el validador con reglas de negocio"""
        self.required_fields = [
            'id', 'amount', 'currency', 'timestamp', 
            'status', 'source', 'customer_id', 'merchant_id'
        ]
        self.valid_currencies = ['USD', 'EUR', 'GBP', 'MXN', 'COP']
        self.valid_statuses = ['SUCCESS', 'FAILED', 'PENDING']
        
    def validate_transaction(self, transaction: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Valida una transacción y retorna (es_válida, lista_de_errores)"""
        errors = []
        
        # 1. Validar campos obligatorios
        for field in self.required_fields:
            if field not in transaction or transaction[field] is None or transaction[field] == '':
                errors.append(f"Campo obligatorio faltante: {field}")
        
        # Si faltan campos obligatorios, retornar error
        if errors:
            return False, errors
        
        # 2. Validar id (no nulo, único)
        if not transaction.get('id'):
            errors.append("ID no puede estar vacío")
        
        # 3. Validar amount (positivo)
        try:
            amount = float(transaction.get('amount', 0))
            if amount <= 0:
                errors.append(f"Monto debe ser positivo. Valor: {amount}")
        except (ValueError, TypeError):
            errors.append(f"Monto inválido: {transaction.get('amount')}")
        
        # 4. Validar currency
        currency = transaction.get('currency', '').upper()
        if currency not in self.valid_currencies:
            errors.append(f"Moneda inválida: {currency}. Permitidas: {self.valid_currencies}")
        
        # 5. Validar timestamp (formato ISO 8601)
        timestamp = transaction.get('timestamp', '')
        try:
            if timestamp:
                # Intentar parsear ISO 8601
                datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        except (ValueError, TypeError):
            errors.append(f"Timestamp inválido: {timestamp}. Debe estar en formato ISO 8601")
        
        # 6. Validar status
        status = transaction.get('status', '').upper()
        if status not in self.valid_statuses:
            errors.append(f"Estado inválido: {status}. Permitidos: {self.valid_statuses}")
        
        # 7. Validar customer_id (alfanumérico, longitud mínima)
        customer_id = transaction.get('customer_id', '')
        if customer_id and not re.match(r'^[A-Za-z0-9_-]{3,20}$', customer_id):
            errors.append(f"customer_id inválido: {customer_id}. Debe ser alfanumérico con 3-20 caracteres")
        
        # 8. Validar merchant_id (alfanumérico, longitud mínima)
        merchant_id = transaction.get('merchant_id', '')
        if merchant_id and not re.match(r'^[A-Za-z0-9_-]{3,20}$', merchant_id):
            errors.append(f"merchant_id inválido: {merchant_id}. Debe ser alfanumérico con 3-20 caracteres")
        
        return len(errors) == 0, errors
    
    def validate_transactions(self, transactions: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Tuple[int, List[str]]]]:
        """Valida una lista de transacciones y retorna (válidas, inválidas, errores)"""
        valid = []
        invalid = []
        errors_list = []
        
        for idx, transaction in enumerate(transactions):
            is_valid, errors = self.validate_transaction(transaction)
            if is_valid:
                valid.append(transaction)
            else:
                # AGREGAR RAZÓN DE ERROR A LA TRANSACCIÓN INVÁLIDA
                invalid_transaction = transaction.copy()
                invalid_transaction['reason'] = '; '.join(errors)
                invalid.append(invalid_transaction)
                errors_list.append((idx, errors))
        
        return valid, invalid, errors_list