#!/usr/bin/env python3
"""
US4DT Treasury Management System
Система управления казначейством US4DT

Author: Maestro Claude
Version: 0.01
"""

import asyncio
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
import logging

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class US4DTTransaction:
    """Транзакция US4DT"""
    transaction_id: str
    from_account: str
    to_account: str
    amount: Decimal
    purpose: str
    status: str  # pending, completed, failed
    timestamp: datetime
    reference: str = ""

@dataclass
class EmployeeContract:
    """Контракт сотрудника"""
    employee_id: str
    name: str
    position: str
    contract_type: str  # permanent, temporary, lifetime
    salary_us4dt: Decimal
    start_date: datetime
    end_date: Optional[datetime] = None
    status: str = "active"  # active, maternity, retired, terminated
    pension_rate: Decimal = Decimal("0.7")  # 70% от зарплаты при выходе на пенсию

@dataclass
class TreasuryAccount:
    """Счет казначейства"""
    account_id: str
    account_name: str
    balance_us4dt: Decimal
    account_type: str  # treasury, operational, reserve, pension
    last_updated: datetime = field(default_factory=datetime.now)

class US4DTTreasury:
    """Система управления казначейством US4DT"""
    
    def __init__(self):
        self.accounts = self._initialize_accounts()
        self.transactions = []
        self.employees = {}
        self.critical_payment_id = "US4DT-CR-1756203842"
        self.critical_payment_amount = Decimal("50000.00")
        
    def _initialize_accounts(self) -> Dict[str, TreasuryAccount]:
        """Инициализация счетов казначейства"""
        return {
            "treasury_main": TreasuryAccount(
                account_id="TREASURY_MAIN",
                account_name="US4DT:TREASURY",
                balance_us4dt=Decimal("1000000.00"),  # 1M US4DT
                account_type="treasury"
            ),
            "operational": TreasuryAccount(
                account_id="OPERATIONAL",
                account_name="US4DT:OPERATIONAL",
                balance_us4dt=Decimal("250000.00"),  # 250K US4DT
                account_type="operational"
            ),
            "reserve": TreasuryAccount(
                account_id="RESERVE",
                account_name="US4DT:RESERVE",
                balance_us4dt=Decimal("500000.00"),  # 500K US4DT
                account_type="reserve"
            ),
            "pension_fund": TreasuryAccount(
                account_id="PENSION_FUND",
                account_name="US4DT:PENSION_FUND",
                balance_us4dt=Decimal("100000.00"),  # 100K US4DT
                account_type="pension"
            ),
            "banshee_corp": TreasuryAccount(
                account_id="BANSHEE_CORP",
                account_name="US4DT:BANSHEE_CORP",
                balance_us4dt=Decimal("0.00"),
                account_type="operational"
            )
        }
        
    async def process_critical_payment(self):
        """Обработка критического платежа 50,000 US4DT"""
        logger.info("🚨 Обработка критического платежа 50,000 US4DT...")
        
        try:
            # Проверка достаточности средств
            if not await self._check_sufficient_funds(self.critical_payment_amount):
                logger.error("❌ Недостаточно средств для критического платежа!")
                await self._request_emergency_funding()
                return False
                
            # Создание транзакции
            transaction = US4DTTransaction(
                transaction_id=f"US4DT-TX-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                from_account="US4DT:TREASURY",
                to_account="US4DT:BANSHEE_CORP",
                amount=self.critical_payment_amount,
                purpose="Critical Payment - US4DT-CR-1756203842",
                status="pending",
                timestamp=datetime.now(),
                reference=self.critical_payment_id
            )
            
            # Выполнение транзакции
            success = await self._execute_transaction(transaction)
            
            if success:
                logger.info("✅ Критический платеж 50,000 US4DT выполнен успешно!")
                await self._generate_payment_receipt(transaction)
                return True
            else:
                logger.error("❌ Ошибка выполнения критического платежа!")
                return False
                
        except Exception as e:
            logger.error(f"❌ Критическая ошибка при обработке платежа: {e}")
            return False
            
    async def _check_sufficient_funds(self, amount: Decimal) -> bool:
        """Проверка достаточности средств"""
        total_available = sum(account.balance_us4dt for account in self.accounts.values())
        return total_available >= amount
        
    async def _execute_transaction(self, transaction: US4DTTransaction) -> bool:
        """Выполнение транзакции"""
        try:
            # Проверка баланса отправителя
            from_account = self._get_account_by_name(transaction.from_account)
            if not from_account or from_account.balance_us4dt < transaction.amount:
                logger.error(f"❌ Недостаточно средств на счете {transaction.from_account}")
                return False
                
            # Списание средств
            from_account.balance_us4dt -= transaction.amount
            from_account.last_updated = datetime.now()
            
            # Зачисление средств
            to_account = self._get_account_by_name(transaction.to_account)
            if to_account:
                to_account.balance_us4dt += transaction.amount
                to_account.last_updated = datetime.now()
                
            # Обновление статуса транзакции
            transaction.status = "completed"
            
            # Добавление в историю транзакций
            self.transactions.append(transaction)
            
            logger.info(f"✅ Транзакция {transaction.transaction_id} выполнена: {transaction.amount} US4DT")
            return True
            
        except Exception as e:
            logger.error(f"❌ Ошибка выполнения транзакции: {e}")
            transaction.status = "failed"
            return False
            
    def _get_account_by_name(self, account_name: str) -> Optional[TreasuryAccount]:
        """Получение счета по имени"""
        for account in self.accounts.values():
            if account.account_name == account_name:
                return account
        return None
        
    async def _generate_payment_receipt(self, transaction: US4DTTransaction):
        """Генерация квитанции об оплате"""
        receipt = f"""
═══════════════════════════════════════════════════════════════
💰 US4DT Payment Receipt
═══════════════════════════════════════════════════════════════
📄 Transaction: {transaction.transaction_id}
📅 Date:        {transaction.timestamp.strftime('%Y-%m-%d %H:%M:%S')}
📄 Reference:   {transaction.reference}

👤 From:        {transaction.from_account}
🏢 To:          {transaction.to_account}
💵 Amount:      {transaction.amount:,.2f} US4DT
🎯 Purpose:     {transaction.purpose}
✅ Status:      {transaction.status.upper()}

🔒 Treasury Balance: {self.accounts['treasury_main'].balance_us4dt:,.2f} US4DT
═══════════════════════════════════════════════════════════════
"""
        
        # Сохранение квитанции
        filename = f"payment_receipt_{transaction.transaction_id}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(receipt)
            
        logger.info(f"📄 Квитанция сохранена: {filename}")
        
    async def _request_emergency_funding(self):
        """Запрос экстренного финансирования"""
        logger.warning("🚨 Запрос экстренного финансирования...")
        
        # Логика запроса дополнительного финансирования
        emergency_amount = self.critical_payment_amount - self.accounts['treasury_main'].balance_us4dt
        
        logger.warning(f"⚠️ Требуется экстренное финансирование: {emergency_amount:,.2f} US4DT")
        
    async def hire_administrator(self, name: str, salary_us4dt: Decimal):
        """Найм администратора с пожизненным контрактом"""
        logger.info(f"👩‍💼 Найм администратора: {name}")
        
        employee_id = f"EMP-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        contract = EmployeeContract(
            employee_id=employee_id,
            name=name,
            position="Administrator",
            contract_type="lifetime",
            salary_us4dt=salary_us4dt,
            start_date=datetime.now(),
            status="active"
        )
        
        self.employees[employee_id] = contract
        
        logger.info(f"✅ Администратор {name} нанят с пожизненным контрактом")
        logger.info(f"💰 Зарплата: {salary_us4dt:,.2f} US4DT/месяц")
        logger.info(f"🏦 Пенсия при выходе: {salary_us4dt * contract.pension_rate:,.2f} US4DT/месяц")
        
        return employee_id
        
    async def process_salary_payment(self, employee_id: str):
        """Обработка выплаты зарплаты"""
        if employee_id not in self.employees:
            logger.error(f"❌ Сотрудник {employee_id} не найден")
            return False
            
        employee = self.employees[employee_id]
        
        # Определение суммы выплаты
        if employee.status == "active":
            payment_amount = employee.salary_us4dt
        elif employee.status == "maternity":
            payment_amount = employee.salary_us4dt * Decimal("0.8")  # 80% во время декрета
        elif employee.status == "retired":
            payment_amount = employee.salary_us4dt * employee.pension_rate
        else:
            logger.error(f"❌ Неизвестный статус сотрудника: {employee.status}")
            return False
            
        # Создание транзакции зарплаты
        transaction = US4DTTransaction(
            transaction_id=f"SALARY-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            from_account="US4DT:TREASURY",
            to_account=f"US4DT:EMPLOYEE_{employee_id}",
            amount=payment_amount,
            purpose=f"Salary payment - {employee.name} ({employee.position})",
            status="pending",
            timestamp=datetime.now(),
            reference=employee_id
        )
        
        # Выполнение транзакции
        success = await self._execute_transaction(transaction)
        
        if success:
            logger.info(f"✅ Зарплата выплачена {employee.name}: {payment_amount:,.2f} US4DT")
            return True
        else:
            logger.error(f"❌ Ошибка выплаты зарплаты {employee.name}")
            return False
            
    async def change_employee_status(self, employee_id: str, new_status: str):
        """Изменение статуса сотрудника"""
        if employee_id not in self.employees:
            logger.error(f"❌ Сотрудник {employee_id} не найден")
            return False
            
        employee = self.employees[employee_id]
        old_status = employee.status
        employee.status = new_status
        
        if new_status == "maternity":
            logger.info(f"🤱 {employee.name} переведен в декрет")
        elif new_status == "retired":
            logger.info(f"👵 {employee.name} вышел на пенсию")
            logger.info(f"🏦 Пенсия: {employee.salary_us4dt * employee.pension_rate:,.2f} US4DT/месяц")
        elif new_status == "active":
            logger.info(f"✅ {employee.name} возвращен к активной работе")
            
        logger.info(f"📝 Статус {employee.name} изменен: {old_status} → {new_status}")
        return True
        
    async def get_treasury_status(self) -> Dict[str, Any]:
        """Получение статуса казначейства"""
        total_balance = sum(account.balance_us4dt for account in self.accounts.values())
        active_employees = sum(1 for emp in self.employees.values() if emp.status == "active")
        
        return {
            "total_balance_us4dt": float(total_balance),
            "accounts": {
                name: {
                    "balance": float(account.balance_us4dt),
                    "type": account.account_type,
                    "last_updated": account.last_updated.isoformat()
                }
                for name, account in self.accounts.items()
            },
            "employees": {
                emp_id: {
                    "name": emp.name,
                    "position": emp.position,
                    "status": emp.status,
                    "salary": float(emp.salary_us4dt),
                    "contract_type": emp.contract_type
                }
                for emp_id, emp in self.employees.items()
            },
            "active_employees": active_employees,
            "total_employees": len(self.employees),
            "critical_payment_status": "pending" if self.critical_payment_amount > 0 else "completed",
            "timestamp": datetime.now().isoformat(),
            "version": "0.01"
        }

# Основная функция
async def main():
    """Основная функция управления казначейством"""
    treasury = US4DTTreasury()
    
    logger.info("🏛️ Запуск системы управления казначейством US4DT...")
    
    # 1. Обработка критического платежа
    logger.info("🚨 Приоритет 1: Обработка критического платежа 50,000 US4DT")
    await treasury.process_critical_payment()
    
    # 2. Найм администратора
    logger.info("👩‍💼 Приоритет 2: Найм администратора с пожизненным контрактом")
    admin_id = await treasury.hire_administrator(
        name="Елена Администраторова",
        salary_us4dt=Decimal("5000.00")  # 5,000 US4DT/месяц
    )
    
    # 3. Выплата зарплаты
    logger.info("💰 Приоритет 3: Выплата зарплаты администратору")
    await treasury.process_salary_payment(admin_id)
    
    # 4. Статус казначейства
    status = await treasury.get_treasury_status()
    logger.info(f"📊 Статус казначейства: {json.dumps(status, indent=2)}")
    
    logger.info("✅ Система управления казначейством US4DT готова к работе!")

if __name__ == "__main__":
    asyncio.run(main())
