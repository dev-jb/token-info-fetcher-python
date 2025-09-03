# Token Info Fetcher

A Python script to interact with smart contracts and fetch comprehensive token information from various blockchain networks including EVM-compatible chains and Solana.

## Features

- **Multi-chain support**: Ethereum, Polygon, BSC, Arbitrum, Base, Solana, HyperVM
- **Token type detection**: Automatically detects ERC20, ERC721, ERC1155, and SPL tokens
- **Comprehensive info retrieval**:
  - Token Name
  - Token Symbol  
  - Token Type (ERC20/ERC721/ERC1155/SPL_TOKEN/SPL_NFT)
  - Token Decimals (for fungible tokens)
  - Total Supply
- **Cross-chain compatibility**: Works with both EVM and Solana ecosystems
- **Error handling**: Graceful handling of contract call failures
- **Easy to use**: Simple function calls with token address and chain ID

## Installation

1. Install required dependencies:
```bash
pip install -r requirements.txt
```

2. Set up your environment variables by copying `.env` file and adding your RPC URLs:
```bash
cp .env .env.local
# Edit .env.local with your actual RPC URLs
```
3. Test Run
```bash
python test_token_fetcher.py
```


Tokens to Test:
Arbitrum: 0x071126cbec1c5562530ab85fd80dd3e3a42a70b8
Solana: Hg8bKz4mvs8KNj9zew1cEF9tDw1x2GViB4RFZjVEmfrD