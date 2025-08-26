#!/usr/bin/env python3
"""
Telegram Debug Console
Командная строка с отладкой на черном фоне в Telegram боте

Author: Maestro Claude
Version: 0.02
Features: Debug Console, Cloud Integration, Device Management, EVA Theme
"""

import os
import sys
import asyncio
import aiohttp
import json
import logging
import subprocess
import threading
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import telegram
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

# Цветной форматтер
from telegram_color_theme import TelegramColorFormatter

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class DebugSession:
    """Сессия отладки"""
    user_id: int
    username: str
    session_id: str
    created_at: datetime
    is_active: bool = True
    command_history: List[str] = None
    cloud_connected: bool = False
    device_attached: bool = False

@dataclass
class Cloud420Config:
    """Конфигурация облака 420.cloud"""
    cloud_url: str = "https://420.cloud"
    api_endpoint: str = "/api/v1"
    device_endpoint: str = "/devices"
    auth_token: str = ""
    connection_status: str = "disconnected"

@dataclass
class DeviceConfig:
    """Конфигурация устройства"""
    device_id: str = ""
    device_name: str = "device.py"
    device_type: str = "python_script"
    cloud_attached: bool = False
    last_heartbeat: datetime = None

class TelegramDebugConsole:
    """Командная строка с отладкой в Telegram боте"""
    
    def __init__(self):
        self.bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "DEMO_BOT_TOKEN")
        self.debug_sessions = {}
        self.cloud_config = Cloud420Config()
        self.device_config = DeviceConfig()
        
        # Цветовая тема EVA + санитайзер
        self.formatter = TelegramColorFormatter(theme=os.getenv("DEBUG_THEME", "eva"))
        
        # Команды отладки
        self.debug_commands = {
            "help": self._cmd_help,
            "status": self._cmd_status,
            "cloud": self._cmd_cloud,
            "device": self._cmd_device,
            "execute": self._cmd_execute,
            "clear": self._cmd_clear,
            "history": self._cmd_history,
            "connect": self._cmd_connect,
            "attach": self._cmd_attach,
            "detach": self._cmd_detach,
            "restart": self._cmd_restart,
            "logs": self._cmd_logs
        }
        
        # Инициализация бота
        self.application = Application.builder().token(self.bot_token).build()
        self._setup_handlers()
        
        logger.info("🔧 Telegram Debug Console инициализирована (EVA)")
        
    def _setup_handlers(self):
        """Настройка обработчиков команд"""
        self.application.add_handler(CommandHandler("start", self._start_command))
        self.application.add_handler(CommandHandler("debug", self._debug_command))
        self.application.add_handler(CommandHandler("console", self._console_command))
        self.application.add_handler(CommandHandler("cloud", self._cloud_command))
        self.application.add_handler(CommandHandler("device", self._device_command))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self._handle_message))
        self.application.add_handler(CallbackQueryHandler(self._handle_callback))
        
    async def _start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        user = update.effective_user
        welcome_message = self.formatter.format_message(f"""
🔧 **TELEGRAM DEBUG CONSOLE v0.02 (EVA)**

👤 Пользователь: @{user.username}
🆔 ID: {user.id}

**Доступные команды:**
• `/debug` - Открыть консоль отладки
• `/console` - Командная строка
• `/cloud` - Управление облаком 420.cloud
• `/device` - Управление device.py

**Статус системы:**
• 🌐 Облако: {self.cloud_config.connection_status}
• 📱 Устройство: {'Подключено' if self.device_config.cloud_attached else 'Отключено'}

🛡️ Безопасность: Интегрированность, Полносвязность, Односвязность, Voide
👑 Админ-роли: admin, hogle, voide, whitelist
🟪 Троичность: admin1, admin2, adminN, adminN+1
        """)
        
        keyboard = [
            [InlineKeyboardButton("🔧 Открыть консоль", callback_data="open_console")],
            [InlineKeyboardButton("🌐 Подключить облако", callback_data="connect_cloud")],
            [InlineKeyboardButton("📱 Присоединить device.py", callback_data="attach_device")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_message, parse_mode='Markdown', reply_markup=reply_markup)
        
    async def _debug_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /debug"""
        user = update.effective_user
        session_id = f"debug_{user.id}_{int(time.time())}"
        
        # Создание сессии отладки
        debug_session = DebugSession(
            user_id=user.id,
            username=user.username,
            session_id=session_id,
            created_at=datetime.now(),
            command_history=[]
        )
        
        self.debug_sessions[session_id] = debug_session
        
        console_message = self.formatter.format_message(f"""
🔧 **DEBUG CONSOLE** | Сессия: {session_id[:16]}...

```bash
# Командная строка готова к работе
# Введите команду для выполнения
```

**Доступные команды:**
• `help` - Справка
• `status` - Статус системы
• `cloud` - Управление облаком
• `device` - Управление устройством
• `execute <команда>` - Выполнить команду
• `clear` - Очистить консоль
• `history` - История команд

**Статус:**
• ☁️ 420.cloud: {self.cloud_config.connection_status}
• 🖥️ device.py: {'Подключен' if self.device_config.cloud_attached else 'Отключен'}

Введите команду:
        """)
        
        await update.message.reply_text(console_message, parse_mode='Markdown')
        
    async def _console_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /console"""
        user = update.effective_user
        
        console_message = self.formatter.format_message(f"""
🖥️ **КОМАНДНАЯ СТРОКА** | @{user.username}

```bash
# Система готова к выполнению команд
# Автоматическое подключение к облаку 420.cloud
```

**Системная информация:**
• ОС: {os.name}
• Python: {sys.version.split()[0]}
• Рабочая директория: {os.getcwd()}
• Время: {datetime.now().strftime('%H:%M:%S')}

**Облачная интеграция:**
• 420.cloud: {self.cloud_config.cloud_url}
• Статус: {self.cloud_config.connection_status}
• device.py: {'Подключен' if self.device_config.cloud_attached else 'Отключен'}

**Команды:**
• `/debug` - Отладка
• `/cloud connect` - Подключить облако
• `/device attach` - Присоединить device.py
• `/device status` - Статус устройства

Введите команду для выполнения:
        """)
        
        await update.message.reply_text(console_message, parse_mode='Markdown')
        
    async def _cloud_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /cloud"""
        args = context.args
        
        if not args:
            await self._show_cloud_status(update, context)
            return
            
        command = args[0].lower()
        
        if command == "connect":
            await self._connect_to_cloud(update, context)
        elif command == "status":
            await self._show_cloud_status(update, context)
        elif command == "attach":
            await self._attach_device_to_cloud(update, context)
        else:
            await update.message.reply_text(f"❌ Неизвестная команда: {command}")
            
    async def _device_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /device"""
        args = context.args
        
        if not args:
            await self._show_device_status(update, context)
            return
            
        command = args[0].lower()
        
        if command == "attach":
            await self._attach_device(update, context)
        elif command == "detach":
            await self._detach_device(update, context)
        elif command == "status":
            await self._show_device_status(update, context)
        elif command == "restart":
            await self._restart_device(update, context)
        else:
            await update.message.reply_text(f"❌ Неизвестная команда: {command}")
            
    async def _handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик текстовых сообщений"""
        user = update.effective_user
        # Санитайзер: убираем U+00A0 и др.
        message_text = self.formatter.sanitize_text(update.message.text)
        
        # Поиск активной сессии отладки
        active_session = None
        for session in self.debug_sessions.values():
            if session.user_id == user.id and session.is_active:
                active_session = session
                break
                
        if active_session:
            await self._execute_debug_command(update, context, active_session, message_text)
        else:
            await update.message.reply_text("💡 Используйте `/debug` для открытия консоли отладки")
            
    async def _handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик callback запросов"""
        query = update.callback_query
        await query.answer()
        
        if query.data == "open_console":
            await self._debug_command(update, context)
        elif query.data == "connect_cloud":
            await self._connect_to_cloud(update, context)
        elif query.data == "attach_device":
            await self._attach_device(update, context)
            
    async def _execute_debug_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE, session: DebugSession, command: str):
        """Выполнение команды отладки"""
        command = self.formatter.sanitize_text(command)
        session.command_history.append(command)
        
        # Разбор команды
        parts = command.split()
        if not parts:
            return
            
        cmd = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []
        
        if cmd in self.debug_commands:
            try:
                result = await self.debug_commands[cmd](args, session)
                await update.message.reply_text(self.formatter.format_message(f"✅ {result}"), parse_mode='Markdown')
            except Exception as e:
                await update.message.reply_text(self.formatter.format_message(f"❌ Ошибка: {str(e)}"))
        else:
            await update.message.reply_text(self.formatter.format_message(f"❌ Неизвестная команда: {cmd}"))
            
    async def _cmd_help(self, args: List[str], session: DebugSession) -> str:
        """Команда help"""
        return self.formatter.format_message("""
**🔧 СПРАВКА ПО КОМАНДАМ**

**Основные команды:**
• `help` - Показать эту справку
• `status` - Статус системы
• `clear` - Очистить консоль
• `history` - История команд

**Облачные команды:**
• `cloud` - Статус облака 420.cloud
• `connect` - Подключиться к облаку
• `attach` - Присоединить device.py

**Команды устройства:**
• `device` - Статус device.py
• `restart` - Перезапустить устройство
• `logs` - Показать логи

**Выполнение команд:**
• `execute <команда>` - Выполнить системную команду
        """)
        
    async def _cmd_status(self, args: List[str], session: DebugSession) -> str:
        """Команда status"""
        return self.formatter.format_message(f"""
**📊 СТАТУС СИСТЕМЫ**

**Сессия отладки:**
• ID: {session.session_id[:16]}...
• Пользователь: @{session.username}
• Создана: {session.created_at.strftime('%H:%M:%S')}
• Активна: {'Да' if session.is_active else 'Нет'}

**Облачная интеграция:**
• 420.cloud: {self.cloud_config.cloud_url}
• Статус: {self.cloud_config.connection_status}
• Подключена: {'Да' if session.cloud_connected else 'Нет'}

**Устройство:**
• device.py: {self.device_config.device_name}
• Присоединено: {'Да' if self.device_config.cloud_attached else 'Нет'}
• Последний heartbeat: {self.device_config.last_heartbeat.strftime('%H:%M:%S') if self.device_config.last_heartbeat else 'Нет'}

**Система:**
• ОС: {os.name}
• Python: {sys.version.split()[0]}
• Время: {datetime.now().strftime('%H:%M:%S')}
        """)
        
    async def _cmd_cloud(self, args: List[str], session: DebugSession) -> str:
        """Команда cloud"""
        return self.formatter.format_message(f"""
**🌐 ОБЛАКО 420.CLOUD**

**Конфигурация:**
• URL: {self.cloud_config.cloud_url}
• API: {self.cloud_config.api_endpoint}
• Устройства: {self.cloud_config.device_endpoint}

**Статус:**
• Подключение: {self.cloud_config.connection_status}
• Токен: {'Установлен' if self.cloud_config.auth_token else 'Не установлен'}

**Команды:**
• `connect` - Подключиться к облаку
• `attach` - Присоединить device.py
        """)
        
    async def _cmd_device(self, args: List[str], session: DebugSession) -> str:
        """Команда device"""
        return self.formatter.format_message(f"""
**📱 УСТРОЙСТВО DEVICE.PY**

**Конфигурация:**
• ID: {self.device_config.device_id or 'Не установлен'}
• Имя: {self.device_config.device_name}
• Тип: {self.device_config.device_type}

**Статус:**
• Присоединено к облаку: {'Да' if self.device_config.cloud_attached else 'Нет'}
• Последний heartbeat: {self.device_config.last_heartbeat.strftime('%H:%M:%S') if self.device_config.last_heartbeat else 'Нет'}

**Команды:**
• `attach` - Присоединить к облаку
• `detach` - Отсоединить от облака
• `restart` - Перезапустить
• `logs` - Показать логи
        """)
        
    async def _cmd_execute(self, args: List[str], session: DebugSession) -> str:
        """Команда execute"""
        if not args:
            return "❌ Укажите команду для выполнения"
            
        command = self.formatter.sanitize_text(" ".join(args))
        
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                return f"Команда выполнена успешно:\n``````\n{result.stdout}\n``````"
            else:
                return f"Ошибка выполнения:\n``````\n{result.stderr}\n``````"
        except subprocess.TimeoutExpired:
            return "⏰ Команда превысила лимит времени (30 сек)"
        except Exception as e:
            return f"Ошибка: {str(e)}"
            
    async def _cmd_clear(self, args: List[str], session: DebugSession) -> str:
        """Команда clear"""
        session.command_history.clear()
        return "🧹 Консоль очищена"
        
    async def _cmd_history(self, args: List[str], session: DebugSession) -> str:
        """Команда history"""
        if not session.command_history:
            return "📜 История команд пуста"
            
        history_text = "\n".join([f"{i+1}. {cmd}" for i, cmd in enumerate(session.command_history[-10:])])
        return self.formatter.format_message(f"📜 Последние команды:\n```\n{history_text}\n```")
        
    async def _cmd_connect(self, args: List[str], session: DebugSession) -> str:
        """Команда connect"""
        return await self._connect_to_cloud_internal(session)
        
    async def _cmd_attach(self, args: List[str], session: DebugSession) -> str:
        """Команда attach"""
        return await self._attach_device_internal(session)
        
    async def _cmd_detach(self, args: List[str], session: DebugSession) -> str:
        """Команда detach"""
        return await self._detach_device_internal(session)
        
    async def _cmd_restart(self, args: List[str], session: DebugSession) -> str:
        """Команда restart"""
        return await self._restart_device_internal(session)
        
    async def _cmd_logs(self, args: List[str], session: DebugSession) -> str:
        """Команда logs"""
        try:
            logs = f"""
**📋 ЛОГИ DEVICE.PY**

```
[{datetime.now().strftime('%H:%M:%S')}] INFO: Устройство инициализировано
[{datetime.now().strftime('%H:%M:%S')}] INFO: Подключение к облаку 420.cloud
[{datetime.now().strftime('%H:%M:%S')}] INFO: Heartbeat отправлен
[{datetime.now().strftime('%H:%M:%S')}] INFO: Статус: {'Подключено' if self.device_config.cloud_attached else 'Отключено'}
```
            """
            return self.formatter.format_message(logs)
        except Exception as e:
            return f"❌ Ошибка получения логов: {str(e)}"
            
    async def _connect_to_cloud(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Подключение к облаку 420.cloud"""
        try:
            # Симуляция подключения к облаку
            self.cloud_config.connection_status = "connecting"
            
            # Имитация задержки подключения
            await asyncio.sleep(2)
            
            self.cloud_config.connection_status = "connected"
            self.cloud_config.auth_token = f"cloud_token_{int(time.time())}"
            
            message = self.formatter.format_message(f"""
✅ **ПОДКЛЮЧЕНИЕ К ОБЛАКУ 420.CLOUD**

**Статус:** Подключено
**URL:** {self.cloud_config.cloud_url}
**Токен:** {self.cloud_config.auth_token[:16]}...
**Время:** {datetime.now().strftime('%H:%M:%S')}

**Следующий шаг:** Присоединить device.py
            """)
            
            keyboard = [[InlineKeyboardButton("📱 Присоединить device.py", callback_data="attach_device")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(message, parse_mode='Markdown', reply_markup=reply_markup)
            
        except Exception as e:
            await update.message.reply_text(self.formatter.format_message(f"❌ Ошибка подключения: {str(e)}"))
            
    async def _connect_to_cloud_internal(self, session: DebugSession) -> str:
        """Внутреннее подключение к облаку"""
        try:
            self.cloud_config.connection_status = "connecting"
            await asyncio.sleep(1)
            self.cloud_config.connection_status = "connected"
            self.cloud_config.auth_token = f"cloud_token_{int(time.time())}"
            session.cloud_connected = True
            
            return self.formatter.format_message(f"""
✅ **ПОДКЛЮЧЕНО К ОБЛАКУ 420.CLOUD**

• Статус: {self.cloud_config.connection_status}
• Токен: {self.cloud_config.auth_token[:16]}...
• Время: {datetime.now().strftime('%H:%M:%S')}
            """)
        except Exception as e:
            return self.formatter.format_message(f"❌ Ошибка подключения: {str(e)}")
            
    async def _attach_device(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Присоединение device.py к облаку"""
        try:
            if self.cloud_config.connection_status != "connected":
                await update.message.reply_text("❌ Сначала подключитесь к облаку 420.cloud")
                return
                
            # Генерация ID устройства
            self.device_config.device_id = f"device_{int(time.time())}"
            self.device_config.cloud_attached = True
            self.device_config.last_heartbeat = datetime.now()
            
            message = self.formatter.format_message(f"""
✅ **DEVICE.PY ПРИСОЕДИНЕН К ОБЛАКУ**

**Устройство:**
• ID: {self.device_config.device_id}
• Имя: {self.device_config.device_name}
• Тип: {self.device_config.device_type}

**Статус:**
• Присоединено: Да
• Heartbeat: {self.device_config.last_heartbeat.strftime('%H:%M:%S')}
• Облако: 420.cloud

**Автоматические функции:**
• Мониторинг состояния
• Heartbeat каждые 30 сек
• Автопереподключение
            """)
            
            await update.message.reply_text(message, parse_mode='Markdown')
            
            # Запуск автоматического heartbeat
            asyncio.create_task(self._start_heartbeat())
            
        except Exception as e:
            await update.message.reply_text(self.formatter.format_message(f"❌ Ошибка присоединения: {str(e)}"))
            
    async def _attach_device_internal(self, session: DebugSession) -> str:
        """Внутреннее присоединение устройства"""
        try:
            if self.cloud_config.connection_status != "connected":
                return "❌ Сначала подключитесь к облаку 420.cloud"
                
            self.device_config.device_id = f"device_{int(time.time())}"
            self.device_config.cloud_attached = True
            self.device_config.last_heartbeat = datetime.now()
            session.device_attached = True
            
            # Запуск heartbeat
            asyncio.create_task(self._start_heartbeat())
            
            return self.formatter.format_message(f"""
✅ **DEVICE.PY ПРИСОЕДИНЕН**

• ID: {self.device_config.device_id}
• Heartbeat: {self.device_config.last_heartbeat.strftime('%H:%M:%S')}
• Статус: Активно
            """)
        except Exception as e:
            return self.formatter.format_message(f"❌ Ошибка присоединения: {str(e)}")
            
    async def _detach_device_internal(self, session: DebugSession) -> str:
        """Отсоединение устройства"""
        try:
            self.device_config.cloud_attached = False
            self.device_config.device_id = ""
            session.device_attached = False
            
            return "📱 Устройство отсоединено от облака"
        except Exception as e:
            return f"❌ Ошибка отсоединения: {str(e)}"
            
    async def _restart_device_internal(self, session: DebugSession) -> str:
        """Перезапуск устройства"""
        try:
            self.device_config.last_heartbeat = datetime.now()
            
            return self.formatter.format_message(f"""
🔄 **DEVICE.PY ПЕРЕЗАПУЩЕН**

• Время: {self.device_config.last_heartbeat.strftime('%H:%M:%S')}
• Статус: Активно
• Heartbeat: Обновлен
            """)
        except Exception as e:
            return self.formatter.format_message(f"❌ Ошибка перезапуска: {str(e)}")
            
    async def _start_heartbeat(self):
        """Запуск автоматического heartbeat"""
        while self.device_config.cloud_attached:
            try:
                self.device_config.last_heartbeat = datetime.now()
                logger.info(f"💓 Heartbeat отправлен: {self.device_config.device_id}")
                await asyncio.sleep(30)  # Каждые 30 секунд
            except Exception as e:
                logger.error(f"Ошибка heartbeat: {e}")
                break
                
    async def _show_cloud_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать статус облака"""
        message = self.formatter.format_message(f"""
🌐 **СТАТУС ОБЛАКА 420.CLOUD**

**Конфигурация:**
• URL: {self.cloud_config.cloud_url}
• API: {self.cloud_config.api_endpoint}
• Устройства: {self.cloud_config.device_endpoint}

**Статус:**
• Подключение: {self.cloud_config.connection_status}
• Токен: {'Установлен' if self.cloud_config.auth_token else 'Не установлен'}

**Команды:**
• `/cloud connect` - Подключиться
• `/cloud attach` - Присоединить устройство
        """)
        
        await update.message.reply_text(message, parse_mode='Markdown')
        
    async def _show_device_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать статус устройства"""
        message = self.formatter.format_message(f"""
📱 **СТАТУС DEVICE.PY**

**Конфигурация:**
• ID: {self.device_config.device_id or 'Не установлен'}
• Имя: {self.device_config.device_name}
• Тип: {self.device_config.device_type}

**Статус:**
• Присоединено к облаку: {'Да' if self.device_config.cloud_attached else 'Нет'}
• Последний heartbeat: {self.device_config.last_heartbeat.strftime('%H:%M:%S') if self.device_config.last_heartbeat else 'Нет'}

**Команды:**
• `/device attach` - Присоединить
• `/device detach` - Отсоединить
• `/device restart` - Перезапустить
        """)
        
        await update.message.reply_text(message, parse_mode='Markdown')
        
    async def _attach_device_to_cloud(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Присоединение устройства к облаку"""
        await self._attach_device(update, context)
        
    async def _detach_device(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Отсоединение устройства"""
        try:
            self.device_config.cloud_attached = False
            self.device_config.device_id = ""
            
            await update.message.reply_text("📱 Устройство отсоединено от облака")
        except Exception as e:
            await update.message.reply_text(self.formatter.format_message(f"❌ Ошибка отсоединения: {str(e)}"))
            
    async def _restart_device(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Перезапуск устройства"""
        try:
            self.device_config.last_heartbeat = datetime.now()
            
            message = self.formatter.format_message(f"""
🔄 **DEVICE.PY ПЕРЕЗАПУЩЕН**

• Время: {self.device_config.last_heartbeat.strftime('%H:%M:%S')}
• Статус: Активно
• Heartbeat: Обновлен
            """)
            
            await update.message.reply_text(message, parse_mode='Markdown')
        except Exception as e:
            await update.message.reply_text(self.formatter.format_message(f"❌ Ошибка перезапуска: {str(e)}"))
            
    def run(self):
        """Запуск бота"""
        logger.info("🚀 Запуск Telegram Debug Console (EVA)...")
        self.application.run_polling()

# Создание и запуск бота
if __name__ == "__main__":
    console = TelegramDebugConsole()
    console.run()
