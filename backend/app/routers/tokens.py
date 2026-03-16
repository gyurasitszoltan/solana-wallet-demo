from fastapi import APIRouter, HTTPException, Query

from app.models.token import TokenHolder, TokenInfo, TokenListItem
from app.services.cache import cache
from app.services.coingecko import coingecko_service
from app.services.jupiter import KNOWN_TOKENS, jupiter_service
from app.services.solana_rpc import solana_rpc

router = APIRouter()


@router.get("/list", response_model=list[TokenListItem])
async def get_token_list():
    cached = cache.get("tokens:list")
    if cached is not None:
        return cached

    mints = list(KNOWN_TOKENS.keys())

    # Try Jupiter first, fall back to CoinGecko
    prices = await jupiter_service.get_price(mints)
    coingecko_prices: dict = {}
    if not prices:
        coingecko_prices = await coingecko_service.get_token_prices(mints)

    result = []
    for mint, meta in KNOWN_TOKENS.items():
        price_usd: float | None = None
        price_change_24h: float | None = None

        # Try Jupiter data
        price_data = prices.get(mint, {})
        price_str = price_data.get("price")
        if price_str:
            price_usd = float(price_str)

        # Fall back to CoinGecko
        if price_usd is None and mint in coingecko_prices:
            cg = coingecko_prices[mint]
            price_usd = cg.get("usd")
            price_change_24h = cg.get("usd_24h_change")

        result.append(
            TokenListItem(
                mint=mint,
                symbol=meta["symbol"],
                name=meta["name"],
                logo_uri=meta.get("logo_uri"),
                price_usd=price_usd,
                price_change_24h=price_change_24h,
            )
        )

    cache.set("tokens:list", result, ttl_seconds=30)
    return result


@router.get("/{mint}/info", response_model=TokenInfo)
async def get_token_info(mint: str):
    cache_key = f"tokens:info:{mint}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    meta = jupiter_service.get_token_meta(mint)

    prices = await jupiter_service.get_price([mint])
    price_data = prices.get(mint, {})
    price_str = price_data.get("price")
    price_usd = float(price_str) if price_str else None
    price_change_24h: float | None = None

    # Fall back to CoinGecko if Jupiter has no price
    if price_usd is None:
        cg_prices = await coingecko_service.get_token_prices([mint])
        cg = cg_prices.get(mint, {})
        price_usd = cg.get("usd")
        price_change_24h = cg.get("usd_24h_change")

    total_supply = None
    try:
        supply_data = await solana_rpc.get_token_supply(mint)
        supply_amount = supply_data.get("value", {})
        total_supply = supply_amount.get("uiAmount")
    except Exception:
        pass

    result = TokenInfo(
        mint=mint,
        symbol=meta["symbol"] if meta else None,
        name=meta["name"] if meta else None,
        decimals=meta["decimals"] if meta else 0,
        logo_uri=meta.get("logo_uri") if meta else None,
        price_usd=price_usd,
        price_change_24h=price_change_24h,
        total_supply=total_supply,
    )
    cache.set(cache_key, result, ttl_seconds=30)
    return result


@router.get("/{mint}/holders", response_model=list[TokenHolder])
async def get_token_holders(
    mint: str, limit: int = Query(default=10, le=20)
):
    try:
        result = await solana_rpc.get_token_largest_accounts(mint)
        accounts = result.get("value", [])

        total = sum(
            float(a.get("uiAmount", 0) or 0) for a in accounts
        )

        holders = []
        for acc in accounts[:limit]:
            ui_amount = float(acc.get("uiAmount", 0) or 0)
            holders.append(
                TokenHolder(
                    address=acc["address"],
                    ui_amount=ui_amount,
                    percentage=round(ui_amount / total * 100, 2)
                    if total > 0
                    else None,
                )
            )
        return holders
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"RPC error: {e}")
