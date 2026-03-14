from pydantic import BaseModel


class TokenInfo(BaseModel):
    mint: str
    symbol: str | None = None
    name: str | None = None
    decimals: int = 0
    logo_uri: str | None = None
    price_usd: float | None = None
    price_change_24h: float | None = None
    total_supply: float | None = None


class TokenHolder(BaseModel):
    address: str
    ui_amount: float
    percentage: float | None = None


class TokenListItem(BaseModel):
    mint: str
    symbol: str
    name: str
    logo_uri: str | None = None
    price_usd: float | None = None
    price_change_24h: float | None = None


class SwapQuote(BaseModel):
    input_mint: str
    input_symbol: str | None = None
    input_amount: float
    output_mint: str
    output_symbol: str | None = None
    output_amount: float
    price_impact_pct: float
    slippage_bps: int
    route_labels: list[str]
    exchange_rate: float


class PoolInfo(BaseModel):
    pool_id: str
    token_a_symbol: str
    token_b_symbol: str
    tvl_usd: float
    volume_24h_usd: float
    apr_24h: float | None = None
    fee_rate: float
