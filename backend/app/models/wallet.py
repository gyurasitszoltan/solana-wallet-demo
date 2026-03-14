from pydantic import BaseModel


class SolBalance(BaseModel):
    address: str
    balance_lamports: int
    balance_sol: float


class TokenBalance(BaseModel):
    mint: str
    symbol: str | None = None
    name: str | None = None
    balance: float
    decimals: int
    ui_amount: float
    logo_uri: str | None = None


class TransactionInfo(BaseModel):
    signature: str
    slot: int
    block_time: int | None
    success: bool
    memo: str | None = None
