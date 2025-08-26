#!/usr/bin/env python3
"""
Device.py - Автоматическое присоединение к облаку 420.cloud

Author: Maestro Claude
Version: 0.01
Features: Cloud Integration, Koldunosos Integration, Heartbeat, Auto-reconnect
"""

import os
import sys
import asyncio
import aiohttp
import json
import logging
import time
import subprocess
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import hashlib
import uuid

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('device.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class DeviceConfig:
    """Конфигурация устройства"""
    device_id: str = ""
    device_name: str = "device.py"
    device_type: str = "python_script"
    cloud_url: str = "https://420.cloud"
    api_endpoint: str = "/api/v1"
    auth_token: str = ""
    heartbeat_interval: int = 30
    auto_reconnect: bool = True
    max_reconnect_attempts: int = 5

@dataclass
class CloudStatus:
    """Статус облака"""
    connected: bool = False
    last_heartbeat: datetime = None
    reconnect_attempts: int = 0
    connection_errors: int = 0
    koldunosos_status: str = "unknown"

@dataclass
class KoldunososConfig:
    """Конфигурация Koldunosos"""
    enabled: bool = True
    db_path: str = ""
    venv_path: str = ""
    fund_status_command: str = "fund-status"
    last_check: datetime = None

class CloudDevice:
    """Устройство для подключения к облаку 420.cloud"""
    
    def __init__(self):
        self.config = DeviceConfig()
        self.status = CloudStatus()
        self.koldunosos = KoldunososConfig()
        self.session = None
        self.heartbeat_task = None
        self.reconnect_task = None
        
        # Генерация уникального ID устройства
        self.config.device_id = f"device_{uuid.uuid4().hex[:8]}"
        
        # Настройка Koldunosos
        self._setup_koldunosos()
        
        logger.info(f"🔧 Device.py инициализирован с ID: {self.config.device_id}")
        
    def _setup_koldunosos(self):
        """Настройка интеграции с Koldunosos"""
        try:
            # Поиск Koldunosos в системе
            koldunosos_path = subprocess.run(
                ["which", "koldunosos"], 
                capture_output=True, 
                text=True
            ).stdout.strip()
            
            if koldunosos_path:
                self.koldunosos.enabled = True
                self.koldunosos.venv_path = os.path.dirname(koldunosos_path)
                logger.info(f"✅ Koldunosos найден: {koldunosos_path}")
            else:
                logger.warning("⚠️ Koldunosos не найден в системе")
                
        except Exception as e:
            logger.error(f"❌ Ошибка настройки Koldunosos: {e}")
            
    async def connect_to_cloud(self) -> bool:
        """Подключение к облаку 420.cloud"""
        try:
            logger.info(f"🌐 Подключение к облаку: {self.config.cloud_url}")
            
            # Создание HTTP сессии
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=30),
                headers={
                    "User-Agent": f"Device.py/{self.config.device_id}",
                    "Content-Type": "application/json"
                }
            )
            
            # Проверка доступности облака
            async with self.session.get(f"{self.config.cloud_url}/health") as response:
                if response.status == 200:
                    self.status.connected = True
                    self.status.connection_errors = 0
                    self.config.auth_token = f"cloud_token_{int(time.time())}"
                    
                    logger.info("✅ Успешно подключен к облаку 420.cloud")
                    
                    # Регистрация устройства
                    await self._register_device()
                    
                    return True
                else:
                    logger.error(f"❌ Облако недоступно: {response.status}")
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Ошибка подключения к облаку: {e}")
            self.status.connection_errors += 1
            return False
            
    async def _register_device(self):
        """Регистрация устройства в облаке"""
        try:
            device_data = {
                "device_id": self.config.device_id,
                "device_name": self.config.device_name,
                "device_type": self.config.device_type,
                "auth_token": self.config.auth_token,
                "capabilities": ["heartbeat", "koldunosos", "auto_reconnect"],
                "timestamp": datetime.now().isoformat()
            }
            
            async with self.session.post(
                f"{self.config.cloud_url}{self.config.api_endpoint}/devices/register",
                json=device_data
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    logger.info(f"✅ Устройство зарегистрировано: {result.get('status', 'unknown')}")
                else:
                    logger.warning(f"⚠️ Ошибка регистрации: {response.status}")
                    
        except Exception as e:
            logger.error(f"❌ Ошибка регистрации устройства: {e}")
            
    async def send_heartbeat(self):
        """Отправка heartbeat в облако"""
        try:
            if not self.status.connected:
                return
                
            # Получение статуса Koldunosos
            koldunosos_status = await self._get_koldunosos_status()
            
            heartbeat_data = {
                "device_id": self.config.device_id,
                "timestamp": datetime.now().isoformat(),
                "status": "active",
                "koldunosos_status": koldunosos_status,
                "system_info": {
                    "python_version": sys.version,
                    "platform": sys.platform,
                    "uptime": time.time()
                }
            }
            
            async with self.session.post(
                f"{self.config.cloud_url}{self.config.api_endpoint}/devices/heartbeat",
                json=heartbeat_data
            ) as response:
                if response.status == 200:
                    self.status.last_heartbeat = datetime.now()
                    logger.info(f"💓 Heartbeat отправлен: {self.status.last_heartbeat.strftime('%H:%M:%S')}")
                else:
                    logger.warning(f"⚠️ Ошибка heartbeat: {response.status}")
                    
        except Exception as e:
            logger.error(f"❌ Ошибка отправки heartbeat: {e}")
            self.status.connection_errors += 1
            
    async def _get_koldunosos_status(self) -> str:
        """Получение статуса Koldunosos"""
        try:
            if not self.koldunosos.enabled:
                return "disabled"
                
            # Выполнение команды koldunosos fund-status
            result = subprocess.run(
                ["koldunosos", "fund-status"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                self.koldunosos.last_check = datetime.now()
                return "active"
            else:
                return f"error_{result.returncode}"
                
        except subprocess.TimeoutExpired:
            return "timeout"
        except Exception as e:
            logger.error(f"❌ Ошибка получения статуса Koldunosos: {e}")
            return "error"
            
    async def start_heartbeat_loop(self):
        """Запуск цикла heartbeat"""
        logger.info(f"💓 Запуск heartbeat каждые {self.config.heartbeat_interval} секунд")
        
        while True:
            try:
                if self.status.connected:
                    await self.send_heartbeat()
                else:
                    logger.warning("⚠️ Облако не подключено, пропуск heartbeat")
                    
                await asyncio.sleep(self.config.heartbeat_interval)
                
            except Exception as e:
                logger.error(f"❌ Ошибка в цикле heartbeat: {e}")
                await asyncio.sleep(5)
                
    async def auto_reconnect_loop(self):
        """Автоматическое переподключение"""
        logger.info("🔄 Запуск автоматического переподключения")
        
        while self.config.auto_reconnect:
            try:
                if not self.status.connected and self.status.reconnect_attempts < self.config.max_reconnect_attempts:
                    logger.info(f"🔄 Попытка переподключения {self.status.reconnect_attempts + 1}/{self.config.max_reconnect_attempts}")
                    
                    if await self.connect_to_cloud():
                        self.status.reconnect_attempts = 0
                        logger.info("✅ Переподключение успешно")
                    else:
                        self.status.reconnect_attempts += 1
                        logger.warning(f"❌ Попытка переподключения неудачна")
                        
                await asyncio.sleep(60)  # Проверка каждую минуту
                
            except Exception as e:
                logger.error(f"❌ Ошибка в цикле переподключения: {e}")
                await asyncio.sleep(30)
                
    async def get_device_status(self) -> Dict[str, Any]:
        """Получение статуса устройства"""
        return {
            "device_id": self.config.device_id,
            "device_name": self.config.device_name,
            "cloud_connected": self.status.connected,
            "last_heartbeat": self.status.last_heartbeat.isoformat() if self.status.last_heartbeat else None,
            "reconnect_attempts": self.status.reconnect_attempts,
            "connection_errors": self.status.connection_errors,
            "koldunosos_status": self.koldunosos.last_check.isoformat() if self.koldunosos.last_check else None,
            "uptime": time.time(),
            "timestamp": datetime.now().isoformat()
        }
        
    async def execute_command(self, command: str) -> Dict[str, Any]:
        """Выполнение команды на устройстве"""
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode,
                "command": command,
                "timestamp": datetime.now().isoformat()
            }
            
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Command timeout",
                "command": command,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "command": command,
                "timestamp": datetime.now().isoformat()
            }
            
    async def restart_device(self):
        """Перезапуск устройства"""
        logger.info("🔄 Перезапуск устройства...")
        
        # Остановка текущих задач
        if self.heartbeat_task:
            self.heartbeat_task.cancel()
        if self.reconnect_task:
            self.reconnect_task.cancel()
            
        # Переподключение к облаку
        await self.connect_to_cloud()
        
        # Перезапуск задач
        self.heartbeat_task = asyncio.create_task(self.start_heartbeat_loop())
        self.reconnect_task = asyncio.create_task(self.auto_reconnect_loop())
        
        logger.info("✅ Устройство перезапущено")
        
    async def shutdown(self):
        """Завершение работы устройства"""
        logger.info("🛑 Завершение работы устройства...")
        
        # Отмена задач
        if self.heartbeat_task:
            self.heartbeat_task.cancel()
        if self.reconnect_task:
            self.reconnect_task.cancel()
            
        # Закрытие сессии
        if self.session:
            await self.session.close()
            
        logger.info("✅ Устройство остановлено")
        
    async def run(self):
        """Основной цикл работы устройства"""
        logger.info("🚀 Запуск device.py...")
        
        try:
            # Подключение к облаку
            if await self.connect_to_cloud():
                logger.info("✅ Успешно подключен к облаку 420.cloud")
                
                # Запуск фоновых задач
                self.heartbeat_task = asyncio.create_task(self.start_heartbeat_loop())
                self.reconnect_task = asyncio.create_task(self.auto_reconnect_loop())
                
                # Основной цикл
                while True:
                    try:
                        await asyncio.sleep(1)
                    except KeyboardInterrupt:
                        logger.info("📱 Получен сигнал остановки")
                        break
                        
            else:
                logger.error("❌ Не удалось подключиться к облаку")
                
        except Exception as e:
            logger.error(f"❌ Критическая ошибка: {e}")
        finally:
            await self.shutdown()

# Функция для запуска устройства
async def main():
    """Главная функция"""
    device = CloudDevice()
    
    try:
        await device.run()
    except KeyboardInterrupt:
        logger.info("📱 Остановка по запросу пользователя")
    except Exception as e:
        logger.error(f"❌ Ошибка запуска: {e}")

# Запуск устройства
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n📱 Device.py остановлен")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        sys.exit(1)
