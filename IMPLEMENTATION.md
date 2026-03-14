# Solana DeFi Demo - Implementációs Terv

> Részletes, lépésről lépésre követhető implementációs útmutató.
> Minden fázishoz pontos fájlok, kódrészletek és API specifikációk tartoznak.

---

## Fázis 1 - Projekt inicializálás és hálózati adatok

### 1.1 Backend inicializálás

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn[standard] httpx pydantic-settings python-dotenv
pip freeze > requirements.txt
```

**Fájlstruktúra létrehozása:**
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── network.py
│   │   ├── wallet.py
│   │   ├── tokens.py
│   │   └── defi.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── solana_rpc.py
│   │   ├── jupiter.py
│   │   ├── coingecko.py
│   │   └── cache.py
│   └── models/
│       ├── __init__.py
│       ├── network.py
│       ├── wallet.py
│       └── token.py
├── requirements.txt
└── .env
```

**`backend/.env`:**
```env
SOLANA_RPC_URL=https://api.mainnet-beta.solana.com
COINGECKO_API_URL=https://api.coingecko.com/api/v3
JUPITER_API_URL=https://api.jup.ag
JUPITER_LITE_API_URL=https://lite-api.jup.ag
RAYDIUM_API_URL=https://api-v3.raydium.io
JUPITER_API_KEY=
```

**`backend/app/config.py`:**
```python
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
```

**`backend/app/main.py`:**
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import network, wallet, tokens, defi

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
```

**Indítás:** `uvicorn app.main:app --reload --port 8000`

### 1.2 Solana RPC kliens service

**`backend/app/services/solana_rpc.py`:**

Ez a core service, ami a Solana JSON-RPC 2.0 hívásokat kezeli. Az `httpx.AsyncClient`-et használjuk async HTTP hívásokhoz.

**Implementálandó metódusok és a mögöttes RPC hívások:**

| Metódus | RPC method | Paraméterek |
|---------|-----------|-------------|
| `get_balance(address)` | `getBalance` | `[address, {"commitment": "confirmed"}]` |
| `get_epoch_info()` | `getEpochInfo` | `[]` |
| `get_slot()` | `getSlot` | `[]` |
| `get_recent_performance_samples(limit)` | `getRecentPerformanceSamples` | `[limit]` |
| `get_vote_accounts()` | `getVoteAccounts` | `[]` |
| `get_token_accounts_by_owner(address)` | `getTokenAccountsByOwner` | `[address, {"programId": "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"}, {"encoding": "jsonParsed"}]` |
| `get_signatures_for_address(address, limit)` | `getSignaturesForAddress` | `[address, {"limit": limit}]` |
| `get_transaction(signature)` | `getTransaction` | `[signature, {"encoding": "jsonParsed", "maxSupportedTransactionVersion": 0}]` |
| `get_token_supply(mint)` | `getTokenSupply` | `[mint]` |
| `get_token_largest_accounts(mint)` | `getTokenLargestAccounts` | `[mint]` |

**JSON-RPC 2.0 hívás formátum:**
```python
async def _rpc_request(self, method: str, params: list) -> dict:
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": method,
        "params": params
    }
    response = await self.client.post(self.rpc_url, json=payload)
    data = response.json()
    if "error" in data:
        raise Exception(f"RPC Error: {data['error']}")
    return data["result"]
```

**Commitment szintek:**
| Szint | Sebesség | Használat |
|-------|---------|-----------|
| `processed` | Leggyorsabb | Real-time adat, nem végleges |
| `confirmed` | Közepes | Ajánlott legtöbb lekérdezéshez |
| `finalized` | Leglassabb | Véglegesen rögzített állapot (default) |

**RPC válasz formátumok referencia:**

`getBalance` válasz:
```json
{ "context": { "slot": 123 }, "value": 1500000000 }
```
A `value` lamport-ban van (1 SOL = 1_000_000_000 lamport).

`getEpochInfo` válasz:
```json
{
  "absoluteSlot": 166598000,
  "blockHeight": 150000000,
  "epoch": 385,
  "slotIndex": 198000,
  "slotsInEpoch": 432000,
  "transactionCount": 215000000000
}
```

`getRecentPerformanceSamples` válasz (TPS számításhoz):
```json
[{
  "slot": 166598000,
  "numTransactions": 2400,
  "numSlots": 60,
  "samplePeriodSecs": 60,
  "numNonVoteTransactions": 800
}]
```
TPS = `numTransactions / samplePeriodSecs`. Non-vote TPS = `numNonVoteTransactions / samplePeriodSecs`.

`getTokenAccountsByOwner` válasz (`jsonParsed` encoding):
```json
{
  "context": { "slot": 123 },
  "value": [{
    "pubkey": "TokenAccountAddress...",
    "account": {
      "data": {
        "parsed": {
          "info": {
            "mint": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
            "owner": "WalletAddress...",
            "tokenAmount": {
              "amount": "150000000",
              "decimals": 6,
              "uiAmount": 150.0,
              "uiAmountString": "150"
            }
          },
          "type": "account"
        },
        "program": "spl-token"
      }
    }
  }]
}
```

`getSignaturesForAddress` válasz:
```json
[{
  "signature": "5UfDuX...",
  "slot": 166598000,
  "err": null,
  "memo": null,
  "blockTime": 1710000000,
  "confirmationStatus": "finalized"
}]
```
`err` = `null` -> sikeres, egyébként hiba objektum.

`getVoteAccounts` válasz:
```json
{
  "current": [{
    "votePubkey": "Vote111...",
    "nodePubkey": "Node111...",
    "activatedStake": 42000000000000,
    "commission": 10,
    "lastVote": 166598000
  }],
  "delinquent": []
}
```

### 1.3 In-memory cache service

**`backend/app/services/cache.py`:**

Egyszerű TTL-alapú cache dict-tel. Kulcs: string, érték: (data, expiry_timestamp).

```python
import time

class Cache:
    def __init__(self):
        self._store: dict[str, tuple[any, float]] = {}

    def get(self, key: str) -> any | None:
        if key in self._store:
            data, expiry = self._store[key]
            if time.time() < expiry:
                return data
            del self._store[key]
        return None

    def set(self, key: str, value: any, ttl_seconds: int = 30):
        self._store[key] = (value, time.time() + ttl_seconds)

cache = Cache()
```

**Ajánlott TTL értékek:**
| Adat típus | TTL |
|-----------|-----|
| Network stats (epoch, slot) | 10s |
| SOL/token egyenleg | 15s |
| Token ár (Jupiter/CoinGecko) | 30s |
| Token metadata | 300s (5 perc) |
| Validator összesítés | 120s |
| Jupiter swap quote | 0s (ne cache-eljük) |

### 1.4 Network router és modellek

**`backend/app/models/network.py`:**
```python
from pydantic import BaseModel

class EpochInfo(BaseModel):
    epoch: int
    slot_index: int
    slots_in_epoch: int
    absolute_slot: int
    epoch_progress_percent: float

class NetworkStats(BaseModel):
    current_slot: int
    tps: float
    epoch: EpochInfo
    sol_price_usd: float | None
    active_validators: int
```

**`backend/app/routers/network.py`:**
- `GET /api/network/stats` - Összesített hálózati statisztikák
  - RPC hívások: `getEpochInfo` + `getSlot` + `getRecentPerformanceSamples(1)`
  - SOL ár: CoinGecko `GET /simple/price?ids=solana&vs_currencies=usd`
  - TPS számítás: `sample.numTransactions / sample.samplePeriodSecs`
- `GET /api/network/validators` - Validator összesítés
  - RPC hívás: `getVoteAccounts`
  - Visszaadott adatok: aktív validátorok száma, teljes stake, top 10 validator

### 1.5 Frontend inicializálás

```bash
npm create vite@latest frontend -- --template vue-ts
cd frontend
npm install
npm install vue-router axios
npm install -D tailwindcss @tailwindcss/vite
```

**Tailwind konfig (`frontend/src/main.ts`):**
```typescript
import './style.css'  // @import "tailwindcss" benne
```

**`frontend/src/style.css`:**
```css
@import "tailwindcss";
```

**`frontend/vite.config.ts`:**
```typescript
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [vue(), tailwindcss()],
  server: {
    proxy: {
      '/api': 'http://localhost:8000'
    }
  }
})
```

**Vue Router setup (`frontend/src/router/index.ts`):**
```typescript
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'dashboard', component: () => import('../views/DashboardView.vue') },
  { path: '/wallet', name: 'wallet', component: () => import('../views/WalletView.vue') },
  { path: '/wallet/:address', name: 'wallet-detail', component: () => import('../views/WalletView.vue') },
  { path: '/defi', name: 'defi', component: () => import('../views/DefiView.vue') },
  { path: '/network', name: 'network', component: () => import('../views/NetworkView.vue') },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
```

**API kliens (`frontend/src/api/client.ts`):**
```typescript
import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export default api
```

**Composable (`frontend/src/composables/useApi.ts`):**
```typescript
import { ref } from 'vue'
import api from '../api/client'

export function useApi<T>(url: string) {
  const data = ref<T | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetch(params?: Record<string, any>) {
    loading.value = true
    error.value = null
    try {
      const res = await api.get(url, { params })
      data.value = res.data
    } catch (e: any) {
      error.value = e.response?.data?.detail || e.message
    } finally {
      loading.value = false
    }
  }

  return { data, loading, error, fetch }
}
```

### 1.6 NetworkView.vue - Hálózati adatok megjelenítése

**Megjelenítendő kártyák:**
1. **Aktuális Slot** - nagy szám kijelzés
2. **TPS** - tranzakciók/másodperc
3. **Epoch info** - epoch szám + progress bar (slot_index / slots_in_epoch)
4. **SOL ár** - USD-ben, CoinGecko-ból
5. **Aktív validátorok** - szám

**Layout:** 2x3 grid Tailwind-del (`grid grid-cols-2 md:grid-cols-3 gap-4`)

**Auto-refresh:** `setInterval` 10 másodpercenként az adatok frissítéséhez, `onUnmounted`-ben clearInterval.

---

## Fázis 2 - Wallet Explorer

### 2.1 Wallet modellek

**`backend/app/models/wallet.py`:**
```python
from pydantic import BaseModel

class SolBalance(BaseModel):
    address: str
    balance_lamports: int
    balance_sol: float  # lamports / 1_000_000_000

class TokenBalance(BaseModel):
    mint: str
    symbol: str | None
    name: str | None
    balance: float
    decimals: int
    ui_amount: float
    logo_uri: str | None

class TransactionInfo(BaseModel):
    signature: str
    slot: int
    block_time: int | None
    success: bool
    fee: int  # lamports
    memo: str | None
```

### 2.2 Wallet router

**`backend/app/routers/wallet.py`:**

**`GET /api/wallet/{address}/balance`**
- RPC: `getBalance(address)`
- Response: `SolBalance`
- Validáció: ellenőrizni, hogy az address 32-44 karakter hosszú base58 string

**`GET /api/wallet/{address}/tokens`**
- RPC: `getTokenAccountsByOwner(address)`
- A válaszból kinyerni: `account.data.parsed.info.mint`, `account.data.parsed.info.tokenAmount`
- Token metadata gazdagítás: Jupiter Token API-ból (ha elérhető) vagy cache-ből
- Response: `list[TokenBalance]`
- Szűrés: 0 egyenlegű tokenek kihagyása

**`GET /api/wallet/{address}/transactions?limit=20`**
- RPC: `getSignaturesForAddress(address, limit)`
- Response: `list[TransactionInfo]`
- Kinyerni: signature, slot, blockTime, err (success = err is None), memo

### 2.3 Token metadata gazdagítás

A `getTokenAccountsByOwner` csak a mint address-t és az egyenleget adja vissza, nevet/szimbólumot nem. Két forrásból gazdagíthatjuk:

**Opció A - Jupiter Token API (ajánlott):**
```
GET https://lite-api.jup.ag/tokens/v2/mints?ids={mint1},{mint2},...
Header: x-api-key: <key>
```
Visszaad: name, symbol, icon, decimals, stb.

**Opció B - Ismert tokenek lokális mapping:**
```python
KNOWN_TOKENS = {
    "So11111111111111111111111111111111111111112": {"symbol": "SOL", "name": "Wrapped SOL", "decimals": 9},
    "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v": {"symbol": "USDC", "name": "USD Coin", "decimals": 6},
    "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB": {"symbol": "USDT", "name": "Tether USD", "decimals": 6},
    "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263": {"symbol": "BONK", "name": "Bonk", "decimals": 5},
    "JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN": {"symbol": "JUP", "name": "Jupiter", "decimals": 6},
    "4k3Dyjzvzp8eMZWUXbBCjEvwSkkk59S5iCNLY3QrkX6R": {"symbol": "RAY", "name": "Raydium", "decimals": 6},
    "mSoLzYCxHdYgdzU16g5QSh3i5K3z3KZK7ytfqcJm7So": {"symbol": "mSOL", "name": "Marinade staked SOL", "decimals": 9},
    "7dHbWXmci3dT8UFYWYZweBLXgycu7Y3iL6trKn1Y7ARj": {"symbol": "stSOL", "name": "Lido Staked SOL", "decimals": 9},
}
```

**Stratégia:** Először lokális mapping-ből keresés, ha nincs találat, Jupiter API lekérdezés, eredmény cache-elése 5 percre.

### 2.4 WalletView.vue

**Komponensek:**

1. **WalletSearch.vue** - Beviteli mező + "Keresés" gomb
   - Input validáció: base58 karakterek, 32-44 karakter
   - Enter-re is keressen
   - `router.push({ name: 'wallet-detail', params: { address } })`

2. **TokenList.vue** - Token egyenlegek táblázat
   - Oszlopok: Logo | Token | Egyenleg | Mint (rövidítve)
   - Sorrendezés: egyenleg szerint csökkenő
   - Mint cím: első 4...utolsó 4 karakter, kattintásra clipboard-ra másolás

3. **TransactionList.vue** - Tranzakció történet
   - Oszlopok: Signature (rövidítve) | Idő | Státusz (zöld/piros) | Fee
   - Signature kattintásra: `https://solscan.io/tx/{signature}` megnyitás új tabban
   - Idő: relatív formátum ("2 perce", "1 órája")

**Layout:**
```
┌─────────────────────────────────┐
│  [WalletSearch]                 │
├─────────────────────────────────┤
│  SOL egyenleg: XX.XXX SOL      │
│  (~$XXX.XX USD)                 │
├────────────────┬────────────────┤
│  Token lista   │  Tranzakciók   │
│  (TokenList)   │  (TxList)      │
└────────────────┴────────────────┘
```

---

## Fázis 3 - Token adatok és árak

### 3.1 CoinGecko service

**`backend/app/services/coingecko.py`:**

**Endpoint-ok:**

| Metódus | URL | Paraméterek |
|---------|-----|-------------|
| `get_sol_price()` | `GET /simple/price` | `ids=solana&vs_currencies=usd&include_24hr_change=true` |
| `get_token_prices(mint_addresses)` | `GET /simple/token_price/solana` | `contract_addresses={mints}&vs_currencies=usd&include_24hr_change=true` |

**Auth opciók:**
- **Publikus (kulcs nélkül):** 5-15 req/perc (instabil), URL: `https://api.coingecko.com/api/v3/`
- **Demo tier (ingyenes regisztráció):** 30 req/perc, 10.000 hívás/hó, URL: `https://pro-api.coingecko.com/api/v3/`
  - Header: `x-cg-pro-api-key: <key>` VAGY query param: `x_cg_pro_api_key=<key>`
  - Regisztráció: https://www.coingecko.com/en/api/pricing

**Ajánlás:** Demo tier regisztráció a stabil rate limit-ért, de kulcs nélkül is működik.

**Fallback:** Ha CoinGecko nem elérhető, Jupiter Price API V3 használata.

### 3.2 Jupiter service

**`backend/app/services/jupiter.py`:**

| Metódus | URL | Paraméterek | Auth |
|---------|-----|-------------|------|
| `get_price(mint_ids)` | `GET /price/v3` | `ids={mint1},{mint2}` (max 50) | `x-api-key` header |
| `get_quote(input_mint, output_mint, amount, slippage_bps)` | `GET /swap/v1/quote` | `inputMint, outputMint, amount, slippageBps` | `x-api-key` header |
| `get_token_list()` | `GET /tokens/v2/tagged?tags=verified` | - | `x-api-key` header |

**Jupiter API Key:**
- Ingyenes tier: 60 request / 60 másodperc
- Regisztráció: https://dev.jup.ag/portal
- Ha nincs API key, a quote endpoint továbbra is működik korlátozott rate-tel

**Jupiter Price API V3 válasz formátum:**
```json
{
  "data": {
    "So11111111111111111111111111111111111111112": {
      "id": "So11111111111111111111111111111111111111112",
      "type": "derivedPrice",
      "price": "170.57"
    }
  },
  "timeTaken": 0.002
}
```

**Jupiter Quote válasz formátum:**
```json
{
  "inputMint": "So11111111111111111111111111111111111111112",
  "inAmount": "1000000000",
  "outputMint": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
  "outAmount": "17057460",
  "otherAmountThreshold": "16886885",
  "swapMode": "ExactIn",
  "slippageBps": 100,
  "priceImpactPct": "0.0001",
  "routePlan": [
    {
      "swapInfo": {
        "ammKey": "...",
        "label": "Raydium",
        "inputMint": "...",
        "outputMint": "...",
        "inAmount": "1000000000",
        "outAmount": "17057460",
        "feeAmount": "2500",
        "feeMint": "..."
      },
      "percent": 100
    }
  ]
}
```

### 3.3 Token router

**`backend/app/routers/tokens.py`:**

**`GET /api/tokens/{mint}/info`**
- Jupiter Token API-ból: metadata (név, szimbólum, logo)
- Jupiter Price API V3-ból: aktuális ár USD-ben
- RPC `getTokenSupply(mint)`: total supply
- Response: `TokenInfo` modell

**`GET /api/tokens/{mint}/holders?limit=10`**
- RPC: `getTokenLargestAccounts(mint)`
- Response: top N holder cím + egyenleg

**`GET /api/tokens/list`**
- Hardcoded lista a legfontosabb Solana tokenekről (SOL, USDC, USDT, BONK, JUP, RAY, mSOL)
- Jupiter Price API V3-ból bulk ár lekérdezés
- Response: token lista árakkal

### 3.4 Token modell

**`backend/app/models/token.py`:**
```python
from pydantic import BaseModel

class TokenInfo(BaseModel):
    mint: str
    symbol: str | None
    name: str | None
    decimals: int
    logo_uri: str | None
    price_usd: float | None
    price_change_24h: float | None
    total_supply: float | None
    market_cap: float | None

class TokenHolder(BaseModel):
    address: str
    amount: float
    decimals: int
    ui_amount: float
    percentage: float | None

class TokenListItem(BaseModel):
    mint: str
    symbol: str
    name: str
    logo_uri: str | None
    price_usd: float | None
    price_change_24h: float | None
```

### 3.5 Frontend - Token megjelenítés

**Token lista a DashboardView-ban:** Grid kártyák, mindegyik kártyán:
- Token logó (img)
- Szimbólum + név
- Ár USD-ben
- 24h változás (zöld ha pozitív, piros ha negatív, %-os kijelzés)

**Wallet token listában:** Egyenleg mellé ár és USD érték megjelenítése:
```
USDC    150.00    $1.00    $150.00
BONK    1,234,567  $0.000018  $22.22
```

---

## Fázis 4 - DeFi funkciók

### 4.1 Jupiter Swap Quote

**`backend/app/routers/defi.py`:**

**`GET /api/defi/jupiter/quote?input_mint=SOL&output_mint=USDC&amount=1&slippage_bps=100`**

Backend logika:
1. Ha `input_mint` rövidített nevet tartalmaz (pl. "SOL"), feloldás mint address-re a `KNOWN_TOKENS` mappingből
2. Amount átváltás: user-friendly összeg -> lamports/smallest unit (pl. 1 SOL = 1_000_000_000)
3. Jupiter Quote API hívás
4. Válasz feldolgozás:
   - `outAmount` átváltás human-readable formátumra
   - `priceImpactPct` kiemelése
   - `routePlan` összefoglalása (melyik DEX-en megy keresztül)

**Response modell:**
```python
class SwapQuote(BaseModel):
    input_mint: str
    input_symbol: str | None
    input_amount: float
    output_mint: str
    output_symbol: str | None
    output_amount: float
    price_impact_pct: float
    slippage_bps: int
    route_labels: list[str]  # ["Raydium", "Orca"] - melyik DEX-eket használja
    exchange_rate: float  # 1 input = X output
```

**`GET /api/defi/jupiter/tokens`**
- Jupiter Token API V2: verified tokenek listája
- Cache: 5 perc
- Response: egyszerűsített lista (mint, symbol, name, logo)

### 4.2 Raydium Pool adatok

**Raydium API V3 endpoint-ok:**

| Endpoint | URL | Leírás |
|----------|-----|--------|
| Pool lista | `GET https://api-v3.raydium.io/pools/info/list` | Top pool-ok (lásd paraméterek lent) |
| Pool info | `GET https://api-v3.raydium.io/pools/info/ids?ids={poolId}` | Konkrét pool adatai |

**Pool lista query paraméterek:**
- `poolType`: `all`, `concentrated`, `standard`, `allFarm`, `concentratedFarm`, `standardFarm`
- `poolSortField`: `liquidity`, `volume_24h`, `volume_7d`, `fee_24h`, `apr_24h`, `apr_7d`, `apr_30d`
- `sortType`: `desc` | `asc`
- `page`: oldalszám (1-től)
- `pageSize`: találatok száma oldalanként

**Nincs API key szükséges.** Swagger docs: `https://api-v3.raydium.io/docs/`

Példa: `GET https://api-v3.raydium.io/pools/info/list?poolType=all&poolSortField=liquidity&sortType=desc&pageSize=10&page=1`

**`GET /api/defi/pools?limit=10&sort=liquidity`**
- Raydium API V3 hívás
- Response: pool-ok listája TVL, volume, APR adatokkal

**Pool modell:**
```python
class PoolInfo(BaseModel):
    pool_id: str
    token_a_symbol: str
    token_b_symbol: str
    tvl_usd: float
    volume_24h_usd: float
    apr_24h: float | None
    fee_rate: float
```

### 4.3 SwapQuote.vue komponens

**UI elemek:**
1. **"From" token** - Dropdown (SOL, USDC, USDT, stb.) + összeg input
2. **"To" token** - Dropdown + számított összeg (readonly)
3. **Csere ikon** - From/To felcserélése
4. **Részletek panel:**
   - Exchange rate: "1 SOL = 170.57 USDC"
   - Price impact: "0.01%"
   - Route: "Raydium -> Orca"
   - Slippage: "1%" (állítható)
5. **Figyelmeztetés:** "Ez csak egy kalkulátor, tranzakciót nem küldünk"

**Debounce:** Az összeg input-ra 500ms debounce, hogy ne küldjünk túl sok API hívást.

### 4.4 PoolTable.vue komponens

**Táblázat oszlopok:**
| Pár | TVL | 24h Volume | APR | Fee |
|-----|-----|-----------|-----|-----|
| SOL/USDC | $12.5M | $3.2M | 24.5% | 0.25% |

**Formázás:**
- Nagyobb összegek: `$12.5M`, `$3.2M` (millió/ezer rövidítés)
- APR zöld szín
- Kattintásra: `https://raydium.io/liquidity/?pool={poolId}` megnyitás

### 4.5 DefiView.vue

**Layout:**
```
┌─────────────────────────────────┐
│  [SwapQuote kalkulátor]         │
│  Két oszlopos swap UI           │
├─────────────────────────────────┤
│  Top likviditási pool-ok        │
│  [PoolTable]                    │
└─────────────────────────────────┘
```

---

## Fázis 5 - Dashboard és finomítások

### 5.1 DashboardView.vue

**Összefoglaló oldal négy szekció:**

1. **Hálózati összefoglaló** (kompakt kártyák)
   - SOL ár | TPS | Epoch | Aktív validátorok
   - Auto-refresh 15 mp

2. **Top tokenek** (horizontális kártya sor)
   - SOL, USDC, BONK, JUP, RAY - ár + 24h változás
   - Kártya kattintásra: navigáció token detail-re

3. **Gyors wallet keresés**
   - Beviteli mező a navbar-ban is vagy a dashboard-on
   - Utolsó keresett címek (localStorage)

4. **DeFi összefoglaló**
   - Top 3 pool TVL szerint

### 5.2 App.vue layout és navigáció

**Navbar:**
```
┌─────────────────────────────────────────┐
│  🔗 Solana DeFi Demo                   │
│  [Dashboard] [Wallet] [DeFi] [Network] │
└─────────────────────────────────────────┘
```

- Tailwind: `bg-gray-900 text-white` sötét navbar
- Aktív link kiemelés: `text-purple-400 border-b-2 border-purple-400`
- Mobile: hamburger menü vagy egyszerű horizontal scroll

### 5.3 Error handling és loading állapotok

**Frontend:**
- Loading: Tailwind `animate-pulse` skeleton kártyák
- Error: Piros alert sáv hibaüzenettel + "Újrapróbálás" gomb
- Empty state: "Nincs adat" üzenet ikonnal

**Backend:**
- RPC timeout: 10 másodperc, `httpx.TimeoutException` kezelés
- Rate limit (429): exponential backoff, max 3 retry
- Hibás cím: 400 Bad Request, értelmes hibaüzenet
- Endpoint-ok `try/except` blokkban, `HTTPException` raise

### 5.4 Reszponzív design

**Breakpoints:**
- Mobile (< 640px): 1 oszlop, stack layout
- Tablet (640-1024px): 2 oszlop grid
- Desktop (> 1024px): 3 oszlop grid, sidebar opcionális

**Tailwind utility-k:**
```html
<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
```

---

## Fontos Solana Token Mint Címek (referencia)

| Token | Mint Address |
|-------|-------------|
| SOL (Wrapped) | `So11111111111111111111111111111111111111112` |
| USDC | `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v` |
| USDT | `Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB` |
| BONK | `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263` |
| JUP | `JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN` |
| RAY | `4k3Dyjzvzp8eMZWUXbBCjEvwSkkk59S5iCNLY3QrkX6R` |
| mSOL | `mSoLzYCxHdYgdzU16g5QSh3i5K3z3KZK7ytfqcJm7So` |
| stSOL | `7dHbWXmci3dT8UFYWYZweBLXgycu7Y3iL6trKn1Y7ARj` |

## SPL Token Program ID

```
TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA
```

---

## API Rate Limitek összefoglaló

| API | Ingyenes limit | Megjegyzés |
|-----|---------------|------------|
| Solana RPC (official) | ~40 req/10s | Rate limited, 429-et ad ha túl sok |
| Jupiter (Free tier) | 60 req/60s | API key szükséges, dev.jup.ag/portal |
| CoinGecko (Demo) | 30 req/perc | Demo API key szükséges |
| Raydium V3 | ~100 req/perc | Nincs auth, de rate limited |

**Következmény:** Cache használata kritikus! Minden lekérdezést cache-eljünk a fenti TTL-ekkel.

---

## Futtatás

**Backend:**
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm run dev
```

**Elérés:** `http://localhost:5173`

A Vite proxy a `/api` kéréseket a `localhost:8000`-re továbbítja.
