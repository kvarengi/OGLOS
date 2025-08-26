import os
from dotenv import load_dotenv

load_dotenv()

# Bot Version
BOT_VERSION = "0.01"

# Multiple Bot Configuration
BOTS_CONFIG = {
    'web3_bot': {
        'name': 'Web3 Bot',
        'token': os.getenv('WEB3_BOT_TOKEN', '8362592312:AAFI9I6sdyabdNyj34zp2vQYbzOUy5emxkM'),
        'description': 'Web3 interactions across multiple blockchains',
        'commands': ['start', 'help', 'balance', 'wallet', 'networks', 'history', 'admin']
    },
    'ghosp_bot': {
        'name': 'Ghosp Bot',
        'token': os.getenv('GHOSP_BOT_TOKEN', '8033038228:AAEVLrNyJuOTwFbuq1fiDQo3pLOAvzAKKmE'),
        'description': 'Revolutionary sleep token system with exchange pricing',
        'commands': ['start', 'help', 'sleep', 'market', 'booking', 'concierge', 'admin']
    },
    'boat_party_bot': {
        'name': 'Boat Party Bot',
        'token': os.getenv('BOAT_PARTY_BOT_TOKEN'),
        'description': 'Organize parties on boats with TON integration',
        'commands': ['start', 'help', 'create', 'join', 'deposit', 'parties', 'admin']
    }
}

# Admin Configuration
ADMIN_USER_IDS = [int(id) for id in os.getenv('ADMIN_USER_IDS', '').split(',') if id]

# Web3 Configuration
ETHEREUM_RPC_URL = os.getenv('ETHEREUM_RPC_URL', 'https://mainnet.infura.io/v3/your-project-id')
POLYGON_RPC_URL = os.getenv('POLYGON_RPC_URL', 'https://polygon-rpc.com')
BSC_RPC_URL = os.getenv('BSC_RPC_URL', 'https://bsc-dataseed.binance.org')

# TON Configuration
TON_API_KEY = os.getenv('TON_API_KEY')
TON_NETWORK = os.getenv('TON_NETWORK', 'mainnet')

# Database Configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///multi_bot.db')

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

# Ghosp Sleep Token System Configuration
GHOSP_SLEEP_TOKENS = {
    1: {'name': 'Кров (базовое размещение)', 'price': 555},
    2: {'name': 'Кров с водой', 'price': 1110},
    3: {'name': 'Кров с комфортом', 'price': 1665},
    4: {'name': 'Кров Комфорт и еда', 'price': 2220},
    5: {'name': 'Кров Основ', 'price': 2775},
    6: {'name': 'Кров Госпитальеров (максимум)', 'price': 3330}
}

GHOSP_CONFIG = {
    'concierge_connection': 12,  # снов
    'concierge_salary': 1,  # сон за прием
    'sale_window_start': '22:00',
    'sale_window_end': '22:22',
    'base_price': 555,  # рублей за 1 сон
    'volatility': 0.05  # ±5%
}
