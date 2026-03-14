# Solana DeFi Demo - Projekt Terv

## Cél

Ismeretszerzési célú DeFi demó alkalmazás, amely a Solana blockchain-ről kérdez le valós adatokat. A projekt segít megérteni a Solana ökoszisztéma működését, a DeFi protokollok felépítését és a blockchain adatok lekérdezésének módját.

## Stack

- **Backend:** Python 3.11+ / FastAPI (venv)
- **Frontend:** Vue 3 + Tailwind CSS + Vite
- **Solana interakció:** Solana JSON-RPC API + publikus DeFi API-k

---

## Mit tudunk lekérdezni a Solana-ról?

### 1. Wallet adatok
- **SOL egyenleg** - Bármely publikus cím SOL egyenlege
- **Token egyenlegek** (SPL tokenek) - Az adott wallet összes tokenje (USDC, BONK, JUP, stb.)
- **Tranzakció történet** - Legutóbbi tranzakciók listája
- **Token account-ok** - A wallethez tartozó összes token account

### 2. Token információk
- **Token metadata** - Név, szimbólum, decimális, logó (Metaplex metadata)
- **Token supply** - Teljes kínálat, cirkuláló mennyiség
- **Top token holderek** - Legnagyobb egyenleggel rendelkező címek
- **Token ár** - Jupiter/Birdeye/CoinGecko API-n keresztül

### 3. DeFi protokoll adatok
- **Jupiter (DEX aggregátor)**
  - Token árak lekérdezése
  - Swap útvonal kalkuláció (quote) - mennyit kapnánk egy cseréért
  - Elérhető token lista
- **Raydium (AMM/DEX)**
  - Likviditási pool-ok listája
  - Pool TVL (Total Value Locked)
  - Pool APY/APR
- **Marinade Finance (Liquid Staking)**
  - mSOL/SOL árfolyam
  - Staking APY
  - Összesített stake mennyiség

### 4. Hálózati adatok
- **Slot/block információk** - Aktuális slot, block time
- **TPS (Transactions Per Second)** - Hálózati teljesítmény
- **Epoch info** - Aktuális epoch, hátralévő slotok
- **Validator-ok** - Aktív validátorok száma, stake eloszlás
- **SOL ár** - Aktuális piaci ár

### 5. NFT adatok (bónusz)
- **NFT-k egy walletben** - Metaplex NFT-k listázása
- **Collection floor price** - Magic Eden/Tensor API

---

## Architektúra

```
┌─────────────────────────┐     ┌──────────────────────────────┐
│   Vue 3 Frontend        │     │   FastAPI Backend             │
│   (Vite + Tailwind)     │────>│                               │
│                         │     │   /api/wallet/{address}       │
│   - Dashboard           │     │   /api/tokens/{mint}          │
│   - Wallet Explorer     │     │   /api/defi/jupiter/quote     │
│   - DeFi Overview       │     │   /api/defi/pools             │
│   - Network Stats       │     │   /api/network/stats          │
│                         │     │                               │
└─────────────────────────┘     └───────────┬──────────────────┘
                                            │
                                ┌───────────▼──────────────────┐
                                │   Külső API-k                 │
                                │                               │
                                │   - Solana JSON-RPC           │
                                │     (mainnet-beta)            │
                                │   - Jupiter API               │
                                │   - CoinGecko API             │
                                │   - Birdeye API (opcionális)  │
                                └───────────────────────────────┘
```

---

## Backend struktúra

```
backend/
├── venv/                    # Python virtuális környezet
├── app/
│   ├── main.py              # FastAPI app, CORS, router mount
│   ├── config.py            # Beállítások (RPC URL, API kulcsok)
│   ├── routers/
│   │   ├── wallet.py        # /api/wallet/* endpointok
│   │   ├── tokens.py        # /api/tokens/* endpointok
│   │   ├── defi.py          # /api/defi/* endpointok
│   │   └── network.py       # /api/network/* endpointok
│   ├── services/
│   │   ├── solana_rpc.py    # Solana RPC kliens wrapper
│   │   ├── jupiter.py       # Jupiter API kliens
│   │   ├── coingecko.py     # CoinGecko API kliens
│   │   └── cache.py         # Egyszerű in-memory cache (TTL)
│   └── models/
│       ├── wallet.py        # Pydantic modellek - wallet
│       ├── token.py         # Pydantic modellek - token
│       └── network.py       # Pydantic modellek - network
├── requirements.txt
└── .env                     # RPC URL, API kulcsok
```

## Frontend struktúra

```
frontend/
├── src/
│   ├── App.vue
│   ├── main.ts
│   ├── views/
│   │   ├── DashboardView.vue    # Főoldal - összefoglaló
│   │   ├── WalletView.vue       # Wallet explorer
│   │   ├── DefiView.vue         # DeFi protokoll adatok
│   │   └── NetworkView.vue      # Hálózati statisztikák
│   ├── components/
│   │   ├── WalletSearch.vue     # Cím beviteli mező
│   │   ├── TokenList.vue        # Token egyenlegek lista
│   │   ├── TransactionList.vue  # Tranzakciók lista
│   │   ├── SwapQuote.vue        # Jupiter swap kalkulátor
│   │   ├── PoolTable.vue        # DeFi pool-ok táblázat
│   │   └── NetworkStats.vue     # Hálózati metrikák kártyák
│   ├── composables/
│   │   └── useApi.ts            # API hívás composable
│   └── api/
│       └── client.ts            # Axios/fetch wrapper
├── index.html
├── vite.config.ts
├── tailwind.config.js
├── tsconfig.json
└── package.json
```

---

## API Endpointok

### Wallet
| Endpoint | Leírás |
|---|---|
| `GET /api/wallet/{address}/balance` | SOL egyenleg |
| `GET /api/wallet/{address}/tokens` | SPL token egyenlegek |
| `GET /api/wallet/{address}/transactions` | Legutóbbi tranzakciók |

### Tokens
| Endpoint | Leírás |
|---|---|
| `GET /api/tokens/{mint}/info` | Token metadata és ár |
| `GET /api/tokens/{mint}/holders` | Top holderek |
| `GET /api/tokens/list` | Népszerű tokenek listája |

### DeFi
| Endpoint | Leírás |
|---|---|
| `GET /api/defi/jupiter/quote?from=SOL&to=USDC&amount=1` | Swap árajánlat |
| `GET /api/defi/jupiter/tokens` | Jupiter token lista |
| `GET /api/defi/pools` | Likviditási pool-ok (Raydium) |

### Network
| Endpoint | Leírás |
|---|---|
| `GET /api/network/stats` | TPS, slot, epoch, SOL ár |
| `GET /api/network/validators` | Validator összesítés |

---

## Implementációs sorrend (fázisok)

### Fázis 1 - Alapok
1. Backend projekt inicializálás (venv, FastAPI, CORS)
2. Frontend projekt inicializálás (Vite, Vue 3, Tailwind, router)
3. Solana RPC kliens implementálás (httpx + JSON-RPC)
4. `/api/network/stats` endpoint - első működő lekérdezés
5. NetworkView.vue - hálózati adatok megjelenítése

### Fázis 2 - Wallet Explorer
1. `/api/wallet/{address}/balance` - SOL egyenleg
2. `/api/wallet/{address}/tokens` - SPL token egyenlegek
3. WalletView.vue - cím keresés + egyenlegek megjelenítése
4. Tranzakció történet endpoint + megjelenítés

### Fázis 3 - Token adatok
1. CoinGecko/Jupiter integráció token árakhoz
2. Token metadata lekérdezés
3. Token info megjelenítés a frontenden
4. Token lista oldal

### Fázis 4 - DeFi funkciók
1. Jupiter swap quote API integráció
2. SwapQuote.vue - swap kalkulátor UI
3. Raydium pool adatok lekérdezése (ha elérhető API)
4. DefiView.vue - DeFi összefoglaló oldal

### Fázis 5 - Dashboard és polish
1. DashboardView.vue - összefoglaló kártyák
2. In-memory cache a backend-en (TTL-lel)
3. Error handling, loading állapotok
4. Reszponzív design finomítás

---

## Kulcs Python csomagok

```
fastapi
uvicorn[standard]
httpx              # async HTTP kliens (Solana RPC + külső API-k)
pydantic-settings  # .env konfiguráció
python-dotenv
```

## Kulcs npm csomagok

```
vue-router
axios
```

---

## Solana RPC végpontok (ingyenes)

- `https://api.mainnet-beta.solana.com` - Hivatalos (rate limited)
- Alternatíva: Helius, QuickNode, Alchemy (ingyenes tier)

## Külső API-k (ingyenes, kulcs nélkül)

- **Jupiter API:** `https://api.jup.ag/` - token árak, swap quote-ok
- **CoinGecko API:** `https://api.coingecko.com/api/v3/` - piaci adatok
- **Solana FM:** `https://api.solana.fm/` - enriched tranzakció adatok

---

## Megjegyzések

- A projekt **csak olvasási** műveleteket végez, nem küld tranzakciókat
- Nincs szükség wallet csatlakoztatásra (bármely publikus cím lekérdezhető)
- Az ingyenes RPC rate limitek miatt érdemes cache-t használni
- A Solana RPC hívások JSON-RPC 2.0 protokollt használnak
