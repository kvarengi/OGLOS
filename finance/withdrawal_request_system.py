#!/usr/bin/env python3
"""
Withdrawal Request System
Система подачи заявок на вывод средств

Author: Maestro Claude
Version: 0.01
"""

import asyncio
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from decimal import Decimal
import logging
import hashlib

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class TONWallet:
    """TON кошелек"""
    address: str
    wallet_type: str = "TON"
    network: str = "mainnet"
    
    def validate(self) -> bool:
        """Валидация TON адреса"""
        # Упрощенная валидация для демо
        if len(self.address) >= 40 and len(self.address) <= 55:
            # Проверка на допустимые символы
            allowed_chars = set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_')
            if all(c in allowed_chars for c in self.address):
                return True
        # UQ/EQ формат
        if self.address.startswith(('UQ', 'EQ', 'kQ', '0Q')):
            return len(self.address) >= 46
        return False

@dataclass
class WithdrawalRequest:
    """Заявка на вывод средств"""
    request_id: str
    applicant_name: str
    service_type: str
    service_description: str
    amount_requested: Decimal
    currency: str
    ton_wallet: TONWallet
    request_date: datetime
    status: str = "pending"  # pending, approved, processing, completed, rejected
    approval_notes: str = ""
    estimated_completion: Optional[datetime] = None

@dataclass
class ServiceRate:
    """Тариф за услуги"""
    service_name: str
    base_rate: Decimal
    currency: str
    billing_period: str  # hourly, daily, monthly, one-time
    description: str

class WithdrawalRequestSystem:
    """Система заявок на вывод средств"""
    
    def __init__(self):
        self.requests = {}
        self.service_rates = self._load_service_rates()
        self.treasury_balance = Decimal("4702618.75")  # Текущий баланс в RUB
        
    def _load_service_rates(self) -> Dict[str, ServiceRate]:
        """Загрузка тарифов за услуги"""
        return {
            "server_architecture": ServiceRate(
                service_name="Серверная архитектура",
                base_rate=Decimal("150000.00"),
                currency="RUB",
                billing_period="one-time",
                description="Разработка и развертывание серверной архитектуры"
            ),
            "cloud_deployment": ServiceRate(
                service_name="Облачное развертывание",
                base_rate=Decimal("75000.00"),
                currency="RUB", 
                billing_period="one-time",
                description="Развертывание Cloud 228 и Cloud 420"
            ),
            "github_monitoring": ServiceRate(
                service_name="GitHub мониторинг",
                base_rate=Decimal("25000.00"),
                currency="RUB",
                billing_period="monthly",
                description="Постоянный мониторинг репозиториев"
            ),
            "payment_system": ServiceRate(
                service_name="Платежная система",
                base_rate=Decimal("100000.00"),
                currency="RUB",
                billing_period="one-time", 
                description="Разработка системы конвертации и платежей"
            ),
            "orchestration": ServiceRate(
                service_name="Оркестрация кластера",
                base_rate=Decimal("80000.00"),
                currency="RUB",
                billing_period="one-time",
                description="Система оркестрации и мониторинга кластера"
            )
        }
        
    def create_withdrawal_request(
        self,
        applicant_name: str,
        service_type: str,
        ton_wallet_address: str,
        additional_description: str = ""
    ) -> WithdrawalRequest:
        """Создание заявки на вывод"""
        logger.info(f"📝 Создание заявки на вывод для {applicant_name}")
        
        # Валидация TON кошелька
        ton_wallet = TONWallet(address=ton_wallet_address)
        if not ton_wallet.validate():
            raise ValueError(f"Неверный формат TON адреса: {ton_wallet_address}")
            
        # Проверка существования услуги
        if service_type not in self.service_rates:
            raise ValueError(f"Неизвестный тип услуги: {service_type}")
            
        service_rate = self.service_rates[service_type]
        
        # Генерация ID заявки
        request_id = f"WR-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Описание услуги
        full_description = service_rate.description
        if additional_description:
            full_description += f" | {additional_description}"
            
        # Создание заявки
        request = WithdrawalRequest(
            request_id=request_id,
            applicant_name=applicant_name,
            service_type=service_type,
            service_description=full_description,
            amount_requested=service_rate.base_rate,
            currency=service_rate.currency,
            ton_wallet=ton_wallet,
            request_date=datetime.now(),
            estimated_completion=datetime.now() + timedelta(hours=24)
        )
        
        # Сохранение заявки
        self.requests[request_id] = request
        
        logger.info(f"✅ Заявка {request_id} создана на сумму {service_rate.base_rate} {service_rate.currency}")
        
        return request
        
    def calculate_ton_amount(self, rub_amount: Decimal) -> Decimal:
        """Расчет суммы в TON"""
        # Примерный курс TON/RUB (в реальности нужно получать актуальный)
        ton_rate = Decimal("400.00")  # 1 TON ≈ 400 RUB
        ton_amount = rub_amount / ton_rate
        return ton_amount.quantize(Decimal("0.01"))
        
    def process_request(self, request_id: str, approve: bool = True, notes: str = "") -> bool:
        """Обработка заявки"""
        if request_id not in self.requests:
            logger.error(f"❌ Заявка {request_id} не найдена")
            return False
            
        request = self.requests[request_id]
        
        if approve:
            # Проверка достаточности средств
            if self.treasury_balance < request.amount_requested:
                logger.error(f"❌ Недостаточно средств в казначействе")
                request.status = "rejected"
                request.approval_notes = "Недостаточно средств в казначействе"
                return False
                
            request.status = "approved"
            request.approval_notes = notes or "Заявка одобрена к выплате"
            
            logger.info(f"✅ Заявка {request_id} одобрена")
            return True
        else:
            request.status = "rejected"
            request.approval_notes = notes or "Заявка отклонена"
            
            logger.info(f"❌ Заявка {request_id} отклонена")
            return False
            
    def execute_withdrawal(self, request_id: str) -> Dict[str, Any]:
        """Выполнение вывода средств"""
        if request_id not in self.requests:
            return {"success": False, "error": "Заявка не найдена"}
            
        request = self.requests[request_id]
        
        if request.status != "approved":
            return {"success": False, "error": "Заявка не одобрена"}
            
        try:
            # Конвертация в TON
            ton_amount = self.calculate_ton_amount(request.amount_requested)
            
            # Симуляция перевода на TON кошелек
            transfer_result = self._simulate_ton_transfer(request, ton_amount)
            
            if transfer_result["success"]:
                request.status = "completed"
                self.treasury_balance -= request.amount_requested
                
                logger.info(f"✅ Вывод выполнен: {ton_amount} TON на {request.ton_wallet.address}")
                
                return {
                    "success": True,
                    "ton_amount": float(ton_amount),
                    "rub_amount": float(request.amount_requested),
                    "transaction_hash": transfer_result["tx_hash"],
                    "wallet_address": request.ton_wallet.address
                }
            else:
                request.status = "failed"
                return {"success": False, "error": transfer_result["error"]}
                
        except Exception as e:
            logger.error(f"❌ Ошибка выполнения вывода: {e}")
            request.status = "failed"
            return {"success": False, "error": str(e)}
            
    def _simulate_ton_transfer(self, request: WithdrawalRequest, ton_amount: Decimal) -> Dict[str, Any]:
        """Симуляция перевода TON"""
        # В реальной системе здесь был бы API TON blockchain
        
        # Генерация хеша транзакции
        tx_data = f"{request.request_id}{request.ton_wallet.address}{ton_amount}{datetime.now()}"
        tx_hash = hashlib.sha256(tx_data.encode()).hexdigest()
        
        return {
            "success": True,
            "tx_hash": tx_hash,
            "network": "TON Mainnet",
            "gas_used": "0.01 TON"
        }
        
    def generate_request_form(self, service_type: str = "server_architecture") -> str:
        """Генерация формы заявки"""
        if service_type not in self.service_rates:
            return "❌ Неизвестный тип услуги"
            
        service_rate = self.service_rates[service_type]
        ton_amount = self.calculate_ton_amount(service_rate.base_rate)
        
        form = f"""
═══════════════════════════════════════════════════════════════
📋 ЗАЯВКА НА ВЫВОД СРЕДСТВ
═══════════════════════════════════════════════════════════════

🎯 УСЛУГА: {service_rate.service_name}
📝 Описание: {service_rate.description}
💰 Сумма: {service_rate.base_rate:,.2f} {service_rate.currency}
💎 В TON: ~{ton_amount} TON
📅 Период: {service_rate.billing_period}

═══════════════════════════════════════════════════════════════
👤 ДАННЫЕ ЗАЯВИТЕЛЯ
═══════════════════════════════════════════════════════════════
📛 Имя заявителя: [ЗАПОЛНИТЕ]
🏦 TON кошелек: [ЗАПОЛНИТЕ TON АДРЕС]
📧 Контакты: [ЗАПОЛНИТЕ]
📝 Дополнительные сведения: [ОПЦИОНАЛЬНО]

═══════════════════════════════════════════════════════════════
⚠️ ВАЖНЫЕ УСЛОВИЯ
═══════════════════════════════════════════════════════════════
• TON адрес должен быть валидным (48 символов)
• Поддерживаются форматы: UQ..., EQ..., kQ...
• Минимальная сумма вывода: 1000 RUB
• Комиссия сети TON: ~0.01 TON
• Время обработки: до 24 часов
• Курс TON/RUB: ~400 RUB за 1 TON

═══════════════════════════════════════════════════════════════
📊 Система заявок v0.01 | Maestro Claude
═══════════════════════════════════════════════════════════════
"""
        return form
        
    def get_request_status(self, request_id: str) -> Dict[str, Any]:
        """Получение статуса заявки"""
        if request_id not in self.requests:
            return {"error": "Заявка не найдена"}
            
        request = self.requests[request_id]
        ton_amount = self.calculate_ton_amount(request.amount_requested)
        
        return {
            "request_id": request.request_id,
            "applicant": request.applicant_name,
            "service": request.service_description,
            "amount_rub": float(request.amount_requested),
            "amount_ton": float(ton_amount),
            "currency": request.currency,
            "ton_wallet": request.ton_wallet.address,
            "status": request.status,
            "request_date": request.request_date.isoformat(),
            "approval_notes": request.approval_notes,
            "estimated_completion": request.estimated_completion.isoformat() if request.estimated_completion else None
        }
        
    def get_all_requests(self) -> Dict[str, Any]:
        """Получение всех заявок"""
        return {
            "total_requests": len(self.requests),
            "pending_requests": len([r for r in self.requests.values() if r.status == "pending"]),
            "approved_requests": len([r for r in self.requests.values() if r.status == "approved"]),
            "completed_requests": len([r for r in self.requests.values() if r.status == "completed"]),
            "treasury_balance_rub": float(self.treasury_balance),
            "requests": {
                req_id: self.get_request_status(req_id) 
                for req_id in self.requests.keys()
            }
        }

# Основная функция
async def main():
    """Демонстрация системы заявок"""
    system = WithdrawalRequestSystem()
    
    logger.info("📋 Система заявок на вывод средств")
    
    # Показ формы заявки
    print("=" * 80)
    print("ФОРМА ЗАЯВКИ НА ВЫВОД")
    print("=" * 80)
    form = system.generate_request_form("server_architecture")
    print(form)
    
    # Пример создания заявки
    print("\n" + "=" * 80)
    print("ПРИМЕР СОЗДАНИЯ ЗАЯВКИ")
    print("=" * 80)
    
    try:
        # Создание заявки (замените на реальные данные)
        request = system.create_withdrawal_request(
            applicant_name="Архитектор Серверов",
            service_type="server_architecture", 
            ton_wallet_address="UQAbCdEfGhIjKlMnOpQrStUvWxYz123456789012345678",  # Пример
            additional_description="Полная разработка Cloud 228 и Cloud 420 кластеров"
        )
        
        print(f"✅ Заявка создана: {request.request_id}")
        
        # Одобрение заявки
        system.process_request(request.request_id, approve=True, notes="Работа выполнена качественно")
        
        # Статус заявки
        status = system.get_request_status(request.request_id)
        print(f"📊 Статус заявки: {json.dumps(status, indent=2, ensure_ascii=False)}")
        
        # Выполнение вывода
        result = system.execute_withdrawal(request.request_id)
        print(f"💸 Результат вывода: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
    except ValueError as e:
        print(f"❌ Ошибка: {e}")
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {e}")

if __name__ == "__main__":
    asyncio.run(main())
