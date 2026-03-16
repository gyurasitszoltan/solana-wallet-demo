# Solana DeFi Demo — Felhasználói Útmutató és Tanulási Kézikönyv

> Ez a dokumentum kettős célt szolgál: egyrészt bemutatja az alkalmazás összes funkcióját, másrészt **átfogó oktatóanyagként** elmagyarázza a Solana blockchain és a DeFi ökoszisztéma működését. Minden fejezet összekapcsolja az elméletet azzal, amit az alkalmazásban látsz.

---

## Tartalomjegyzék

1. [Mi a Solana?](#1-mi-a-solana)
2. [Hogyan működik a Solana belülről?](#2-hogyan-működik-a-solana-belülről)
3. [Validátorok és staking](#3-validátorok-és-staking)
4. [Accountok és tokenek](#4-accountok-és-tokenek)
5. [Tranzakciók a Solana-n](#5-tranzakciók-a-solana-n)
6. [DeFi a Solana-n](#6-defi-a-solana-n)
7. [Az alkalmazás funkciói](#7-az-alkalmazás-funkciói)
   - [Dashboard](#71-dashboard)
   - [Wallet Explorer](#72-wallet-explorer)
   - [Transactions](#73-transactions)
   - [New Tokens](#74-new-tokens)
   - [DeFi](#75-defi)
   - [Network Stats](#76-network-stats)
8. [Info Tooltip rendszer](#8-info-tooltip-rendszer)
9. [Solana ökoszisztéma térképe](#9-solana-ökoszisztéma-térképe)
10. [Fogalomtár](#10-fogalomtár)

---

## 1. Mi a Solana?

A Solana egy **layer-1 blockchain**, amelyet 2020-ban indítottak el. Fő megkülönböztető jegyei:

- **Nagyon magas sebesség:** ~3 000–5 000 tranzakció másodpercenként (TPS), csúcson 65 000+ TPS is elérhető
- **Alacsony díjak:** Egy tranzakció általában $0.00025 alatt van
- **Gyors véglegesítés:** ~400 milliszekundum egy slot (blokk) ideje

### Miben más, mint az Ethereum?

| | Solana | Ethereum |
|---|---|---|
| Konszenzus | PoH + PoS | PoS |
| TPS | ~3 000–5 000 | ~15–30 |
| Tranzakciós díj | ~$0.00025 | $0.50–$50+ |
| Blokk ideje | ~400 ms | ~12 sec |
| Smart contract | Program (Rust/C) | Smart Contract (Solidity) |
| Token standard | SPL Token | ERC-20 |

### A SOL token

A **SOL** a Solana hálózat natív kriptovalutája. Szerepei:
- Tranzakciós díjak fizetése (gas)
- Staking — validátorok biztosítéka és delegálói jutalmak alapja
- Account rent fizetése (lásd később)

A legkisebb egység a **lamport**: 1 SOL = 1 000 000 000 lamport (10⁹).

> 💡 **Az alkalmazásban:** A Dashboard-on és a Network Stats oldalon mindig látod az aktuális SOL árat USD-ben, valós időben frissítve.

---

## 2. Hogyan működik a Solana belülről?

### Proof of History (PoH) — Az idő bizonyítéka

A Solana legfontosabb innovációja a **Proof of History**. Ez nem egy konszenzus mechanizmus önmagában, hanem egy **kriptográfiai óra** — egy folyamatosan futó SHA-256 hash lánc, amely bizonyítja, hogy az egyes eseményeknek meghatározott sorrendben és időpontban kellett megtörténniük.

```
hash(0) → hash(1) → hash(2) → ... → hash(n)
   ↓          ↓         ↓
 "A esemény bekerült 1234. hash-nél"
 "B esemény bekerült 5678. hash-nél"
```

Ez azt jelenti, hogy a hálózat csomópontjainak nem kell valós idejű kommunikációban egyeztetniük az időrenden — a PoH lánc maga bizonyítja a sorrendet.

### Proof of Stake (PoS) — A konszenzus

A PoH mellett a Solana **Tower BFT** nevű PoS-alapú konszenzust használ. A validátorok SOL-t zárolnak be (stake), és ennek arányában kapnak szavazati jogot a blokkok érvényesítésére.

### Slot és Epoch

A Solana időszámítása:

```
Slot (≈400 ms)
  │
  ├── Egy leader validátor blokkot állít elő
  │
Epoch (≈2 nap, 432 000 slot)
  │
  ├── A validator schedule átrendeződik
  ├── Staking jutalmak kifizetése
  └── Delegálói változások életbe lépnek
```

- **Slot:** A Solana legkisebb időegysége, ~400 milliszekundum. Minden slotban egy kiválasztott **leader** validátor állítja elő a blokkot.
- **Epoch:** 432 000 slotból áll (~2 nap). Az epoch végén osztják ki a staking jutalmakat, és frissül a validátor ütemezés.

> 💡 **Az alkalmazásban:** A Network Stats oldalon látod az aktuális slot számát (ez percenként ~150-et ugrik), az epoch számát és egy haladásjelzőt, amely megmutatja, hány %-ban teljesítettük az aktuális epochot.

### TPS — Tranzakciók másodpercenként

A Solana TPS értéke tartalmaz **vote tranzakciókat** is. Ezek a validátorok belső szavazatai — nem felhasználói tranzakciók. Ezért látod mindkét értéket:

- **TPS:** Összes tranzakció (vote + valódi)
- **Non-vote TPS:** Csak a valódi, felhasználói tranzakciók

> 💡 **Az alkalmazásban:** A Network Stats oldalon mindkét értéket külön is megmutatja az alkalmazás.

---

## 3. Validátorok és staking

### Mi az a validátor?

A validátor egy szerver (node), amely:
1. Tárolja a Solana lánc másolatát
2. Feldolgozza és érvényesíti a tranzakciókat
3. Szavaz a blokkok helyességéről
4. Időnként ő maga állítja elő a blokkot (leader szerepben)

Jelenleg ~1 500–2 000 aktív validátor működik a Solana mainnet-en.

### Stake és delegálás

A Solana staking **delegálás alapú**: nem kell validátort futtatnod ahhoz, hogy részt vegyél. Bárki delegálhatja a SOL-ját egy validátorra.

```
Te (SOL holder)
    │
    ├── Delegálod a SOL-t → Validátor X
    │                           │
    │                     Szavaz, blokkot állít elő
    │                           │
    └── Megkapod a jutalmat ◄── Jutalom (infláció - komisszió)
```

**Komisszió (commission):** A validátor által levont jutalék. Ha egy validátor komissiója 7%, akkor a te jutalékodból 7%-ot megtart magának, a maradék 93% jön hozzád.

**Jelenlegi APY:** A Solana staking éves hozama általában 5–8% körül van, a Solana infláció mértékétől függően.

### Delinquent validátorok

Ha egy validátor leáll vagy nem szavaz időben, **delinquent** (késlekedő) státuszba kerül. Ez nem jelent azonnali büntetést (slashing nincs a Solana-n), de a jutalék elmarad.

> 💡 **Az alkalmazásban:** A Network Stats oldal alján található **Top 10 Validators** táblázat mutatja a legnagyobb stake-kel rendelkező validátorokat, kommissziójukkal együtt. Az aktív vs. delinquent validátorok számát a fejlécben látod.

---

## 4. Accountok és tokenek

### Az account modell

A Solana az **account alapú modell** (ellentétben az Ethereum UTXO modelljével). Minden adat — egyenlegek, token holdingok, programkód — egy-egy accountban tárolódik.

Minden accountnak van:
- **Pubkey (publikus kulcs):** Az account "címe" — ez az, amit megoszthatsz másokkal
- **Lamport egyenleg:** A benne tárolt SOL mennyisége
- **Data:** Az account által tárolt adatok (pl. egy token program esetén a holder neve és egyenlege)
- **Owner:** Melyik program kezeli ezt az accountot
- **Rent:** Minimális SOL, amit az account-nak tárolnia kell, hogy "életben maradjon"

### Rent (bérleti díj)

A Solana-n az accountoknak SOL-t kell tárolniuk, hogy ne törlődjön ki az adatuk. Ez a **rent**. A jelenlegi minimum ~0.002 SOL egy alap token account-hoz. Ha egy account **rent-exempt** (elég SOL-t tárol), örökre megmarad.

> 💡 **Tipp:** Ez az oka, hogy ha egy Solana wallet-et létrehozol, az első kis összeg (0.002 SOL) valójában a rent — nem "elveszett" pénz, hanem az account fenntartásának ára.

### SOL — A natív token

A SOL egyenleget **nem egy külön token account tárolja**, hanem magában a fő wallet account-ban. Ezért a SOL egyenleg lekérdezése más API hívást igényel, mint az SPL tokeneké.

### SPL tokenek

Az **SPL (Solana Program Library) Token** a Solana natív token szabványa — ez az Ethereum ERC-20 megfelelője. Minden SPL token rendelkezik:

- **Mint address:** Az egyedi "gyári" cím, amely azonosítja a tokent — pl. az USDC mint-je mindig ugyanaz a cím
- **Decimals:** Hány tizedesjegyig osztható (pl. USDC: 6, SOL: 9, BONK: 5)
- **Mint authority:** Ki tud új tokeneket kibocsátani? Ha ez "revoked" (visszavont), a supply rögzített
- **Freeze authority:** Ki tudja befagyasztani a token account-okat? Ha ez is revoked, senki sem tudja befagyasztani a tokenjeidet

#### Token account-ok

Amikor egy új SPL tokent kapsz, a Solana **automatikusan létrehoz egy dedikált token account-ot** a wallet-edhez — ez tárolja az adott token egyenlegedet. Emiatt:

```
Wallet (főcím)
   │
   ├── SOL egyenleg (a főcím-ben tárolva)
   │
   ├── USDC Token Account (külön account, ~0.002 SOL rent)
   ├── BONK Token Account (külön account, ~0.002 SOL rent)
   └── JUP Token Account  (külön account, ~0.002 SOL rent)
```

Ez azt jelenti, hogy ha 10 különböző SPL tokened van, 10 különböző token account-od is van — mindegyik ~0.002 SOL rent-et tárol.

> 💡 **Az alkalmazásban:** A Wallet Explorer-ben a "Token Holdings" táblázat pontosan ezeket a token account-okat listázza: minden sor egy-egy token account, az egyenleggel és a token nevével.

### Ismert tokenek az alkalmazásban

| Token | Leírás | Típus |
|-------|--------|-------|
| **SOL** | Natív token, staking, gázdíj | Layer-1 |
| **USDC** | USD Coin — stabil érme | Stablecoin |
| **USDT** | Tether — stabil érme | Stablecoin |
| **BONK** | Solana meme token | Meme |
| **JUP** | Jupiter DEX aggregátor token | DEX |
| **RAY** | Raydium AMM platform token | DeFi |
| **mSOL** | Marinade liquid staking SOL | Liquid staking |
| **stSOL** | Lido liquid staking SOL | Liquid staking |

---

## 5. Tranzakciók a Solana-n

### Tranzakció felépítése

Egy Solana tranzakció tartalmaz:
- **Signature(s):** A küldő(k) aláírása — ez azonosítja és hitelesíti a tranzakciót
- **Message:** Az utasítások listája (mi történjen)
- **Recent blockhash:** Egy friss blokkhash, amely "időbélyegzi" a tranzakciót (~2 percig érvényes)

### Utasítások (Instructions)

A tranzakció **utasításokból** áll — egy tranzakcióban több utasítás is lehet, amelyek atomilag hajtódnak végre (vagy mind sikerül, vagy egyik sem).

Példa egy swap tranzakcióra:
```
Tranzakció:
  ├── Utasítás 1: Számítsd ki a swap útvonalat
  ├── Utasítás 2: Vonj le X SOL a küldőtől
  ├── Utasítás 3: Küldj Y USDC a fogadónak
  └── Utasítás 4: Fizess díjat a likviditás-nyújtóknak
```

### Tranzakció típusok

Az alkalmazás az alábbi típusokat különbözteti meg:

| Típus | Mi történik |
|-------|------------|
| **SOL Transfer** | SOL küldése egyik wallet-ből a másikba |
| **Token Transfer** | SPL token küldése |
| **Swap** | Token csere egy DEX-en (pl. SOL → USDC) |
| **Other** | Minden más: NFT mintelés, staking, program interakciók |

### Tranzakció státusz

- **Zöld pont:** Sikeres tranzakció
- **Piros pont:** Sikertelen tranzakció (pl. slippage exceeded, insufficient funds)

> Fontos: A Solana-n a sikertelen tranzakciókért is kell díjat fizetni (nagyon kis összeget).

### Signature

Minden tranzakció rendelkezik egy egyedi **signature**-rel — ez egy base58 kódolt string, amellyel a tranzakció megtalálható bármely block explorerben (pl. Solscan, Solana Explorer).

> 💡 **Az alkalmazásban:** A Transactions oldalon minden sor egy valós, épp most lezajlott Solana tranzakciót mutat. A signature-re kattintva megnyílik a Solscan, ahol a teljes részleteket láthatod.

---

## 6. DeFi a Solana-n

### Mi a DeFi?

A **DeFi (Decentralized Finance)** olyan pénzügyi szolgáltatások összessége, amelyek blockchain-en futnak, közvetítő (bank, tőzsde) nélkül. A Solana az egyik legaktívabb DeFi ökoszisztéma.

### AMM — Automated Market Maker

A hagyományos tőzsdéken egy **order book** van: vevők és eladók ajánlatai találkoznak. A DeFi-ben az **AMM** (Automated Market Maker) modellt használják: egy matematikai képlet határozza meg az árat.

#### Hogyan működik egy liquidity pool?

```
Liquidity Pool: SOL/USDC
   ┌─────────────────────────────┐
   │  100 SOL  +  10 000 USDC   │  ← Likviditás-nyújtók tették be
   │                             │
   │  Ár formula: x × y = k     │
   │  100 × 10 000 = 1 000 000  │
   └─────────────────────────────┘

Ha valaki 10 SOL-t cserél USDC-re:
  → Pool-ba kerül: 110 SOL
  → x × y = k → 110 × y = 1 000 000
  → y = 9 090.9 USDC marad
  → Kap: 10 000 - 9 090.9 = 909.1 USDC
  → Ár: 909.1 / 10 = ~90.9 USDC/SOL (slippage!)
```

#### Price impact (árhatás)

Minél nagyobb az összeged a pool méretéhez képest, annál nagyobb a **price impact** — annál rosszabb árat kapsz. Ez a slippage egyik forrása.

#### Likviditás-nyújtók (LP)

Akik SOL-t és USDC-t tesznek a pool-ba, **LP token**-t kapnak cserébe. Ez bizonyítja a részesedésüket. Cserébe:
- Megkapják a swap díjak arányos részét (általában 0.01%–1%)
- Ki vannak téve az **impermanent loss** (átmeneti veszteség) kockázatának

#### Impermanent Loss

Ha az általad betett két token ára eltér egymástól (pl. SOL megduplázódik), a pool automatikusan "kiegyensúlyozza" magát, és a kivehető SOL mennyisége csökken. Ez az impermanent loss — addig "átmeneti", amíg bent tartod az LP-t.

### TVL — Total Value Locked

A **TVL** (Total Value Locked) megmutatja, mennyi USD értékű eszköz van egy pool-ban vagy protokollban elzárva. Minél nagyobb a TVL, annál mélyebb a likviditás és kisebb a slippage.

> 💡 **Az alkalmazásban:** A DeFi oldalon a "Top Liquidity Pools" táblázatban látod a legnagyobb Solana pool-ok TVL-jét, 24h volumenjét és APR-jét.

### DEX és DEX aggregátor

A **DEX (Decentralized Exchange)** egy decentralizált tőzsde, ahol pool-okon keresztül cserélhetsz tokeneket. A Solana legnagyobb DEX-ei:

- **Raydium:** AMM + CLMM (Concentrated Liquidity Market Maker), a legtöbb SOL/token pár megtalálható
- **Orca:** Felhasználóbarát DEX, Whirlpool (CLMM) pool-okkal
- **Meteora:** Dinamikus pool-ok, több likviditási stratégiával

#### Jupiter — DEX aggregátor

A **Jupiter** nem maga egy DEX, hanem egy **aggregátor**: megkeresi a legjobb swap útvonalat az összes Solana DEX-en keresztül. Képes több pool-on átmenni egy tranzakcióban (pl. SOL → RAY → USDC a legjobb ár érdekében).

```
Kérdés: Melyik a legjobb út SOL → USDC-re?

Jupiter lehetséges útvonalak:
  Útvonal 1: Raydium SOL/USDC pool          → 93.2 USDC
  Útvonal 2: Orca SOL/USDC Whirlpool        → 93.1 USDC
  Útvonal 3: Raydium SOL/USDT + Orca USDT/USDC → 93.4 USDC ✓ (legjobb!)

Jupiter a 3. útvonalat ajánlja.
```

> 💡 **Az alkalmazásban:** A DeFi oldal **Swap Calculator** funkciója pontosan ezt csinálja: a Jupiter API-on keresztül lekérdezi a legjobb aktuális útvonalat és árat bármely token párra. Az alkalmazás **read-only** — tényleges csere nem történik.

### Liquid Staking

A hagyományos SOL staking hátránya, hogy a zárolt SOL nem likvid — nem tudod kereskedni vagy DeFi-ben használni, amíg delegálva van.

A **liquid staking** megoldás:

```
Te:  1 SOL delegálsz → Marinade Finance
          ↓
     Kapsz: 1 mSOL tokent
          ↓
     Az mSOL:
       - Szabadon kereskedhető
       - Használható DeFi-ben (collateral, LP)
       - Értéke folyamatosan nő (jutalommal együtt)
          ↓
     Ha visszaváltasz: mSOL → 1.0X SOL (ahol X > 1, jutalomból)
```

**mSOL (Marinade Finance):** A Marinade protokoll liquid staking tokenje. Értéke mindig magasabb a SOL-nál, mert tartalmazza a felhalmozott staking jutalmakat.

**stSOL (Lido):** A Lido protokoll Solana liquid staking tokenje, hasonló elvek szerint működik.

> 💡 **Az alkalmazásban:** A Top Tokens widgetben az mSOL (~127 USD) és stSOL (~113 USD) ára mindig magasabb a SOL-nál (~93 USD), éppen a felhalmozott staking jutalmak miatt.

---

## 7. Az alkalmazás funkciói

### 7.1 Dashboard

**Elérés:** Főoldal, automatikusan megnyílik

A Dashboard egy gyors összefoglalót ad a Solana ökoszisztéma aktuális állapotáról. 15 másodpercenként frissül.

#### Mit látsz?

**SOL PRICE** — A SOL aktuális USD ára (CoinGecko API). A SOL értéke a Solana hálózat iránti kereslet egyik legfontosabb mutatója.

**TPS** — Az aktuális tranzakciós sebesség. Normál állapotban 2 000–5 000 között van. Magasabb TPS = aktívabb hálózat.

**EPOCH** — Az aktuális epoch száma. Minden ~2 napban növekszik egyet. Ez az alapja a staking jutalmak kiszámításának.

**VALIDATORS** — Az aktív validátorok száma. Minél több, annál decentralizáltabb a hálózat.

#### Top Tokens widget

8 ismert Solana token aktuális ára CoinGecko alapján. Megmutatja a Solana ökoszisztéma legfontosabb eszközeinek értékét egy pillantással.

#### Top Pools by TVL

A 3 legnagyobb likviditású pool Raydium adatok alapján. A TVL (Total Value Locked) megmutatja, mekkora értékű eszköz dolgozik éppen ezekben a pool-okban.

#### Wallet keresés

Bármely Solana publikus cím beírható — az alkalmazás automatikusan a Wallet Explorer oldalra navigál és betölti az adott wallet adatait.

---

### 7.2 Wallet Explorer

**Elérés:** "Wallet" menü, vagy Dashboard-on keresés

#### Hogyan használd?

1. Másold be bármely Solana wallet cím (pl. egy közismert whale wallet, saját cím, vagy egy protokoll treasury)
2. Kattints a **Search** gombra
3. Az oldal betölti az adatokat a Solana RPC-ről

#### Próbáld ki ezekkel a közismert címekkel:

| Cím | Mi ez? |
|-----|--------|
| `GThUX1Atko4tqhN2NaiTazWSeFWMuiUvfFnyJyUghFMJ` | Solana Foundation |
| `5Q544fKrFoe6tsEbD7S8EmxGTJYAKtTVhAW5Q5pge4j1` | Raydium program authority |

#### Mit látsz?

**SOL egyenleg** — A wallet aktuális SOL egyenlege SOL-ban és lamport-ban. Az egész szám a SOL, a zárójelben a pontos lamport érték.

**Token Holdings** — Az összes SPL token, amit a wallet tart:
- Token neve és szimbóluma
- Mennyiség (UI Amount — az ember által olvasható forma, már figyelembe veszi a decimálokat)
- Token program address

**Transaction History** — Az utolsó 20 tranzakció:
- Signature (kattintható → Solscan)
- Típus (SOL Transfer, Token Transfer, stb.)
- Összeg
- Státusz
- Idő

> 💡 **Tanulási tipp:** Keresd meg a saját, vagy egy közismert wallet tranzakcióit, és nézd meg Solscan-en a részleteket. Láthatod, milyen programokkal interaktált, milyen token account-ok változtak.

---

### 7.3 Transactions

**Elérés:** "Transactions" menü

Ez az oldal a **Solana hálózat globális tranzakcióit** mutatja valós időben — nem egy konkrét wallet, hanem a teljes lánc legfrissebb tranzakciói. 10 másodpercenként frissül.

#### Szűrők

| Szűrő | Mit mutat |
|-------|-----------|
| **All** | Minden típusú tranzakció |
| **SOL Transfers** | Csak natív SOL átutalások |
| **Token Transfers** | Csak SPL token mozgások |
| **Swaps** | Csak DEX csere tranzakciók |
| **Other** | Program interakciók, NFT, staking, stb. |

#### Mit mutat egy sor?

- **Signature** — A tranzakció azonosítója (kattints a Solscan-en való megtekintéshez)
- **Type** — A tranzakció típusa, színkódolt badge-dzsel
- **From / To** — A küldő és fogadó wallet (kattintható → Wallet Explorer)
- **Amount** — Az átutalt összeg
- **Status** — ● zöld = sikeres, ● piros = sikertelen
- **Time** — Hány másodperce/perccel ezelőtt (pl. "5s ago")

> 💡 **Tanulási tipp:** Figyeld meg, hogy a legtöbb tranzakció "Other" típusú. Ez azért van, mert a Solana-n óriási a program interakciók száma — DeFi, NFT, játékok, stb. A "pure" SOL Transfer viszonylag ritka.

---

### 7.4 New Tokens

**Elérés:** "New Tokens" menü

Ez az oldal a Solana ökoszisztéma legaktívabb, legkockázatosabb részét mutatja: az újonnan létrejövő tokeneket és pool-okat. 30 másodpercenként frissül.

#### New Pools fül (GeckoTerminal API)

Az utóbbi percekben/órákban létrehozott **új likviditási pool-ok** listája. Minden sor egy új token pair-t mutat, amelynek épp most indult meg a kereskedése.

| Oszlop | Mit jelent |
|--------|-----------|
| **Token** | Az új token neve és logója |
| **Pair** | A kereskedési pár (pl. OpenAI/SOL) |
| **DEX** | Melyik DEX-en kereskedik (PumpSwap, Raydium, Meteora, stb.) |
| **Price** | Aktuális ár USD-ben |
| **1H %** | Árváltozás az elmúlt 1 órában (zöld = növekedett, piros = csökkent) |
| **Liquidity** | A pool-ban lévő teljes likviditás USD-ben |
| **Vol 1H** | Az elmúlt 1 óra forgalma USD-ben |
| **FDV** | Fully Diluted Valuation — az összes token × aktuális ár |
| **Txns 1H** | Az elmúlt 1 óra tranzakcióinak száma (buy/sell) |
| **Age** | Mikor jött létre a pool |

> ⚠️ **Kockázati figyelmeztetés:** Az új pool-ok döntő többsége rövid életű és kockázatos. A "pump and dump" sémák és a rug pull-ok jellemzően itt jelennek meg először.

#### New Tokens fül (RugCheck API)

A Solana-n **bárki képes új tokent létrehozni** percek alatt és szinte ingyen. A RugCheck API összegyűjti a legfrissebb token minteket és alapvető biztonsági elemzést végez.

| Oszlop | Mit jelent |
|--------|-----------|
| **Symbol** | Token szimbóluma (sokszor ismeretlen) |
| **Mint Address** | A token egyedi azonosítója a Solana-n |
| **Creator** | Ki hozta létre |
| **Decimals** | Hány tizedesjegyig osztható |
| **Mint Auth** | 🟡 = még ki lehet bocsátani új tokeneket; 🟢 = revoked (rögzített supply) |
| **Freeze Auth** | 🟡 = valaki befagyaszthatja a token account-odat; 🟢 = revoked (biztonságos) |

**Kockázati elemzés (Check gomb):**

A **Check** gombra kattintva megnyílik a token teljes RugCheck riportja:

- **Risk Score (0–1000):**
  - 700+ (zöld): Relatíve alacsony kockázat
  - 400–699 (sárga): Közepes kockázat
  - 0–399 (piros): Magas kockázat
- **Rugged badge:** Ha a token korábban már "rugoltak" — a likviditást kivonták
- **Kockázati faktorok:** Konkrét problémák listája (pl. "Mintable: creator can mint unlimited tokens")

> 💡 **Tanulási tipp:** A Mint Auth és Freeze Auth revoke-olása azért fontos, mert:
> - Ha a Mint Auth aktív, a létrehozó bármikor végtelen tokent bocsáthat ki → az ár nullára eshet
> - Ha a Freeze Auth aktív, valaki befagyaszthatja a token account-odat → nem férsz hozzá a tokenjeidhez
> Egy megbízható projekt általában mindkettőt visszavonja.

#### Trending fül (GeckoTerminal API)

Jelenleg legtöbbet kereskedett tokenek és pool-ok. A magas forgalom mutatja az aktuális piaci érdeklődést, de nem jelent minőségi garanciát.

---

### 7.5 DeFi

**Elérés:** "DeFi" menü

#### Swap Calculator (Jupiter)

A bal oldali panel egy **olvasható kalkulátor** — megmutatja, hogy egy adott swap esetén mennyit kapnál, de tranzakciót nem indít.

**Hogyan használd:**
1. Válaszd ki a **From** tokent (pl. SOL)
2. Add meg a mennyiséget (pl. 1)
3. Válaszd ki a **To** tokent (pl. USDC)
4. Az alkalmazás automatikusan lekérdezi a Jupiter API-t és megmutatja:
   - A várható kimeneti összeget
   - A price impact-et
   - Az ajánlott útvonalat (melyik DEX-eken megy keresztül)

**Price Impact értelmezése:**
- < 0.1%: Kiváló — nagy likviditás, kis trade
- 0.1–1%: Normális
- 1–5%: Magas — fontold meg a csökkentését
- 5%+: Nagyon magas — a trade szinte biztosan veszteséges lesz

**Route (útvonal):**
A Jupiter megmutatja, melyik DEX-eken megy keresztül a csere. Pl.:
- `SOL → Raydium → USDC` (egy lépés)
- `SOL → Raydium → USDT → Orca → USDC` (két lépés, split route)

#### Top Liquidity Pools (Raydium)

A Raydium API alapján a legnagyobb TVL-lű pool-ok:

| Oszlop | Mit jelent |
|--------|-----------|
| **Pair** | A két token a pool-ban |
| **TVL** | Total Value Locked — az összes betett likviditás értéke |
| **24H Volume** | Napi forgalom — minél több, annál több díjat termelnek az LP-k |
| **APR** | Éves százalékos hozam a likviditás-nyújtóknak (díjak + jutalmak) |
| **Fee** | Swap díj, ami az LP-knek megy (pl. 0.01% stablecoin pool-okra) |

> 💡 **Tanulási tipp:** A TVL és a Volume aránya mutatja a pool hatékonyságát. Egy pool, amelynek nagy a volumene a TVL-hez képest, több díjat termel az LP-knek. Pl. 1M TVL-lel és 500K napi volumene is van → nagyon hatékony.

---

### 7.6 Network Stats

**Elérés:** "Network" menü

Ez a leginkább "technikai" oldal — a Solana hálózat belső állapotát mutatja valós időben. 10 másodpercenként frissül.

#### Fő mutatók

**SOL PRICE** (zöld szín, 24h változással) — Az aktuális ár és napi százalékos változás.

**TPS és Non-vote TPS** — Az összes és a valódi felhasználói tranzakciók sebessége.

**CURRENT SLOT** — Percenként ~150-et ugrik. Ha ez leáll, a hálózat megállt — de ez rendkívül ritka.

**EPOCH** — Az aktuális epoch és hány %-ban teljesítettük (progress bar-ral vizualizálva).

**ACTIVE VALIDATORS** — Szavazó, aktív validátorok száma.

**TOTAL STAKE** — Az összes delegált SOL mennyisége. Jelenleg ~424 millió SOL van stake-elve (a teljes kínálat ~60%-a), ami a Solana hálózat biztonságának alapja.

#### Epoch Progress Bar

A vizuális haladásjelző megmutatja:
- Az aktuális slot számát az epoch teljes slotjaihoz viszonyítva
- Hány %-ban vagyunk az epoch végén

#### Top 10 Validators táblázat

A legnagyobb stake-kel rendelkező validátorok:

| Oszlop | Mit jelent |
|--------|-----------|
| **#** | Rangsor stake szerint |
| **Vote Key** | A validátor szavazási kulcsa (kattintható) |
| **Stake (SOL)** | Összesen delegált SOL mennyisége |
| **Commission** | A levont jutalék százaléka |

> 💡 **Tanulási tipp:** Figyeld meg, hogy a top validátorok általában 0–7% komisszió között vannak. A 0% komisszió vonzó, de figyeld a megbízhatóságukat is — egy delinquent validátor 0% komisszióval is rosszabb, mint egy 5%-os, de megbízható.

---

## 8. Info Tooltip rendszer

Az alkalmazás minden Solana-specifikus szakkifejezés mellett megjelenít egy kis **ⓘ** ikont. Ha fölé viszed az egeret, egy buborékban megjelenik a fogalom magyar nyelvű magyarázata.

Ez a rendszer **~90 fogalmat** magyaráz meg az egész alkalmazásban — a slot-tól és epoch-tól kezdve az AMM-en és TVL-en át a rug pull-ig.

Néhány példa:

| Fogalom | Ahol megjelenik |
|---------|----------------|
| TPS | Dashboard, Network Stats |
| Epoch | Dashboard, Network Stats |
| Stake | Network Stats validators táblázat |
| Commission | Network Stats validators táblázat |
| TVL | DeFi pools táblázat |
| APR | DeFi pools táblázat |
| Price Impact | DeFi swap calculator |
| Mint Authority | New Tokens táblázat |
| Freeze Authority | New Tokens táblázat |
| Liquidity | New Tokens pools táblázat |

---

## 9. Solana ökoszisztéma térképe

```
                        SOLANA MAINNET
                             │
          ┌──────────────────┼──────────────────┐
          │                  │                  │
    Validátorok          Programok          Felhasználók
    (node-ok)         (smart contract)      (wallet-ek)
          │                  │                  │
    ┌─────┴────┐    ┌────────┼────────┐    ┌───┴────┐
    │  Stake   │    │        │        │    │  SOL   │
    │  Jutalom │    ▼        ▼        ▼    │ Tokenek│
    └──────────┘  DEX    Staking   NFT     └────────┘
                   │        │
           ┌───────┤        └──────────────┐
           │       │                       │
        Raydium  Orca         Marinade  Lido
        (AMM)   (CLMM)       (mSOL)   (stSOL)
           │       │
           └───────┴──────────────────────┐
                                          │
                                       Jupiter
                                    (aggregátor)
                                          │
                                   Legjobb swap ár
                                    mindenhonnan


Az ALKALMAZÁS ezeket figyeli (read-only):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Solana RPC → Network stats, wallet, tranzakciók
  Jupiter API → Token árak, swap quote
  Raydium API → Pool adatok (TVL, APR)
  CoinGecko → Token árak (fallback)
  GeckoTerminal → Új pool-ok, trending
  RugCheck → Új tokenek kockázatelemzés
```

---

## 10. Fogalomtár

| Fogalom | Magyar magyarázat |
|---------|-------------------|
| **Account** | Adattároló egység a Solana-n; minden wallet, token egyenleg és program egy account |
| **AMM** | Automated Market Maker — matematikai képlettel árazza be a tokeneket, nem order book-kal |
| **APR / APY** | Éves százalékos hozam; APR nem számolja az összetett kamatot, APY igen |
| **Block / Slot** | A lánc legkisebb egysége; Solana-n ~400 ms/slot |
| **CLMM** | Concentrated Liquidity Market Maker — az LP-k szűkebb ársávra koncentrálhatják a likviditást |
| **Commission** | Validátor által levont jutalék a staking jutalmakból |
| **DEX** | Decentralized Exchange — decentralizált tőzsde, közvetítő nélküli kereskedés |
| **Delinquent** | Nem szavazó, inaktív validátor |
| **Epoch** | ~432 000 slotból álló időszak (~2 nap); a staking jutalmak epochonként fizetődnek ki |
| **FDV** | Fully Diluted Valuation — az összes lehetséges token × aktuális ár |
| **Freeze Authority** | Jog, ami befagyaszthatja a token account-okat; ha revoked, nincs ilyen jog |
| **Impermanent Loss** | AMM pool-ba tett likviditás értékvesztése az árváltozás miatt |
| **Lamport** | A SOL legkisebb egysége; 1 SOL = 10⁹ lamport |
| **Liquidity Pool** | Két token készlete, amelyből a DEX-ek kereskednek |
| **LP Token** | A pool-ba tett likviditást igazoló token |
| **Mint** | Új token kibocsátása; a token "gyári" address is mint address |
| **Mint Authority** | Jog, ami új tokeneket bocsáthat ki; ha revoked, a supply rögzített |
| **mSOL** | Marinade Finance liquid staking token — folyamatosan növekvő értékű SOL |
| **PoH** | Proof of History — kriptográfiai időbélyeg-lánc, a Solana fő innovációja |
| **PoS** | Proof of Stake — a validátorok stake-jük arányában kapnak szavazati jogot |
| **Price Impact** | Swap esetén mennyit ront a te kereskedésed az áron |
| **Program** | Solana-n a smart contract neve; módosíthatatlan kód a blokkláncon |
| **Pubkey** | Publikus kulcs — a wallet/account "címe", szabadon megosztható |
| **Raydium** | AMM DEX a Solana-n; a legjelentősebb likviditási forrás |
| **Rent** | SOL-ban fizetendő "bérleti díj" az account adatainak tárolásáért |
| **Rug Pull** | Átverés: a fejlesztők kivonják a likviditást és eltűnnek |
| **RugCheck** | API szolgáltatás új tokenek kockázatelemzésére |
| **Signature** | Tranzakció azonosítója; base58 kódolt egyedi string |
| **Slippage** | A várható és tényleges csereár különbsége |
| **SPL Token** | Solana Program Library Token — a Solana token szabványa (ERC-20 megfelelője) |
| **Stake** | Delegált SOL a validátornak, hogy részt vegyen a konszenzusban |
| **stSOL** | Lido Staked SOL — liquid staking token |
| **Token Account** | Egy adott SPL token egyenlegét tároló account |
| **TPS** | Transactions Per Second — tranzakciók másodpercenként |
| **TVL** | Total Value Locked — pool-ban/protokollban zárolt eszközök értéke |
| **Validator** | Szerver, amely érvényesíti a tranzakciókat és szavaz a blokkokra |
| **Vote Key** | A validátor szavazási kulcsa a konszenzushoz |
| **Whale** | Nagy egyenleggel rendelkező wallet (általában >1000 SOL) |

---

*Oktatási célú útmutató — a Solana ökoszisztéma megismerésére és megértésére.*
