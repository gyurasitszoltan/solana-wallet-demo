import httpx

from app.services.cache import cache


class GeckoTerminalService:
    """GeckoTerminal API client - free, no API key required."""

    BASE_URL = "https://api.geckoterminal.com/api/v2"

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=15.0)

    async def get_new_pools(self, page: int = 1) -> list[dict]:
        """Get newly created pools on Solana with token details."""
        cache_key = f"geckoterminal:new_pools:{page}"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

        try:
            resp = await self.client.get(
                f"{self.BASE_URL}/networks/solana/new_pools",
                params={"include": "base_token,quote_token,dex", "page": page},
            )
            resp.raise_for_status()
            data = resp.json()

            pools = data.get("data", [])
            included = data.get("included", [])

            # Build lookup for included resources (tokens, dex)
            included_map = {}
            for item in included:
                key = f"{item['type']}:{item['id']}"
                included_map[key] = item.get("attributes", {})

            results = []
            for pool in pools:
                attrs = pool.get("attributes", {})
                rels = pool.get("relationships", {})

                # Resolve base and quote tokens
                base_token_rel = rels.get("base_token", {}).get("data", {})
                quote_token_rel = rels.get("quote_token", {}).get("data", {})
                dex_rel = rels.get("dex", {}).get("data", {})

                base_token = included_map.get(
                    f"{base_token_rel.get('type')}:{base_token_rel.get('id')}", {}
                )
                quote_token = included_map.get(
                    f"{quote_token_rel.get('type')}:{quote_token_rel.get('id')}", {}
                )
                dex = included_map.get(
                    f"{dex_rel.get('type')}:{dex_rel.get('id')}", {}
                )

                results.append({
                    "pool_address": attrs.get("address"),
                    "pool_name": attrs.get("name"),
                    "pool_created_at": attrs.get("pool_created_at"),
                    "dex_name": dex.get("name"),
                    "base_token": {
                        "address": base_token.get("address"),
                        "name": base_token.get("name"),
                        "symbol": base_token.get("symbol"),
                        "image_url": base_token.get("image_url"),
                    },
                    "quote_token": {
                        "address": quote_token.get("address"),
                        "name": quote_token.get("name"),
                        "symbol": quote_token.get("symbol"),
                        "image_url": quote_token.get("image_url"),
                    },
                    "base_token_price_usd": attrs.get("base_token_price_usd"),
                    "quote_token_price_usd": attrs.get("quote_token_price_usd"),
                    "fdv_usd": attrs.get("fdv_usd"),
                    "market_cap_usd": attrs.get("market_cap_usd"),
                    "reserve_in_usd": attrs.get("reserve_in_usd"),
                    "price_change_h1": attrs.get("price_change_percentage", {}).get("h1"),
                    "price_change_h24": attrs.get("price_change_percentage", {}).get("h24"),
                    "volume_h1_usd": (attrs.get("volume_usd", {}) or {}).get("h1"),
                    "volume_h24_usd": (attrs.get("volume_usd", {}) or {}).get("h24"),
                    "transactions_h1": attrs.get("transactions", {}).get("h1"),
                })

            cache.set(cache_key, results, ttl_seconds=30)
            return results
        except Exception:
            return []

    async def get_trending_pools(self) -> list[dict]:
        """Get trending pools on Solana."""
        cache_key = "geckoterminal:trending_pools"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

        try:
            resp = await self.client.get(
                f"{self.BASE_URL}/networks/solana/trending_pools",
                params={"include": "base_token,quote_token,dex"},
            )
            resp.raise_for_status()
            data = resp.json()

            pools = data.get("data", [])
            included = data.get("included", [])

            included_map = {}
            for item in included:
                key = f"{item['type']}:{item['id']}"
                included_map[key] = item.get("attributes", {})

            results = []
            for pool in pools:
                attrs = pool.get("attributes", {})
                rels = pool.get("relationships", {})

                base_token_rel = rels.get("base_token", {}).get("data", {})
                quote_token_rel = rels.get("quote_token", {}).get("data", {})
                dex_rel = rels.get("dex", {}).get("data", {})

                base_token = included_map.get(
                    f"{base_token_rel.get('type')}:{base_token_rel.get('id')}", {}
                )
                quote_token = included_map.get(
                    f"{quote_token_rel.get('type')}:{quote_token_rel.get('id')}", {}
                )
                dex = included_map.get(
                    f"{dex_rel.get('type')}:{dex_rel.get('id')}", {}
                )

                results.append({
                    "pool_address": attrs.get("address"),
                    "pool_name": attrs.get("name"),
                    "pool_created_at": attrs.get("pool_created_at"),
                    "dex_name": dex.get("name"),
                    "base_token": {
                        "address": base_token.get("address"),
                        "name": base_token.get("name"),
                        "symbol": base_token.get("symbol"),
                        "image_url": base_token.get("image_url"),
                    },
                    "quote_token": {
                        "address": quote_token.get("address"),
                        "name": quote_token.get("name"),
                        "symbol": quote_token.get("symbol"),
                        "image_url": quote_token.get("image_url"),
                    },
                    "base_token_price_usd": attrs.get("base_token_price_usd"),
                    "fdv_usd": attrs.get("fdv_usd"),
                    "market_cap_usd": attrs.get("market_cap_usd"),
                    "reserve_in_usd": attrs.get("reserve_in_usd"),
                    "price_change_h1": attrs.get("price_change_percentage", {}).get("h1"),
                    "price_change_h24": attrs.get("price_change_percentage", {}).get("h24"),
                    "volume_h1_usd": (attrs.get("volume_usd", {}) or {}).get("h1"),
                    "volume_h24_usd": (attrs.get("volume_usd", {}) or {}).get("h24"),
                    "transactions_h1": attrs.get("transactions", {}).get("h1"),
                })

            cache.set(cache_key, results, ttl_seconds=30)
            return results
        except Exception:
            return []


gecko_terminal = GeckoTerminalService()
