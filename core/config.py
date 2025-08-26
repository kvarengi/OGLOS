import os
from dotenv import load_dotenv

load_dotenv()

# Bot Version
BOT_VERSION = "0.2"

# Telegram Configuration
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN', '8362592312:AAFI9I6sdyabdNyj34zp2vQYbzOUy5emxkM')
ADMIN_USER_IDS = [int(id) for id in os.getenv('ADMIN_USER_IDS', '').split(',') if id]

# Coder Hierarchy System
CODER_ROLES = {
    'admin_coders': {
        'name': '👑 Админы-Кодеры',
        'emoji': '👑',
        'level': 4,
        'permissions': ['all_admin', 'code_edit', 'user_manage', 'system_control', 'role_assign'],
        'description': 'Полный доступ ко всем функциям бота'
    },
    'senior_coders': {
        'name': '🧙‍♂️ Синьоры-Кодеры', 
        'emoji': '🧙‍♂️',
        'level': 3,
        'permissions': ['code_edit', 'code_review', 'mentoring', 'advanced_features'],
        'description': 'Редактирование кода, ментoring, продвинутые функции'
    },
    'junior_coders': {
        'name': '💻 Джуны-Кодеры',
        'emoji': '💻', 
        'level': 2,
        'permissions': ['code_view', 'basic_edit', 'learning_tools'],
        'description': 'Просмотр кода, базовое редактирование, обучающие инструменты'
    },
    'young_padawans': {
        'name': '🌱 Юные-Падаваны',
        'emoji': '🌱',
        'level': 1, 
        'permissions': ['code_view', 'basic_commands', 'tutorials'],
        'description': 'Просмотр кода, базовые команды, обучающие материалы'
    }
}

# Role assignments (будет загружаться из базы данных)
USER_ROLES = {}

# Web3 Configuration
ETHEREUM_RPC_URL = os.getenv('ETHEREUM_RPC_URL', 'https://mainnet.infura.io/v3/your-project-id')
POLYGON_RPC_URL = os.getenv('POLYGON_RPC_URL', 'https://polygon-rpc.com')
BSC_RPC_URL = os.getenv('BSC_RPC_URL', 'https://bsc-dataseed.binance.org')

# TON Configuration
TON_API_KEY = os.getenv('TON_API_KEY')
TON_NETWORK = os.getenv('TON_NETWORK', 'mainnet')  # mainnet or testnet

# Database
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///web3_bot.db')

# Supported Networks
SUPPORTED_NETWORKS = {
    'ethereum': {
        'name': 'Ethereum',
        'rpc_url': ETHEREUM_RPC_URL,
        'chain_id': 1,
        'symbol': 'ETH',
        'explorer': 'https://etherscan.io'
    },
    'polygon': {
        'name': 'Polygon',
        'rpc_url': POLYGON_RPC_URL,
        'chain_id': 137,
        'symbol': 'MATIC',
        'explorer': 'https://polygonscan.com'
    },
    'bsc': {
        'name': 'BSC',
        'rpc_url': BSC_RPC_URL,
        'chain_id': 56,
        'symbol': 'BNB',
        'explorer': 'https://bscscan.com'
    },
    'ton': {
        'name': 'TON',
        'api_key': TON_API_KEY,
        'network': TON_NETWORK,
        'symbol': 'TON',
        'explorer': 'https://tonscan.org'
    }
}
