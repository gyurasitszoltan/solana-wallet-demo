import re

from fastapi import APIRouter, HTTPException, Query

from app.models.wallet import SolBalance, TokenBalance, TransactionInfo
from app.services.jupiter import jupiter_service
from app.services.solana_rpc import solana_rpc

router = APIRouter()

LAMPORTS_PER_SOL = 1_000_000_000
BASE58_PATTERN = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")


def validate_address(address: str):
    if not BASE58_PATTERN.match(address):
        raise HTTPException(
            status_code=400, detail="Invalid Solana address format"
        )


@router.get("/{address}/balance", response_model=SolBalance)
async def get_balance(address: str):
    validate_address(address)
    try:
        result = await solana_rpc.get_balance(address)
        lamports = result.get("value", 0)
        return SolBalance(
            address=address,
            balance_lamports=lamports,
            balance_sol=round(lamports / LAMPORTS_PER_SOL, 9),
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"RPC error: {e}")


@router.get("/{address}/tokens", response_model=list[TokenBalance])
async def get_tokens(address: str):
    validate_address(address)
    try:
        result = await solana_rpc.get_token_accounts_by_owner(address)
        accounts = result.get("value", [])

        tokens = []
        for acc in accounts:
            parsed = acc["account"]["data"]["parsed"]["info"]
            token_amount = parsed["tokenAmount"]
            ui_amount = token_amount.get("uiAmount", 0)

            if ui_amount is None or ui_amount == 0:
                continue

            mint = parsed["mint"]
            meta = jupiter_service.get_token_meta(mint)

            tokens.append(
                TokenBalance(
                    mint=mint,
                    symbol=meta["symbol"] if meta else None,
                    name=meta["name"] if meta else None,
                    balance=float(token_amount["amount"]),
                    decimals=token_amount["decimals"],
                    ui_amount=ui_amount,
                    logo_uri=meta.get("logo_uri") if meta else None,
                )
            )

        tokens.sort(key=lambda t: t.ui_amount, reverse=True)
        return tokens
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"RPC error: {e}")


@router.get(
    "/{address}/transactions", response_model=list[TransactionInfo]
)
async def get_transactions(
    address: str, limit: int = Query(default=20, le=50)
):
    validate_address(address)
    try:
        signatures = await solana_rpc.get_signatures_for_address(
            address, limit
        )
        return [
            TransactionInfo(
                signature=sig["signature"],
                slot=sig["slot"],
                block_time=sig.get("blockTime"),
                success=sig.get("err") is None,
                memo=sig.get("memo"),
            )
            for sig in signatures
        ]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"RPC error: {e}")
