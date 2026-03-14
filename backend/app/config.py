from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    solana_rpc_url: str = "https://api.mainnet-beta.solana.com"
    coingecko_api_url: str = "https://api.coingecko.com/api/v3"
    jupiter_api_url: str = "https://api.jup.ag"
    jupiter_lite_api_url: str = "https://lite-api.jup.ag"
    raydium_api_url: str = "https://api-v3.raydium.io"
    jupiter_api_key: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
