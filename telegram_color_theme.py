#!/usr/bin/env python3
"""
Telegram Color Theme - Разноцветная разметка для темного чата

Author: Maestro Claude
Version: 0.02
Features: Dark Theme Colors, Syntax Highlighting, Visual Enhancement, EVA Theme, Sanitizer
"""

import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

@dataclass
class ColorTheme:
    """Цветовая тема для Telegram"""
    # Основные цвета
    primary: str = "🔵"      # Синий - основная информация
    success: str = "✅"       # Зеленый - успех
    warning: str = "⚠️"       # Желтый - предупреждения
    error: str = "❌"         # Красный - ошибки
    info: str = "ℹ️"          # Голубой - информация
    
    # Специальные цвета
    security: str = "🔒"      # Безопасность
    admin: str = "👑"         # Администраторы
    trinity: str = "🔺"       # Троичность
    cloud: str = "🌐"         # Облако
    device: str = "📱"        # Устройства
    debug: str = "🔧"         # Отладка
    audit: str = "📊"         # Аудит
    whitelist: str = "📋"     # Белый список
    
    # Статусы
    online: str = "🟢"        # Онлайн
    offline: str = "🔴"       # Оффлайн
    connecting: str = "🟡"    # Подключение
    loading: str = "⏳"        # Загрузка
    
    # Действия
    add: str = "➕"           # Добавить
    remove: str = "➖"        # Удалить
    edit: str = "✏️"          # Редактировать
    check: str = "🔍"         # Проверить
    restart: str = "🔄"       # Перезапуск
    stop: str = "⏹️"          # Остановить
    start: str = "▶️"         # Запустить
    
    # Время
    time: str = "⏰"           # Время
    date: str = "📅"          # Дата
    duration: str = "⏱️"       # Длительность
    
    # Пользователи
    user: str = "👤"          # Пользователь
    admin_user: str = "👑"    # Админ пользователь
    blocked_user: str = "🚫"  # Заблокированный
    whitelist_user: str = "✅" # В белом списке

@dataclass
class EVAColorTheme(ColorTheme):
    """EVA: неоновая палитра для темного режима"""
    primary: str = "🟣"      # Фиолетовый акцент
    success: str = "🟢"
    warning: str = "🟡"
    error: str = "🟥"
    info: str = "🔷"
    security: str = "🛡️"
    admin: str = "👾"
    trinity: str = "🟪"
    cloud: str = "☁️"
    device: str = "🖥️"
    debug: str = "🧪"
    audit: str = "📈"
    whitelist: str = "🧾"
    online: str = "🟢"
    offline: str = "🟥"
    connecting: str = "🟠"
    loading: str = "⏳"

class TelegramColorFormatter:
    """Форматтер цветной разметки для Telegram"""
    
    def __init__(self, theme: str = "default"):
        if theme.lower() == "eva":
            self.theme = EVAColorTheme()
        else:
            self.theme = ColorTheme()
        self.color_patterns = {
            # Системные сообщения
            r'\*\*([^*]+)\*\*': f"{self.theme.primary}\\1{self.theme.primary}",
            r'✅ ([^✅]+)': f"{self.theme.success}\\1",
            r'❌ ([^❌]+)': f"{self.theme.error}\\1",
            r'⚠️ ([^⚠️]+)': f"{self.theme.warning}\\1",
            r'ℹ️ ([^ℹ️]+)': f"{self.theme.info}\\1",
            
            # Безопасность
            r'🔒 ([^🔒]+)': f"{self.theme.security}\\1",
            r'👑 ([^👑]+)': f"{self.theme.admin}\\1",
            r'🔺 ([^🔺]+)': f"{self.theme.trinity}\\1",
            
            # Облако и устройства
            r'🌐 ([^🌐]+)': f"{self.theme.cloud}\\1",
            r'📱 ([^📱]+)': f"{self.theme.device}\\1",
            r'🔧 ([^🔧]+)': f"{self.theme.debug}\\1",
            
            # Статусы
            r'🟢 ([^🟢]+)': f"{self.theme.online}\\1",
            r'🔴 ([^🔴]+)': f"{self.theme.offline}\\1",
            r'🟡 ([^🟡]+)': f"{self.theme.connecting}\\1",
            r'⏳ ([^⏳]+)': f"{self.theme.loading}\\1",
            
            # Действия
            r'➕ ([^➕]+)': f"{self.theme.add}\\1",
            r'➖ ([^➖]+)': f"{self.theme.remove}\\1",
            r'✏️ ([^✏️]+)': f"{self.theme.edit}\\1",
            r'🔍 ([^🔍]+)': f"{self.theme.check}\\1",
            r'🔄 ([^🔄]+)': f"{self.theme.restart}\\1",
            
            # Время
            r'⏰ ([^⏰]+)': f"{self.theme.time}\\1",
            r'📅 ([^📅]+)': f"{self.theme.date}\\1",
            r'⏱️ ([^⏱️]+)': f"{self.theme.duration}\\1",
            
            # Пользователи
            r'👤 ([^👤]+)': f"{self.theme.user}\\1",
            r'🚫 ([^🚫]+)': f"{self.theme.blocked_user}\\1",
        }
        
    @staticmethod
    def sanitize_text(text: str) -> str:
        """Удаляет неразрывные и скрытые пробелы, BOM и нулевую ширину."""
        if text is None:
            return ""
        # NBSP, ZWSP, ZWNJ, BOM
        replacements = ["\u00A0", "\u200B", "\u200C", "\ufeff"]
        for r in replacements:
            text = text.replace(r.encode('utf-8').decode('unicode_escape'), '') if r.startswith('\\u') else text.replace(r, '')
        # Запасной путь для прямых символов
        text = text.replace('\u00A0', ' ').replace('\u200b', '').replace('\u200c', '').replace('\ufeff', '')
        return text.strip()

    def format_message(self, message: str) -> str:
        """Форматирование сообщения с цветами"""
        formatted = self.sanitize_text(message)
        
        # Применение цветовых паттернов
        for pattern, replacement in self.color_patterns.items():
            formatted = re.sub(pattern, replacement, formatted)
            
        return formatted
        
    def format_status_message(self, status_type: str, content: str) -> str:
        """Форматирование статусного сообщения"""
        status_icons = {
            "success": self.theme.success,
            "error": self.theme.error,
            "warning": self.theme.warning,
            "info": self.theme.info,
            "security": self.theme.security,
            "admin": self.theme.admin,
            "trinity": self.theme.trinity,
            "cloud": self.theme.cloud,
            "device": self.theme.device,
            "debug": self.theme.debug,
            "audit": self.theme.audit,
            "whitelist": self.theme.whitelist
        }
        
        icon = status_icons.get(status_type, self.theme.info)
        return f"{icon} {content}"
        
    def format_code_block(self, code: str, language: str = "python") -> str:
        """Форматирование блока кода"""
        code = self.sanitize_text(code)
        return f"""
```{language}
{code}
```
        """
        
    def format_table(self, headers: List[str], rows: List[List[str]]) -> str:
        """Форматирование таблицы"""
        table = f"{self.theme.info} **ТАБЛИЦА**\n\n"
        
        # Заголовки
        table += "| " + " | ".join(headers) + " |\n"
        table += "|" + "|".join(["---"] * len(headers)) + "|\n"
        
        # Строки
        for row in rows:
            table += "| " + " | ".join(row) + " |\n"
            
        return table
        
    def format_progress_bar(self, current: int, total: int, width: int = 20) -> str:
        """Форматирование прогресс-бара"""
        progress = int((current / total) * width)
        bar = "█" * progress + "░" * (width - progress)
        percentage = int((current / total) * 100)
        
        if percentage < 30:
            color = self.theme.error
        elif percentage < 70:
            color = self.theme.warning
        else:
            color = self.theme.success
            
        return f"{color} Прогресс: [{bar}] {percentage}%"
        
    def format_alert(self, alert_type: str, message: str) -> str:
        """Форматирование алерта"""
        message = self.sanitize_text(message)
        alert_icons = {
            "success": f"{self.theme.success} **УСПЕХ**",
            "error": f"{self.theme.error} **ОШИБКА**",
            "warning": f"{self.theme.warning} **ПРЕДУПРЕЖДЕНИЕ**",
            "info": f"{self.theme.info} **ИНФОРМАЦИЯ**",
            "security": f"{self.theme.security} **БЕЗОПАСНОСТЬ**",
            "critical": f"🚨 **КРИТИЧЕСКОЕ**"
        }
        
        header = alert_icons.get(alert_type, alert_icons["info"])
        return f"{header}\n\n{message}"
        
    def format_list(self, items: List[str], list_type: str = "bullet") -> str:
        """Форматирование списка"""
        items = [self.sanitize_text(i) for i in items]
        if list_type == "bullet":
            return "\n".join([f"• {item}" for item in items])
        elif list_type == "numbered":
            return "\n".join([f"{i+1}. {item}" for i, item in enumerate(items)])
        elif list_type == "check":
            return "\n".join([f"✅ {item}" for item in items])
        elif list_type == "cross":
            return "\n".join([f"❌ {item}" for item in items])
        else:
            return "\n".join([f"• {item}" for item in items])
            
    def format_header(self, text: str, level: int = 1) -> str:
        """Форматирование заголовка"""
        text = self.sanitize_text(text)
        if level == 1:
            return f"{self.theme.primary} **{text.upper()}**"
        elif level == 2:
            return f"{self.theme.info} **{text}**"
        elif level == 3:
            return f"{self.theme.warning} **{text}**"
        else:
            return f"**{text}**"
            
    def format_key_value(self, key: str, value: str, icon: str = None) -> str:
        """Форматирование пары ключ-значение"""
        key = self.sanitize_text(key)
        value = self.sanitize_text(value)
        if icon:
            return f"{icon} **{key}:** {value}"
        else:
            return f"**{key}:** {value}"
            
    def format_timestamp(self, timestamp: str) -> str:
        """Форматирование временной метки"""
        return f"{self.theme.time} {timestamp}"
        
    def format_user_mention(self, username: str, user_type: str = "user") -> str:
        """Форматирование упоминания пользователя"""
        username = self.sanitize_text(username)
        user_icons = {
            "user": self.theme.user,
            "admin": self.theme.admin_user,
            "blocked": self.theme.blocked_user,
            "whitelist": self.theme.whitelist_user
        }
        
        icon = user_icons.get(user_type, self.theme.user)
        return f"{icon} @{username}"
        
    def format_system_info(self, info_type: str, value: str) -> str:
        """Форматирование системной информации"""
        value = self.sanitize_text(value)
        info_icons = {
            "os": "💻",
            "python": "🐍",
            "memory": "💾",
            "cpu": "⚡",
            "network": "🌐",
            "disk": "💿",
            "uptime": "⏱️",
            "version": "📋"
        }
        
        icon = info_icons.get(info_type, self.theme.info)
        return f"{icon} **{info_type.upper()}:** {value}"
        
    def format_security_level(self, level: str) -> str:
        """Форматирование уровня безопасности"""
        level_icons = {
            "low": f"{self.theme.success} Низкий",
            "medium": f"{self.theme.warning} Средний",
            "high": f"{self.theme.error} Высокий",
            "critical": f"🚨 Критический"
        }
        
        return level_icons.get(level.lower(), f"{self.theme.info} {level}")
        
    def format_permission(self, permission: str, granted: bool = True) -> str:
        """Форматирование разрешения"""
        permission = self.sanitize_text(permission)
        if granted:
            return f"{self.theme.success} {permission}"
        else:
            return f"{self.theme.error} {permission}"
            
    def format_connection_status(self, status: str) -> str:
        """Форматирование статуса подключения"""
        status_icons = {
            "connected": f"{self.theme.online} Подключено",
            "disconnected": f"{self.theme.offline} Отключено",
            "connecting": f"{self.theme.connecting} Подключение...",
            "error": f"{self.theme.error} Ошибка подключения"
        }
        
        return status_icons.get(status.lower(), f"{self.theme.info} {status}")

# Пример использования
if __name__ == "__main__":
    formatter = TelegramColorFormatter(theme="eva")
    print("=== EVA Theme Preview ===")
    print(formatter.format_status_message("success", "Операция выполнена успешно"))
    print(formatter.format_alert("warning", "Внимание! Обнаружена подозрительная активность"))
    items = ["Проверка безопасности", "Обновление системы", "Резервное копирование"]
    print(formatter.format_list(items, "check"))
    print(formatter.format_header("Система безопасности", 1))
    print(formatter.format_key_value("Статус", "Активен", formatter.theme.success))
    print(formatter.format_user_mention("admin", "admin"))
    print(formatter.format_system_info("python", "3.11.9"))
    print(formatter.format_security_level("high"))
    print(formatter.format_connection_status("connected"))
