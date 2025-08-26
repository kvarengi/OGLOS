import sqlite3
import json
from datetime import datetime
from typing import Optional, List, Dict

class Database:
    def __init__(self, db_path: str = "web3_bot.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    wallet_address TEXT,
                    coder_role TEXT DEFAULT 'young_padawans',
                    role_assigned_by INTEGER,
                    role_assigned_at TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Transactions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    network TEXT,
                    tx_hash TEXT,
                    from_address TEXT,
                    to_address TEXT,
                    amount REAL,
                    token_symbol TEXT,
                    status TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
            
            # Wallets table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS wallets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    network TEXT,
                    address TEXT,
                    private_key TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
            
            conn.commit()
    
    def add_user(self, user_id: int, username: str = None, first_name: str = None, last_name: str = None):
        """Add or update user"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO users (user_id, username, first_name, last_name, last_activity)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (user_id, username, first_name, last_name))
            conn.commit()
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
            row = cursor.fetchone()
            if row:
                columns = [description[0] for description in cursor.description]
                return dict(zip(columns, row))
        return None
    
    def add_transaction(self, user_id: int, network: str, tx_hash: str, from_address: str, 
                       to_address: str, amount: float, token_symbol: str, status: str = "pending"):
        """Add transaction record"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO transactions (user_id, network, tx_hash, from_address, to_address, amount, token_symbol, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, network, tx_hash, from_address, to_address, amount, token_symbol, status))
            conn.commit()
    
    def get_user_transactions(self, user_id: int, limit: int = 10) -> List[Dict]:
        """Get user's transaction history"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM transactions 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (user_id, limit))
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
    
    def add_wallet(self, user_id: int, network: str, address: str, private_key: str = None):
        """Add wallet for user"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO wallets (user_id, network, address, private_key)
                VALUES (?, ?, ?, ?)
            ''', (user_id, network, address, private_key))
            conn.commit()
    
    def get_user_wallets(self, user_id: int) -> List[Dict]:
        """Get user's wallets"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM wallets WHERE user_id = ?', (user_id,))
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
    
    def set_user_role(self, user_id: int, role: str, assigned_by: int):
        """Set user's coder role"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE users 
                SET coder_role = ?, role_assigned_by = ?, role_assigned_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
            ''', (role, assigned_by, user_id))
            conn.commit()
    
    def get_user_role(self, user_id: int) -> str:
        """Get user's coder role"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT coder_role FROM users WHERE user_id = ?', (user_id,))
            row = cursor.fetchone()
            return row[0] if row else 'young_padawans'
    
    def get_users_by_role(self, role: str) -> List[Dict]:
        """Get all users with specific role"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE coder_role = ?', (role,))
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
    
    def get_role_statistics(self) -> Dict[str, int]:
        """Get statistics of users by role"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT coder_role, COUNT(*) FROM users GROUP BY coder_role')
            rows = cursor.fetchall()
            return {role: count for role, count in rows}
