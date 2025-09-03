#!/usr/bin/env python3
"""
Test script for the Token Info Fetcher
"""

import sys
import os

# Add the current directory to the path so we can import our module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from token_info_fetcher import get_token_info, print_token_info, TokenType, ChainConfig

def test_connection():
    """Test connection to different chains"""
    print("Testing blockchain connections...")
    
    chains_to_test = [1, 137, 56, 42161, 8453, "solana", "hypervm"]
    
    for chain_id in chains_to_test:
        try:
            from token_info_fetcher import TokenInfoFetcher
            fetcher = TokenInfoFetcher(chain_id)
            chain_name = ChainConfig.get_chain_name(chain_id)
            print(f"✅ Connected to {chain_name} (Chain ID: {chain_id})")
        except Exception as e:
            print(f"❌ Failed to connect to Chain ID {chain_id}: {e}")

def test_known_tokens():
    """Test with known token addresses"""
    print("\nTesting known tokens...")
    
    test_cases = [
        # (address, chain_id, expected_symbol, description)
        ("0xdAC17F958D2ee523a2206206994597C13D831ec7", 1, "USDT", "USDT on Ethereum"),
        ("0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913", 8453, "USDC", "USDC on Base"),
        ("So11111111111111111111111111111111111111112", "solana", "WSOL", "Wrapped SOL on Solana"),
    ]
    
    for address, chain_id, expected_symbol, description in test_cases:
        try:
            print(f"\nTesting {description}...")
            token_info = get_token_info(address, chain_id)
            
            print(f"✅ Successfully fetched: {token_info.name} ({token_info.symbol})")
            print(f"   Type: {token_info.token_type.value}")
            
            if token_info.symbol.upper() == expected_symbol.upper():
                print(f"✅ Symbol matches expected: {expected_symbol}")
            else:
                print(f"⚠️  Symbol mismatch. Expected: {expected_symbol}, Got: {token_info.symbol}")
                
        except Exception as e:
            print(f"❌ Failed to fetch {description}: {e}")

def interactive_test():
    """Interactive test where user can input token address"""
    print("\n" + "="*50)
    print("Interactive Test")
    print("="*50)
    
    while True:
        try:
            address = input("\nEnter token contract address (or 'quit' to exit): ").strip()
            
            if address.lower() in ['quit', 'exit', 'q']:
                break
                
            if not address:
                continue
                
            chain_input = input("Enter chain ID (1=Ethereum, 137=Polygon, 56=BSC, 42161=Arbitrum, 8453=Base, 'solana'=Solana, 'hypervm'=HyperVM) [default=1]: ").strip()
            
            if chain_input.lower() in ['solana', 'hypervm']:
                chain_id = chain_input.lower()
            elif chain_input:
                chain_id = int(chain_input)
            else:
                chain_id = 1
            
            print(f"\nFetching token info for {address} on chain {chain_id}...")
            
            token_info = get_token_info(address, chain_id)
            print_token_info(token_info)
            
            # Additional validation
            if token_info.token_type not in [TokenType.UNKNOWN]:
                print("✅ Token type successfully detected")
            else:
                print("⚠️  Could not determine token type")
                
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("Token Info Fetcher - Test Suite")
    print("=" * 40)
    
    # Test connections
    test_connection()
    
    # Test known tokens
    test_known_tokens()
    
    # Interactive testing
    try:
        interactive_test()
    except KeyboardInterrupt:
        print("\nTest suite completed.")
