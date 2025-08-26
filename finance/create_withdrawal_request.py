#!/usr/bin/env python3
"""
Interactive Withdrawal Request Creator
Интерактивное создание заявки на вывод средств

Author: Maestro Claude
Version: 0.01
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from finance.withdrawal_request_system import WithdrawalRequestSystem
import json

def get_user_input(prompt: str, required: bool = True) -> str:
    """Получение пользовательского ввода"""
    while True:
        value = input(f"{prompt}: ").strip()
        if value or not required:
            return value
        print("❌ Это поле обязательно для заполнения!")

def select_service() -> str:
    """Выбор услуги"""
    services = {
        "1": "server_architecture",
        "2": "cloud_deployment", 
        "3": "github_monitoring",
        "4": "payment_system",
        "5": "orchestration"
    }
    
    print("\n🎯 ДОСТУПНЫЕ УСЛУГИ:")
    print("1. Серверная архитектура (150,000 RUB)")
    print("2. Облачное развертывание (75,000 RUB)")
    print("3. GitHub мониторинг (25,000 RUB/мес)")
    print("4. Платежная система (100,000 RUB)")
    print("5. Оркестрация кластера (80,000 RUB)")
    
    while True:
        choice = input("\nВыберите услугу (1-5): ").strip()
        if choice in services:
            return services[choice]
        print("❌ Неверный выбор! Введите число от 1 до 5.")

def main():
    """Основная функция создания заявки"""
    print("═" * 80)
    print("📋 СОЗДАНИЕ ЗАЯВКИ НА ВЫВОД СРЕДСТВ НА TON КОШЕЛЕК")
    print("═" * 80)
    
    system = WithdrawalRequestSystem()
    
    try:
        # Выбор услуги
        service_type = select_service()
        
        # Показ формы для выбранной услуги
        print("\n" + "═" * 80)
        print("📄 ФОРМА ЗАЯВКИ")
        print("═" * 80)
        form = system.generate_request_form(service_type)
        print(form)
        
        # Сбор данных
        print("\n" + "═" * 80)
        print("📝 ЗАПОЛНЕНИЕ ЗАЯВКИ")
        print("═" * 80)
        
        applicant_name = get_user_input("👤 Ваше имя")
        ton_wallet = get_user_input("🏦 TON кошелек (формат UQ...)")
        additional_info = get_user_input("📝 Дополнительная информация", required=False)
        
        # Создание заявки
        print("\n🔄 Создание заявки...")
        
        request = system.create_withdrawal_request(
            applicant_name=applicant_name,
            service_type=service_type,
            ton_wallet_address=ton_wallet,
            additional_description=additional_info
        )
        
        print(f"\n✅ ЗАЯВКА СОЗДАНА УСПЕШНО!")
        print(f"📄 ID заявки: {request.request_id}")
        print(f"💰 Сумма: {request.amount_requested} {request.currency}")
        print(f"💎 В TON: ~{system.calculate_ton_amount(request.amount_requested)} TON")
        print(f"🏦 TON кошелек: {request.ton_wallet.address}")
        
        # Автоматическое одобрение для демо
        print(f"\n🔄 Обработка заявки...")
        approved = system.process_request(
            request.request_id, 
            approve=True, 
            notes="Автоматическое одобрение для демонстрации"
        )
        
        if approved:
            print("✅ Заявка одобрена!")
            
            # Выполнение вывода
            confirm = input("\n💸 Выполнить вывод средств? (y/n): ").strip().lower()
            if confirm in ['y', 'yes', 'да', 'д']:
                print("🔄 Выполнение вывода...")
                result = system.execute_withdrawal(request.request_id)
                
                if result["success"]:
                    print("\n🎉 ВЫВОД ВЫПОЛНЕН УСПЕШНО!")
                    print(f"💎 Переведено: {result['ton_amount']} TON")
                    print(f"💰 Эквивалент: {result['rub_amount']} RUB")
                    print(f"🔗 Хеш транзакции: {result['transaction_hash']}")
                    print(f"🏦 На кошелек: {result['wallet_address']}")
                else:
                    print(f"❌ Ошибка вывода: {result['error']}")
            else:
                print("⏸️ Вывод отложен. Заявка остается в статусе 'approved'")
        else:
            print("❌ Заявка отклонена")
            
        # Сохранение отчета
        report_file = f"withdrawal_report_{request.request_id}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(system.get_request_status(request.request_id), f, indent=2, ensure_ascii=False)
        
        print(f"\n📄 Отчет сохранен: {report_file}")
        
    except ValueError as e:
        print(f"\n❌ Ошибка валидации: {e}")
    except KeyboardInterrupt:
        print(f"\n\n⛔ Создание заявки прервано пользователем")
    except Exception as e:
        print(f"\n❌ Неожиданная ошибка: {e}")
    
    print(f"\n{'═' * 80}")
    print("📊 Система заявок v0.01 | Maestro Claude")
    print("═" * 80)

if __name__ == "__main__":
    main()
