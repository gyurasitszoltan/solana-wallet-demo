import httpx

from app.config import settings
from app.services.cache import cache

# Mapping: Solana mint address → CoinGecko coin ID
MINT_TO_COINGECKO_ID = {
    "So11111111111111111111111111111111111111112": "solana",
    "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v": "usd-coin",
    "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB": "tether",
    "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263": "bonk",
    "JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN": "jupiter-exchange-solana",
    "4k3Dyjzvzp8eMZWUXbBCjEvwSkkk59S5iCNLY3QrkX6R": "raydium",
    "mSoLzYCxHdYgdzU16g5QSh3i5K3z3KZK7ytfqcJm7So": "msol",
    "7dHbWXmci3dT8UFYWYZweBLXgycu7Y3iL6trKn1Y7ARj": "lido-staked-sol",
}

COINGECKO_ID_TO_MINT = {v: k for k, v in MINT_TO_COINGECKO_ID.items()}

# All known CoinGecko IDs for bulk fetching
ALL_CG_IDS = list(MINT_TO_COINGECKO_ID.values())


class CoinGeckoService:
    def __init__(self):
        self.base_url = settings.coingecko_api_url
        self.client = httpx.AsyncClient(timeout=10.0)

    async def _fetch_all_prices(self) -> dict:
        """Fetch prices for all known tokens in a single API call.

        Returns raw CoinGecko data keyed by coin ID:
        { "solana": { "usd": 93.5, "usd_24h_change": -2.1 }, ... }
        """
        cached = cache.get("coingecko:all_prices")
        if cached is not None:
            return cached

        try:
            resp = await self.client.get(
                f"{self.base_url}/simple/price",
                params={
                    "ids": ",".join(ALL_CG_IDS),
                    "vs_currencies": "usd",
                    "include_24hr_change": "true",
                },
            )
            resp.raise_for_status()
            data = resp.json()
            cache.set("coingecko:all_prices", data, ttl_seconds=60)
            return data
        except Exception:
            return {}

    async def get_sol_price(self) -> dict | None:
        """Get SOL price. Uses shared bulk fetch."""
        data = await self._fetch_all_prices()
        return data.get("solana") or None

    async def get_token_prices(self, mint_addresses: list[str]) -> dict:
        """Fetch token prices using CoinGecko coin IDs.

        Returns a dict keyed by mint address:
        { mint: { "usd": price, "usd_24h_change": change } }
        """
        if not mint_addresses:
            return {}

        data = await self._fetch_all_prices()

        result: dict = {}
        for mint in mint_addresses:
            cg_id = MINT_TO_COINGECKO_ID.get(mint)
            if cg_id and cg_id in data:
                result[mint] = data[cg_id]

        return result


coingecko_service = CoinGeckoService()
