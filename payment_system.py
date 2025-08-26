#!/usr/bin/env python3
"""
Платежная система архитектуры Питонье
Поддержка криптовалют и традиционных методов оплаты
"""

from dataclasses import dataclass
from typing import Dict, List, Any, Optional
from enum import Enum
from datetime import datetime, timedelta
import hashlib
import json
import uuid
import qrcode
from decimal import Decimal

class PaymentMethod(Enum):
    """Методы оплаты"""
    TON = "ton"
    ETHEREUM = "ethereum"
    POLYGON = "polygon"
    BSC = "bsc"
    CRYPTO = "crypto"
    FIAT = "fiat"
    SLEEP_TOKENS = "sleep_tokens"

class PaymentStatus(Enum):
    """Статусы платежей"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    FAILED = "failed"
    EXPIRED = "expired"
    REFUNDED = "refunded"

class PaymentType(Enum):
    """Типы платежей"""
    SERVER_CONNECTION = "server_connection"
    ROLE_UPGRADE = "role_upgrade"
    PREMIUM_FEATURES = "premium_features"
    DONATION = "donation"
    SUBSCRIPTION = "subscription"

@dataclass
class PaymentRequest:
    """Запрос на платеж"""
    payment_id: str
    user_id: int
    amount: Decimal
    currency: str
    payment_method: PaymentMethod
    payment_type: PaymentType
    description: str
    created_at: datetime
    expires_at: datetime
    status: PaymentStatus = PaymentStatus.PENDING
    transaction_hash: Optional[str] = None
    confirmed_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертация в словарь"""
        return {
            "payment_id": self.payment_id,
            "user_id": self.user_id,
            "amount": str(self.amount),
            "currency": self.currency,
            "payment_method": self.payment_method.value,
            "payment_type": self.payment_type.value,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
            "expires_at": self.expires_at.isoformat(),
            "status": self.status.value,
            "transaction_hash": self.transaction_hash,
            "confirmed_at": self.confirmed_at.isoformat() if self.confirmed_at else None
        }

@dataclass
class PaymentAddress:
    """Адрес для платежа"""
    address: str
    network: str
    qr_code_data: str
    amount: Optional[Decimal] = None
    memo: Optional[str] = None

class PaymentSystem:
    """Система платежей архитектуры Питонье"""
    
    def __init__(self):
        self.payment_requests: Dict[str, PaymentRequest] = {}
        self.payment_addresses = self._init_payment_addresses()
        self.pricing = self._init_pricing()
        self.exchange_rates = self._init_exchange_rates()
        
    def _init_payment_addresses(self) -> Dict[str, str]:
        """Инициализация адресов для платежей"""
        return {
            "ton": "EQD4FPq-PRDieyQKkizFTRtSDyucUIqrj0v_zXJmqaDp6_0t",
            "ethereum": "0x742d35Cc6634C0532925a3b8D4C9db96C4b4d8b6",
            "polygon": "0x742d35Cc6634C0532925a3b8D4C9db96C4b4d8b6",
            "bsc": "0x742d35Cc6634C0532925a3b8D4C9db96C4b4d8b6"
        }
    
    def _init_pricing(self) -> Dict[str, Dict[str, Decimal]]:
        """Инициализация цен"""
        return {
            "server_connection": {
                "basic": Decimal("5.00"),      # $5
                "standard": Decimal("15.00"),  # $15
                "premium": Decimal("35.00"),   # $35
                "enterprise": Decimal("75.00") # $75
            },
            "role_upgrade": {
                "junior_coder": Decimal("10.00"),    # $10
                "senior_coder": Decimal("25.00"),    # $25
                "senior_admin": Decimal("50.00"),    # $50
                "admin": Decimal("100.00")           # $100
            },
            "premium_features": {
                "quantum_resonance": Decimal("20.00"),   # $20
                "lunar_forecast": Decimal("15.00"),      # $15
                "advanced_monitoring": Decimal("30.00"), # $30
                "priority_support": Decimal("25.00")     # $25
            },
            "subscription": {
                "monthly": Decimal("9.99"),    # $9.99/месяц
                "quarterly": Decimal("24.99"), # $24.99/квартал
                "yearly": Decimal("89.99")     # $89.99/год
            }
        }
    
    def _init_exchange_rates(self) -> Dict[str, Decimal]:
        """Инициализация курсов валют"""
        return {
            "USD": Decimal("1.00"),
            "TON": Decimal("2.50"),    # $2.50 за TON
            "ETH": Decimal("2000.00"), # $2000 за ETH
            "MATIC": Decimal("0.80"),  # $0.80 за MATIC
            "BNB": Decimal("300.00"),  # $300 за BNB
            "RUB": Decimal("0.011"),   # $0.011 за RUB
            "EUR": Decimal("1.10"),    # $1.10 за EUR
        }
    
    def create_payment_request(self, user_id: int, payment_type: PaymentType, 
                             payment_method: PaymentMethod, amount: Optional[Decimal] = None,
                             description: str = "") -> PaymentRequest:
        """Создание запроса на платеж"""
        payment_id = str(uuid.uuid4())
        
        # Определение суммы на основе типа платежа
        if amount is None:
            amount = self._get_default_amount(payment_type)
        
        # Конвертация в USD если нужно
        if payment_method != PaymentMethod.SLEEP_TOKENS:
            amount_usd = self._convert_to_usd(amount, "USD")
        else:
            amount_usd = amount
        
        # Создание запроса
        payment_request = PaymentRequest(
            payment_id=payment_id,
            user_id=user_id,
            amount=amount_usd,
            currency="USD",
            payment_method=payment_method,
            payment_type=payment_type,
            description=description or self._get_default_description(payment_type),
            created_at=datetime.now(),
            expires_at=datetime.now() + timedelta(hours=24)
        )
        
        self.payment_requests[payment_id] = payment_request
        return payment_request
    
    def _get_default_amount(self, payment_type: PaymentType) -> Decimal:
        """Получение стандартной суммы для типа платежа"""
        if payment_type == PaymentType.SERVER_CONNECTION:
            return self.pricing["server_connection"]["standard"]
        elif payment_type == PaymentType.ROLE_UPGRADE:
            return self.pricing["role_upgrade"]["junior_coder"]
        elif payment_type == PaymentType.PREMIUM_FEATURES:
            return self.pricing["premium_features"]["quantum_resonance"]
        elif payment_type == PaymentType.SUBSCRIPTION:
            return self.pricing["subscription"]["monthly"]
        else:
            return Decimal("10.00")
    
    def _get_default_description(self, payment_type: PaymentType) -> str:
        """Получение стандартного описания для типа платежа"""
        descriptions = {
            PaymentType.SERVER_CONNECTION: "Подключение сервера к архитектуре Питонье",
            PaymentType.ROLE_UPGRADE: "Повышение роли в системе",
            PaymentType.PREMIUM_FEATURES: "Премиум функции",
            PaymentType.DONATION: "Поддержка проекта",
            PaymentType.SUBSCRIPTION: "Подписка на сервисы"
        }
        return descriptions.get(payment_type, "Платеж")
    
    def _convert_to_usd(self, amount: Decimal, currency: str) -> Decimal:
        """Конвертация в USD"""
        if currency == "USD":
            return amount
        
        rate = self.exchange_rates.get(currency, Decimal("1.00"))
        return amount * rate
    
    def get_payment_address(self, payment_request: PaymentRequest) -> PaymentAddress:
        """Получение адреса для платежа"""
        method = payment_request.payment_method.value
        
        if method in self.payment_addresses:
            address = self.payment_addresses[method]
            
            # Создание QR кода
            qr_data = self._generate_qr_data(payment_request, address)
            
            return PaymentAddress(
                address=address,
                network=method.upper(),
                qr_code_data=qr_data,
                amount=payment_request.amount,
                memo=payment_request.payment_id
            )
        
        raise ValueError(f"Неподдерживаемый метод оплаты: {method}")
    
    def _generate_qr_data(self, payment_request: PaymentRequest, address: str) -> str:
        """Генерация данных для QR кода"""
        method = payment_request.payment_method.value
        
        if method == "ton":
            # TON формат: ton://transfer/address?amount=amount&text=memo
            amount_nano = int(payment_request.amount * 1_000_000_000)  # Конвертация в нано
            return f"ton://transfer/{address}?amount={amount_nano}&text={payment_request.payment_id}"
        
        elif method in ["ethereum", "polygon", "bsc"]:
            # Ethereum формат: ethereum:address?value=amount&memo=memo
            amount_wei = int(payment_request.amount * 10**18)  # Конвертация в wei
            return f"ethereum:{address}?value={amount_wei}&memo={payment_request.payment_id}"
        
        else:
            # Простой формат для других методов
            return f"{method}:{address}?amount={payment_request.amount}&memo={payment_request.payment_id}"
    
    def check_payment_status(self, payment_id: str) -> PaymentStatus:
        """Проверка статуса платежа"""
        if payment_id not in self.payment_requests:
            return PaymentStatus.FAILED
        
        payment = self.payment_requests[payment_id]
        
        # Проверка истечения срока
        if datetime.now() > payment.expires_at:
            payment.status = PaymentStatus.EXPIRED
            return PaymentStatus.EXPIRED
        
        return payment.status
    
    def confirm_payment(self, payment_id: str, transaction_hash: str) -> bool:
        """Подтверждение платежа"""
        if payment_id not in self.payment_requests:
            return False
        
        payment = self.payment_requests[payment_id]
        
        if payment.status == PaymentStatus.PENDING:
            payment.status = PaymentStatus.CONFIRMED
            payment.transaction_hash = transaction_hash
            payment.confirmed_at = datetime.now()
            return True
        
        return False
    
    def get_user_payments(self, user_id: int) -> List[PaymentRequest]:
        """Получение платежей пользователя"""
        return [
            payment for payment in self.payment_requests.values()
            if payment.user_id == user_id
        ]
    
    def get_payment_statistics(self) -> Dict[str, Any]:
        """Получение статистики платежей"""
        total_payments = len(self.payment_requests)
        confirmed_payments = len([p for p in self.payment_requests.values() if p.status == PaymentStatus.CONFIRMED])
        total_amount = sum(p.amount for p in self.payment_requests.values() if p.status == PaymentStatus.CONFIRMED)
        
        # Статистика по методам оплаты
        method_stats = {}
        for payment in self.payment_requests.values():
            method = payment.payment_method.value
            if method not in method_stats:
                method_stats[method] = {"count": 0, "amount": Decimal("0")}
            method_stats[method]["count"] += 1
            if payment.status == PaymentStatus.CONFIRMED:
                method_stats[method]["amount"] += payment.amount
        
        return {
            "total_payments": total_payments,
            "confirmed_payments": confirmed_payments,
            "total_amount": str(total_amount),
            "success_rate": (confirmed_payments / total_payments * 100) if total_payments > 0 else 0,
            "method_statistics": method_stats
        }
    
    def create_sleep_token_payment(self, user_id: int, sleep_tokens: int) -> PaymentRequest:
        """Создание платежа в токенах сна"""
        # Конвертация токенов сна в USD (1 токен = $5.55)
        amount_usd = Decimal(str(sleep_tokens * 5.55))
        
        return self.create_payment_request(
            user_id=user_id,
            payment_type=PaymentType.SERVER_CONNECTION,
            payment_method=PaymentMethod.SLEEP_TOKENS,
            amount=amount_usd,
            description=f"Оплата {sleep_tokens} токенов сна"
        )
    
    def get_pricing_info(self) -> Dict[str, Any]:
        """Получение информации о ценах"""
        return {
            "server_connection": {
                "basic": {"usd": str(self.pricing["server_connection"]["basic"]), "ton": str(self.pricing["server_connection"]["basic"] / self.exchange_rates["TON"])},
                "standard": {"usd": str(self.pricing["server_connection"]["standard"]), "ton": str(self.pricing["server_connection"]["standard"] / self.exchange_rates["TON"])},
                "premium": {"usd": str(self.pricing["server_connection"]["premium"]), "ton": str(self.pricing["server_connection"]["premium"] / self.exchange_rates["TON"])},
                "enterprise": {"usd": str(self.pricing["server_connection"]["enterprise"]), "ton": str(self.pricing["server_connection"]["enterprise"] / self.exchange_rates["TON"])}
            },
            "role_upgrade": {
                "junior_coder": {"usd": str(self.pricing["role_upgrade"]["junior_coder"]), "ton": str(self.pricing["role_upgrade"]["junior_coder"] / self.exchange_rates["TON"])},
                "senior_coder": {"usd": str(self.pricing["role_upgrade"]["senior_coder"]), "ton": str(self.pricing["role_upgrade"]["senior_coder"] / self.exchange_rates["TON"])},
                "senior_admin": {"usd": str(self.pricing["role_upgrade"]["senior_admin"]), "ton": str(self.pricing["role_upgrade"]["senior_admin"] / self.exchange_rates["TON"])},
                "admin": {"usd": str(self.pricing["role_upgrade"]["admin"]), "ton": str(self.pricing["role_upgrade"]["admin"] / self.exchange_rates["TON"])}
            },
            "premium_features": {
                "quantum_resonance": {"usd": str(self.pricing["premium_features"]["quantum_resonance"]), "ton": str(self.pricing["premium_features"]["quantum_resonance"] / self.exchange_rates["TON"])},
                "lunar_forecast": {"usd": str(self.pricing["premium_features"]["lunar_forecast"]), "ton": str(self.pricing["premium_features"]["lunar_forecast"] / self.exchange_rates["TON"])},
                "advanced_monitoring": {"usd": str(self.pricing["premium_features"]["advanced_monitoring"]), "ton": str(self.pricing["premium_features"]["advanced_monitoring"] / self.exchange_rates["TON"])},
                "priority_support": {"usd": str(self.pricing["premium_features"]["priority_support"]), "ton": str(self.pricing["premium_features"]["priority_support"] / self.exchange_rates["TON"])}
            },
            "subscription": {
                "monthly": {"usd": str(self.pricing["subscription"]["monthly"]), "ton": str(self.pricing["subscription"]["monthly"] / self.exchange_rates["TON"])},
                "quarterly": {"usd": str(self.pricing["subscription"]["quarterly"]), "ton": str(self.pricing["subscription"]["quarterly"] / self.exchange_rates["TON"])},
                "yearly": {"usd": str(self.pricing["subscription"]["yearly"]), "ton": str(self.pricing["subscription"]["yearly"] / self.exchange_rates["TON"])}
            },
            "exchange_rates": {k: str(v) for k, v in self.exchange_rates.items()}
        }

# Глобальный экземпляр платежной системы
payment_system = PaymentSystem()


