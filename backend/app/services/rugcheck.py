import httpx

from app.services.cache import cache


class RugCheckService:
    """RugCheck API client - free, no API key required for basic endpoints."""

    BASE_URL = "https://api.rugcheck.xyz/v1"

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=15.0)

    async def get_new_tokens(self) -> list[dict]:
        """Get recently created new tokens on Solana."""
        cache_key = "rugcheck:new_tokens"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

        try:
            resp = await self.client.get(f"{self.BASE_URL}/stats/new_tokens")
            resp.raise_for_status()
            data = resp.json()

            results = []
            for token in data if isinstance(data, list) else []:
                results.append({
                    "mint": token.get("mint"),
                    "symbol": token.get("symbol"),
                    "decimals": token.get("decimals"),
                    "creator": token.get("creator"),
                    "mint_authority": token.get("mintAuthority"),
                    "freeze_authority": token.get("freezeAuthority"),
                    "program": token.get("program"),
                    "created_at": token.get("createdAt") or token.get("createAt"),
                })

            cache.set(cache_key, results, ttl_seconds=30)
            return results
        except Exception:
            return []

    async def get_token_report(self, mint: str) -> dict | None:
        """Get risk report summary for a token."""
        cache_key = f"rugcheck:report:{mint}"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

        try:
            resp = await self.client.get(
                f"{self.BASE_URL}/tokens/{mint}/report/summary"
            )
            resp.raise_for_status()
            data = resp.json()

            result = {
                "mint": data.get("mint"),
                "creator": data.get("creator"),
                "score": data.get("score"),
                "score_normalised": data.get("score_normalised"),
                "rugged": data.get("rugged"),
                "risks": data.get("risks", []),
                "total_market_liquidity": data.get("totalMarketLiquidity"),
                "total_holders": data.get("totalHolders"),
                "price": data.get("price"),
                "transfer_fee": data.get("transferFee"),
                "top_holders": data.get("topHolders", [])[:5],
                "verification": data.get("verification"),
                "deploy_platform": data.get("deployPlatform"),
                "mint_authority": data.get("mintAuthority"),
                "freeze_authority": data.get("freezeAuthority"),
            }

            cache.set(cache_key, result, ttl_seconds=60)
            return result
        except Exception:
            return None

    async def get_trending_tokens(self) -> list[dict]:
        """Get trending tokens from RugCheck."""
        cache_key = "rugcheck:trending"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

        try:
            resp = await self.client.get(f"{self.BASE_URL}/stats/trending")
            resp.raise_for_status()
            data = resp.json()

            results = []
            for token in data if isinstance(data, list) else []:
                results.append({
                    "mint": token.get("mint"),
                    "vote_count": token.get("vote_count"),
                    "up_count": token.get("up_count"),
                })

            cache.set(cache_key, results, ttl_seconds=60)
            return results
        except Exception:
            return []


rugcheck_service = RugCheckService()
