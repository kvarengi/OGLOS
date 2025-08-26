#!/usr/bin/env python3
"""
Security Officer Module - Михал Узорный (ГРУ)
Система безопасности для Python Bot с классификацией угроз
"""

import os
import logging
import hashlib
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from enum import Enum

class ThreatLevel(Enum):
    """Уровни угроз"""
    LOW = "низкий"
    MEDIUM = "средний"
    HIGH = "высокий"
    CRITICAL = "критический"

class AttackType(Enum):
    """Типы атак"""
    CODE_INJECTION = "code_injection"
    TOKEN_THEFT = "token_theft"
    BOT_IMPERSONATION = "bot_impersonation"
    UNAUTHORIZED_ACCESS = "unauthorized_access"
    DATA_EXFILTRATION = "data_exfiltration"

class SecurityOfficer:
    """Офицер безопасности - Михал Узорный"""
    
    def __init__(self):
        self.officer_name = "Михал Узорный"
        self.unit = "Служба безопасности"
        self.clearance_level = "ОГРАНИЧЕННЫЙ ДОСТУП"
        self.incident_log = []
        self.threat_patterns = self._initialize_threat_patterns()
        self.setup_logging()
        
    def setup_logging(self):
        """Настройка системы логирования"""
        logging.basicConfig(
            filename='security_log.txt',
            level=logging.WARNING,
            format='%(asctime)s - SECURITY - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        self.logger = logging.getLogger('SecurityOfficer')
    
    def _initialize_threat_patterns(self) -> Dict[str, Any]:
        """Инициализация паттернов угроз"""
        return {
            'dangerous_imports': [
                'os.system', 'subprocess.call', 'eval(', 'exec(',
                'import os', '__import__', 'open(', 'file(',
                'input(', 'raw_input(', 'compile(', 'execfile('
            ],
            'suspicious_commands': [
                '/code', '/run', '/exec', '/shell', '/bash',
                'python', 'sh', 'cmd', 'powershell'
            ],
            'restricted_files': [
                'config.py', 'security_officer.py', '.env',
                'W3bPythonBotToken', 'private_key', 'password'
            ],
            'network_indicators': [
                'socket', 'urllib', 'requests', 'http',
                'ftp', 'ssh', 'telnet', 'nc ', 'netcat'
            ]
        }
    
    def analyze_code_execution_threat(self, code: str, user_id: int) -> Dict[str, Any]:
        """Анализ угрозы выполнения кода - ПРИОРИТЕТ ГРУ"""
        threat_assessment = {
            'timestamp': datetime.now().isoformat(),
            'user_id': user_id,
            'officer': self.officer_name,
            'unit': self.unit,
            'threat_level': ThreatLevel.CRITICAL,  # По умолчанию критический
            'attack_type': AttackType.CODE_INJECTION,
            'code_hash': hashlib.sha256(code.encode()).hexdigest(),
            'threats_detected': [],
            'action_required': True,
            'classification': 'ПОТЕНЦИАЛЬНАЯ АТАКА - ВЫПОЛНЕНИЕ КОДА'
        }
        
        # Анализ опасных импортов
        for pattern in self.threat_patterns['dangerous_imports']:
            if pattern in code.lower():
                threat_assessment['threats_detected'].append({
                    'type': 'dangerous_import',
                    'pattern': pattern,
                    'risk': 'высокий'
                })
        
        # Анализ сетевых операций
        for pattern in self.threat_patterns['network_indicators']:
            if pattern in code.lower():
                threat_assessment['threats_detected'].append({
                    'type': 'network_operation',
                    'pattern': pattern,
                    'risk': 'критический'
                })
        
        # Анализ файловых операций
        for pattern in self.threat_patterns['restricted_files']:
            if pattern in code:
                threat_assessment['threats_detected'].append({
                    'type': 'file_access',
                    'pattern': pattern,
                    'risk': 'критический'
                })
        
        # Оценка итогового уровня угрозы
        if len(threat_assessment['threats_detected']) >= 3:
            threat_assessment['threat_level'] = ThreatLevel.CRITICAL
        elif len(threat_assessment['threats_detected']) >= 2:
            threat_assessment['threat_level'] = ThreatLevel.HIGH
        elif len(threat_assessment['threats_detected']) >= 1:
            threat_assessment['threat_level'] = ThreatLevel.MEDIUM
        else:
            threat_assessment['threat_level'] = ThreatLevel.LOW
        
        # Логирование инцидента
        self.log_security_incident(threat_assessment)
        
        return threat_assessment
    
    def security_clearance_check(self, user_id: int, command: str) -> bool:
        """Проверка допуска безопасности"""
        
        # Все команды выполнения кода требуют проверки ГРУ
        if any(cmd in command.lower() for cmd in self.threat_patterns['suspicious_commands']):
            self.logger.warning(
                f"SECURITY ALERT - User {user_id} attempted command: {command}"
            )
            return False
        
        return True
    
    def log_security_incident(self, threat_assessment: Dict[str, Any]):
        """Логирование инцидента безопасности"""
        incident = {
            'incident_id': f"INC-{int(time.time())}",
            'timestamp': threat_assessment['timestamp'],
            'officer': self.officer_name,
            'classification': threat_assessment['classification'],
            'threat_level': threat_assessment['threat_level'].value,
            'details': threat_assessment
        }
        
        self.incident_log.append(incident)
        
        # Критические угрозы логируются как ERROR
        if threat_assessment['threat_level'] in [ThreatLevel.CRITICAL, ThreatLevel.HIGH]:
            self.logger.error(f"КРИТИЧЕСКАЯ УГРОЗА: {incident}")
        else:
            self.logger.warning(f"Инцидент безопасности: {incident}")
    
    def generate_security_report(self) -> str:
        """Генерация отчёта безопасности"""
        report = f"""
═══════════════════════════════════════════════════════════════
🛡️  ОТЧЁТ БЕЗОПАСНОСТИ
═══════════════════════════════════════════════════════════════
👤 Офицер: {self.officer_name}
🏛️  Подразделение: {self.unit}
🔐 Уровень доступа: {self.clearance_level}
📅 Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

🚨 КЛАССИФИКАЦИЯ УГРОЗ:
▸ Выполнение кода через /code - ПОТЕНЦИАЛЬНАЯ АТАКА
▸ Команды /run, /exec - ВЫСОКАЯ УГРОЗА
▸ Импорты os, subprocess - КРИТИЧЕСКАЯ УГРОЗА

📊 СТАТИСТИКА ИНЦИДЕНТОВ:
▸ Всего инцидентов: {len(self.incident_log)}
▸ Критических: {len([i for i in self.incident_log if 'КРИТИЧЕСКАЯ' in str(i)])}
▸ Высоких: {len([i for i in self.incident_log if 'HIGH' in str(i)])}

🔍 ПОСЛЕДНИЕ ИНЦИДЕНТЫ:
"""
        
        # Последние 5 инцидентов
        for incident in self.incident_log[-5:]:
            report += f"▸ {incident['incident_id']}: {incident['classification']}\n"
        
        report += f"""
🛡️  РЕКОМЕНДАЦИИ БЕЗОПАСНОСТИ:
▸ НЕМЕДЛЕННО заблокировать выполнение произвольного кода
▸ Внедрить sandbox для изоляции выполнения
▸ Усилить мониторинг команд /code и /run
▸ Провести аудит всех токенов доступа

👮‍♂️ Офицер безопасности: {self.officer_name}
═══════════════════════════════════════════════════════════════
        """
        
        return report
    
    def emergency_security_protocol(self):
        """Протокол экстренной безопасности"""
        alert = f"""
🚨 ЭКСТРЕННЫЙ ПРОТОКОЛ БЕЗОПАСНОСТИ АКТИВИРОВАН 🚨
═══════════════════════════════════════════════════════════════
👤 Офицер: {self.officer_name}
⏰ Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

🔴 УГРОЗА: ВЫПОЛНЕНИЕ ПРОИЗВОЛЬНОГО КОДА
🔴 СТАТУС: ПОТЕНЦИАЛЬНАЯ АТАКА НА СИСТЕМУ

📋 НЕМЕДЛЕННЫЕ ДЕЙСТВИЯ:
1. Остановить все боты
2. Изолировать токены доступа
3. Провести аудит логов
4. Уведомить вышестоящее командование

🛡️ СЛУЖБА БЕЗОПАСНОСТИ КОНТРОЛИРУЕТ СИТУАЦИЮ
═══════════════════════════════════════════════════════════════
        """
        
        print(alert)
        self.logger.critical("ЭКСТРЕННЫЙ ПРОТОКОЛ АКТИВИРОВАН")
        
        return alert

# Глобальный экземпляр офицера безопасности
security_officer = SecurityOfficer()

def analyze_code_threat(code: str, user_id: int) -> Dict[str, Any]:
    """Внешний API для анализа угроз кода"""
    return security_officer.analyze_code_execution_threat(code, user_id)

def security_check(user_id: int, command: str) -> bool:
    """Внешний API для проверки безопасности"""
    return security_officer.security_clearance_check(user_id, command)

def get_security_report() -> str:
    """Внешний API для получения отчёта"""
    return security_officer.generate_security_report()

def emergency_alert():
    """Внешний API для экстренного оповещения"""
    return security_officer.emergency_security_protocol()

if __name__ == "__main__":
    # Демонстрация работы системы безопасности
    print("🛡️ Инициализация системы безопасности...")
    print(f"👤 Офицер: {security_officer.officer_name}")
    print(f"🏛️ Подразделение: {security_officer.unit}")
    
    # Тестовый анализ угрозы
    test_code = "import os; os.system('rm -rf /')"
    threat = analyze_code_threat(test_code, 12345)
    print(f"\n🚨 Анализ угрозы: {threat['classification']}")
    print(f"🔴 Уровень: {threat['threat_level'].value}")
    
    # Отчёт безопасности
    print("\n" + get_security_report())
