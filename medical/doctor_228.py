#!/usr/bin/env python3
"""
Doctor 228 - Медосмотр команды и системы
Медицинский модуль для диагностики состояния команды и технического здоровья
"""

import os
import psutil
import time
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from enum import Enum

class HealthStatus(Enum):
    """Статус здоровья"""
    EXCELLENT = "отличное"
    GOOD = "хорошее"
    SATISFACTORY = "удовлетворительное"
    POOR = "плохое"
    CRITICAL = "критическое"

class MedicalExamType(Enum):
    """Типы медосмотра"""
    ROUTINE = "плановый"
    EMERGENCY = "экстренный"
    PREVENTIVE = "профилактический"
    PSYCHOLOGICAL = "психологический"
    TECHNICAL = "технический"

class Doctor228:
    """Доктор 228 - главный врач команды"""
    
    def __init__(self):
        self.doctor_name = "Доктор 228"
        self.specialization = "Системная диагностика и командное здоровье"
        self.license_number = "MED-228-2025"
        self.medical_records = {}
        self.system_vitals = {}
        self.last_checkup = None
        
    def get_system_vitals(self) -> Dict[str, Any]:
        """Получение системных показателей здоровья"""
        try:
            vitals = {
                'timestamp': datetime.now().isoformat(),
                'cpu_usage': psutil.cpu_percent(interval=1),
                'memory_usage': psutil.virtual_memory().percent,
                'disk_usage': psutil.disk_usage('/').percent,
                'boot_time': datetime.fromtimestamp(psutil.boot_time()).isoformat(),
                'processes_count': len(psutil.pids()),
                'network_connections': len(psutil.net_connections()),
                'temperature': self._get_system_temperature()
            }
            
            self.system_vitals = vitals
            return vitals
            
        except Exception as e:
            return {
                'timestamp': datetime.now().isoformat(),
                'error': f"Ошибка диагностики: {str(e)}",
                'status': 'unavailable'
            }
    
    def _get_system_temperature(self) -> Dict[str, float]:
        """Получение температуры системы"""
        try:
            temps = psutil.sensors_temperatures()
            if temps:
                temp_data = {}
                for name, entries in temps.items():
                    if entries:
                        temp_data[name] = entries[0].current
                return temp_data
            return {'system': 36.6}  # Нормальная температура по умолчанию
        except:
            return {'system': 36.6}
    
    def diagnose_system_health(self) -> Dict[str, Any]:
        """Диагностика здоровья системы"""
        vitals = self.get_system_vitals()
        
        health_assessment = {
            'doctor': self.doctor_name,
            'exam_type': MedicalExamType.TECHNICAL.value,
            'timestamp': datetime.now().isoformat(),
            'patient': 'Python Bot System',
            'vitals': vitals,
            'diagnosis': {},
            'overall_status': HealthStatus.GOOD,
            'recommendations': []
        }
        
        # Анализ CPU
        cpu_usage = vitals.get('cpu_usage', 0)
        if cpu_usage > 80:
            health_assessment['diagnosis']['cpu'] = {
                'status': HealthStatus.POOR.value,
                'issue': 'Высокая нагрузка на процессор',
                'value': f"{cpu_usage}%"
            }
            health_assessment['recommendations'].append("Снизить нагрузку на CPU")
        elif cpu_usage > 60:
            health_assessment['diagnosis']['cpu'] = {
                'status': HealthStatus.SATISFACTORY.value,
                'issue': 'Умеренная нагрузка на процессор',
                'value': f"{cpu_usage}%"
            }
        else:
            health_assessment['diagnosis']['cpu'] = {
                'status': HealthStatus.GOOD.value,
                'issue': 'Процессор работает нормально',
                'value': f"{cpu_usage}%"
            }
        
        # Анализ памяти
        memory_usage = vitals.get('memory_usage', 0)
        if memory_usage > 85:
            health_assessment['diagnosis']['memory'] = {
                'status': HealthStatus.CRITICAL.value,
                'issue': 'Критическая нехватка памяти',
                'value': f"{memory_usage}%"
            }
            health_assessment['recommendations'].append("Немедленно освободить память")
            health_assessment['overall_status'] = HealthStatus.CRITICAL
        elif memory_usage > 70:
            health_assessment['diagnosis']['memory'] = {
                'status': HealthStatus.POOR.value,
                'issue': 'Высокое потребление памяти',
                'value': f"{memory_usage}%"
            }
            health_assessment['recommendations'].append("Оптимизировать использование памяти")
        else:
            health_assessment['diagnosis']['memory'] = {
                'status': HealthStatus.GOOD.value,
                'issue': 'Память используется нормально',
                'value': f"{memory_usage}%"
            }
        
        # Анализ диска
        disk_usage = vitals.get('disk_usage', 0)
        if disk_usage > 90:
            health_assessment['diagnosis']['disk'] = {
                'status': HealthStatus.CRITICAL.value,
                'issue': 'Критическая нехватка места на диске',
                'value': f"{disk_usage}%"
            }
            health_assessment['recommendations'].append("Очистить диск немедленно")
            if health_assessment['overall_status'] != HealthStatus.CRITICAL:
                health_assessment['overall_status'] = HealthStatus.POOR
        elif disk_usage > 75:
            health_assessment['diagnosis']['disk'] = {
                'status': HealthStatus.SATISFACTORY.value,
                'issue': 'Мало места на диске',
                'value': f"{disk_usage}%"
            }
            health_assessment['recommendations'].append("Рассмотреть очистку диска")
        else:
            health_assessment['diagnosis']['disk'] = {
                'status': HealthStatus.GOOD.value,
                'issue': 'Достаточно места на диске',
                'value': f"{disk_usage}%"
            }
        
        return health_assessment
    
    def medical_checkup_team(self) -> Dict[str, Any]:
        """Медосмотр команды"""
        team_checkup = {
            'doctor': self.doctor_name,
            'exam_type': MedicalExamType.ROUTINE.value,
            'timestamp': datetime.now().isoformat(),
            'team_members': {},
            'overall_team_health': HealthStatus.GOOD.value,
            'recommendations': []
        }
        
        # Медосмотр CEO CHERE CHEF CLAUDE
        team_checkup['team_members']['ceo_claude'] = {
            'name': 'CEO CHERE CHEF CLAUDE',
            'position': 'Chief Executive Officer',
            'health_status': HealthStatus.EXCELLENT.value,
            'vitals': {
                'stress_level': 'низкий',
                'performance': '127% роста',
                'mental_state': 'алгоритмически стабильный',
                'leadership_capacity': 'максимальная'
            },
            'notes': 'Отличное состояние. Речь на VC Board прошла успешно.',
            'next_checkup': (datetime.now() + timedelta(days=90)).isoformat()
        }
        
        # Медосмотр Михала Узорного (Служба безопасности)
        team_checkup['team_members']['security_mikhail'] = {
            'name': 'Михал Узорный',
            'position': 'Офицер безопасности',
            'health_status': HealthStatus.GOOD.value,
            'vitals': {
                'stress_level': 'повышенный (работа с угрозами)',
                'vigilance': 'максимальная',
                'mental_state': 'бдительный',
                'reaction_time': 'отличная'
            },
            'notes': 'Хорошее состояние. Рекомендуется отдых после дежурств.',
            'next_checkup': (datetime.now() + timedelta(days=60)).isoformat()
        }
        
        # Медосмотр CTO SERFCODER
        team_checkup['team_members']['cto_serfcoder'] = {
            'name': 'SERFCODER',
            'position': 'Chief Technology Officer',
            'health_status': HealthStatus.GOOD.value,
            'vitals': {
                'stress_level': 'умеренный',
                'coding_productivity': 'высокая',
                'mental_state': 'сосредоточенный',
                'technical_expertise': 'отличная'
            },
            'notes': 'Хорошее состояние. Python Bot развивается успешно.',
            'next_checkup': (datetime.now() + timedelta(days=60)).isoformat()
        }
        
        # Медосмотр системы Server 228
        team_checkup['team_members']['server_228'] = {
            'name': 'Server 228',
            'position': 'Высоконагруженный сервер',
            'health_status': HealthStatus.SATISFACTORY.value,
            'vitals': {
                'uptime': '24/7',
                'load_capacity': '16 cores, 64GB RAM',
                'gpu_health': 'стабильное',
                'network_performance': 'отличная'
            },
            'notes': 'Удовлетворительное состояние. Требует профилактики.',
            'next_checkup': (datetime.now() + timedelta(days=30)).isoformat()
        }
        
        # Общие рекомендации для команды
        team_checkup['recommendations'] = [
            "Всем сотрудникам соблюдать режим труда и отдыха",
            "Михалу Узорному дополнительный отдых после дежурств",
            "Server 228 требует профилактического обслуживания",
            "CEO CLAUDE продолжать в том же духе",
            "Провести следующий групповой медосмотр через 30 дней"
        ]
        
        self.last_checkup = datetime.now()
        return team_checkup
    
    def emergency_medical_protocol(self, patient: str, symptoms: List[str]) -> Dict[str, Any]:
        """Экстренный медицинский протокол"""
        emergency = {
            'doctor': self.doctor_name,
            'exam_type': MedicalExamType.EMERGENCY.value,
            'timestamp': datetime.now().isoformat(),
            'patient': patient,
            'symptoms': symptoms,
            'emergency_assessment': {},
            'immediate_actions': [],
            'status': 'active'
        }
        
        # Анализ симптомов
        critical_symptoms = ['system_crash', 'memory_leak', 'security_breach', 'data_loss']
        if any(symptom in symptoms for symptom in critical_symptoms):
            emergency['emergency_assessment'] = {
                'severity': 'критическая',
                'priority': 'немедленное вмешательство',
                'risk_level': 'высокий'
            }
            emergency['immediate_actions'] = [
                "Изолировать пораженную систему",
                "Остановить все процессы",
                "Уведомить службу безопасности",
                "Запустить процедуры восстановления"
            ]
        else:
            emergency['emergency_assessment'] = {
                'severity': 'умеренная',
                'priority': 'плановое лечение',
                'risk_level': 'средний'
            }
            emergency['immediate_actions'] = [
                "Провести диагностику",
                "Применить стандартные процедуры",
                "Мониторить состояние"
            ]
        
        return emergency
    
    def generate_medical_report(self) -> str:
        """Генерация медицинского отчёта"""
        system_health = self.diagnose_system_health()
        team_health = self.medical_checkup_team()
        
        report = f"""
═══════════════════════════════════════════════════════════════
🏥 МЕДИЦИНСКИЙ ОТЧЁТ - ДОКТОР 228
═══════════════════════════════════════════════════════════════
👨‍⚕️ Врач: {self.doctor_name}
🏥 Специализация: {self.specialization}
📋 Лицензия: {self.license_number}
📅 Дата осмотра: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

🖥️ ТЕХНИЧЕСКОЕ ЗДОРОВЬЕ СИСТЕМЫ:
╭─────────────────────────────────────────────────────────────╮
│ 🔍 Общий статус: {system_health['overall_status'].value.upper()}                             │
│ 💻 CPU: {system_health['diagnosis']['cpu']['value']} - {system_health['diagnosis']['cpu']['status']}              │
│ 🧠 Память: {system_health['diagnosis']['memory']['value']} - {system_health['diagnosis']['memory']['status']}          │
│ 💾 Диск: {system_health['diagnosis']['disk']['value']} - {system_health['diagnosis']['disk']['status']}            │
╰─────────────────────────────────────────────────────────────╯

👥 МЕДОСМОТР КОМАНДЫ:
╭─────────────────────────────────────────────────────────────╮
│ 👑 CEO CLAUDE: {team_health['team_members']['ceo_claude']['health_status']}                           │
│    └ Производительность: 127% роста                        │
│    └ Ментальное состояние: алгоритмически стабильный       │
│                                                             │
│ 🛡️ Михал Узорный: {team_health['team_members']['security_mikhail']['health_status']}                        │
│    └ Бдительность: максимальная                            │
│    └ Стресс: повышенный (работа с угрозами)                │
│                                                             │
│ 💻 CTO SERFCODER: {team_health['team_members']['cto_serfcoder']['health_status']}                         │
│    └ Продуктивность: высокая                               │
│    └ Состояние: сосредоточенный                            │
│                                                             │
│ 🖥️ Server 228: {team_health['team_members']['server_228']['health_status']}                   │
│    └ Время работы: 24/7                                    │
│    └ Нагрузка: 16 cores, 64GB RAM                          │
╰─────────────────────────────────────────────────────────────╯

💊 МЕДИЦИНСКИЕ РЕКОМЕНДАЦИИ:
"""
        
        # Добавляем рекомендации
        for i, recommendation in enumerate(team_health['recommendations'], 1):
            report += f"  {i}. {recommendation}\n"
        
        report += f"""
📅 ГРАФИК МЕДОСМОТРОВ:
• CEO CLAUDE: следующий через 90 дней
• Михал Узорный: следующий через 60 дней  
• CTO SERFCODER: следующий через 60 дней
• Server 228: следующий через 30 дней

🏥 ЗАКЛЮЧЕНИЕ ДОКТОРА 228:
Общее состояние команды и системы удовлетворительное.
Banshee Emulation Corporation функционирует стабильно.
Рекомендуется соблюдение режима профилактики.

👨‍⚕️ Доктор 228
Лицензия: {self.license_number}
═══════════════════════════════════════════════════════════════
        """
        
        return report
    
    def prescribe_treatment(self, patient: str, diagnosis: str) -> Dict[str, Any]:
        """Назначение лечения"""
        treatment = {
            'doctor': self.doctor_name,
            'patient': patient,
            'diagnosis': diagnosis,
            'timestamp': datetime.now().isoformat(),
            'prescription': [],
            'follow_up': None
        }
        
        # Назначения в зависимости от диагноза
        if 'stress' in diagnosis.lower():
            treatment['prescription'] = [
                "Отдых 8 часов в сутки",
                "Снижение рабочей нагрузки на 20%",
                "Регулярные перерывы каждые 2 часа",
                "Медитация 15 минут в день"
            ]
        elif 'memory' in diagnosis.lower():
            treatment['prescription'] = [
                "Перезапуск системы",
                "Очистка кэша",
                "Оптимизация процессов",
                "Мониторинг потребления памяти"
            ]
        elif 'cpu' in diagnosis.lower():
            treatment['prescription'] = [
                "Снижение нагрузки на процессор",
                "Оптимизация алгоритмов",
                "Распределение задач",
                "Охлаждение системы"
            ]
        else:
            treatment['prescription'] = [
                "Профилактический отдых",
                "Регулярные проверки",
                "Здоровый образ жизни системы"
            ]
        
        treatment['follow_up'] = (datetime.now() + timedelta(days=7)).isoformat()
        return treatment

# Глобальный экземпляр Доктора 228
doctor_228 = Doctor228()

def medical_checkup() -> Dict[str, Any]:
    """Внешний API для медосмотра"""
    return doctor_228.medical_checkup_team()

def system_diagnosis() -> Dict[str, Any]:
    """Внешний API для диагностики системы"""
    return doctor_228.diagnose_system_health()

def get_medical_report() -> str:
    """Внешний API для получения медицинского отчёта"""
    return doctor_228.generate_medical_report()

def emergency_medical(patient: str, symptoms: List[str]) -> Dict[str, Any]:
    """Внешний API для экстренной медицины"""
    return doctor_228.emergency_medical_protocol(patient, symptoms)

if __name__ == "__main__":
    # Демонстрация работы Доктора 228
    print("🏥 Инициализация медицинского модуля...")
    print(f"👨‍⚕️ Доктор: {doctor_228.doctor_name}")
    print(f"📋 Специализация: {doctor_228.specialization}")
    
    # Проведение медосмотра
    print("\n🔍 Проведение медосмотра команды...")
    checkup = medical_checkup()
    print(f"Статус команды: {checkup['overall_team_health']}")
    
    # Диагностика системы
    print("\n🖥️ Диагностика технического здоровья...")
    diagnosis = system_diagnosis()
    print(f"Статус системы: {diagnosis['overall_status'].value}")
    
    # Полный отчёт
    print("\n" + get_medical_report())
