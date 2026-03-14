from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import defi, network, new_tokens, tokens, transactions, wallet

app = FastAPI(title="Solana DeFi Demo API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(network.router, prefix="/api/network", tags=["network"])
app.include_router(wallet.router, prefix="/api/wallet", tags=["wallet"])
app.include_router(tokens.router, prefix="/api/tokens", tags=["tokens"])
app.include_router(defi.router, prefix="/api/defi", tags=["defi"])
app.include_router(transactions.router, prefix="/api/transactions", tags=["transactions"])
app.include_router(new_tokens.router, prefix="/api/new-tokens", tags=["new-tokens"])
