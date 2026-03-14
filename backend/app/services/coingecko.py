import httpx

from app.config import settings
from app.services.cache import cache


class CoinGeckoService:
    def __init__(self):
        self.base_url = settings.coingecko_api_url
        self.client = httpx.AsyncClient(timeout=10.0)

    async def get_sol_price(self) -> dict | None:
        cached = cache.get("coingecko:sol_price")
        if cached is not None:
            return cached

        try:
            resp = await self.client.get(
                f"{self.base_url}/simple/price",
                params={
                    "ids": "solana",
                    "vs_currencies": "usd",
                    "include_24hr_change": "true",
                },
            )
            resp.raise_for_status()
            data = resp.json()
            result = data.get("solana", {})
            cache.set("coingecko:sol_price", result, ttl_seconds=30)
            return result
        except Exception:
            return None

    async def get_token_prices(self, mint_addresses: list[str]) -> dict:
        if not mint_addresses:
            return {}

        cache_key = f"coingecko:token_prices:{','.join(sorted(mint_addresses))}"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

        try:
            resp = await self.client.get(
                f"{self.base_url}/simple/token_price/solana",
                params={
                    "contract_addresses": ",".join(mint_addresses),
                    "vs_currencies": "usd",
                    "include_24hr_change": "true",
                },
            )
            resp.raise_for_status()
            data = resp.json()
            cache.set(cache_key, data, ttl_seconds=30)
            return data
        except Exception:
            return {}


coingecko_service = CoinGeckoService()
