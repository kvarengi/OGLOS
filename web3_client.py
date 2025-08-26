from web3 import Web3
import requests
import json
from typing import Dict, Optional, Tuple
from config import SUPPORTED_NETWORKS
import asyncio
import aiohttp

class Web3Client:
    def __init__(self):
        self.connections = {}
        self.init_connections()
    
    def init_connections(self):
        """Initialize Web3 connections for different networks"""
        for network, config in SUPPORTED_NETWORKS.items():
            if network != 'ton' and config.get('rpc_url'):
                try:
                    self.connections[network] = Web3(Web3.HTTPProvider(config['rpc_url']))
                except Exception as e:
                    print(f"Failed to connect to {network}: {e}")
    
    def get_balance(self, network: str, address: str) -> Optional[float]:
        """Get balance for a given address on specified network"""
        if network == 'ton':
            return self.get_ton_balance(address)
        
        if network not in self.connections:
            return None
        
        try:
            balance_wei = self.connections[network].eth.get_balance(address)
            balance_eth = self.connections[network].from_wei(balance_wei, 'ether')
            return float(balance_eth)
        except Exception as e:
            print(f"Error getting balance for {network}: {e}")
            return None
    
    def get_ton_balance(self, address: str) -> Optional[float]:
        """Get TON balance using TON API"""
        try:
            url = f"https://toncenter.com/api/v2/getAddressBalance?address={address}"
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                if data.get('ok'):
                    balance_nano = int(data['result'])
                    balance_ton = balance_nano / 1_000_000_000  # Convert from nano to TON
                    return balance_ton
        except Exception as e:
            print(f"Error getting TON balance: {e}")
        return None
    
    def validate_address(self, network: str, address: str) -> bool:
        """Validate wallet address for given network"""
        if network == 'ton':
            return self.validate_ton_address(address)
        
        if network not in self.connections:
            return False
        
        try:
            return self.connections[network].is_address(address)
        except:
            return False
    
    def validate_ton_address(self, address: str) -> bool:
        """Validate TON address format"""
        # Basic TON address validation
        if not address.startswith('EQ') and not address.startswith('UQ'):
            return False
        if len(address) != 48:
            return False
        return True
    
    def get_token_balance(self, network: str, token_address: str, wallet_address: str) -> Optional[float]:
        """Get ERC-20 token balance"""
        if network == 'ton':
            return self.get_ton_token_balance(token_address, wallet_address)
        
        if network not in self.connections:
            return None
        
        # ERC-20 ABI for balanceOf function
        abi = [{"constant": True, "inputs": [{"name": "_owner", "type": "address"}], 
                "name": "balanceOf", "outputs": [{"name": "balance", "type": "uint256"}], 
                "type": "function"}]
        
        try:
            contract = self.connections[network].eth.contract(address=token_address, abi=abi)
            balance = contract.functions.balanceOf(wallet_address).call()
            return float(balance) / (10 ** 18)  # Assuming 18 decimals
        except Exception as e:
            print(f"Error getting token balance: {e}")
            return None
    
    def get_ton_token_balance(self, token_address: str, wallet_address: str) -> Optional[float]:
        """Get TON token balance"""
        try:
            url = f"https://toncenter.com/api/v2/getTokenData?address={token_address}"
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                if data.get('ok'):
                    # Implementation depends on specific TON token standard
                    return 0.0  # Placeholder
        except Exception as e:
            print(f"Error getting TON token balance: {e}")
        return None
    
    def get_gas_price(self, network: str) -> Optional[int]:
        """Get current gas price"""
        if network == 'ton':
            return None  # TON doesn't use gas fees in the same way
        
        if network not in self.connections:
            return None
        
        try:
            gas_price = self.connections[network].eth.gas_price
            return gas_price
        except Exception as e:
            print(f"Error getting gas price for {network}: {e}")
            return None
    
    def estimate_transfer_fee(self, network: str, from_address: str, to_address: str, amount: float) -> Optional[float]:
        """Estimate transfer fee"""
        if network == 'ton':
            return 0.05  # TON has very low fees
        
        if network not in self.connections:
            return None
        
        try:
            # Estimate gas for a simple transfer
            gas_estimate = 21000  # Standard ETH transfer gas
            gas_price = self.get_gas_price(network)
            if gas_price:
                fee_wei = gas_estimate * gas_price
                fee_eth = self.connections[network].from_wei(fee_wei, 'ether')
                return float(fee_eth)
        except Exception as e:
            print(f"Error estimating transfer fee: {e}")
        return None
    
    async def get_multiple_balances(self, addresses: Dict[str, str]) -> Dict[str, Dict[str, float]]:
        """Get balances for multiple addresses across networks"""
        results = {}
        
        for network, address in addresses.items():
            if network in SUPPORTED_NETWORKS:
                balance = self.get_balance(network, address)
                if balance is not None:
                    results[network] = {
                        'address': address,
                        'balance': balance,
                        'symbol': SUPPORTED_NETWORKS[network]['symbol']
                    }
        
        return results

