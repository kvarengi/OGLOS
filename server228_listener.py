#!/usr/bin/env python3
"""
Server 228 Repository Listener
Активное слушание репозиториев на Server 228

Author: Maestro Claude
Version: 0.01
"""

import asyncio
import aiohttp
import json
import os
import subprocess
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
import websockets
import logging

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class RepositoryListener:
    """Конфигурация слушателя репозитория"""
    name: str
    path: str
    branch: str = "main"
    watch_files: List[str] = field(default_factory=list)
    auto_sync: bool = True
    last_sync: datetime = field(default_factory=datetime.now)
    status: str = "idle"

class Server228Listener:
    """Сервис активного слушания репозиториев на Server 228"""
    
    def __init__(self):
        self.server228_url = "http://192.168.1.228:7000"
        self.listeners = self._load_repository_listeners()
        self.websocket_connections = {}
        self.monitoring_active = True
        self.session = None
        
    def _load_repository_listeners(self) -> List[RepositoryListener]:
        """Загрузка конфигурации слушателей"""
        return [
            RepositoryListener(
                name="OGLOS",
                path="/var/repos/oglos",
                watch_files=["Class_Shuman_Resonance.py", "OgleMetaParallax.py"],
                auto_sync=True
            ),
            RepositoryListener(
                name="telegram-bot-ecosystem",
                path="/var/repos/telegram-bots", 
                watch_files=["telegram_bot.py", "ghosp_bot.py"],
                auto_sync=True
            ),
            RepositoryListener(
                name="ghosp-bot",
                path="/var/repos/ghosp",
                watch_files=["ghosp_bot.py", "payment_system.py"],
                auto_sync=True
            )
        ]
        
    async def start_listening(self):
        """Запуск активного слушания"""
        logger.info("🎧 Запуск активного слушания репозиториев на Server 228...")
        
        self.session = aiohttp.ClientSession()
        
        # Проверка доступности Server 228
        if not await self._check_server228_availability():
            logger.error("❌ Server 228 недоступен")
            return
            
        # Запуск слушателей для каждого репозитория
        tasks = []
        for listener in self.listeners:
            task = asyncio.create_task(self._listen_repository(listener))
            tasks.append(task)
            
        # Запуск WebSocket соединений
        tasks.append(asyncio.create_task(self._setup_websocket_connections()))
        
        # Запуск общего мониторинга
        tasks.append(asyncio.create_task(self._general_monitoring()))
        
        await asyncio.gather(*tasks)
        
    async def _check_server228_availability(self) -> bool:
        """Проверка доступности Server 228"""
        try:
            async with self.session.get(f"{self.server228_url}/health") as response:
                if response.status == 200:
                    logger.info("✅ Server 228 доступен")
                    return True
                else:
                    logger.warning(f"⚠️ Server 228 отвечает с кодом {response.status}")
                    return False
        except Exception as e:
            logger.error(f"❌ Ошибка подключения к Server 228: {e}")
            return False
            
    async def _listen_repository(self, listener: RepositoryListener):
        """Слушание конкретного репозитория"""
        logger.info(f"📡 Слушание репозитория {listener.name}...")
        
        while self.monitoring_active:
            try:
                # Проверка изменений в репозитории
                changes = await self._check_repository_changes(listener)
                
                if changes:
                    logger.info(f"🆕 Обнаружены изменения в {listener.name}: {changes}")
                    
                    # Обновление статуса
                    listener.status = "syncing"
                    listener.last_sync = datetime.now()
                    
                    # Синхронизация с Server 228
                    if listener.auto_sync:
                        await self._sync_with_server228(listener, changes)
                        
                    # Уведомление через WebSocket
                    await self._notify_websocket_clients(listener, changes)
                    
                await asyncio.sleep(10)  # Проверка каждые 10 секунд
                
            except Exception as e:
                logger.error(f"❌ Ошибка слушания {listener.name}: {e}")
                listener.status = "error"
                await asyncio.sleep(30)
                
    async def _check_repository_changes(self, listener: RepositoryListener) -> Optional[Dict[str, Any]]:
        """Проверка изменений в репозитории"""
        try:
            # Проверка через git status
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=listener.path,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0 and result.stdout.strip():
                # Есть изменения
                changes = {
                    "type": "git_changes",
                    "repository": listener.name,
                    "files": result.stdout.strip().split('\n'),
                    "timestamp": datetime.now().isoformat()
                }
                return changes
                
            # Проверка последнего коммита
            result = subprocess.run(
                ["git", "log", "-1", "--pretty=format:%H %s %ct"],
                cwd=listener.path,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                commit_info = result.stdout.strip().split()
                if len(commit_info) >= 3:
                    commit_hash, message, timestamp = commit_info[0], commit_info[1], commit_info[2]
                    
                    # Проверка, не обрабатывали ли мы уже этот коммит
                    if hasattr(listener, 'last_commit_hash') and listener.last_commit_hash != commit_hash:
                        listener.last_commit_hash = commit_hash
                        return {
                            "type": "new_commit",
                            "repository": listener.name,
                            "commit_hash": commit_hash,
                            "message": message,
                            "timestamp": datetime.fromtimestamp(int(timestamp)).isoformat()
                        }
                        
        except Exception as e:
            logger.error(f"❌ Ошибка проверки изменений в {listener.name}: {e}")
            
        return None
        
    async def _sync_with_server228(self, listener: RepositoryListener, changes: Dict[str, Any]):
        """Синхронизация с Server 228"""
        try:
            # Отправка изменений на Server 228
            sync_data = {
                "repository": listener.name,
                "path": listener.path,
                "changes": changes,
                "timestamp": datetime.now().isoformat()
            }
            
            async with self.session.post(
                f"{self.server228_url}/sync-repository",
                json=sync_data
            ) as response:
                if response.status == 200:
                    logger.info(f"✅ Синхронизация {listener.name} с Server 228 успешна")
                    listener.status = "synced"
                else:
                    logger.error(f"❌ Ошибка синхронизации {listener.name}: {response.status}")
                    listener.status = "sync_error"
                    
        except Exception as e:
            logger.error(f"❌ Ошибка синхронизации {listener.name}: {e}")
            listener.status = "sync_error"
            
    async def _setup_websocket_connections(self):
        """Настройка WebSocket соединений"""
        logger.info("🔌 Настройка WebSocket соединений...")
        
        # WebSocket сервер для клиентов
        async def websocket_handler(websocket, path):
            client_id = f"client_{len(self.websocket_connections)}"
            self.websocket_connections[client_id] = websocket
            
            logger.info(f"🔗 Новое WebSocket соединение: {client_id}")
            
            try:
                async for message in websocket:
                    # Обработка сообщений от клиентов
                    data = json.loads(message)
                    await self._handle_websocket_message(client_id, data)
            except websockets.exceptions.ConnectionClosed:
                logger.info(f"🔌 WebSocket соединение закрыто: {client_id}")
            finally:
                if client_id in self.websocket_connections:
                    del self.websocket_connections[client_id]
                    
        # Запуск WebSocket сервера
        start_server = websockets.serve(websocket_handler, "localhost", 8765)
        await start_server
        
        logger.info("✅ WebSocket сервер запущен на ws://localhost:8765")
        
        # Бесконечный цикл
        await asyncio.Future()
        
    async def _notify_websocket_clients(self, listener: RepositoryListener, changes: Dict[str, Any]):
        """Уведомление WebSocket клиентов"""
        if not self.websocket_connections:
            return
            
        notification = {
            "type": "repository_update",
            "repository": listener.name,
            "changes": changes,
            "timestamp": datetime.now().isoformat()
        }
        
        message = json.dumps(notification)
        
        # Отправка всем подключенным клиентам
        disconnected_clients = []
        for client_id, websocket in self.websocket_connections.items():
            try:
                await websocket.send(message)
                logger.debug(f"📤 Уведомление отправлено клиенту {client_id}")
            except websockets.exceptions.ConnectionClosed:
                disconnected_clients.append(client_id)
            except Exception as e:
                logger.error(f"❌ Ошибка отправки клиенту {client_id}: {e}")
                disconnected_clients.append(client_id)
                
        # Удаление отключенных клиентов
        for client_id in disconnected_clients:
            del self.websocket_connections[client_id]
            
    async def _handle_websocket_message(self, client_id: str, data: Dict[str, Any]):
        """Обработка сообщений от WebSocket клиентов"""
        message_type = data.get("type")
        
        if message_type == "subscribe":
            # Подписка на уведомления
            repositories = data.get("repositories", [])
            logger.info(f"📋 Клиент {client_id} подписался на репозитории: {repositories}")
            
        elif message_type == "get_status":
            # Запрос статуса
            status = await self._get_listener_status()
            await self.websocket_connections[client_id].send(json.dumps(status))
            
        elif message_type == "trigger_sync":
            # Принудительная синхронизация
            repository = data.get("repository")
            if repository:
                listener = next((l for l in self.listeners if l.name == repository), None)
                if listener:
                    await self._sync_with_server228(listener, {"type": "manual_sync"})
                    
    async def _get_listener_status(self) -> Dict[str, Any]:
        """Получение статуса всех слушателей"""
        return {
            "type": "listener_status",
            "listeners": [
                {
                    "name": listener.name,
                    "status": listener.status,
                    "last_sync": listener.last_sync.isoformat(),
                    "path": listener.path
                }
                for listener in self.listeners
            ],
            "websocket_clients": len(self.websocket_connections),
            "timestamp": datetime.now().isoformat()
        }
        
    async def _general_monitoring(self):
        """Общий мониторинг системы"""
        while self.monitoring_active:
            try:
                # Статистика слушателей
                stats = {
                    "total_listeners": len(self.listeners),
                    "active_listeners": len([l for l in self.listeners if l.status == "synced"]),
                    "websocket_clients": len(self.websocket_connections),
                    "server228_available": await self._check_server228_availability(),
                    "timestamp": datetime.now().isoformat()
                }
                
                logger.info(f"📊 Server 228 Listener Stats: {json.dumps(stats, indent=2)}")
                
                await asyncio.sleep(60)  # Статистика каждую минуту
                
            except Exception as e:
                logger.error(f"❌ Ошибка общего мониторинга: {e}")
                await asyncio.sleep(30)
                
    async def stop_listening(self):
        """Остановка слушания"""
        logger.info("🛑 Остановка активного слушания...")
        self.monitoring_active = False
        
        # Закрытие WebSocket соединений
        for client_id, websocket in self.websocket_connections.items():
            try:
                await websocket.close()
            except Exception as e:
                logger.error(f"❌ Ошибка закрытия WebSocket {client_id}: {e}")
                
        if self.session:
            await self.session.close()

# Запуск сервиса
async def main():
    """Основная функция"""
    listener = Server228Listener()
    
    try:
        await listener.start_listening()
    except KeyboardInterrupt:
        logger.info("\n🛑 Получен сигнал остановки...")
        await listener.stop_listening()
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
        await listener.stop_listening()

if __name__ == "__main__":
    asyncio.run(main())
