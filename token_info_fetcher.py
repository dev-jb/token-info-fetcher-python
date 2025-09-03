"""
Token Info Fetcher - Ethereum Smart Contract Interaction

This module provides functionality to fetch token information from various
blockchain networks including Ethereum, Polygon, BSC, and Arbitrum.

Supports:
- ERC20 tokens (name, symbol, decimals, totalSupply)
- ERC721 tokens (name, symbol, totalSupply)
- ERC1155 tokens (basic detection)
"""

import os
import json
from typing import Dict, Optional, Union, Tuple
from dataclasses import dataclass
from enum import Enum
import base64

from web3 import Web3
from eth_abi import decode
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class TokenType(Enum):
    """Enum for different token standards"""
    ERC20 = "ERC20"
    ERC721 = "ERC721"
    ERC1155 = "ERC1155"
    SPL_TOKEN = "SPL_TOKEN"  # Solana token
    SPL_NFT = "SPL_NFT"     # Solana NFT
    UNKNOWN = "UNKNOWN"


@dataclass
class TokenInfo:
    """Data class to hold token information"""
    name: str
    symbol: str
    token_type: TokenType
    decimals: Optional[int] = None
    total_supply: Optional[int] = None
    contract_address: str = ""
    chain_id: Union[int, str] = 0


class ChainConfig:
    """Configuration for different blockchain networks"""
    
    CHAINS = {
        1: {
            "name": "Ethereum Mainnet",
            "rpc_url": os.getenv("ETHEREUM_RPC_URL", "https://eth.llamarpc.com"),
            "explorer": "https://etherscan.io"
        },
        137: {
            "name": "Polygon",
            "rpc_url": os.getenv("POLYGON_RPC_URL", "https://polygon-rpc.com"),
            "explorer": "https://polygonscan.com"
        },
        56: {
            "name": "BSC",
            "rpc_url": os.getenv("BSC_RPC_URL", "https://bsc-dataseed.binance.org/"),
            "explorer": "https://bscscan.com"
        },
        42161: {
            "name": "Arbitrum One",
            "rpc_url": os.getenv("ARBITRUM_RPC_URL", "https://arb1.arbitrum.io/rpc"),
            "explorer": "https://arbiscan.io"
        },
        8453: {
            "name": "Base",
            "rpc_url": os.getenv("BASE_RPC_URL", "https://mainnet.base.org"),
            "explorer": "https://basescan.org"
        },
        "solana": {
            "name": "Solana Mainnet",
            "rpc_url": os.getenv("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com"),
            "explorer": "https://solscan.io"
        },
        "hypervm": {
            "name": "HyperVM",
            "rpc_url": os.getenv("HYPERVM_RPC_URL", "https://rpc.hypervm.net"),
            "explorer": "https://explorer.hypervm.net"
        }
    }
    
    @classmethod
    def get_rpc_url(cls, chain_id: Union[int, str]) -> str:
        """Get RPC URL for given chain ID"""
        if chain_id not in cls.CHAINS:
            raise ValueError(f"Unsupported chain ID: {chain_id}")
        return cls.CHAINS[chain_id]["rpc_url"]
    
    @classmethod
    def get_chain_name(cls, chain_id: Union[int, str]) -> str:
        """Get chain name for given chain ID"""
        if chain_id not in cls.CHAINS:
            return f"Unknown Chain {chain_id}"
        return cls.CHAINS[chain_id]["name"]
    
    @classmethod
    def is_solana_chain(cls, chain_id: Union[int, str]) -> bool:
        """Check if the chain is a Solana-based chain"""
        return str(chain_id).startswith("solana")


class SolanaTokenFetcher:
    """Class for fetching Solana token information"""
    
    def __init__(self, chain_id: str):
        """Initialize the Solana fetcher"""
        self.chain_id = chain_id
        self.rpc_url = ChainConfig.get_rpc_url(chain_id)
    
    def _make_rpc_request(self, method: str, params: list) -> Optional[dict]:
        """Make an RPC request to Solana"""
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": method,
                "params": params
            }
            
            response = requests.post(self.rpc_url, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            if "error" in result:
                print(f"Solana RPC error: {result['error']}")
                return None
                
            return result.get("result")
            
        except Exception as e:
            print(f"Error making Solana RPC request: {e}")
            return None
    
    def _get_token_metadata(self, mint_address: str) -> Optional[dict]:
        """Get token metadata from Solana"""
        try:
            # Get account info for the token mint
            account_info = self._make_rpc_request("getAccountInfo", [
                mint_address,
                {"encoding": "base64"}
            ])
            
            if not account_info or not account_info.get("value"):
                return None
            
            # Decode the mint data to get token info
            data = account_info["value"]["data"][0]
            decoded_data = base64.b64decode(data)
            
            # Basic SPL token mint structure parsing
            # This is a simplified version - real implementation would need proper struct parsing
            if len(decoded_data) >= 82:  # Minimum size for SPL token mint
                # Extract decimals (byte 44)
                decimals = decoded_data[44] if len(decoded_data) > 44 else 0
                
                # Extract supply (bytes 36-44, little endian)
                supply_bytes = decoded_data[36:44]
                supply = int.from_bytes(supply_bytes, byteorder='little')
                
                return {
                    "decimals": decimals,
                    "supply": supply,
                    "mint_authority": None,  # Would need more parsing
                    "freeze_authority": None
                }
            
            return None
            
        except Exception as e:
            print(f"Error getting token metadata: {e}")
            return None
    
    def _get_token_metadata_from_metaplex(self, mint_address: str) -> Optional[dict]:
        """Try to get token metadata from Metaplex standard"""
        try:
            # This is a simplified approach - real implementation would use Metaplex SDK
            # For now, we'll try to make some educated guesses or use a metadata service
            
            # Try to get metadata account (simplified)
            # In reality, you'd derive the metadata PDA properly
            metadata_info = self._make_rpc_request("getAccountInfo", [
                mint_address,  # This should be the metadata account address
                {"encoding": "base64"}
            ])
            
            # This is a placeholder - real implementation would parse Metaplex metadata
            return {
                "name": f"SPL Token ({mint_address[:8]}...)",
                "symbol": "SPL",
                "uri": None
            }
            
        except Exception as e:
            print(f"Error getting Metaplex metadata: {e}")
            return None
    
    def fetch_token_info(self, token_address: str) -> TokenInfo:
        """Fetch Solana token information"""
        try:
            # Get basic token mint information
            mint_info = self._get_token_metadata(token_address)
            
            # Try to get metadata (name, symbol, etc.)
            metadata = self._get_token_metadata_from_metaplex(token_address)
            
            if mint_info:
                name = metadata.get("name", f"SPL Token") if metadata else f"SPL Token"
                symbol = metadata.get("symbol", "SPL") if metadata else "SPL"
                decimals = mint_info.get("decimals", 0)
                total_supply = mint_info.get("supply", 0)
                
                # Determine if it's an NFT (usually 0 decimals and supply of 1)
                if decimals == 0 and total_supply == 1:
                    token_type = TokenType.SPL_NFT
                else:
                    token_type = TokenType.SPL_TOKEN
                
                return TokenInfo(
                    name=name,
                    symbol=symbol,
                    token_type=token_type,
                    decimals=decimals,
                    total_supply=total_supply,
                    contract_address=token_address,
                    chain_id=self.chain_id
                )
            else:
                # Fallback when we can't get mint info
                return TokenInfo(
                    name="Unknown SPL Token",
                    symbol="SPL",
                    token_type=TokenType.SPL_TOKEN,
                    decimals=None,
                    total_supply=None,
                    contract_address=token_address,
                    chain_id=self.chain_id
                )
                
        except Exception as e:
            print(f"Error fetching Solana token info: {e}")
            return TokenInfo(
                name="Error",
                symbol="ERROR",
                token_type=TokenType.UNKNOWN,
                contract_address=token_address,
                chain_id=self.chain_id
            )


class TokenInfoFetcher:
    """Main class for fetching token information from smart contracts"""
    
    # Standard ERC20 ABI (minimal required functions)
    ERC20_ABI = [
        {
            "constant": True,
            "inputs": [],
            "name": "name",
            "outputs": [{"name": "", "type": "string"}],
            "type": "function"
        },
        {
            "constant": True,
            "inputs": [],
            "name": "symbol",
            "outputs": [{"name": "", "type": "string"}],
            "type": "function"
        },
        {
            "constant": True,
            "inputs": [],
            "name": "decimals",
            "outputs": [{"name": "", "type": "uint8"}],
            "type": "function"
        },
        {
            "constant": True,
            "inputs": [],
            "name": "totalSupply",
            "outputs": [{"name": "", "type": "uint256"}],
            "type": "function"
        }
    ]
    
    # Standard ERC721 ABI (minimal required functions)
    ERC721_ABI = [
        {
            "constant": True,
            "inputs": [],
            "name": "name",
            "outputs": [{"name": "", "type": "string"}],
            "type": "function"
        },
        {
            "constant": True,
            "inputs": [],
            "name": "symbol",
            "outputs": [{"name": "", "type": "string"}],
            "type": "function"
        },
        {
            "constant": True,
            "inputs": [],
            "name": "totalSupply",
            "outputs": [{"name": "", "type": "uint256"}],
            "type": "function"
        },
        {
            "constant": True,
            "inputs": [{"name": "interfaceId", "type": "bytes4"}],
            "name": "supportsInterface",
            "outputs": [{"name": "", "type": "bool"}],
            "type": "function"
        }
    ]
    
    # ERC165 interface IDs for token standard detection
    ERC165_INTERFACE_ID = "0x01ffc9a7"
    ERC721_INTERFACE_ID = "0x80ac58cd"
    ERC1155_INTERFACE_ID = "0xd9b67a26"
    
    def __init__(self, chain_id: Union[int, str]):
        """Initialize the fetcher with a specific chain"""
        self.chain_id = chain_id
        self.rpc_url = ChainConfig.get_rpc_url(chain_id)
        
        # Check if it's a Solana chain
        if ChainConfig.is_solana_chain(chain_id):
            self.is_solana = True
            self.solana_fetcher = SolanaTokenFetcher(chain_id)
            self.w3 = None
        else:
            self.is_solana = False
            self.solana_fetcher = None
            self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
            
            if not self.w3.is_connected():
                raise ConnectionError(f"Failed to connect to {ChainConfig.get_chain_name(chain_id)} at {self.rpc_url}")
    
    def _safe_contract_call(self, contract, function_name: str, *args) -> Optional[any]:
        """Safely call a contract function and return None if it fails"""
        try:
            function = getattr(contract.functions, function_name)
            return function(*args).call()
        except Exception as e:
            print(f"Warning: Failed to call {function_name}: {str(e)}")
            return None
    
    def _detect_token_type(self, contract_address: str) -> TokenType:
        """Detect the token type using ERC165 supportsInterface"""
        try:
            # Create contract with minimal ABI for supportsInterface
            minimal_abi = [{
                "constant": True,
                "inputs": [{"name": "interfaceId", "type": "bytes4"}],
                "name": "supportsInterface",
                "outputs": [{"name": "", "type": "bool"}],
                "type": "function"
            }]
            
            contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(contract_address),
                abi=minimal_abi
            )
            
            # Check for ERC721
            if self._safe_contract_call(contract, "supportsInterface", self.ERC721_INTERFACE_ID):
                return TokenType.ERC721
            
            # Check for ERC1155
            if self._safe_contract_call(contract, "supportsInterface", self.ERC1155_INTERFACE_ID):
                return TokenType.ERC1155
            
            # If no specific interface is supported, try ERC20 methods
            erc20_contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(contract_address),
                abi=self.ERC20_ABI
            )
            
            # Try to call decimals function (ERC20 specific)
            if self._safe_contract_call(erc20_contract, "decimals") is not None:
                return TokenType.ERC20
            
        except Exception as e:
            print(f"Error detecting token type: {str(e)}")
        
        return TokenType.UNKNOWN
    
    def fetch_erc20_info(self, contract_address: str) -> TokenInfo:
        """Fetch ERC20 token information"""
        contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(contract_address),
            abi=self.ERC20_ABI
        )
        
        name = self._safe_contract_call(contract, "name") or "Unknown"
        symbol = self._safe_contract_call(contract, "symbol") or "Unknown"
        decimals = self._safe_contract_call(contract, "decimals")
        total_supply = self._safe_contract_call(contract, "totalSupply")
        
        return TokenInfo(
            name=name,
            symbol=symbol,
            token_type=TokenType.ERC20,
            decimals=decimals,
            total_supply=total_supply,
            contract_address=contract_address,
            chain_id=self.chain_id
        )
    
    def fetch_erc721_info(self, contract_address: str) -> TokenInfo:
        """Fetch ERC721 token information"""
        contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(contract_address),
            abi=self.ERC721_ABI
        )
        
        name = self._safe_contract_call(contract, "name") or "Unknown"
        symbol = self._safe_contract_call(contract, "symbol") or "Unknown"
        total_supply = self._safe_contract_call(contract, "totalSupply")
        
        return TokenInfo(
            name=name,
            symbol=symbol,
            token_type=TokenType.ERC721,
            decimals=0,  # NFTs don't have decimals
            total_supply=total_supply,
            contract_address=contract_address,
            chain_id=self.chain_id
        )
    
    def fetch_token_info(self, token_address: str) -> TokenInfo:
        """
        Main function to fetch token information
        
        Args:
            token_address: The contract address of the token (or mint address for Solana)
            
        Returns:
            TokenInfo object with all available information
        """
        try:
            # Handle Solana chains
            if self.is_solana:
                return self.solana_fetcher.fetch_token_info(token_address)
            
            # Handle EVM-compatible chains (Ethereum, Base, etc.)
            # Validate address
            token_address = Web3.to_checksum_address(token_address)
            
            # Check if address is a contract
            code = self.w3.eth.get_code(token_address)
            if code == b'':
                raise ValueError(f"No contract found at address {token_address}")
            
            # Detect token type
            token_type = self._detect_token_type(token_address)
            
            # Fetch information based on token type
            if token_type == TokenType.ERC20:
                return self.fetch_erc20_info(token_address)
            elif token_type == TokenType.ERC721:
                return self.fetch_erc721_info(token_address)
            elif token_type == TokenType.ERC1155:
                # For ERC1155, we can only get basic info
                return TokenInfo(
                    name="ERC1155 Token",
                    symbol="ERC1155",
                    token_type=TokenType.ERC1155,
                    decimals=None,
                    total_supply=None,
                    contract_address=token_address,
                    chain_id=self.chain_id
                )
            else:
                # Try ERC20 as fallback
                try:
                    return self.fetch_erc20_info(token_address)
                except:
                    return TokenInfo(
                        name="Unknown Token",
                        symbol="UNKNOWN",
                        token_type=TokenType.UNKNOWN,
                        contract_address=token_address,
                        chain_id=self.chain_id
                    )
                    
        except Exception as e:
            print(f"Error fetching token info: {str(e)}")
            return TokenInfo(
                name="Error",
                symbol="ERROR",
                token_type=TokenType.UNKNOWN,
                contract_address=token_address,
                chain_id=self.chain_id
            )


def get_token_info(token_address: str, chain_id: Union[int, str]) -> TokenInfo:
    """
    Convenience function to get token information
    
    Args:
        token_address: The contract address of the token (or mint address for Solana)
        chain_id: The blockchain network ID (1=Ethereum, 137=Polygon, "solana"=Solana, etc.)
        
    Returns:
        TokenInfo object with token details
    """
    fetcher = TokenInfoFetcher(chain_id)
    return fetcher.fetch_token_info(token_address)


def print_token_info(token_info: TokenInfo):
    """Pretty print token information"""
    print(f"\n{'='*50}")
    print(f"Token Information")
    print(f"{'='*50}")
    print(f"Name: {token_info.name}")
    print(f"Symbol: {token_info.symbol}")
    print(f"Type: {token_info.token_type.value}")
    print(f"Contract Address: {token_info.contract_address}")
    print(f"Chain: {ChainConfig.get_chain_name(token_info.chain_id)} (ID: {token_info.chain_id})")
    
    if token_info.decimals is not None:
        print(f"Decimals: {token_info.decimals}")
    
    if token_info.total_supply is not None:
        if token_info.token_type in [TokenType.ERC20, TokenType.SPL_TOKEN] and token_info.decimals:
            # Convert to human readable format for fungible tokens
            human_supply = token_info.total_supply / (10 ** token_info.decimals)
            print(f"Total Supply: {human_supply:,.2f} {token_info.symbol}")
            print(f"Total Supply (Raw): {token_info.total_supply}")
        else:
            print(f"Total Supply: {token_info.total_supply}")
    
    print(f"{'='*50}\n")


if __name__ == "__main__":
    # Example usage
    
    # Well-known token addresses for testing
    examples = [
        # Ethereum Mainnet
        ("0xdAC17F958D2ee523a2206206994597C13D831ec7", 1, "USDT (Ethereum)"),  # USDT
        ("0x7Bd29408f11D2bFC23c34f18275bBf23bB716Bc7", 1, "Meebits NFT"),     # Meebits NFT (ERC721)
        
        # Base
        ("0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913", 8453, "USDC (Base)"),  # USDC on Base
        
        # Polygon
        ("0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174", 137, "USDC (Polygon)"), # USDC on Polygon
        
        # Solana (these are example mint addresses - replace with real ones)
        ("So11111111111111111111111111111111111111112", "solana", "Wrapped SOL"),  # WSOL
        ("EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v", "solana", "USDC (Solana)"),  # USDC on Solana
    ]
    
    print("Token Info Fetcher - Example Usage")
    print("Note: Make sure to set up your RPC URLs in the .env file for better performance")
    
    for address, chain_id, description in examples:
        print(f"\nFetching info for {description}...")
        try:
            token_info = get_token_info(address, chain_id)
            print_token_info(token_info)
        except Exception as e:
            print(f"Failed to fetch {description}: {str(e)}")
            
    # Interactive example
    print("\n" + "="*60)
    print("Interactive Mode:")
    print("="*60)
    
    try:
        token_address = input("Enter token contract address (or mint address for Solana): ").strip()
        print("Available chains:")
        print("1 = Ethereum, 137 = Polygon, 56 = BSC, 42161 = Arbitrum")
        print("8453 = Base, 'solana' = Solana, 'hypervm' = HyperVM")
        
        chain_input = input("Enter chain ID: ").strip()
        
        # Handle string chain IDs
        if chain_input.lower() in ['solana', 'hypervm']:
            chain_id = chain_input.lower()
        else:
            chain_id = int(chain_input)
        
        print(f"\nFetching token information...")
        token_info = get_token_info(token_address, chain_id)
        print_token_info(token_info)
        
    except KeyboardInterrupt:
        print("\nExiting...")
    except Exception as e:
        print(f"Error: {str(e)}")
