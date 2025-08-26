#!/usr/bin/env python3
"""
GitHub Monitor Service
Постоянный мониторинг GitHub репозиториев с автоматическим деплоем

Author: Maestro Claude
Version: 0.01
"""

import asyncio
import aiohttp
import json
import subprocess
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
import hashlib

@dataclass
class RepositoryConfig:
    """Конфигурация репозитория"""
    name: str
    owner: str
    branch: str = "main"
    auto_deploy: bool = True
    deploy_script: str = "deploy.py"
    last_commit_hash: str = ""
    last_check: datetime = field(default_factory=datetime.now)

class GitHubMonitor:
    """Сервис мониторинга GitHub"""
    
    def __init__(self):
        self.github_token = os.getenv("GITHUB_TOKEN")
        self.repositories = self._load_repositories()
        self.session = None
        self.monitoring_active = True
        
    def _load_repositories(self) -> List[RepositoryConfig]:
        """Загрузка конфигурации репозиториев"""
        return [
            RepositoryConfig(
                name="OGLOS",
                owner="kvarengi",
                auto_deploy=True,
                deploy_script="deploy_oglos.py"
            ),
            RepositoryConfig(
                name="telegram-bot-ecosystem", 
                owner="kvarengi",
                auto_deploy=True,
                deploy_script="deploy_bots.py"
            ),
            RepositoryConfig(
                name="ghosp-bot",
                owner="kvarengi", 
                auto_deploy=True,
                deploy_script="deploy_ghosp.py"
            )
        ]
        
    async def start_monitoring(self):
        """Запуск мониторинга"""
        print("🔍 Запуск GitHub мониторинга...")
        
        self.session = aiohttp.ClientSession(
            headers={"Authorization": f"token {self.github_token}"}
        )
        
        # Запуск мониторинга для каждого репозитория
        tasks = []
        for repo in self.repositories:
            task = asyncio.create_task(self._monitor_repository(repo))
            tasks.append(task)
            
        # Запуск общего мониторинга
        tasks.append(asyncio.create_task(self._general_monitoring()))
        
        await asyncio.gather(*tasks)
        
    async def _monitor_repository(self, repo: RepositoryConfig):
        """Мониторинг конкретного репозитория"""
        print(f"📡 Мониторинг {repo.owner}/{repo.name}...")
        
        while self.monitoring_active:
            try:
                # Получение последнего коммита
                last_commit = await self._get_last_commit(repo)
                
                if last_commit and last_commit['sha'] != repo.last_commit_hash:
                    print(f"🆕 Новый коммит в {repo.owner}/{repo.name}: {last_commit['message']}")
                    
                    # Обновление информации о репозитории
                    repo.last_commit_hash = last_commit['sha']
                    repo.last_check = datetime.now()
                    
                    # Автоматический деплой
                    if repo.auto_deploy:
                        await self._trigger_deployment(repo, last_commit)
                        
                await asyncio.sleep(30)  # Проверка каждые 30 секунд
                
            except Exception as e:
                print(f"❌ Ошибка мониторинга {repo.owner}/{repo.name}: {e}")
                await asyncio.sleep(60)
                
    async def _get_last_commit(self, repo: RepositoryConfig) -> Optional[Dict[str, Any]]:
        """Получение последнего коммита"""
        url = f"https://api.github.com/repos/{repo.owner}/{repo.name}/commits/{repo.branch}"
        
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    print(f"⚠️ Не удалось получить коммит для {repo.owner}/{repo.name}: {response.status}")
                    return None
        except Exception as e:
            print(f"❌ Ошибка запроса к GitHub API: {e}")
            return None
            
    async def _trigger_deployment(self, repo: RepositoryConfig, commit: Dict[str, Any]):
        """Запуск автоматического деплоя"""
        print(f"🚀 Запуск деплоя для {repo.owner}/{repo.name}...")
        
        try:
            # Клонирование/обновление репозитория
            await self._update_repository(repo)
            
            # Запуск скрипта деплоя
            if os.path.exists(repo.deploy_script):
                result = subprocess.run(
                    ["python", repo.deploy_script],
                    capture_output=True,
                    text=True,
                    cwd=f"./repos/{repo.name}"
                )
                
                if result.returncode == 0:
                    print(f"✅ Деплой {repo.owner}/{repo.name} успешен")
                    await self._notify_deployment_success(repo, commit)
                else:
                    print(f"❌ Ошибка деплоя {repo.owner}/{repo.name}: {result.stderr}")
                    await self._notify_deployment_failure(repo, commit, result.stderr)
            else:
                print(f"⚠️ Скрипт деплоя {repo.deploy_script} не найден")
                
        except Exception as e:
            print(f"❌ Ошибка деплоя {repo.owner}/{repo.name}: {e}")
            
    async def _update_repository(self, repo: RepositoryConfig):
        """Обновление репозитория"""
        repo_path = f"./repos/{repo.name}"
        
        if os.path.exists(repo_path):
            # Обновление существующего репозитория
            subprocess.run(
                ["git", "pull", "origin", repo.branch],
                cwd=repo_path
            )
        else:
            # Клонирование нового репозитория
            os.makedirs("./repos", exist_ok=True)
            subprocess.run([
                "git", "clone", 
                f"https://github.com/{repo.owner}/{repo.name}.git",
                repo_path
            ])
            
    async def _notify_deployment_success(self, repo: RepositoryConfig, commit: Dict[str, Any]):
        """Уведомление об успешном деплое"""
        message = {
            "type": "deployment_success",
            "repository": f"{repo.owner}/{repo.name}",
            "commit": commit['sha'][:7],
            "message": commit['message'],
            "timestamp": datetime.now().isoformat(),
            "version": "0.01"
        }
        
        # Отправка уведомления в Telegram
        await self._send_telegram_notification(message)
        
    async def _notify_deployment_failure(self, repo: RepositoryConfig, commit: Dict[str, Any], error: str):
        """Уведомление об ошибке деплоя"""
        message = {
            "type": "deployment_failure", 
            "repository": f"{repo.owner}/{repo.name}",
            "commit": commit['sha'][:7],
            "message": commit['message'],
            "error": error,
            "timestamp": datetime.now().isoformat(),
            "version": "0.01"
        }
        
        # Отправка уведомления в Telegram
        await self._send_telegram_notification(message)
        
    async def _send_telegram_notification(self, message: Dict[str, Any]):
        """Отправка уведомления в Telegram"""
        bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        chat_id = os.getenv("TELEGRAM_CHAT_ID")
        
        if bot_token and chat_id:
            try:
                text = self._format_telegram_message(message)
                url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
                
                async with self.session.post(url, json={
                    "chat_id": chat_id,
                    "text": text,
                    "parse_mode": "HTML"
                }) as response:
                    if response.status == 200:
                        print("✅ Уведомление отправлено в Telegram")
                    else:
                        print(f"❌ Ошибка отправки уведомления: {response.status}")
            except Exception as e:
                print(f"❌ Ошибка отправки Telegram уведомления: {e}")
                
    def _format_telegram_message(self, message: Dict[str, Any]) -> str:
        """Форматирование сообщения для Telegram"""
        if message["type"] == "deployment_success":
            return f"""
🚀 <b>Деплой успешен!</b>

📦 Репозиторий: <code>{message['repository']}</code>
🔗 Коммит: <code>{message['commit']}</code>
💬 Сообщение: {message['message']}
⏰ Время: {message['timestamp']}
📋 Версия: {message['version']}
"""
        else:
            return f"""
❌ <b>Ошибка деплоя!</b>

📦 Репозиторий: <code>{message['repository']}</code>
🔗 Коммит: <code>{message['commit']}</code>
💬 Сообщение: {message['message']}
🚨 Ошибка: {message['error']}
⏰ Время: {message['timestamp']}
📋 Версия: {message['version']}
"""
            
    async def _general_monitoring(self):
        """Общий мониторинг системы"""
        while self.monitoring_active:
            try:
                # Статистика мониторинга
                stats = {
                    "total_repositories": len(self.repositories),
                    "active_monitoring": self.monitoring_active,
                    "last_check": datetime.now().isoformat(),
                    "uptime": "running"
                }
                
                print(f"📊 GitHub Monitor Stats: {json.dumps(stats, indent=2)}")
                
                await asyncio.sleep(300)  # Статистика каждые 5 минут
                
            except Exception as e:
                print(f"❌ Ошибка общего мониторинга: {e}")
                await asyncio.sleep(60)
                
    async def stop_monitoring(self):
        """Остановка мониторинга"""
        print("🛑 Остановка GitHub мониторинга...")
        self.monitoring_active = False
        
        if self.session:
            await self.session.close()

# Запуск сервиса
async def main():
    """Основная функция"""
    monitor = GitHubMonitor()
    
    try:
        await monitor.start_monitoring()
    except KeyboardInterrupt:
        print("\n🛑 Получен сигнал остановки...")
        await monitor.stop_monitoring()
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")
        await monitor.stop_monitoring()

if __name__ == "__main__":
    asyncio.run(main())
