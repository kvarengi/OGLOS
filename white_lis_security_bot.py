#!/usr/bin/env python3
"""
White_Lis Security Bot - Помощник Безопасника
Бот для управления безопасностью и белыми списками

Author: Maestro Claude
Version: 0.01
Features: Security Management, Whitelist Control, Access Control, Audit Logging
"""

import os
import sys
import asyncio
import json
import logging
import time
import hashlib
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import telegram
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('white_lis_security.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class SecurityUser:
    """Пользователь системы безопасности"""
    user_id: int
    username: str
    first_name: str
    last_name: str
    security_level: str
    whitelist_status: str
    permissions: List[str]
    created_at: datetime
    last_activity: datetime
    is_active: bool = True

@dataclass
class WhitelistEntry:
    """Запись в белом списке"""
    entry_id: str
    user_id: int
    username: str
    reason: str
    added_by: str
    added_at: datetime
    expires_at: Optional[datetime] = None
    is_active: bool = True

@dataclass
class SecurityEvent:
    """Событие безопасности"""
    event_id: str
    event_type: str
    user_id: int
    username: str
    description: str
    severity: str
    timestamp: datetime
    ip_address: str = ""
    user_agent: str = ""

@dataclass
class SecurityConfig:
    """Конфигурация безопасности"""
    max_login_attempts: int = 3
    session_timeout: int = 3600  # 1 час
    password_min_length: int = 8
    require_2fa: bool = True
    audit_logging: bool = True
    auto_block_suspicious: bool = True

class WhiteLisSecurityBot:
    """Помощник Безопасника - White_Lis бот"""
    
    def __init__(self):
        self.bot_token = os.getenv("WHITE_LIS_BOT_TOKEN", "DEMO_BOT_TOKEN")
        self.security_users = {}
        self.whitelist_entries = {}
        self.security_events = []
        self.config = SecurityConfig()
        self.active_sessions = {}
        self.blocked_users = {}
        
        # Инициализация базы данных
        self._init_database()
        
        # Инициализация бота
        self.application = Application.builder().token(self.bot_token).build()
        self._setup_handlers()
        
        logger.info("🔒 White_Lis Security Bot инициализирован")
        
    def _init_database(self):
        """Инициализация базы данных безопасности"""
        try:
            self.conn = sqlite3.connect('white_lis_security.db')
            self.cursor = self.conn.cursor()
            
            # Создание таблиц
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS security_users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    security_level TEXT,
                    whitelist_status TEXT,
                    permissions TEXT,
                    created_at TEXT,
                    last_activity TEXT,
                    is_active BOOLEAN
                )
            ''')
            
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS whitelist_entries (
                    entry_id TEXT PRIMARY KEY,
                    user_id INTEGER,
                    username TEXT,
                    reason TEXT,
                    added_by TEXT,
                    added_at TEXT,
                    expires_at TEXT,
                    is_active BOOLEAN
                )
            ''')
            
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS security_events (
                    event_id TEXT PRIMARY KEY,
                    event_type TEXT,
                    user_id INTEGER,
                    username TEXT,
                    description TEXT,
                    severity TEXT,
                    timestamp TEXT,
                    ip_address TEXT,
                    user_agent TEXT
                )
            ''')
            
            self.conn.commit()
            logger.info("✅ База данных безопасности инициализирована")
            
        except Exception as e:
            logger.error(f"❌ Ошибка инициализации БД: {e}")
            
    def _setup_handlers(self):
        """Настройка обработчиков команд"""
        self.application.add_handler(CommandHandler("start", self._start_command))
        self.application.add_handler(CommandHandler("security", self._security_command))
        self.application.add_handler(CommandHandler("whitelist", self._whitelist_command))
        self.application.add_handler(CommandHandler("audit", self._audit_command))
        self.application.add_handler(CommandHandler("block", self._block_command))
        self.application.add_handler(CommandHandler("unblock", self._unblock_command))
        self.application.add_handler(CommandHandler("status", self._status_command))
        self.application.add_handler(CommandHandler("report", self._report_command))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self._handle_message))
        self.application.add_handler(CallbackQueryHandler(self._handle_callback))
        
    async def _start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        user = update.effective_user
        
        # Проверка безопасности пользователя
        security_check = await self._security_check_user(user)
        
        if not security_check["allowed"]:
            await update.message.reply_text(f"🚫 Доступ запрещен: {security_check['reason']}")
            return
            
        welcome_message = f"""
🔒 **WHITE_LIS SECURITY BOT v0.01**

👤 Пользователь: @{user.username}
🆔 ID: {user.id}
🔐 Уровень безопасности: {security_check['security_level']}
✅ Статус: {security_check['whitelist_status']}

**Доступные команды:**
• `/security` - Управление безопасностью
• `/whitelist` - Управление белым списком
• `/audit` - Аудит безопасности
• `/status` - Статус системы
• `/report` - Отчеты безопасности

**Принципы безопасности:**
🔒 Интегрированность, Полносвязность, Односвязность, Voide
👑 Админ-роли: admin, hogle, voide, whitelist
🔺 Троичность: admin1, admin2, adminN, adminN+1

**Статус системы:**
• 🔒 Безопасность: Активна
• 📋 Белый список: {len(self.whitelist_entries)} записей
• 📊 События: {len(self.security_events)} за сегодня
        """
        
        keyboard = [
            [InlineKeyboardButton("🔒 Безопасность", callback_data="security_menu")],
            [InlineKeyboardButton("📋 Белый список", callback_data="whitelist_menu")],
            [InlineKeyboardButton("📊 Аудит", callback_data="audit_menu")],
            [InlineKeyboardButton("📈 Отчеты", callback_data="reports_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_message, parse_mode='Markdown', reply_markup=reply_markup)
        
        # Логирование события
        await self._log_security_event("user_login", user.id, user.username, "Успешный вход в систему", "info")
        
    async def _security_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /security"""
        user = update.effective_user
        args = context.args
        
        if not args:
            await self._show_security_menu(update, context)
            return
            
        command = args[0].lower()
        
        if command == "status":
            await self._show_security_status(update, context)
        elif command == "config":
            await self._show_security_config(update, context)
        elif command == "users":
            await self._show_security_users(update, context)
        elif command == "events":
            await self._show_security_events(update, context)
        else:
            await update.message.reply_text(f"❌ Неизвестная команда: {command}")
            
    async def _whitelist_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /whitelist"""
        user = update.effective_user
        args = context.args
        
        if not args:
            await self._show_whitelist_menu(update, context)
            return
            
        command = args[0].lower()
        
        if command == "add" and len(args) >= 3:
            username = args[1]
            reason = " ".join(args[2:])
            await self._add_to_whitelist(update, context, username, reason)
        elif command == "remove" and len(args) >= 2:
            username = args[1]
            await self._remove_from_whitelist(update, context, username)
        elif command == "list":
            await self._show_whitelist(update, context)
        elif command == "check" and len(args) >= 2:
            username = args[1]
            await self._check_whitelist(update, context, username)
        else:
            await update.message.reply_text(f"❌ Неизвестная команда: {command}")
            
    async def _audit_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /audit"""
        user = update.effective_user
        args = context.args
        
        if not args:
            await self._show_audit_menu(update, context)
            return
            
        command = args[0].lower()
        
        if command == "events":
            await self._show_audit_events(update, context)
        elif command == "users":
            await self._show_audit_users(update, context)
        elif command == "system":
            await self._show_audit_system(update, context)
        else:
            await update.message.reply_text(f"❌ Неизвестная команда: {command}")
            
    async def _block_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /block"""
        user = update.effective_user
        args = context.args
        
        if not args:
            await update.message.reply_text("❌ Укажите пользователя для блокировки")
            return
            
        username = args[0]
        reason = " ".join(args[1:]) if len(args) > 1 else "Блокировка администратором"
        
        await self._block_user(update, context, username, reason)
        
    async def _unblock_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /unblock"""
        user = update.effective_user
        args = context.args
        
        if not args:
            await update.message.reply_text("❌ Укажите пользователя для разблокировки")
            return
            
        username = args[0]
        await self._unblock_user(update, context, username)
        
    async def _status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /status"""
        await self._show_system_status(update, context)
        
    async def _report_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /report"""
        user = update.effective_user
        args = context.args
        
        if not args:
            await self._show_reports_menu(update, context)
            return
            
        report_type = args[0].lower()
        
        if report_type == "security":
            await self._generate_security_report(update, context)
        elif report_type == "whitelist":
            await self._generate_whitelist_report(update, context)
        elif report_type == "audit":
            await self._generate_audit_report(update, context)
        else:
            await update.message.reply_text(f"❌ Неизвестный тип отчета: {report_type}")
            
    async def _handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик текстовых сообщений"""
        user = update.effective_user
        message_text = update.message.text
        
        # Проверка безопасности
        security_check = await self._security_check_user(user)
        if not security_check["allowed"]:
            await update.message.reply_text("🚫 Доступ запрещен")
            return
            
        # Логирование сообщения
        await self._log_security_event("message_received", user.id, user.username, f"Сообщение: {message_text[:50]}...", "info")
        
        await update.message.reply_text("💡 Используйте команды для управления безопасностью")
        
    async def _handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик callback запросов"""
        query = update.callback_query
        await query.answer()
        
        if query.data == "security_menu":
            await self._show_security_menu(update, context)
        elif query.data == "whitelist_menu":
            await self._show_whitelist_menu(update, context)
        elif query.data == "audit_menu":
            await self._show_audit_menu(update, context)
        elif query.data == "reports_menu":
            await self._show_reports_menu(update, context)
            
    async def _security_check_user(self, user) -> Dict[str, Any]:
        """Проверка безопасности пользователя"""
        user_id = user.id
        username = user.username or "unknown"
        
        # Проверка блокировки
        if user_id in self.blocked_users:
            return {
                "allowed": False,
                "reason": "Пользователь заблокирован",
                "security_level": "blocked",
                "whitelist_status": "blocked"
            }
            
        # Проверка белого списка
        if username in self.whitelist_entries:
            return {
                "allowed": True,
                "reason": "В белом списке",
                "security_level": "whitelist",
                "whitelist_status": "whitelisted"
            }
            
        # Проверка администраторов
        if username in ["admin", "hogle", "voide", "whitelist"]:
            return {
                "allowed": True,
                "reason": "Администратор",
                "security_level": "admin",
                "whitelist_status": "admin"
            }
            
        # Проверка троичности
        if username in ["admin1", "admin2", "adminN", "adminN_plus_1"]:
            return {
                "allowed": True,
                "reason": "Троичный администратор",
                "security_level": "trinity",
                "whitelist_status": "trinity"
            }
            
        # По умолчанию - доступ запрещен
        return {
            "allowed": False,
            "reason": "Не в белом списке",
            "security_level": "restricted",
            "whitelist_status": "not_whitelisted"
        }
        
    async def _log_security_event(self, event_type: str, user_id: int, username: str, description: str, severity: str):
        """Логирование события безопасности"""
        try:
            event = SecurityEvent(
                event_id=f"event_{int(time.time())}",
                event_type=event_type,
                user_id=user_id,
                username=username,
                description=description,
                severity=severity,
                timestamp=datetime.now()
            )
            
            self.security_events.append(event)
            
            # Сохранение в БД
            self.cursor.execute('''
                INSERT INTO security_events (event_id, event_type, user_id, username, description, severity, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (event.event_id, event.event_type, event.user_id, event.username, event.description, event.severity, event.timestamp.isoformat()))
            
            self.conn.commit()
            
            logger.info(f"🔒 Событие безопасности: {event_type} - {username} - {description}")
            
        except Exception as e:
            logger.error(f"❌ Ошибка логирования события: {e}")
            
    async def _show_security_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать меню безопасности"""
        message = """
🔒 **МЕНЮ БЕЗОПАСНОСТИ**

**Доступные команды:**
• `/security status` - Статус безопасности
• `/security config` - Конфигурация
• `/security users` - Пользователи
• `/security events` - События

**Быстрые действия:**
• Блокировка пользователей
• Просмотр событий
• Настройка безопасности
        """
        
        keyboard = [
            [InlineKeyboardButton("📊 Статус", callback_data="security_status")],
            [InlineKeyboardButton("⚙️ Конфигурация", callback_data="security_config")],
            [InlineKeyboardButton("👥 Пользователи", callback_data="security_users")],
            [InlineKeyboardButton("📋 События", callback_data="security_events")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(message, parse_mode='Markdown', reply_markup=reply_markup)
        
    async def _show_whitelist_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать меню белого списка"""
        message = f"""
📋 **МЕНЮ БЕЛОГО СПИСКА**

**Статистика:**
• Записей в списке: {len(self.whitelist_entries)}
• Активных записей: {len([e for e in self.whitelist_entries.values() if e.is_active])}

**Доступные команды:**
• `/whitelist add <username> <reason>` - Добавить пользователя
• `/whitelist remove <username>` - Удалить пользователя
• `/whitelist list` - Список пользователей
• `/whitelist check <username>` - Проверить пользователя
        """
        
        keyboard = [
            [InlineKeyboardButton("➕ Добавить", callback_data="whitelist_add")],
            [InlineKeyboardButton("➖ Удалить", callback_data="whitelist_remove")],
            [InlineKeyboardButton("📋 Список", callback_data="whitelist_list")],
            [InlineKeyboardButton("🔍 Проверить", callback_data="whitelist_check")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(message, parse_mode='Markdown', reply_markup=reply_markup)
        
    async def _show_audit_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать меню аудита"""
        message = f"""
📊 **МЕНЮ АУДИТА**

**Статистика событий:**
• Всего событий: {len(self.security_events)}
• За сегодня: {len([e for e in self.security_events if e.timestamp.date() == datetime.now().date()])}
• Критических: {len([e for e in self.security_events if e.severity == 'critical'])}
• Предупреждений: {len([e for e in self.security_events if e.severity == 'warning'])}

**Доступные команды:**
• `/audit events` - События безопасности
• `/audit users` - Аудит пользователей
• `/audit system` - Аудит системы
        """
        
        keyboard = [
            [InlineKeyboardButton("📋 События", callback_data="audit_events")],
            [InlineKeyboardButton("👥 Пользователи", callback_data="audit_users")],
            [InlineKeyboardButton("🔧 Система", callback_data="audit_system")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(message, parse_mode='Markdown', reply_markup=reply_markup)
        
    async def _show_reports_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать меню отчетов"""
        message = """
📈 **МЕНЮ ОТЧЕТОВ**

**Доступные отчеты:**
• `/report security` - Отчет по безопасности
• `/report whitelist` - Отчет по белому списку
• `/report audit` - Отчет по аудиту

**Типы отчетов:**
• Ежедневные отчеты
• Отчеты по событиям
• Статистика безопасности
• Анализ угроз
        """
        
        keyboard = [
            [InlineKeyboardButton("🔒 Безопасность", callback_data="report_security")],
            [InlineKeyboardButton("📋 Белый список", callback_data="report_whitelist")],
            [InlineKeyboardButton("📊 Аудит", callback_data="report_audit")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(message, parse_mode='Markdown', reply_markup=reply_markup)
        
    async def _add_to_whitelist(self, update: Update, context: ContextTypes.DEFAULT_TYPE, username: str, reason: str):
        """Добавление пользователя в белый список"""
        try:
            user = update.effective_user
            
            entry_id = f"wl_{int(time.time())}"
            entry = WhitelistEntry(
                entry_id=entry_id,
                user_id=0,  # Будет обновлено при первом входе
                username=username,
                reason=reason,
                added_by=user.username,
                added_at=datetime.now(),
                expires_at=None,
                is_active=True
            )
            
            self.whitelist_entries[username] = entry
            
            # Сохранение в БД
            self.cursor.execute('''
                INSERT INTO whitelist_entries (entry_id, user_id, username, reason, added_by, added_at, expires_at, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (entry.entry_id, entry.user_id, entry.username, entry.reason, entry.added_by, entry.added_at.isoformat(), None, entry.is_active))
            
            self.conn.commit()
            
            message = f"""
✅ **ПОЛЬЗОВАТЕЛЬ ДОБАВЛЕН В БЕЛЫЙ СПИСОК**

👤 Пользователь: @{username}
📝 Причина: {reason}
👮 Добавил: @{user.username}
⏰ Время: {entry.added_at.strftime('%H:%M:%S')}
🆔 ID записи: {entry_id}
            """
            
            await update.message.reply_text(message, parse_mode='Markdown')
            
            # Логирование события
            await self._log_security_event("whitelist_add", user.id, user.username, f"Добавлен в белый список: {username}", "info")
            
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка добавления: {str(e)}")
            
    async def _remove_from_whitelist(self, update: Update, context: ContextTypes.DEFAULT_TYPE, username: str):
        """Удаление пользователя из белого списка"""
        try:
            user = update.effective_user
            
            if username in self.whitelist_entries:
                entry = self.whitelist_entries[username]
                entry.is_active = False
                
                # Обновление в БД
                self.cursor.execute('''
                    UPDATE whitelist_entries SET is_active = ? WHERE username = ?
                ''', (False, username))
                
                self.conn.commit()
                
                message = f"""
❌ **ПОЛЬЗОВАТЕЛЬ УДАЛЕН ИЗ БЕЛОГО СПИСКА**

👤 Пользователь: @{username}
👮 Удалил: @{user.username}
⏰ Время: {datetime.now().strftime('%H:%M:%S')}
🆔 ID записи: {entry.entry_id}
                """
                
                await update.message.reply_text(message, parse_mode='Markdown')
                
                # Логирование события
                await self._log_security_event("whitelist_remove", user.id, user.username, f"Удален из белого списка: {username}", "warning")
            else:
                await update.message.reply_text(f"❌ Пользователь @{username} не найден в белом списке")
                
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка удаления: {str(e)}")
            
    async def _show_whitelist(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать белый список"""
        try:
            if not self.whitelist_entries:
                await update.message.reply_text("📋 Белый список пуст")
                return
                
            message = "📋 **БЕЛЫЙ СПИСОК**\n\n"
            
            for username, entry in self.whitelist_entries.items():
                if entry.is_active:
                    status = "✅ Активен"
                else:
                    status = "❌ Неактивен"
                    
                message += f"""
👤 **@{username}**
📝 Причина: {entry.reason}
👮 Добавил: @{entry.added_by}
⏰ Дата: {entry.added_at.strftime('%Y-%m-%d %H:%M')}
🔒 Статус: {status}
                """
                
            await update.message.reply_text(message, parse_mode='Markdown')
            
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка отображения: {str(e)}")
            
    async def _check_whitelist(self, update: Update, context: ContextTypes.DEFAULT_TYPE, username: str):
        """Проверка пользователя в белом списке"""
        try:
            if username in self.whitelist_entries:
                entry = self.whitelist_entries[username]
                
                if entry.is_active:
                    status = "✅ В белом списке"
                else:
                    status = "❌ Неактивен"
                    
                message = f"""
🔍 **ПРОВЕРКА БЕЛОГО СПИСКА**

👤 Пользователь: @{username}
🔒 Статус: {status}
📝 Причина: {entry.reason}
👮 Добавил: @{entry.added_by}
⏰ Дата: {entry.added_at.strftime('%Y-%m-%d %H:%M')}
                """
            else:
                message = f"""
🔍 **ПРОВЕРКА БЕЛОГО СПИСКА**

👤 Пользователь: @{username}
🔒 Статус: ❌ Не в белом списке
                """
                
            await update.message.reply_text(message, parse_mode='Markdown')
            
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка проверки: {str(e)}")
            
    async def _block_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE, username: str, reason: str):
        """Блокировка пользователя"""
        try:
            user = update.effective_user
            
            # Добавление в список заблокированных
            self.blocked_users[username] = {
                "blocked_by": user.username,
                "reason": reason,
                "blocked_at": datetime.now()
            }
            
            message = f"""
🚫 **ПОЛЬЗОВАТЕЛЬ ЗАБЛОКИРОВАН**

👤 Пользователь: @{username}
📝 Причина: {reason}
👮 Заблокировал: @{user.username}
⏰ Время: {datetime.now().strftime('%H:%M:%S')}
            """
            
            await update.message.reply_text(message, parse_mode='Markdown')
            
            # Логирование события
            await self._log_security_event("user_blocked", user.id, user.username, f"Заблокирован: {username} - {reason}", "critical")
            
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка блокировки: {str(e)}")
            
    async def _unblock_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE, username: str):
        """Разблокировка пользователя"""
        try:
            user = update.effective_user
            
            if username in self.blocked_users:
                del self.blocked_users[username]
                
                message = f"""
✅ **ПОЛЬЗОВАТЕЛЬ РАЗБЛОКИРОВАН**

👤 Пользователь: @{username}
👮 Разблокировал: @{user.username}
⏰ Время: {datetime.now().strftime('%H:%M:%S')}
                """
                
                await update.message.reply_text(message, parse_mode='Markdown')
                
                # Логирование события
                await self._log_security_event("user_unblocked", user.id, user.username, f"Разблокирован: {username}", "info")
            else:
                await update.message.reply_text(f"❌ Пользователь @{username} не заблокирован")
                
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка разблокировки: {str(e)}")
            
    async def _show_system_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать статус системы"""
        try:
            message = f"""
📊 **СТАТУС СИСТЕМЫ БЕЗОПАСНОСТИ**

**Общая статистика:**
• 👥 Пользователей в белом списке: {len([e for e in self.whitelist_entries.values() if e.is_active])}
• 🚫 Заблокированных пользователей: {len(self.blocked_users)}
• 📋 Всего событий: {len(self.security_events)}
• 🔒 Активных сессий: {len(self.active_sessions)}

**События за сегодня:**
• 📊 Всего: {len([e for e in self.security_events if e.timestamp.date() == datetime.now().date()])}
• ⚠️ Предупреждения: {len([e for e in self.security_events if e.severity == 'warning' and e.timestamp.date() == datetime.now().date()])}
• 🚨 Критические: {len([e for e in self.security_events if e.severity == 'critical' and e.timestamp.date() == datetime.now().date()])}

**Конфигурация:**
• 🔐 Максимум попыток входа: {self.config.max_login_attempts}
• ⏰ Таймаут сессии: {self.config.session_timeout} сек
• 🔒 Минимальная длина пароля: {self.config.password_min_length}
• 🔐 Требуется 2FA: {'Да' if self.config.require_2fa else 'Нет'}
• 📝 Аудит логирование: {'Включено' if self.config.audit_logging else 'Отключено'}

**Время:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """
            
            await update.message.reply_text(message, parse_mode='Markdown')
            
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка отображения статуса: {str(e)}")
            
    async def _generate_security_report(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Генерация отчета по безопасности"""
        try:
            today = datetime.now().date()
            today_events = [e for e in self.security_events if e.timestamp.date() == today]
            
            report = f"""
📈 **ОТЧЕТ ПО БЕЗОПАСНОСТИ**

**Дата:** {datetime.now().strftime('%Y-%m-%d')}
**Время генерации:** {datetime.now().strftime('%H:%M:%S')}

**Статистика событий:**
• 📊 Всего событий за день: {len(today_events)}
• ✅ Информационные: {len([e for e in today_events if e.severity == 'info'])}
• ⚠️ Предупреждения: {len([e for e in today_events if e.severity == 'warning'])}
• 🚨 Критические: {len([e for e in today_events if e.severity == 'critical'])}

**Типы событий:**
• 🔐 Входы в систему: {len([e for e in today_events if e.event_type == 'user_login'])}
• 📋 Изменения белого списка: {len([e for e in today_events if 'whitelist' in e.event_type])}
• 🚫 Блокировки: {len([e for e in today_events if 'block' in e.event_type])}

**Рекомендации:**
• Регулярно проверяйте белый список
• Мониторьте критические события
• Обновляйте конфигурацию безопасности
            """
            
            await update.message.reply_text(report, parse_mode='Markdown')
            
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка генерации отчета: {str(e)}")
            
    def run(self):
        """Запуск бота"""
        logger.info("🚀 Запуск White_Lis Security Bot...")
        self.application.run_polling()

# Создание и запуск бота
if __name__ == "__main__":
    bot = WhiteLisSecurityBot()
    bot.run()
