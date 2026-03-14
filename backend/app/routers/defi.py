import httpx
from fastapi import APIRouter, HTTPException, Query

from app.config import settings
from app.models.token import PoolInfo, SwapQuote
from app.services.cache import cache
from app.services.jupiter import KNOWN_TOKENS, jupiter_service

router = APIRouter()


@router.get("/jupiter/quote", response_model=SwapQuote)
async def get_swap_quote(
    input_mint: str = Query(..., description="Input token symbol or mint"),
    output_mint: str = Query(..., description="Output token symbol or mint"),
    amount: float = Query(..., gt=0, description="Amount in human-readable units"),
    slippage_bps: int = Query(default=100, ge=1, le=5000),
):
    resolved_input = jupiter_service.resolve_mint(input_mint)
    resolved_output = jupiter_service.resolve_mint(output_mint)

    if not resolved_input or not resolved_output:
        raise HTTPException(status_code=400, detail="Unknown token")

    input_meta = jupiter_service.get_token_meta(resolved_input)
    output_meta = jupiter_service.get_token_meta(resolved_output)

    input_decimals = input_meta["decimals"] if input_meta else 9
    output_decimals = output_meta["decimals"] if output_meta else 6

    raw_amount = int(amount * (10**input_decimals))

    quote = await jupiter_service.get_quote(
        resolved_input, resolved_output, raw_amount, slippage_bps
    )
    if not quote:
        raise HTTPException(
            status_code=502, detail="Jupiter quote unavailable"
        )

    out_amount = int(quote.get("outAmount", 0)) / (10**output_decimals)
    price_impact = float(quote.get("priceImpactPct", 0))

    route_labels = []
    for step in quote.get("routePlan", []):
        label = step.get("swapInfo", {}).get("label", "Unknown")
        if label not in route_labels:
            route_labels.append(label)

    exchange_rate = out_amount / amount if amount > 0 else 0

    return SwapQuote(
        input_mint=resolved_input,
        input_symbol=input_meta["symbol"] if input_meta else None,
        input_amount=amount,
        output_mint=resolved_output,
        output_symbol=output_meta["symbol"] if output_meta else None,
        output_amount=round(out_amount, 6),
        price_impact_pct=price_impact,
        slippage_bps=slippage_bps,
        route_labels=route_labels,
        exchange_rate=round(exchange_rate, 6),
    )


@router.get("/jupiter/tokens")
async def get_jupiter_tokens():
    tokens = [
        {
            "mint": mint,
            "symbol": meta["symbol"],
            "name": meta["name"],
            "logo_uri": meta.get("logo_uri"),
        }
        for mint, meta in KNOWN_TOKENS.items()
    ]
    return tokens


@router.get("/pools", response_model=list[PoolInfo])
async def get_pools(
    limit: int = Query(default=10, le=50),
    sort: str = Query(default="liquidity"),
):
    cache_key = f"defi:pools:{sort}:{limit}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                f"{settings.raydium_api_url}/pools/info/list",
                params={
                    "poolType": "all",
                    "poolSortField": sort,
                    "sortType": "desc",
                    "pageSize": limit,
                    "page": 1,
                },
            )
            resp.raise_for_status()
            data = resp.json()

        pools_data = data.get("data", {}).get("data", [])
        result = []
        for pool in pools_data:
            mint_a = pool.get("mintA", {})
            mint_b = pool.get("mintB", {})
            result.append(
                PoolInfo(
                    pool_id=pool.get("id", ""),
                    token_a_symbol=mint_a.get("symbol", "???"),
                    token_b_symbol=mint_b.get("symbol", "???"),
                    tvl_usd=pool.get("tvl", 0),
                    volume_24h_usd=pool.get("day", {}).get("volume", 0),
                    apr_24h=pool.get("day", {}).get("apr", None),
                    fee_rate=pool.get("feeRate", 0),
                )
            )

        cache.set(cache_key, result, ttl_seconds=60)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=502, detail=f"Raydium API error: {e}"
        )
