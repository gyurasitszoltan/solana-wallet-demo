from fastapi import APIRouter, HTTPException, Query

from app.models.new_token import NewPool, NewToken, TokenReport
from app.services.geckoterminal import gecko_terminal
from app.services.rugcheck import rugcheck_service

router = APIRouter()


@router.get("/new-pools", response_model=list[NewPool])
async def get_new_pools(
    page: int = Query(default=1, ge=1, le=10, description="Page number"),
):
    """Get newly created pools on Solana via GeckoTerminal."""
    try:
        pools = await gecko_terminal.get_new_pools(page=page)
        return pools
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Failed to fetch new pools: {e}")


@router.get("/trending-pools", response_model=list[NewPool])
async def get_trending_pools():
    """Get trending pools on Solana via GeckoTerminal."""
    try:
        pools = await gecko_terminal.get_trending_pools()
        return pools
    except Exception as e:
        raise HTTPException(
            status_code=502, detail=f"Failed to fetch trending pools: {e}"
        )


@router.get("/new-tokens", response_model=list[NewToken])
async def get_new_tokens():
    """Get recently created new tokens on Solana via RugCheck."""
    try:
        tokens = await rugcheck_service.get_new_tokens()
        return tokens
    except Exception as e:
        raise HTTPException(
            status_code=502, detail=f"Failed to fetch new tokens: {e}"
        )


@router.get("/token-report/{mint}", response_model=TokenReport | None)
async def get_token_report(mint: str):
    """Get risk/safety report for a token via RugCheck."""
    try:
        report = await rugcheck_service.get_token_report(mint)
        if report is None:
            raise HTTPException(status_code=404, detail="Report not found")
        return report
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=502, detail=f"Failed to fetch token report: {e}"
        )
