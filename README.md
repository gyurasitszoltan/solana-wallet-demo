# Solana DeFi Demo

Oktatási célú DeFi demó alkalmazás, amely valós adatokat kérdez le a Solana blockchain-ről. A projekt segít megérteni a Solana ökoszisztéma működését, a DeFi protokollok felépítését és a blockchain adatok lekérdezésének módját.

> **Fontos:** Az alkalmazás kizárólag olvasási műveleteket végez — nem küld tranzakciókat, nem szükséges wallet csatlakoztatás.

## Képernyőképek

| Dashboard | Wallet Explorer |
|-----------|----------------|
| Hálózati összefoglaló, top tokenek és pool-ok | Bármely Solana cím egyenlege és tranzakciói |

| New Tokens | Network Stats |
|------------|--------------|
| Legújabb tokenek, trending pool-ok, RugCheck kockázati elemzés | TPS, epoch, validator adatok élőben |

## Funkciók

- **📊 Dashboard** — SOL ár, TPS, epoch állapot, top tokenek és likviditási pool-ok összefoglalója
- **👛 Wallet Explorer** — Bármely publikus Solana cím SOL egyenlege, SPL token holdingjai és teljes tranzakció história
- **🔄 Transactions** — Globális legfrissebb tranzakciók típus szerinti szűréssel (SOL transfer, token transfer, swap)
- **🆕 New Tokens** — Új pool-ok (GeckoTerminal), trending tokenek, és legújabb rug check-elt tokenek (RugCheck API)
- **💱 DeFi** — Jupiter swap kalkulátor valós útvonal számítással, Raydium likviditási pool-ok TVL és APR adatokkal
- **🌐 Network** — Részletes hálózati statisztikák: slot, epoch, validátorok, stake eloszlás

## Info Tooltip Rendszer

Minden Solana ökoszisztémával kapcsolatos kifejezés mellett megjelenik egy **ⓘ** ikon. Fölé húzva az egeret, magyar nyelvű magyarázó szöveg jelenik meg. Ez a funkció az oktatási jelleget erősíti — ~90 egyedi fogalom van magyarázva az egész alkalmazásban.

## Tech Stack

### Backend
- **Python 3.11+** / **FastAPI** — REST API szerver
- **httpx** — Aszinkron HTTP kliens (Solana RPC + külső API-k)
- **Pydantic** — Adatvalidáció és modellek
- **In-memory TTL cache** — Rate limit kezelés

### Frontend
- **Vue 3** (Composition API + `<script setup>`)
- **TypeScript**
- **Tailwind CSS v4**
- **Vite 8**
- **Vue Router 5**
- **Axios**

### Külső API-k (ingyenes, kulcs nélkül)
| API | Mire használjuk |
|-----|-----------------|
| [Solana JSON-RPC](https://docs.solana.com/api/http) | Wallet, tranzakció, hálózati adatok |
| [Jupiter API](https://api.jup.ag) | Token árak, swap quote-ok |
| [CoinGecko API](https://api.coingecko.com) | SOL piaci ár |
| [Raydium API v3](https://api-v3.raydium.io) | Likviditási pool adatok |
| [GeckoTerminal API](https://api.geckoterminal.com) | New pools, trending tokenek |
| [RugCheck API](https://api.rugcheck.xyz) | Újonnan megjelent tokenek kockázati elemzéssel |

## Telepítés és indítás

### Előfeltételek
- Python 3.11+
- Node.js 20+

### Backend

```bash
cd backend

# Virtuális környezet létrehozása
python -m venv venv
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate         # Windows

# Függőségek telepítése
pip install -r requirements.txt

# Környezeti változók beállítása
cp .env.example .env
# szükség esetén szerkeszd a .env fájlt

# Szerver indítása
uvicorn app.main:app --reload
```

A backend elérhető: `http://localhost:8000`
API dokumentáció: `http://localhost:8000/docs`

### Frontend

```bash
cd frontend

# Függőségek telepítése
npm install

# Fejlesztői szerver indítása
npm run dev
```

Az alkalmazás elérhető: `http://localhost:5173`

### Környezeti változók (`.env`)

```env
SOLANA_RPC_URL=https://api.mainnet-beta.solana.com
COINGECKO_API_URL=https://api.coingecko.com/api/v3
JUPITER_API_URL=https://api.jup.ag
JUPITER_LITE_API_URL=https://lite-api.jup.ag
RAYDIUM_API_URL=https://api-v3.raydium.io
JUPITER_API_KEY=         # opcionális, magasabb rate limit-hez
```

> Az ingyenes Solana RPC endpoint rate limited. Nagyobb forgalomnál érdemes ingyenes tier-t igényelni [Helius](https://helius.dev), [QuickNode](https://quicknode.com) vagy [Alchemy](https://alchemy.com) szolgáltatóknál.

## Projekt Struktúra

```
solana-wallet-demo/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, router mount
│   │   ├── config.py            # Beállítások (.env)
│   │   ├── routers/             # API végpontok
│   │   │   ├── network.py       # /api/network/*
│   │   │   ├── wallet.py        # /api/wallet/*
│   │   │   ├── tokens.py        # /api/tokens/*
│   │   │   ├── defi.py          # /api/defi/*
│   │   │   └── transactions.py  # /api/transactions/*
│   │   ├── services/            # Üzleti logika
│   │   │   ├── solana_rpc.py    # Solana RPC kliens
│   │   │   ├── jupiter.py       # Jupiter API kliens
│   │   │   ├── coingecko.py     # CoinGecko API kliens
│   │   │   └── cache.py         # TTL cache
│   │   └── models/              # Pydantic modellek
│   └── requirements.txt
└── frontend/
    └── src/
        ├── views/               # Oldalak
        │   ├── DashboardView.vue
        │   ├── WalletView.vue
        │   ├── TransactionsView.vue
        │   ├── NewTokensView.vue
        │   ├── DefiView.vue
        │   └── NetworkView.vue
        ├── components/          # Újrafelhasználható komponensek
        │   ├── InfoTip.vue      # Hover tooltip minden Solana fogalomhoz
        │   ├── SwapQuote.vue
        │   ├── PoolTable.vue
        │   └── ...
        ├── glossary.ts          # ~90 Solana fogalom magyar magyarázattal
        └── api/client.ts        # Axios wrapper
```

## API Végpontok

| Endpoint | Leírás |
|----------|--------|
| `GET /api/network/stats` | TPS, slot, epoch, SOL ár |
| `GET /api/network/validators` | Validator összesítés |
| `GET /api/wallet/{address}/balance` | SOL egyenleg |
| `GET /api/wallet/{address}/tokens` | SPL token egyenlegek |
| `GET /api/wallet/{address}/transactions` | Tranzakció história |
| `GET /api/tokens/list` | Népszerű tokenek |
| `GET /api/tokens/{mint}/info` | Token metadata és ár |
| `GET /api/defi/jupiter/quote` | Swap árajánlat |
| `GET /api/defi/pools` | Raydium likviditási pool-ok |
| `GET /api/transactions/recent` | Legújabb globális tranzakciók |

## Megjegyzések

- A projekt **csak olvasási** műveleteket végez, semmiféle tranzakciót nem indít
- Nincs szükség wallet csatlakoztatásra — bármely publikus Solana cím vizsgálható
- Az ingyenes RPC rate limitek miatt az alkalmazás TTL-alapú cache-t használ
- A Solana RPC hívások JSON-RPC 2.0 protokollt használnak

---

*Oktatási célú projekt — a Solana ökoszisztéma megismerésére.*
