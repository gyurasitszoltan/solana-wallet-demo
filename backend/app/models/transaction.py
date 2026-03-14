from pydantic import BaseModel


class RecentTransaction(BaseModel):
    signature: str
    slot: int
    block_time: int | None = None
    success: bool
    fee: int  # lamports
    tx_type: str  # "transfer", "token_transfer", "swap", "other"
    source: str | None = None
    destination: str | None = None
    amount_sol: float | None = None
    token_mint: str | None = None
    token_symbol: str | None = None
    token_amount: float | None = None
    program: str | None = None
    # Swap-specific fields
    input_token_mint: str | None = None
    input_token_symbol: str | None = None
    input_token_amount: float | None = None
    output_token_mint: str | None = None
    output_token_symbol: str | None = None
    output_token_amount: float | None = None
