from fastapi import APIRouter, HTTPException, Query

from app.models.token import TokenHolder, TokenInfo, TokenListItem
from app.services.cache import cache
from app.services.jupiter import KNOWN_TOKENS, jupiter_service
from app.services.solana_rpc import solana_rpc

router = APIRouter()


@router.get("/list", response_model=list[TokenListItem])
async def get_token_list():
    cached = cache.get("tokens:list")
    if cached is not None:
        return cached

    mints = list(KNOWN_TOKENS.keys())
    prices = await jupiter_service.get_price(mints)

    result = []
    for mint, meta in KNOWN_TOKENS.items():
        price_data = prices.get(mint, {})
        price_str = price_data.get("price")
        price_usd = float(price_str) if price_str else None

        result.append(
            TokenListItem(
                mint=mint,
                symbol=meta["symbol"],
                name=meta["name"],
                logo_uri=meta.get("logo_uri"),
                price_usd=price_usd,
                price_change_24h=None,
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
        price_change_24h=None,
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
