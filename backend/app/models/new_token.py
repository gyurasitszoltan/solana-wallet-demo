from pydantic import BaseModel


class TokenMeta(BaseModel):
    address: str | None = None
    name: str | None = None
    symbol: str | None = None
    image_url: str | None = None


class TransactionCounts(BaseModel):
    buys: int | None = None
    sells: int | None = None
    buyers: int | None = None
    sellers: int | None = None


class NewPool(BaseModel):
    pool_address: str | None = None
    pool_name: str | None = None
    pool_created_at: str | None = None
    dex_name: str | None = None
    base_token: TokenMeta = TokenMeta()
    quote_token: TokenMeta = TokenMeta()
    base_token_price_usd: str | None = None
    quote_token_price_usd: str | None = None
    fdv_usd: str | None = None
    market_cap_usd: str | None = None
    reserve_in_usd: str | None = None
    price_change_h1: str | None = None
    price_change_h24: str | None = None
    volume_h1_usd: str | None = None
    volume_h24_usd: str | None = None
    transactions_h1: TransactionCounts | None = None


class NewToken(BaseModel):
    mint: str | None = None
    symbol: str | None = None
    decimals: int | None = None
    creator: str | None = None
    mint_authority: str | None = None
    freeze_authority: str | None = None
    program: str | None = None
    created_at: str | None = None


class TokenRisk(BaseModel):
    name: str | None = None
    value: str | None = None
    description: str | None = None
    score: int | None = None
    level: str | None = None


class TokenReport(BaseModel):
    mint: str | None = None
    creator: str | None = None
    score: int | None = None
    score_normalised: float | None = None
    rugged: bool | None = None
    risks: list[dict] = []
    total_market_liquidity: float | None = None
    total_holders: int | None = None
    price: float | None = None
    transfer_fee: dict | None = None
    top_holders: list[dict] = []
    verification: dict | None = None
    deploy_platform: str | None = None
    mint_authority: str | None = None
    freeze_authority: str | None = None
