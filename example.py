#!/usr/bin/env python3
"""
Simple example script demonstrating how to use the TokenInfoFetcher
"""

from token_info_fetcher import get_token_info, print_token_info, TokenType

def main():
    """Main function with example usage"""
    
    # Example 1: ERC20 Token (USDT on Ethereum)
    print("Example 1: Fetching ERC20 Token Info (USDT on Ethereum)")
    usdt_address = "0xdAC17F958D2ee523a2206206994597C13D831ec7"
    ethereum_chain_id = 1
    
    try:
        usdt_info = get_token_info(usdt_address, ethereum_chain_id)
        print_token_info(usdt_info)
    except Exception as e:
        print(f"Error fetching USDT info: {e}")
    
    # Example 2: ERC721 Token (Meebits NFT)
    print("Example 2: Fetching ERC721 Token Info (Meebits NFT)")
    meebits_address = "0x7Bd29408f11D2bFC23c34f18275bBf23bB716Bc7"
    
    try:
        meebits_info = get_token_info(meebits_address, ethereum_chain_id)
        print_token_info(meebits_info)
    except Exception as e:
        print(f"Error fetching Meebits info: {e}")
    
    # Example 3: Base Chain Token (USDC on Base)
    print("Example 3: Fetching Token Info on Base Chain (USDC)")
    base_usdc_address = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
    base_chain_id = 8453
    
    try:
        base_usdc_info = get_token_info(base_usdc_address, base_chain_id)
        print_token_info(base_usdc_info)
    except Exception as e:
        print(f"Error fetching Base USDC info: {e}")
    
    # Example 4: Solana Token (Wrapped SOL)
    print("Example 4: Fetching Solana Token Info (Wrapped SOL)")
    wsol_address = "So11111111111111111111111111111111111111112"
    solana_chain_id = "solana"
    
    try:
        wsol_info = get_token_info(wsol_address, solana_chain_id)
        print_token_info(wsol_info)
    except Exception as e:
        print(f"Error fetching WSOL info: {e}")
    
    # Example 5: Custom token lookup
    print("Example 5: Custom Token Lookup")
    custom_address = input("Enter a token contract address (or mint address for Solana): ").strip()
    
    if custom_address:
        try:
            print("Available chains:")
            print("1 = Ethereum, 137 = Polygon, 56 = BSC, 42161 = Arbitrum")
            print("8453 = Base, 'solana' = Solana, 'hypervm' = HyperVM")
            
            chain_input = input("Enter chain ID (default=1 for Ethereum): ").strip()
            
            if chain_input.lower() in ['solana', 'hypervm']:
                chain_id = chain_input.lower()
            elif chain_input:
                chain_id = int(chain_input)
            else:
                chain_id = 1
            
            custom_info = get_token_info(custom_address, chain_id)
            print_token_info(custom_info)
            
            # Additional analysis
            if custom_info.token_type in [TokenType.ERC20, TokenType.SPL_TOKEN]:
                print(f"Analysis: This is a {custom_info.token_type.value} token (fungible token)")
                if custom_info.total_supply and custom_info.decimals:
                    human_supply = custom_info.total_supply / (10 ** custom_info.decimals)
                    print(f"Human-readable supply: {human_supply:,.2f} {custom_info.symbol}")
                    
            elif custom_info.token_type in [TokenType.ERC721, TokenType.SPL_NFT]:
                print(f"Analysis: This is a {custom_info.token_type.value} token (NFT collection)")
                if custom_info.total_supply:
                    print(f"Total NFTs in collection: {custom_info.total_supply}")
                    
            elif custom_info.token_type == TokenType.ERC1155:
                print("Analysis: This is an ERC1155 token (multi-token standard)")
                
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
