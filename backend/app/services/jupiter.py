import httpx

from app.config import settings
from app.services.cache import cache

KNOWN_TOKENS = {
    "So11111111111111111111111111111111111111112": {
        "symbol": "SOL",
        "name": "Wrapped SOL",
        "decimals": 9,
        "logo_uri": "https://raw.githubusercontent.com/solana-labs/token-list/main/assets/mainnet/So11111111111111111111111111111111111111112/logo.png",
    },
    "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v": {
        "symbol": "USDC",
        "name": "USD Coin",
        "decimals": 6,
        "logo_uri": "https://raw.githubusercontent.com/solana-labs/token-list/main/assets/mainnet/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/logo.png",
    },
    "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB": {
        "symbol": "USDT",
        "name": "Tether USD",
        "decimals": 6,
        "logo_uri": "https://raw.githubusercontent.com/solana-labs/token-list/main/assets/mainnet/Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB/logo.svg",
    },
    "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263": {
        "symbol": "BONK",
        "name": "Bonk",
        "decimals": 5,
        "logo_uri": "https://arweave.net/hQiPZOsRZXGXBJd_82PhVdlM_hACsT_q6wqwf5cSY7I",
    },
    "JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN": {
        "symbol": "JUP",
        "name": "Jupiter",
        "decimals": 6,
        "logo_uri": "https://static.jup.ag/jup/icon.png",
    },
    "4k3Dyjzvzp8eMZWUXbBCjEvwSkkk59S5iCNLY3QrkX6R": {
        "symbol": "RAY",
        "name": "Raydium",
        "decimals": 6,
        "logo_uri": "https://raw.githubusercontent.com/solana-labs/token-list/main/assets/mainnet/4k3Dyjzvzp8eMZWUXbBCjEvwSkkk59S5iCNLY3QrkX6R/logo.png",
    },
    "mSoLzYCxHdYgdzU16g5QSh3i5K3z3KZK7ytfqcJm7So": {
        "symbol": "mSOL",
        "name": "Marinade staked SOL",
        "decimals": 9,
        "logo_uri": "https://raw.githubusercontent.com/solana-labs/token-list/main/assets/mainnet/mSoLzYCxHdYgdzU16g5QSh3i5K3z3KZK7ytfqcJm7So/logo.png",
    },
    "7dHbWXmci3dT8UFYWYZweBLXgycu7Y3iL6trKn1Y7ARj": {
        "symbol": "stSOL",
        "name": "Lido Staked SOL",
        "decimals": 9,
        "logo_uri": "https://raw.githubusercontent.com/solana-labs/token-list/main/assets/mainnet/7dHbWXmci3dT8UFYWYZweBLXgycu7Y3iL6trKn1Y7ARj/logo.png",
    },
}

SYMBOL_TO_MINT = {v["symbol"]: k for k, v in KNOWN_TOKENS.items()}


class JupiterService:
    def __init__(self):
        self.api_url = settings.jupiter_api_url
        self.client = httpx.AsyncClient(timeout=10.0)

    def _headers(self) -> dict:
        headers = {}
        if settings.jupiter_api_key:
            headers["x-api-key"] = settings.jupiter_api_key
        return headers

    async def get_price(self, mint_ids: list[str]) -> dict:
        if not mint_ids:
            return {}

        cache_key = f"jupiter:price:{','.join(sorted(mint_ids))}"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

        try:
            resp = await self.client.get(
                f"{self.api_url}/price/v3",
                params={"ids": ",".join(mint_ids)},
                headers=self._headers(),
            )
            resp.raise_for_status()
            data = resp.json().get("data", {})
            cache.set(cache_key, data, ttl_seconds=30)
            return data
        except Exception:
            return {}

    async def get_quote(
        self,
        input_mint: str,
        output_mint: str,
        amount: int,
        slippage_bps: int = 100,
    ) -> dict | None:
        try:
            resp = await self.client.get(
                f"{self.api_url}/swap/v1/quote",
                params={
                    "inputMint": input_mint,
                    "outputMint": output_mint,
                    "amount": str(amount),
                    "slippageBps": slippage_bps,
                },
                headers=self._headers(),
            )
            resp.raise_for_status()
            return resp.json()
        except Exception:
            return None

    def resolve_mint(self, symbol_or_mint: str) -> str | None:
        if symbol_or_mint in KNOWN_TOKENS:
            return symbol_or_mint
        upper = symbol_or_mint.upper()
        if upper in SYMBOL_TO_MINT:
            return SYMBOL_TO_MINT[upper]
        return symbol_or_mint

    def get_token_meta(self, mint: str) -> dict | None:
        return KNOWN_TOKENS.get(mint)


jupiter_service = JupiterService()
