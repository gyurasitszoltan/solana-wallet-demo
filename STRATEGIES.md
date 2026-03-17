# STRATEGIES.md

## Solana-alapú, **algoritmizálható** DeFi stratégiák
_Dátum: 2026-03-16_

Ez a jegyzet kifejezetten olyan Solana-ökoszisztémás stratégiákat gyűjt össze, amelyek:
- **szabályalapon leírhatók**,
- **mérhető inputokra** támaszkodnak (ár, funding, APY, LTV, likviditás, spread, volatilitás, account health),
- **API-n / SDK-n / on-chain tranzakciókon keresztül automatizálhatók**,
- és **nem igényelnek diszkrecionális döntést**.

### Mi nincs benne?
- airdrop-vadászat,
- governance-spekuláció,
- „community feeling” / social-only memecoin trading,
- NFT floor-spekuláció,
- bármilyen olyan játék, ahol a belépő/exit nem formalizálható.

---

## Gyors áttekintés

| # | Stratégia | Fő stack | Megvalósítás | Kockázat |
|---|---|---|---|---|
| 1 | Időalapú DCA / value averaging | Jupiter Recurring | könnyű | alacsony-közepes |
| 2 | TWAP / VWAP szeletelt végrehajtás | Jupiter Metis | könnyű-közepes | alacsony-közepes |
| 3 | Trigger-lépcsőzés + OCO / OTOCO | Jupiter Trigger | könnyű-közepes | közepes |
| 4 | Spot-perp cash-and-carry | Jupiter + Drift | közepes | közepes |
| 5 | Funding-rate carry | Drift (+ spot hedge) | közepes | közepes-magas |
| 6 | LST/SOL diszkont-prémium mean reversion | Marinade / Jito / Sanctum / Jupiter | közepes | közepes-magas |
| 7 | Stablecoin depeg/repeg arbitrage | Jupiter + lending | közepes | magas |
| 8 | Aktív concentrated liquidity range LP | Orca Whirlpools | közepes | közepes-magas |
| 9 | Volatilitás-adaptív DLMM bin rotáció | Meteora DLMM | közepes | közepes-magas |
| 10 | Delta-neutral LP hedge | Orca / Meteora + Drift | nehéz | magas |
| 11 | JIT / maker spread capture bot | Drift | nehéz | magas |
| 12 | Lending APY-rotáció | Kamino Lend / Earn + marginfi | könnyű-közepes | közepes |
| 13 | Correlated-asset loop e-mode-ban | marginfi e-mode | közepes | közepes-magas |
| 14 | Leveraged LST carry | Kamino Multiply | közepes | magas |
| 15 | Native stake collateral carry | marginfi Staked Collateral | közepes | közepes |
| 16 | LST kosár-optimalizáló | Marinade / Jito / Sanctum / Jupiter | közepes | közepes |
| 17 | Jito (Re)staking yield ladder | Jito | nehéz | magas |
| 18 | Liquidator / keeper bot | Drift | nehéz | nagyon magas |
| 19 | Cross-DEX atomi arbitrázs (ciklikus arb) | Jupiter + Raydium + Orca + Meteora + Phoenix + Jito bundles | nehéz | magas |
| 20 | Oracle-DEX áreltérés-arbitrázs | Pyth + Jupiter / Raydium / Orca | közepes-nehéz | közepes-magas |
| 21 | Phoenix CLOB spread capture / market making | Phoenix + Pyth | nehéz | magas |
| 22 | Cross-protocol borrow-lend ráta-spread | Kamino Lend + marginfi + Drift Lending | közepes | közepes-magas |
| 23 | Drift Insurance Fund yield-rotáció | Drift Insurance Fund | közepes | magas |
| 24 | Multi-asset threshold rebalancer | Jupiter Metis + Pyth | könnyű-közepes | közepes |
| 25 | Vault reward harvesting + auto-compounding | Kamino + Meteora + Orca + Jupiter | könnyű-közepes | alacsony-közepes |
| 26 | Smart money wallet tracker / copy-trade | Helius / geyser + Jupiter | közepes | közepes-magas |
| 27 | New pool sniper / early LP grinder | Raydium / Meteora / Orca pool creation events + Jupiter | közepes-nehéz | nagyon magas |
| 28 | Pool TVL / liquidity flow momentum | Helius / geyser + Pyth + Jupiter | közepes | közepes-magas |
| 29 | Wallet-cluster / insider-flow detector | Helius / geyser + graph analytics | nehéz | magas |
| 30 | pump.fun / token-launch momentum grinder | pump.fun API + Raydium migration + Jupiter | közepes | nagyon magas |

---

## Részletes stratégialista

### 1) Időalapú DCA / value averaging
- **Típus:** execution + allokációs stratégia
- **Stack:** Jupiter Recurring
- **Alaplogika:** fix időközönként vásárolsz egy céleszközt (pl. SOL, JitoSOL, mSOL, BTC, ETH wrapped változatai), vagy a buy-size-ot a célportfóliótól való eltéréshez igazítod.
- **Mérhető inputok:** idő, aktuális ár, célallokáció, eltérés a célallokációtól, minimális orderméret.
- **Algoritmusötlet:**
  - minden nap / hét ugyanabban az időben ellenőrzés,
  - ha az eszköz súlya a portfólióban a cél alatt van, vétel,
  - ha value averaging kell, akkor a vételi mennyiség = célérték - aktuális pozícióérték.
- **Mikor jó?** hosszú távú accumulation-re, treasury kezelésre, egyszerű bot-alapnak.
- **Fő kockázat:** fee drag, illikvid párokon slippage, rossz időzítés trendforduló előtt.
- **Megjegyzés:** ez a legegyszerűbben automatizálható Solana-native stratégia.

### 2) TWAP / VWAP szeletelt végrehajtás
- **Típus:** execution alpha
- **Stack:** Jupiter Metis quote + swap
- **Alaplogika:** egy nagy megbízást kisebb szeletekre bontasz, hogy csökkentsd a price impactet és a slippage-et.
- **Mérhető inputok:** cél-notional, slippage cap, szeletméret, végrehajtási időablak, route quality, köztes tokenek kockázata.
- **Algoritmusötlet:**
  - teljes order felosztása `N` darab clipre,
  - minden clip előtt friss Jupiter quote,
  - ha a route price impact túl magas, kihagyás vagy kisebb clip,
  - végrehajtás csak akkor, ha a kapott útvonal megfelel az elvárt minőségnek.
- **Mikor jó?** nagyobb treasury-átforgatásnál, LST-kosár rebalance-nál, DCA motor mögött.
- **Fő kockázat:** adverse selection, piaci elcsúszás a futás közben, részleges kitöltés.

### 3) Trigger-lépcsőzés + OCO / OTOCO
- **Típus:** szabályalapú belépő/exit rendszer
- **Stack:** Jupiter Trigger
- **Alaplogika:** előre lerakott árszintek mentén dolgozol; például lépcsős vétel esésben, lépcsős profitrealizálás emelkedésben, vagy belépő + automatikus TP/SL lánc.
- **Mérhető inputok:** trigger ár, lépcsőköz, pozícióméret, volatilitás, slippage cap, lejárat.
- **Algoritmusötlet:**
  - 3-10 árszint kijelölése ATR vagy realized vol alapján,
  - buy-below / sell-above logika,
  - OCO-val egyszerre TP és SL,
  - OTOCO-val feltételes belépő után automatikus kimeneti pár aktiválása.
- **Mikor jó?** breakout, mean-reversion, swing execution.
- **Fő kockázat:** gyors gap-eken a stratégia rossz sorrendben töltődhet, order-vault tőke állhat.

### 4) Spot-perp cash-and-carry
- **Típus:** klasszikus delta-semleges carry
- **Stack:** Jupiter spot + Drift perp
- **Alaplogika:** megveszed az alapterméket spoton, és ugyanekkora nomináltal shortolod a perp piacot; a profitod a basis/funding összehúzódásából és/vagy a fundingből jön.
- **Mérhető inputok:** spot ár, perp mark, oracle ár, annualized basis, funding, fee, elérhető margin.
- **Belépési szabály példa:** csak akkor nyit, ha az évesített carry > összes költség + biztonsági buffer.
- **Kilépési szabály példa:** ha a basis visszatér az átlaghoz, vagy a várható funding előnye eltűnik.
- **Mikor jó?** SOL, BTC, ETH jellegű nagyobb piaci eszközökön.
- **Fő kockázat:** hedge drift, funding előjelváltás, likvidáció rossz margin-kezelés mellett.

### 5) Funding-rate carry
- **Típus:** perp funding harvest
- **Stack:** Drift
- **Alaplogika:** azt az oldalt tartod, amelyik fundinget kap; a tiszta delta-kitettséget spot vagy korrelált eszköz segítségével nullázod.
- **Mérhető inputok:** funding forecast, long/short imbalance, rebate pool helyzet, order book állapot, spread.
- **Algoritmusötlet:**
  - funding előrejelzés számítása a következő ciklusokra,
  - csak akkor nyit, ha a nettó funding > fee + hedge cost + execution risk,
  - hedge periodikus rebalancinggel.
- **Mikor jó?** erősen egyoldalú pozícionáltságú piacokon.
- **Fő kockázat:** funding cap, funding gyors normalizálódása, hedge oldali költség.

### 6) LST/SOL diszkont-prémium mean reversion
- **Típus:** relative-value / basis arbitrage
- **Stack:** Marinade (mSOL), Jito (JitoSOL), Sanctum / Jupiter
- **Alaplogika:** az LST-k „fair” SOL-értékét hasonlítod a DEX-es árhoz; ha nagy az eltérés, a spreadre fogadsz.
- **Mérhető inputok:** true price / implied price, DEX quote, swap cost, unstake path, likviditási mélység, APY különbség.
- **Algoritmusötlet:**
  - fair value számítás `LST/SOL`,
  - DEX ár - fair value = premium/discount,
  - ha az eltérés > fee + buffer, long discount / short premium jellegű spread trade.
- **Példák:**
  - mSOL vs SOL,
  - JitoSOL vs SOL,
  - INF-alapú LST route-ok vs közvetlen DEX route.
- **Fő kockázat:** tartós depeg, likviditási kiszáradás, protokollspecifikus kockázat.

### 7) Stablecoin depeg/repeg arbitrage
- **Típus:** stat arb / event-driven arb
- **Stack:** Jupiter + lending piacok
- **Alaplogika:** a Solana DEX-eken megjelenő stablecoin ár-eltéréseket kereskeded; extrém esetben a hitelezési piacokat is bevonod.
- **Mérhető inputok:** stable pair quote-ok, borrow APY, supply APY, route depth, spread.
- **Algoritmusötlet:**
  - ha egy stabil coin tartósan 1 dollár alatt forog, megveszed és magasabban értékesíted / beváltod / ellenoldali route-on zárod,
  - vagy olcsó stablecoint veszel, és drágább stabil ellen fedezed.
- **Mikor jó?** rövid, stresszes piaci epizódokban.
- **Fő kockázat:** az eltérés nem technikai, hanem fundamentális; issuer/freeze/regulatory risk.

### 8) Aktív concentrated liquidity range LP
- **Típus:** market making / fee farming
- **Stack:** Orca Whirlpools
- **Alaplogika:** szűk vagy közepesen szűk sávba teszed a likviditást, majd szabályalapon újraközépre húzod.
- **Mérhető inputok:** current tick, realized vol, inventory skew, fee APR, range utilization.
- **Algoritmusötlet:**
  - középár köré range nyitás,
  - ha ár elhagyja a sáv 70-80%-át, rebalance,
  - vol növekedésnél range szélesítés,
  - inventory torzulásnál aszimmetrikus újranyitás.
- **Mikor jó?** nagy forgalmú párokon, pl. SOL/USDC, JitoSOL/SOL, mSOL/SOL.
- **Fő kockázat:** impermanent loss, túl sok rebalance, fee < IL.

### 9) Volatilitás-adaptív DLMM bin rotáció
- **Típus:** dinamikus LP stratégia
- **Stack:** Meteora DLMM
- **Alaplogika:** a likviditást diszkrét price bin-ek között osztod szét, és a binszélességet a volatilitáshoz igazítod.
- **Mérhető inputok:** aktív bin, dinamikus fee, bin occupancy, realized vol, inventory.
- **Algoritmusötlet:**
  - alacsony volnál szűk, koncentrált binsáv,
  - magas volnál szélesebb eloszlás,
  - egyoldalú inventory esetén skewed bin-elosztás,
  - range reset csak akkor, ha várható többletfee > reset cost.
- **Mikor jó?** tokenlaunchok, magas fee-s, de még kezelhető likviditású párok.
- **Fő kockázat:** price jump több binen át, túl agresszív koncentráció.

### 10) Delta-neutral LP hedge
- **Típus:** fee farming + derivatív hedge
- **Stack:** Orca vagy Meteora + Drift
- **Alaplogika:** LP-zol egy volatilis párban, de a nettó delta kitettséget perppel lefeded.
- **Mérhető inputok:** LP pozíció delta-ja, hedge notional, funding, fee APR, hedge drift.
- **Algoritmusötlet:**
  - LP pozíció kezdeti delta becslése,
  - ellenirányú perp pozíció nyitása,
  - delta újraszámolása ármozgás után,
  - csak akkor rebalance, ha a delta-eltérés átlépi a küszöböt.
- **Mikor jó?** akkor, ha a pool fee-je és incentive-je felülmúlja a hedge költségét.
- **Fő kockázat:** hedge nem tökéletes, funding átfordul, gyors piac miatt sok rebalance kell.

### 11) JIT / maker spread capture bot
- **Típus:** microstructure alpha
- **Stack:** Drift
- **Alaplogika:** maker árajánlatokat tartasz fenn az oracle körül, inventory-alapon szélesítve/szűkítve a spreadet.
- **Mérhető inputok:** oracle ár, bid/ask spread, inventory, fill ratio, adverse selection, vol.
- **Algoritmusötlet:**
  - alapszpread = `k * vol`,
  - inventory eltérésnél a bid/ask aszimmetrikus eltolása,
  - csak post-only / maker jellegű logika,
  - extrém volnál quotes szüneteltetése.
- **Mikor jó?** nagy likviditású perp marketeken.
- **Fő kockázat:** toxic flow, hirtelen vol spike, inventory felhalmozódás.

### 12) Lending APY-rotáció
- **Típus:** yield allocator
- **Stack:** Kamino Lend / Kamino Earn / marginfi
- **Alaplogika:** a szabad tőkét oda mozgatod, ahol a kockázattal korrigált nettó hozam jobb.
- **Mérhető inputok:** supply APY, borrow APY, utilization, incentive APR, withdraw penalty, protocol cap, smart contract diversification score.
- **Algoritmusötlet:**
  - minden ciklusban rangsorolás nettó APY szerint,
  - csak akkor rebalance, ha a különbség > fee + hiszterézis,
  - minimum cash buffer fenntartása.
- **Mikor jó?** idle treasury, stable bucket, parkoló tőke kezelés.
- **Fő kockázat:** APY gyorsan visszaátlagosodik; a “legjobb” APY gyakran csak rövid ideig él.

### 13) Correlated-asset loop e-mode-ban
- **Típus:** korrelált carry / recursive loop
- **Stack:** marginfi e-mode
- **Alaplogika:** korrelált eszközpárok (pl. SOL és LST-k) között magasabb collateral weight mellett iteráltan növeled az expozíciót.
- **Mérhető inputok:** e-mode collateral weight, health factor, borrow APY, LST yield, DEX slippage.
- **Algoritmusötlet:**
  - deposit SOL vagy LST,
  - borrow korrelált párt,
  - swap vissza a collateral oldalra,
  - ismétlés egy előre rögzített max LTV / health cap mellett.
- **Mikor jó?** akkor, ha a correlated carry pozitív.
- **Fő kockázat:** e-mode előny megszűnik, ha nem támogatott asset kerül a számlára; borrow rate spike; LST depeg.

### 14) Leveraged LST carry
- **Típus:** leveraged yield
- **Stack:** Kamino Multiply
- **Alaplogika:** LST-kitettséget növelsz kölcsönvett SOL-lal vagy más komponenssel, de csak akkor, ha a nettó APY pozitív.
- **Mérhető inputok:** Net APY, LTV, liquidation distance, borrow APY, staking APY, swap slippage.
- **Algoritmusötlet:**
  - csak pozitív Net APY-nál nyitás,
  - leverage sávok (pl. 2x-4x-6x) között váltás a Net APY és liquidation buffer szerint,
  - automatikus deleveraging, ha a borrow > yield tartósan.
- **Mikor jó?** JitoSOL/SOL, mSOL/SOL vagy más yield-bearing vaultok esetén.
- **Fő kockázat:** borrow rate tartósan meghaladja a yieldet; liquidation; LST smart contract risk.

### 15) Native stake collateral carry
- **Típus:** low-beta carry / capital efficiency
- **Stack:** marginfi Staked Collateral
- **Alaplogika:** natív stake account ellen veszel fel SOL-t úgy, hogy közben a validator rewardot továbbra is megkapod.
- **Mérhető inputok:** validator APY, SOL borrow rate, health factor, deployed capital APY.
- **Algoritmusötlet:**
  - stake account deposit collateralnak,
  - SOL borrow,
  - borrowed SOL alacsony kockázatú stratégiába irányítása,
  - negatív carry esetén automatikus visszafizetés.
- **Mikor jó?** ha nem akarsz LST-vé konvertálni, de likviditást szeretnél.
- **Fő kockázat:** hosszú ideig tartó negatív carry; rossz másodlagos deployment.

### 16) LST kosár-optimalizáló
- **Típus:** portfolio construction
- **Stack:** Marinade / Jito / Sanctum / Jupiter
- **Alaplogika:** több LST között súlyozol hozam, likviditás, prémium/diszkont és DeFi-használhatóság alapján.
- **Mérhető inputok:** staking/MEV/restaking hozam, DEX likviditás, spread, borrowability, collateral utility.
- **Algoritmusötlet:**
  - minden LST-re score,
  - súlyok a score alapján,
  - threshold rebalance heti / kétheti ciklussal,
  - max súly egy protokollra.
- **Mikor jó?** egyetlen LST koncentráció csökkentésére.
- **Fő kockázat:** a modell túl lassan reagál strukturális változásra.

### 17) Jito (Re)staking yield ladder
- **Típus:** advanced yield stacking
- **Stack:** Jito
- **Alaplogika:** a bázis JitoSOL pozíció egy részét további (re)staking rétegekbe irányítod, ha a többlethozam kompenzálja a többletkockázatot.
- **Mérhető inputok:** extra reward rate, lockup / liquidity, smart contract risk budget, stake concentration.
- **Algoritmusötlet:**
  - a teljes JitoSOL-állomány csak egy részét engeded tovább,
  - max allocation per network / vault,
  - reward-visszaesésnél vagy risk-score romlásnál unwind.
- **Mikor jó?** haladó yield stack esetén.
- **Fő kockázat:** restaking réteg új kockázatokat hoz be; likviditás széttöredezik.

### 18) Liquidator / keeper bot
- **Típus:** infrastruktúra-alapú alpha
- **Stack:** Drift
- **Alaplogika:** egészségtelen accountokat, triggerelhető állapotokat és profitábilis keeper-akciókat figyelsz; csak pozitív várható PnL mellett lősz.
- **Mérhető inputok:** health, collateral mix, liquidation fee, compute cost, competition, chain congestion.
- **Algoritmusötlet:**
  - account stream figyelés,
  - profit calc minden lehetséges likvidációra,
  - tx-sorrendezés prioritási díjjal,
  - re-simulate közvetlenül küldés előtt.
- **Mikor jó?** ha van stabil infra, gyors RPC, jó monitoring.
- **Fő kockázat:** verseny, failed tx, rossz állapotbecslés, magas operatív komplexitás.

### 19) Cross-DEX atomi arbitrázs (ciklikus arb)
- **Típus:** pure arbitrage
- **Stack:** Jupiter route engine + Raydium CLMM + Orca Whirlpools + Meteora DLMM + Phoenix + Jito bundles
- **Alaplogika:** ugyanarra a tokenpárra (vagy háromszög/ciklikus útvonalon) különböző Solana AMM-eken / CLMM-eken / CLOB-on egyidejű áreltérést keresel, és a korrekciót egyetlen atomi tranzakción belül hajtod végre. A profit a venue-ok közötti pillanatszerkezeti árkülönbségből jön; a kockázat közel nulla, mert a teljes round-trip egy tranzakción belül történik (atomi: vagy minden láb végrehajtódik, vagy egyik sem).
- **Mérhető inputok:** poolonkénti effektív vételi/eladási ár (pool state-ből), pool-reserves / likviditási mélység a quote-árszinten, pool fee tier-ek venue-nként, várható slippage lábanként, Jito tip floor (aktuális blokk), priority fee + compute unit cost, route-hossz (2-láb vs. 3-láb ciklus).
- **Algoritmusötlet:**
  - folyamatos pool-state polling gRPC / websocketen (geyser plugin vagy Triton),
  - minden célpárhoz: effektív buy-price és sell-price számítás a top-N venue-on,
  - ha `buy_venue_A × (1 + fee_A) < sell_venue_B × (1 − fee_B) − jito_tip − compute_cost`, arb konstrukció,
  - opcionális bővítés: 3-lábú háromszög útvonalak (pl. SOL→USDC→mSOL→SOL),
  - tranzakció szimuláció küldés előtt; ha a szimulált profit < minimum küszöb, kihagyás,
  - Jito bundle-ként beküldés az atomi végrehajtásért és frontrunning-védelemért,
  - dinamikus Jito tip: a várható profit egy százalékával tippelsz, de soha nem több, mint a profit 50%-a.
- **Mikor jó?** magas volatilitású periódusokban; új token-listingek körüli likviditásmigrációkor; ha egy nagy swap egyoldalúan eltolta egy pool árát; különböző fee-tierek közötti strukturális árrésben.
- **Fő kockázat:** extrém verseny (sok bot ugyanezeket az arbokat támadja), failed tx compute-ot éget, stale quote-ok miatt negatív PnL, Jito tip-háborúk elfogyaszthatják a profitot, MEV-szintű latencia-verseny.
- **Megjegyzés:** Rust-szintű optimalizálásra, gRPC stream-ekre, szofisztikált route-felderítésre és nagyon alacsony latenciájú infrara van szükség.

### 20) Oracle-DEX áreltérés-arbitrázs
- **Típus:** stat arb / oracle arb
- **Stack:** Pyth Network orákulumok + Jupiter / Raydium / Orca
- **Alaplogika:** a Pyth orákulum aggregált árát (és a confidence intervallumát) összehasonlítod a tényleges DEX-es pool-árakkal. Ha egy DEX pool ára szignifikánsan eltér az orákulum ártól a confidence-sávon és a tranzakciós költségeken túl, a „rosszul árazott" pool ellen kereskedsz, és a konvergenciából profitálsz.
- **Mérhető inputok:** Pyth oracle price (on-chain account), Pyth confidence interval (CI), Pyth EMA / TWAP, DEX spot árak (több venue-on párhuzamosan), pool-mélység a quote-árszinten, tranzakciós költség (fee + priority fee), idő az utolsó oracle-frissítés óta, történeti eltérés mean-reversion sebessége.
- **Algoritmusötlet:**
  - feliratkozás Pyth price feed frissítésekre (websocket vagy on-chain account stream),
  - minden céleszközhöz: `deviation = DEX_price − Pyth_price`,
  - ha `DEX_price > Pyth_price + k × CI + total_cost` → eladás DEX-en (a pool túlárazott),
  - ha `DEX_price < Pyth_price − k × CI − total_cost` → vétel DEX-en (a pool alulárazott),
  - pozícióméret fordítottan arányos a CI szélességével (széles CI = bizonytalan orákulum = kisebb trade),
  - pozíció zárás, ha az eltérés visszatér 1-sigma-n belülre, vagy max holding idő lejárt,
  - hard stop, ha az eltérés `m × CI` fölé szélesedik (az orákulum lehet, hogy téved).
- **Mikor jó?** volatilis ármozgások alatt, amikor az AMM pool-árak lemaradnak az oracle-frissítésektől; nagy swap után, ami eltolta a pool árát a fair value-tól.
- **Fő kockázat:** maga az orákulum is tévedhet vagy késhet (a Pyth CI ezt jelzi); a pool-ár nem feltétlenül konvergál, ha fundamentális hír van mögötte; inventory-kockázat a tartási periódus alatt; magas verseny.
- **Megjegyzés:** a 6-os stratégia (LST diszkont/prémium) speciális eset, ahol az LST belső értékéből számol fair value-t. Ez a stratégia általános: bármelyik Pyth-es eszközhöz alkalmazható, és az orákulum maga a referencia — más mérőszám, más döntési logika, más eszközuniverzum.

### 21) Phoenix CLOB spread capture / market making
- **Típus:** microstructure alpha / market making
- **Stack:** Phoenix on-chain order book + Pyth oracle
- **Alaplogika:** a Phoenix teljes egészében on-chain CLOB-ján (central limit order book) mindkét oldalon limit ordereket tartasz fenn, és a bid-ask spreadből profitálsz. A 11-es stratégiával (Drift JIT/maker) ellentétben, amely a Drift hibrid AMM/CLOB-ján a JIT-likviditási mechanizmussal működik, ez hagyományos limit order book szemantikára épít: place, cancel, fill — pontosan úgy, mint egy CEX orderbook.
- **Mérhető inputok:** Phoenix order book állapot (bid/ask szintek, mélység, queue pozíció), Pyth oracle mid-price, spread, realized volatilitás, aktuális inventory pozíció, fill rate és adverse selection rate, Phoenix trading fee-k, compute unit cost per order cancel/place.
- **Algoritmusötlet:**
  - feliratkozás Phoenix market event-ekre (on-chain event stream / geyser),
  - fair mid kiszámítása Pyth oracle + friss trade flow alapján,
  - `bid = mid − half_spread`, `ask = mid + half_spread`, ahol `half_spread = base_spread + k × realized_vol + inventory_penalty`,
  - Post-Only limit orderek mindkét oldalon,
  - fill esetén: inventory frissítés, skewed quote-ok újraszámolása, orderek cseréje,
  - inventory management: ha az inventory meghaladja a küszöböt, agresszív skewing; ha extrém, Jupiter-on keresztüli piaci eladás,
  - magas-vol eseményeknél quote-olás szüneteltetése (vol spike detector).
- **Mikor jó?** likvid Phoenix piacokon (SOL/USDC a fő piac); rangebound / alacsony trendkörnyezetben működik a legjobban.
- **Fő kockázat:** adverse selection (informált flow felszedi a stale quote-okat), inventory-felhalmozódás trendben, verseny más makerekkel, order-cancel latencia.
- **Megjegyzés:** a Phoenix architekturálisan eltérő a Drift-től: tiszta on-chain CLOB AMM nélkül, crank-free, atomi settlement-tel. A quoting-mechanika, a fill-szemantika és a kompetitív dinamika alapvetően más.

### 22) Cross-protocol borrow-lend ráta-spread
- **Típus:** rate arb / carry
- **Stack:** Kamino Lend + marginfi + Drift (spot lending)
- **Alaplogika:** egyidejűleg kölcsönveszel egy eszközt ott, ahol a borrow rate a legalacsonyabb, és kiadod (lend) ugyanazt az eszközt ott, ahol a supply rate a legmagasabb, ezzel kiaknázod a pozitív rátkülönbséget. A 12-es stratégiával (lending APY-rotáció) ellentétben, amely a szabad tőkét a legjobb supply APY-ra mozgatja (egyoldalú), ez a stratégia aktívan kölcsönvesz és kiad egyidejűleg (kétoldalú, collateral-igényes).
- **Mérhető inputok:** borrow APY protokollonként (Kamino, marginfi, Drift), supply APY protokollonként, utilization rate-ek, borrow / supply cap-ek, incentive token reward-ok (KMNO, DRIFT stb.), collateral-igény a borrow oldalon, liquidation threshold-ok, withdrawal likviditás (supply oldalon mennyire gyorsan tudsz kijönni).
- **Algoritmusötlet:**
  - minden N percben: lekérdezni a borrow rate-eket és supply rate-eket a céleszközhöz (USDC, SOL stb.) minden lending protokollon,
  - nettó spread számítás: `supply_APY_best − borrow_APY_cheapest − collateral_opportunity_cost`,
  - ha a nettó spread > minimum küszöb (pl. évesítve 2% minden költség után), pozíció nyitás,
  - collateral deposit a borrow-oldali protokollon, céleszköz kölcsönvétele, kölcsönvett eszköz deposit a lend-oldali protokollon,
  - spread folyamatos monitorozása; ha a küszöb alá kompresszálódik, unwind,
  - health factor monitor a borrow oldalon; deleveraging, ha a health a biztonsági buffer alá esik,
  - incentive-token rewardok mint kiegészítő spread-komponens beszámítása.
- **Mikor jó?** ha a utilization rate-ek eltérnek a protokollok között (pl. egy nagy borrower feltolja az egyik rate-et); incentive-kampányok alatt, amelyek szubvencionálnak egy protokollon a supply rate-et.
- **Fő kockázat:** a rate-konvergencia gyors lehet (a spread eltűnik, mielőtt a költségek megtérülnek); collateral lockup csökkenti a tőkehatékonyságot; liquidációs kockázat a borrow oldalon; protokoll-kockázat (többszörös smart contract kitettség).

### 23) Drift Insurance Fund yield-rotáció
- **Típus:** yield / kockázattal korrigált allokáció
- **Stack:** Drift Insurance Fund (USDC, SOL, BTC, ETH vault-ok)
- **Alaplogika:** a tőkét a Drift több per-eszköz Insurance Fund vault-ja között allokálod a kockázattal korrigált revenue-yield alapján, és rotálsz a vault-ok között, ahogy a revenue pool kifizetések és kockázati profilok változnak. Az Insurance Fund óránként fizet a stakereknek a protokoll-bevételéből (trading fee-k, likvidációs díjak, borrow fee-k) arányosan, de a kockázati profil eszközönként különbözik, mert minden vault más piaci veszteséget backstoppol.
- **Mérhető inputok:** revenue pool kifizetés-rate vault-onként (óránkénti settlement), teljes staked összeg vault-onként (a részesedés meghatározása), történeti drawdown-események vault-onként, 13 napos unstaking cooldown hatás (forgone yield), évesített yield vault-onként, protokoll kereskedési volumen (előrejelző indikátor a bevételhez), open interest piaconként (kockázati indikátor).
- **Algoritmusötlet:**
  - óránkénti revenue settlement-ek követése minden Drift Insurance Fund vault-on (USDC, SOL, BTC, ETH),
  - gördülő évesített yield számítása vault-onként: `(hourly_payout × 8760) / total_staked`,
  - kockázati score számítása vault-onként: történeti bankruptcy események, aktuális open interest, nagy accountok likvidációközelsége,
  - vault-ok rangsorolása `yield / risk_score` szerint,
  - unstaking kezdeményezése az alulteljesítő vault-ból (13 napos cooldown indul),
  - cooldown után restaking a legjobban rangsorolt vault-ba,
  - **a 13 napos cooldown miatt, amely alatt nincs reward, csak akkor rotáció, ha a várható yield-javulás a következő ciklusban meghaladja a cooldown alatti kiesett yield-et**,
  - minimum allokáció az USDC vault-ban biztonsági alapként.
- **Mikor jó?** ha a Drift piacok közötti bevétel-eloszlás eltolódik (pl. egy volatilis periód magas perp trading fee-ket generál a SOL piacon, de nem a BTC-n); ha egy vault túlzsúfolt lesz (nagy TVL, hígított yield), miközben egy másik alul-allokált.
- **Fő kockázat:** a 13 napos cooldown jelentős illikviditást és opportunity costot okoz; az Insurance Fund lehívható likvidációs esemény során (tail risk: részleges vagy teljes veszteség); a yield eredendően változó.
- **Megjegyzés:** egyetlen meglévő stratégia sem érinti a Drift Insurance Fundot. Ez egy egyedi, protokollspecifikus yield-forrás, saját kockázat/hozam jellemzőkkel.

### 24) Multi-asset threshold rebalancer
- **Típus:** portfolio construction / execution
- **Stack:** Jupiter Metis (swap végrehajtás) + Pyth (price feed-ek) + opcionálisan Drift (perp hedge)
- **Alaplogika:** célsúlyozású portfóliót tartasz fenn több Solana-native eszközosztály között (SOL, BTC, ETH, stablecoinok, LST-k, DeFi tokenek), és Jupiter-on keresztül rebalancing trade-eket indítasz, ha bármelyik eszköz súlya a céltól egy konfigurálható küszöbnél jobban eltér. A 16-os stratégiával (LST kosár-optimalizáló) ellentétben, amely kizárólag LST-kre korlátozódik és yield/likviditási score-ok alapján optimalizál, ez egy általános célú, több eszközosztályt átfogó rebalancer, amelyet súlyeltérés-küszöb vezérel.
- **Mérhető inputok:** aktuális portfóliósúlyok (token account balance-ok + Pyth árak alapján), célsúlyok, eltérés-küszöb (abszolút vagy százalékos), trade-méret limitek, slippage cap-ek, rebalance cooldown-periódus, eszközönkénti realized volatilitás (vol-weighted variánsokhoz).
- **Algoritmusötlet:**
  - célportfólió definiálása: pl. 40% SOL, 20% BTC (wBTC), 15% ETH (wETH), 15% USDC, 10% JitoSOL,
  - minden ciklusban (pl. óránként): aktuális súlyok számítása az on-chain balance-okból és Pyth-árakból,
  - minden eszközhöz: `deviation = abs(current_weight − target_weight)`,
  - ha bármelyik `deviation > threshold` (pl. 5%), azonosítja az eladandókat (túlsúlyos) és veendőket (alulsúlyos),
  - végrehajtás Jupiter TWAP-szerű szeletelt trade-ekkel (a 2-es stratégia execution logikáját újrahasznosítva),
  - opcionális: volatility-parity variáns, ahol a célsúlyok `1/vol_i` normalizálva,
  - opcionális: momentum overlay, ahol a célsúlyok pozitív N-napos hozamú eszközök felé billennek,
  - rebalancing PnL külön mérése a buy-and-hold PnL-től a rebalancing alpha mértékéhez.
- **Mikor jó?** treasury management több eszközre; szisztematikus kockázatkezelés; bármelyik szcenárió, ahol az eszközosztály-drift-et mechanikusan kell korrigálni.
- **Fő kockázat:** trendő piacokon a rebalancing eladja a nyerteseket és veszi a veszteseket (rebalancing drag); fee drag gyakori rebalancing esetén; slippage kevésbé likvid párokon.

### 25) Vault reward harvesting + auto-compounding optimalizáló
- **Típus:** yield optimization / execution
- **Stack:** Kamino Earn vaultok + Meteora pozíciók + Orca Whirlpools + Jupiter (reward swapok) + Drift (opcionális, trading reward-okhoz)
- **Alaplogika:** több DeFi pozíció (LP pozíciók, lending depositok, vault stake-ek) mentén monitorozod a felgyűlt reward tokeneket, kiszámítod az optimális harvesting időpontot a gas-költség és a reward-érték alapján, majd begyűjtöd, reward-tokeneket céleszközre swappolod, és visszaforgatod a pozíciókba. Míg a Kamino vaultok belsőleg auto-compoundolnak, sok Solana DeFi pozíció (direkt Orca LP, Meteora pozíciók, protokoll incentive tokenek, Drift kereskedési rewardok) NEM auto-compoundol, és manuális claimelést igényel.
- **Mérhető inputok:** felgyűlt de nem claimelt reward összeg pozíciónként (on-chain account állapotból), reward-token árak (Pyth / Jupiter quote), harvest tranzakciós költség (compute unit + priority fee), compound tranzakciós költség, idő az utolsó harvest óta, reward emission rate, reward-token volatilitás (ha volatilis, hamarabb adj el), pozícióméret.
- **Algoritmusötlet:**
  - minden aktív DeFi pozíció és a hozzá tartozó reward-token típusok nyilvántartása,
  - minden ciklusban: felgyűlt, de nem claimelt rewardok lekérdezése pozíciónként,
  - minden pozícióra: `reward_value = accrued_tokens × token_price`,
  - `harvest_cost = compute_units × priority_fee + swap_fees`,
  - harvest, ha `reward_value > harvest_cost × multiplier` (ahol a multiplier konfigurálható minimális profit-szorzó, pl. 3×),
  - claimálás után reward tokenek swapja a céleszközre Jupiteren (pl. KMNO → USDC, ORCA → SOL),
  - swapolt eszközök visszaforgatása az eredeti pozícióba vagy egy magasabb hozamú pozícióba,
  - volatilis reward tokeneknél gyorsabb harvest-ütemterv az ár-kockázat csökkentésére,
  - több harvest batchelése egyetlen tranzakcióba, ahol lehetséges (compute budget engedve).
- **Mikor jó?** bármelyik portfólióban, amely több aktív DeFi pozíciót tart, amelyek reward tokeneket generálnak; különösen értékes sok kis pozíció kezelésénél, ahol a manuális claimálás nem praktikus.
- **Fő kockázat:** reward token árkiesése a felhalmozás és claim között; harvest tranzakció sikertelensége compute-ot éget; reward program változások (emissziós ráta változás, program véget ér); compounding olyan pozícióba, ami később értéket veszít.
- **Megjegyzés:** a 12-es stratégia (lending APY rotáció) a supply-oldali tőkét mozgatja protokollok között a legjobb APY-ra. Ez a stratégia nem mozgatja a tőkét a protokollok között — a meglévő pozíciókon felgyűlő reward tokenek begyűjtését, swapját és újrabefektetését optimalizálja. Más trigger (reward felhalmozódás vs. APY különbség), más akció (harvest+compound vs. withdraw+redeposit), más scope (összes DeFi pozíció vs. csak lending).

### 26) Smart money wallet tracker / copy-trade
- **Típus:** on-chain signal / copy-trading
- **Stack:** Helius DAS API / Geyser gRPC (tranzakció-stream) + Jupiter (végrehajtás) + lokális wallet-adatbázis
- **Alaplogika:** nem az árat figyeled elsődlegesen, hanem bizonyítottan profitábilis walletek on-chain aktivitását. Ha egy „smart money" wallet vásárol, te is vásárolsz — konfigurálható késleltetéssel, méretarányban és szűrőkkel. Az alapfeltevés: aki historikusan konzisztensen profitábilis volt on-chain, annak a jövőbeli döntései is informatív jelzések.
- **Mérhető inputok:** target wallet lista (manuálisan kurált vagy algoritmikusan szűrt), wallet historikus PnL (on-chain rekonstruált), wallet win-rate, átlagos holding idő, tranzakció méret, tranzakció típus (swap, LP, lend, stake), token kategória, wallet frissessége (mikor volt az utolsó aktív trade), a wallet portfólió-koncentrációja.
- **Algoritmusötlet:**
  - **Wallet discovery fázis (offline):** Solana tranzakció-historból visszakeresed azokat a walleteket, amelyek N hónap alatt pozitív realizált PnL-t értek el, legalább M trade-del, és amelyek nem bot-jellegű (pl. nem arb/liquidator). Scoring: PnL, Sharpe, win-rate, aktivitás konzisztenciája.
  - **Wallet monitoring (real-time):** Helius gRPC-n feliratkozás a célwalletekre (accountSubscribe); minden beérkező tranzakciót dekódolsz (Jupiter swap? LP add? Lending deposit?).
  - **Trade filter:** nem minden tranzakciót másolsz: csak swapokat, csak bizonyos méret felett, csak olyan tokenekre, amelyeknek van elégséges likviditás. Kizárod: NFT-ket, ismert scam-tokeneket, airdrop-claimeket.
  - **Delayed copy:** a trigger után `T` másodperc / blokk késleltetés, hogy a wallet saját trade-je settleljen és ne legyen frontrunning-vád. Jellemzően 2-10 blokk delay.
  - **Position sizing:** soha nem a wallet méretét másolod, hanem fix fraction vagy Kelly-criterion alapú. Egy wallet-trade = a saját tőkéd X%-a, de soha nem több, mint Y.
  - **Exit:** ha a target wallet zárja a pozíciót, te is zárod; vagy saját trailing-stop / max holding time limitet használsz, mert a wallet exit-jét nem mindig kapod el időben.
  - **Wallet rotation:** ha egy wallet 30 napon belül negatívba fordul, kiveszed a tracking listából; ha egy új wallet a discovery pipeline-ból kijön, hozzáadod.
- **Mikor jó?** olyan piacokon, ahol az információs aszimmetria nagy (kisebb tokenek, friss listelések); ha nem akarsz saját alpha-generáló modellt építeni, de van kapacitásod mások döntéseit szűrni és követni.
- **Fő kockázat:** a legtöbb „smart money" wallet edge-je nem konzisztens — a historikus PnL nem prediktív; a wallet-tulajdonos cserélődhet (eladott wallet); adversarial: ha egy wallet tudja, hogy követik, szándékosan rossz jelzéseket adhat (poisoning); latencia: mire te bemész, az ár már elmozdult; a copy-trade crowded trade-be fordul, ha sokan követik ugyanazt a walletet.
- **Megjegyzés:** a wallet discovery a neheze, nem a copy. Érdemes több forrást kombinálni: on-chain PnL rekonstrukció + ismert DeFi influencerek nyilvános walletjei + protokoll-team walletjei (de vigyázat: ezek nem mindig trade-elnek, hanem operációs tranzakciókat csinálnak).

### 27) New pool sniper / early LP grinder
- **Típus:** on-chain event-driven / high-risk momentum
- **Stack:** Raydium pool creation events + Meteora DLMM pool creation + Orca Whirlpools createPool + Jupiter (swap) + Jito bundles
- **Alaplogika:** az új pool létrehozásának pillanatában (on-chain event) minimális tőkével belépsz, mielőtt a tágabb piac reagálna. A logika a póker-analógiádra épül: egyetlen trade-en nem lehet sokat veszíteni (fix, kis méret), de ha sok ilyet játszol, a nyertesek várhatóan kompenzálják a veszteseket — feltéve, hogy van egy szisztematikus szűrőd, ami kiszűri a nyilvánvaló scam-poolokat és rugtokat.
- **Mérhető inputok:** pool creation tranzakció (program-specifikus: Raydium `initialize`, Meteora `createPool`, stb.), pool token pair (mi a base, mi a quote), kezdő likviditás (SOL / USDC mennyiség a poolban), token metadata (név, symbol, mint authority, freeze authority, supply), token holder eloszlás (top 10 wallet hányada), token kora (mikor mintelték), token forrásprogram (pump.fun migration, Raydium launchpad, stb.), korábbi pool-ok ugyanarra a tokenre.
- **Algoritmusötlet:**
  - **Event stream:** Geyser gRPC-n figyelés a DEX programok pool-creation instructionjeire. Raydium, Meteora, Orca mindegyiknek más a program ID-ja és instruction layout-ja.
  - **Instant filter (< 1 sec döntés):**
    - ❌ SKIP ha: freeze authority aktív (a token creator befagyaszthatja a számlát), mint authority nem revoked (korlátlan minting lehetséges), a teljes supply > 90%-a egyetlen walletben van, a pool kezdő likviditása < küszöb (pl. < 2 SOL).
    - ✅ ENTER ha: a fenti szűrők átmennek, és a pool quote-oldali likviditása > minimum, és a token holderei szétszórtak.
  - **Entry:** fix kis méretű vétel (pl. 0,05–0,2 SOL) Jito bundle-ként az alacsony latenciáért.
  - **Exit terv (szigorú):**
    - Take-profit: 2×, 3×, 5× szinteken lépcsőzött eladás (pl. 50% at 2×, 30% at 3×, 20% at 5×).
    - Stop-loss: ha az ár a belépés alá esik 50%-kal, teljes exit.
    - Time-stop: ha 30 perc után nincs 50%+ mozgás, exit (nem ragad be illiquid pozícióba).
    - Liquidity-stop: ha a pool likviditása drámaian csökken (LP removal = rug), azonnali exit.
  - **Bankroll management:** minden egyes trade = a teljes bankroll fix, kis százaléka (pl. 1–2%). 100 trade-ből 70 veszteséges lehet, de a 30 nyertes kompenzál. Kelly-criterion variáns alkalmazható a long-run optimalizálásra.
- **Mikor jó?** a Solana ekoszisztéma jelenlegi állapotában, ahol napi szinten több száz új pool jön létre; különösen pump.fun → Raydium migration időszakban, amikor az organikus érdeklődés robbanásszerű.
- **Fő kockázat:** nagyon magas bukási arány (a legtöbb új token értéktelen); rug pull (az LP-t eltávolítják); honeypot (venni lehet, eladni nem); MEV-verseny más sniperekkel; regulációs kockázat (egyes token-launchok securities lehetnek); a magas tranzakciós terhelés compute-ot éget a failed tx-eken.
- **A póker-analógia formalizálva:** ha a bankroll 10 SOL, és trade-enként 0,1 SOL-t kockáztatsz, 100 trade-et tudsz játszani. Ha a win-rate 25% és az átlagos winner 4× a bet, az EV = 100 × (0,25 × 0,3 − 0,75 × 0,1) = +0,75 SOL / 100 trade. A kulcs: a szűrő minősége (win-rate emelése) és az exit-disciplina (a vesztesek korlátozása).
- **Megjegyzés:** ez a legmagasabb kockázatú stratégia a listán, de kis tőkével és szigorú bankroll-menedzsmenttel a downside abszolút értékben korlátozott. A 30-as stratégia (pump.fun grinder) ennek egy specifikusabb változata.

### 28) Pool TVL / liquidity flow momentum
- **Típus:** on-chain flow signal / momentum
- **Stack:** Helius geyser / RPC + pool state monitoring + Pyth + Jupiter
- **Alaplogika:** nem az árat figyeled, hanem a tőkeáramlásokat: melyik poolba folyik be pénz, melyikből folyik ki. Ha egy pool TVL-je hirtelen nő (sok LP ad hozzá likviditást), az jelzés lehet arra, hogy informált szereplők pozícionálódnak. Ha a TVL csökken, az korai warning. A pénz útja gyakran megelőzi az ármozgást.
- **Mérhető inputok:** pool TVL (reserve-ok on-chain állapotából), TVL változás (Δ abszolút és %), TVL változás rátája (gyorsulás), LP add/remove tranzakciók száma és mérete, LP add/remove walletek profilja (smart money overlap?), pool fee revenue (van-e organikus kereskedési aktivitás?), a pool kora, a pool-pár típusa (stable/stable, major/stable, micro/SOL).
- **Algoritmusötlet:**
  - **Pool universum:** a top 200-500 pool TVL és napi volumene alapján. Kiszűröd a nagyon kis és a nagyon illiquid poolokat.
  - **TVL delta tracking:** minden ciklusban (pl. 5 perc): `tvl_delta = current_tvl − tvl_N_blocks_ago`. Normalizálás: `tvl_delta_pct = tvl_delta / tvl_N_blocks_ago`.
  - **Inflow signal:** ha `tvl_delta_pct > threshold` (pl. > 10% 1 órán belül) ÉS a beáramló LP-k között van smart money overlap (a 26-os stratégia wallet-listájával), LONG jelzés.
  - **Outflow signal:** ha `tvl_delta_pct < −threshold` ÉS a kiáramló LP-k nagymértékűek, WARNING / EXIT jelzés meglévő pozíciókra.
  - **Entry:** a token vétele Jupiter-on, ha az inflow signal aktív. Méret arányos a TVL-növekedés mértékével.
  - **Exit:** ha a TVL-delta visszafordul (az inflow megáll vagy outflow indul), exit. Vagy trailing-stop az ármozgáson.
  - **Cross-pool aggregáció:** ha egy token több poolján egyszerre indul TVL-növekedés, az erősebb jelzés, mint egyetlen pool.
- **Mikor jó?** korai felismerése annak, hogy egy token köré organikus érdeklődés épül; „follow the liquidity" logika, ami megelőzi az ármozgást.
- **Fő kockázat:** a TVL-növekedés lehet manipulált (valaki belövi, hogy jelzést generáljon, majd kiszáll = wash LP); a TVL-momentum nem mindig korrelál az ármomentummal; latencia: mire a jelzés megjelenik, az ár már mozdult; sok false positive.

### 29) Wallet-cluster / insider-flow detector
- **Típus:** on-chain graph analytics / signal extraction
- **Stack:** Helius geyser + gRPC tranzakció-stream + graph-adatbázis (Neo4j / igraph / networkx) + Jupiter
- **Alaplogika:** egyetlen wallet figyelése helyett (26-os stratégia) walletcsoportokat (klasztereket) azonosítasz, amelyek koordináltan mozognak. Ha 5-10 látszólag független wallet egyszerre veszi ugyanazt a tokent, az erősebb jelzés, mint egyetlen wallet. Ez az „insider flow detection" on-chain változata — a koordinált vásárlás gyakran megelőzi a publikus hírt vagy a listing-et.
- **Mérhető inputok:** tranzakciók idősora wallet-token páronként, wallet-wallet funding kapcsolatok (melyik wallet küldött SOL-t melyiknek — common funder), időbeli korreláció (hány wallet vett ugyanabból a tokenből T időablakon belül), wallet-overlap score (hány wallet van közösen jelen több tokenben), klaszter méret, klaszter historikus teljesítmény.
- **Algoritmusötlet:**
  - **Klaszter discovery (offline, periodikus):**
    - Solana tranzakció-streamből gráf építés: wallet → wallet transfer élek (SOL, USDC küldés), wallet → token swap élek.
    - Common funder detection: ha 10 wallet ugyanarról a „treasury" walletről kapta a funding-et, valószínűleg egy entitás.
    - Temporal clustering: ha N wallet ΔT időn belül (pl. 60 másodperc) ugyanazt a tokent veszi, klaszterbe sorolás.
    - Historikus klaszter-score: az adott klaszter korábbi koordinált vásárlásai hányszor voltak profitábilisak.
  - **Real-time detection:**
    - minden swap-tranzakciót dequeue-olsz,
    - ha egy token T időn belül > K egyedi wallettől kap buy tranzakciót, és ezek közül > M egy ismert klaszterből jön → ALERT.
    - `signal_strength = cluster_score × num_wallets × avg_trade_size / token_mcap`.
  - **Entry:** ha `signal_strength > threshold`, kis méretű vétel Jupiter-on. A méret arányos a signal erősségével, de soha nem több, mint a bankroll X%-a.
  - **Exit:** time-based (max holding 4-24 óra), price-based (trailing stop), vagy signal-based (a klaszter elkezd eladni).
- **Mikor jó?** insider/team-buyok felismerése listing/announcement előtt; koordinált „group buy" detektálása; a 26-os stratégia magasabb szintű változata, ahol nem egyedi walleteket, hanem hálózati mintákat figyelsz.
- **Fő kockázat:** hamis pozitívek (organikus, de véletlenül szinkronizált vásárlás); a klaszter-detekció számításigényes és késhet; adversarial environment (a klaszter tagjai szándékosan obfuszkálják a funding-gráfot mixer/bridge használatával); a jelzés gyorsan crowded-dé válhat.
- **Megjegyzés:** ez a legalapvetőbb on-chain „alfa-kinyerő" stratégia — nem az árat, nem a spreadet, nem a yield-et figyeled, hanem az emberi viselkedés on-chain lábnyomát. A 26-os stratégia (egyedi wallet tracking) ennek egyszerűsített változata; a 29-es a hálózati szintű kiterjesztés.

### 30) pump.fun / token-launch momentum grinder
- **Típus:** event-driven micro-speculation
- **Stack:** pump.fun API / websocket + Raydium migration event monitoring + Jupiter + Jito bundles
- **Alaplogika:** a pump.fun (vagy hasonló launchpad) platformon létrehozott tokenek életciklusát figyeled, és a legígéretesebb pillanatban — jellemzően a bonding curve completion → Raydium migration átmenetnél — lépsz be minimális tőkével. Ez a 27-es stratégia (new pool sniper) specifikus alváltozata, de más a trigger és más a szűrési logika: itt a pump.fun bonding curve dinamikáját is felhasználod.
- **Mérhető inputok:** pump.fun bonding curve állapot (hány % van feltöltve), bonding curve feltöltési sebessége (gyorsulás), unique buyer-ek száma, buyer-ek wallet-profilja (új wallet vs. régi, aktív wallet), token metadata (név, szimbólum, kép — létezik-e social presence), Raydium migration tranzakció (ez az „IPO pillanata"), migration utáni Raydium pool állapot (likviditás, ár).
- **Algoritmusötlet:**
  - **Phase 1 — Pump.fun figyelés:**
    - websocket-en figyelés az aktív bonding curve-ökre,
    - scoring: `curve_fill_rate × unique_buyers × avg_buy_size × social_signal_bonus`,
    - ha a score > threshold ÉS a curve > 80% filled, watchlistre kerül.
  - **Phase 2 — Migration snipe:**
    - ha a token átmigrál Raydiumra (bonding curve complete → pool creation), Jito bundle-ként azonnali kis vétel.
    - Entry méret: fix, kis összeg (0,05–0,1 SOL). Soha nem több.
  - **Phase 3 — Strict exit:**
    - lépcsőzött take-profit: 2×, 5×, 10× szinteken (ha a token „catches", a profit exponenciális).
    - Abszolút stop-loss: -60% → teljes exit. Nincs „hodl" mentalitás.
    - Time stop: max 2 óra holding → exit (az attention economy gyors, ha 2 óra alatt nem mozdult, nem fog).
    - LP removal detector: ha a Raydium pool LP-je csökken > 30%, azonnali exit (rug signal).
  - **Bankroll rendszer:**
    - napi budget: a teljes bankroll max 10%-a egy nap alatt.
    - per-trade limit: a bankroll 1-2%-a.
    - Ha a napi veszteség eléri a budget-et, aznap nem kereskedik tovább (tilt protection).
    - Napi statisztika: win-rate, avg winner / avg loser, EV tracking.
- **Mikor jó?** a jelenlegi Solana meta-ban, ahol napi szinten több ezer pump.fun token jön létre, és a piaci figyelem (attention) a legszűkösebb erőforrás. A bot előnye az emberrel szemben: szűrhet, gyorsabban reagálhat, és emotionálisan nem ragad be.
- **Fő kockázat:** a legtöbb pump.fun token 0-ra megy (a win-rate jellemzően 15-30%); rug pull és honeypot; MEV-verseny más sniperekkel; a regulációs kockázat valós (sok ilyen token securities); ha a pump.fun platformot exploitálják vagy lekapcsolják, a stratégia egy csapásra megszűnik.
- **A póker-analógia mélyebben:** ez nem cash game, hanem turbó sit-and-go. Minden token egy „verseny", ahol vagy korán kiütsz (TP), vagy korán kiesel (SL). A profi nem az egyedi kéz eredményét nézi, hanem az 500 kézre vetített EV-t. Ugyanez itt: 500 snipe-ból 150 nyertes, 350 vesztes — de a nyertesek átlagosan 3-5×-öt hoznak, a vesztesek átlagosan 0,5×-öt visznek el. Nettó: pozitív EV, de csak **extrém fegyelmezett exit-szabályokkal**.

---

## Ha priorizálnod kell

### A legkönnyebben automatizálható induló ötletek
1. **Időalapú DCA / value averaging**
2. **TWAP / VWAP execution**
3. **Trigger-lépcsőzés + OCO**
4. **Lending APY-rotáció**
5. **LST kosár-optimalizáló**
6. **Multi-asset threshold rebalancer**
7. **Vault reward harvesting + auto-compounding**

### Középhaladó, de reálisan botolható
1. **Spot-perp cash-and-carry**
2. **Funding-rate carry**
3. **Orca range LP**
4. **Meteora DLMM rotáció**
5. **Kamino Multiply Net APY alapú carry**
6. **Cross-protocol borrow-lend ráta-spread**
7. **Drift Insurance Fund yield-rotáció**

### Haladó / infraigényes
1. **Delta-neutral LP hedge**
2. **Drift maker bot**
3. **Jito restaking ladder**
4. **Liquidator / keeper bot**
5. **Cross-DEX atomi arbitrázs**
6. **Oracle-DEX áreltérés-arbitrázs**
7. **Phoenix CLOB market making**

### On-chain analytics / wallet & flow alapú
1. **Smart money wallet tracker** — közepes infra, a discovery a neheze
2. **Pool TVL / liquidity flow momentum** — közepes infra, sok false positive
3. **Wallet-cluster / insider-flow detector** — nehéz infra (gráf-analytics), de magas potenciális alpha

### Kis tőkés, magas frekvenciájú micro-speculation
1. **New pool sniper / early LP grinder** — magas kockázat, de fix kis tétek
2. **pump.fun / token-launch momentum grinder** — a legagresszívebb, de bankroll-menedzsmenttel kezelhető

---

## Közös technikai követelmények egy normális Solana-bothoz

- **Websocket + RPC fallback:** ne csak pollolj.
- **State freshness guard:** stale oracle / stale quote esetén ne küldj ordert.
- **Simulation-first pipeline:** küldés előtt mindig szimuláció.
- **Priority fee / tx-landing logika:** Solanán ez nem opcionális.
- **Idempotens order manager:** ne duplázd a végrehajtást reconnect után.
- **Health / LTV circuit breaker:** automatikus deleveraging és hard stop.
- **Max slippage és max price impact guard.**
- **Route allowlist / denylist:** bizonyos poolokat kizárhatsz.
- **Position sizing kernel:** egyetlen trade se tudja kinyírni a teljes stratégiát.
- **PnL attribution:** külön mérd a fee-t, fundinget, carry-t, IL-t, hedge costot.
- **Audit trail:** minden döntéshez legyen mentett input és kimenet.
- **Protocol diversification:** ne egyetlen LST-re / lending marketre építs mindent.

---

## Választási heurisztika — részletes

### Ha treasury-szerű, alacsony operációs igényű megoldást akarsz → 1, 2, 12, 16, 24, 25

Ezek a stratégiák minimális felügyeletet igényelnek, alacsony a komplexitásuk, és a cél nem az alpha-generálás, hanem a meglévő tőke hatékony kezelése. Jellemzőjük, hogy nincs szükség real-time piaci figyelésre vagy bonyolult hedge-pozíciókra — a bot ciklikusan (óránként, naponta, hetente) fut, és egyszerű szabályok alapján dönt.

- **1 (DCA / value averaging):** rendszeres vásárlás fix időközönként — a legegyszerűbb kiindulópont, zéró piaci időzítési döntés.
- **2 (TWAP / VWAP execution):** nagyobb összegű treasury-átforgatásnál vagy rebalance-nál csökkenti a price impactet — nem stratégia önmagában, hanem a többi stratégia végrehajtási rétege.
- **12 (Lending APY-rotáció):** a parkoló tőkét mindig a legjobban fizető lending protokollon tartja — egyszerű rangsorolás, ritka rebalance.
- **16 (LST kosár-optimalizáló):** ha SOL-t tartasz, az LST-kosár yield-optimalizált és diverzifikált módja a staking-nek — heti/kétheti ciklussal.
- **24 (Multi-asset rebalancer):** ha több eszközosztályban (SOL, BTC, ETH, stablecoinok) gondolkodsz, ez automatikusan korrigálja a drift-et egy célportfólió felé — „set and forget" jellegű.
- **25 (Vault reward harvesting):** ha már vannak DeFi pozícióid, ez összegyűjti és visszaforgatja a reward tokeneket — operációs teher nélkül maximalizálja a compound hatást.

**Jellemző felhasználó:** DAO treasury, hosszú távú holder, aki nem akar aktívan kereskedni, de a tőkéje ne álljon tétlenül.

---

### Ha market-neutral carry érdekel → 4, 5, 10, 15, 22

Ezek a stratégiák úgy termelnek hozamot, hogy a piaci irány-kitettséget (delta) minimalizálják vagy nullázzák. A profit nem az ármozgásból, hanem strukturális piaci torzításokból jön: basis, funding, ráta-különbség, fee income. A kockázat alacsonyabb, mint a direktionális pozícióknál, de a hedge-költség és a hedge tökéletlensége valós.

- **4 (Spot-perp cash-and-carry):** long spot + short perp = delta-semleges pozíció, a profit a basis és/vagy funding konvergenciájából jön. A legklasszikusabb carry trade.
- **5 (Funding-rate carry):** a fundinget kapó oldalt tartod, és spot-tal hedge-elsz. Agresszívebb, mint a cash-and-carry, mert a funding előjelváltás gyors lehet.
- **10 (Delta-neutral LP hedge):** LP pozíciót nyitsz (fee income), de a delta-kitettséget Drift perppel lefeded. A profitod = fee − IL − hedge cost. Akkor éri meg, ha a pool fee-je és incentive-je felülmúlja a hedge költségét.
- **15 (Native stake collateral carry):** natív stake account ellen kölcsönveszel SOL-t, a validator reward továbbra is jön — a carry = staking APY − borrow APY. Alacsony béta, de a spread szűk lehet.
- **22 (Cross-protocol borrow-lend spread):** egyidejűleg kölcsönveszel olcsón és kiadsz drágán — a spread a két lending protokoll közötti rátkülönbségből jön. Más mint az APY-rotáció, mert itt aktívan kölcsönveszel is, ami collateral-t köt le és liquidációs kockázatot hoz.

**Jellemző felhasználó:** aki stabil, nem-direktionális hozamot keres; aki nem akar az ármozgásra fogadni, de a tőkéjét dolgoztatni akarja.

---

### Ha LST-specialista akarsz lenni → 6, 14, 16, 17

A liquid staking tokenek (mSOL, JitoSOL, bSOL, INF stb.) a Solana DeFi egyik legfontosabb építőkövei. Ezek a stratégiák kifejezetten az LST-k árdinamikáját, yield-struktúráját és DeFi-kompozícióját aknázzák ki. Egymást kiegészítik: a 16-os az allokációt optimalizálja, a 6-os a rövid távú árazási hibákat kereskedi, a 14-es tőkeáttétellel növeli a carry-t, a 17-es pedig a Jito restaking rétegeit stackeli.

- **6 (LST/SOL diszkont-prémium mean reversion):** az LST fair value-ja és a DEX ára közötti eltérést keresed. Ha az mSOL 0,5%-kal olcsóbban forog, mint a belső értéke, megveszed és várod a konvergenciát. Relative-value trade.
- **14 (Leveraged LST carry):** Kamino Multiply-jal LST-kitettséget növelsz kölcsönvett SOL-lal. A carry = LST staking APY − borrow APY, tőkeáttétellel szorozva. Csak pozitív net APY-nál éri meg.
- **16 (LST kosár-optimalizáló):** több LST között súlyozol yield, likviditás, spread és DeFi-használhatóság alapján. Ez a „portfólió-szintű" LST stratégia — nem egy LST-re teszel, hanem diverzifikálsz és optimalizálsz.
- **17 (Jito restaking yield ladder):** a JitoSOL pozíció egy részét további restaking rétegekbe irányítod, ha a többlethozam kompenzálja a többletkockázatot. Ez a legagresszívebb yield-stacking az LST-k terén.

**Jellemző felhasználó:** aki a Solana staking-ökoszisztémát mélyen ismeri, és az LST-kben látja a legjobb risk/reward-ot; aki inkább SOL-denomináltan gondolkodik.

---

### Ha pure alpha / arbitrázs érdekel → 19, 20

Ezek a stratégiák árazási hibákat keresnek és aknáznak ki — az ideális esetben közel zéró piaci kockázattal. Az arbitrázs a legősibb kereskedési forma: ha ugyanaz az eszköz két helyen más áron forog, megveszed olcsón és eladod drágán. A kihívás az, hogy ezek az árazási hibák milliszekundumokig élnek, és sok versenytárs vadászik rájuk.

- **19 (Cross-DEX atomi arbitrázs):** különböző Solana DEX-ek (Raydium, Orca, Meteora, Phoenix) közötti árkülönbséget aknázod ki egyetlen atomi tranzakcióban. Jito bundle-lel küldöd, hogy frontrunning-védett legyen. A profit pillanatszerkezeti — a kockázat közel nulla (atomi), de a verseny brutális és Rust-szintű optimalizálást, gRPC stream-eket igényel.
- **20 (Oracle-DEX áreltérés-arbitrázs):** a Pyth orákulum árát hasonlítod a DEX pool-árakhoz. Ha a DEX-en szignifikánsan más az ár, mint amit a Pyth mond (a confidence intervallumon és fee-ken túl), a konvergenciára fogadsz. Nem feltétlenül atomi — lehet, hogy tartanod kell a pozíciót, amíg az ár visszatér. Ez a 6-os (LST mean reversion) általánosítása bármilyen Pyth-es eszközre.

**Jellemző felhasználó:** aki infra-szintű fejlesztői háttérrel rendelkezik (Rust, gRPC, alacsony latenciájú rendszerek); aki MEV-szintű versenyben tud gondolkodni; aki tudja, hogy a profit per trade kicsi, de a volumen kompenzál.

---

### Ha market making / microstructure alpha érdekel → 8, 9, 11, 18, 21

Ezek a stratégiák likviditást nyújtanak a piacnak, és a bid-ask spread-ből, a fee-kből és a mikrostrukturális előnyökből profitálnak. A market maker folyamatosan mindkét oldalon áraz (vételi és eladási ajánlatot tart fenn), és a kettő közötti különbségből él. A kockázat az, hogy informált kereskedők (toxic flow) rendszeresen a rossz oldalon töltenek.

- **8 (Orca concentrated LP):** szűk sávba koncentrált likviditás az Orca Whirlpools-on. Szabályalapú rebalance: ha az ár elhagyja a sáv 70-80%-át, újraközépre húzod; vol növekedésnél szélesítesz. A fee income vs. impermanent loss a kulcskérdés.
- **9 (Meteora DLMM bin rotáció):** a Meteora diszkrét price bin-jei között osztod szét a likviditást, a volatilitáshoz igazítva a binszélességet. Alacsony volnál koncentrált, magas volnál széles eloszlás. Hasonló a 8-ashoz, de más mechanika (bin vs. tick range).
- **11 (Drift JIT/maker bot):** a Drift hibrid AMM/CLOB rendszerében maker árajánlatokat tartasz fenn az oracle körül. A Drift JIT-mechanizmusa lehetővé teszi, hogy a taker order végrehajtása előtt likviditást adj — speciális, Drift-specifikus microstructure.
- **18 (Liquidator/keeper bot):** nem klasszikus MM, de microstructure alpha: egészségtelen accountokat likvidálsz profitért. A „kereslet" a rossz pozíciókból jön, a „kínálat" a te gyors végrehajtásod.
- **21 (Phoenix CLOB market making):** klasszikus order book market making a Phoenix on-chain CLOB-ján. Place/cancel/fill szemantika, pontosan úgy, mint egy CEX-en. Architekturálisan más mint a Drift (tiszta CLOB, nincs AMM, crank-free) — a fill-szemantika, a verseny és a quoting-mechanika alapvetően eltér.

**Jellemző felhasználó:** aki érti a piaci mikrostruktúrát (spread, adverse selection, inventory risk); aki sub-second reagálásra képes infrastruktúrát tud építeni; aki elfogadja, hogy a profit per trade kicsi, de konzisztens és volumen-arányos.

---

### Ha yield-optimalizáció érdekel → 12, 14, 23, 25

Ezek a stratégiák a DeFi protokollok által kínált hozamokat maximalizálják — nem aktív kereskedéssel, hanem a tőke allokációjának optimalizálásával. A közös szál: a hozam forrása mindig valamilyen protokoll-mechanizmus (lending APY, staking reward, insurance revenue, incentive token), és a bot feladata, hogy a tőkét mindig a legjobb risk-adjusted yield-re irányítsa.

- **12 (Lending APY-rotáció):** a szabad tőkét a legjobb supply APY-t kínáló lending protokollra mozgatod. Egyoldalú és egyszerű — csak a supply oldalt kezeled, nincs borrow, nincs hedge. A legjobb kiindulópont yield-optimalizációhoz.
- **14 (Leveraged LST carry):** az LST staking yield-et tőkeáttétellel növeled Kamino Multiply-jal. A nettó APY = (staking APY × leverage) − borrow APY. Erősebb hozam, de liquidációs kockázattal — csak pozitív net APY-nál nyit.
- **23 (Drift Insurance Fund yield-rotáció):** a Drift Insurance Fund vault-jai óránként fizetnek a protokoll-bevételéből. A bot a tőkét a legjobb yield/risk arányú vault-ba allokálja. Egyedülálló yield-forrás, amit más stratégia nem érint — de 13 napos cooldown-nal, ami erősen korlátozza a rotáció gyakoriságát.
- **25 (Vault reward harvesting):** a meglévő DeFi pozíciókon felgyűlő reward tokeneket (KMNO, ORCA, DRIFT stb.) optimális időzítéssel begyűjti, swappolja és visszaforgatja. Nem mozgatja a tőkét — a compound hatást maximalizálja a gas-költség figyelembevételével. A legkisebb kockázatú yield-optimalizáció, mert a meglévő pozíciókat nem változtatja meg.

**Jellemző felhasználó:** aki stabil, passzív hozamot keres; aki nem akar piaci irányra fogadni; aki inkább a DeFi protokollok mechanizmusait akarja kiaknázni, mint az ármozgást kereskedni.

---

### Ha on-chain analytics / wallet & flow alapú alpha érdekel → 26, 28, 29

Ezek a stratégiák nem az árat, nem a spreadet és nem a yield-et figyelik elsődlegesen, hanem **az emberi viselkedés on-chain lábnyomát**: ki mit vesz, hová áramlik a tőke, milyen wallet-csoportok mozognak koordináltan. Az inputjuk tranzakció-stream, wallet-gráf és TVL-delta — nem candlestick. Ez egy paradigmaváltás a többi stratégiához képest: a signal nem a piacból, hanem a piaci szereplőkből jön.

- **26 (Smart money wallet tracker):** egyedi, historikusan profitábilis walleteket követsz, és a tranzakcióikat szűrve, késleltetve másolod. Ez a legegyszerűbb on-chain analytics stratégia — „kövesse, aki tud" logika. A kihívás a wallet discovery: megtalálni azokat, akik tényleg konzisztensen profitábilisak, és nem botok, liquidatorok vagy wash-traderek.
- **28 (Pool TVL / liquidity flow momentum):** nem az árat, hanem a tőkeáramlásokat figyeled: melyik poolba folyik be pénz (inflow → bullish signal), melyikből folyik ki (outflow → bearish signal). A pénz útja megelőzi az árat — ha sok informált LP rakja be a tőkéjét, az ár általában követi. A 26-os (wallet tracking) kiegészítése: itt nem egyedi walleteket, hanem aggregált tőkemozgást nézel.
- **29 (Wallet-cluster / insider-flow detector):** a legkomplexebb: nem egyedi walleteket (26-os), nem aggregált TVL-t (28-as), hanem **hálózati mintákat** keresel. Ha 5-10 wallet koordináltan veszi ugyanazt a tokent, és ezek a walletek historikusan ugyanarról a „treasury"-ről kapták a funding-jüket, az erős jelzés. Gráf-adatbázist és temporal clusteringet igényel — magas infraigény, de a legmagasabb alpha-potenciál az on-chain analytics kategóriában.

**Jellemző felhasználó:** aki nem akar ármozgás-alapú döntéseket hozni, hanem az on-chain adatokban lát alpha-t; aki érti, hogy a Solana tranzakció-gráf egy óriási nyilvános adatbázis, amiből viselkedési minták kinyerhetők; aki inkább data engineer / data scientist gondolkodásmódú, mint kereskedő.

---

### Ha kis tőkés micro-speculation / „póker grinder" megközelítés érdekel → 27, 30

Ezek a stratégiák a Solana ökoszisztéma legdinamikusabb szegmensét célozzák: az új tokenek és poolok piacát. A kockázat egyénileg nagyon magas (a legtöbb token 0-ra megy), de a póker-analógiád kulcsa: **ha a tétméret fix és kicsi, a bankroll nagy a téthez képest, és a szűrőd pozitív expected value-t ad, a sorozat összesítve profitábilis** — még akkor is, ha az egyedi trade-ek 70-75%-a veszteséges.

- **27 (New pool sniper / early LP grinder):** bármilyen DEX-en (Raydium, Meteora, Orca) létrejövő új pool creation event-re reagálsz. Univerzálisabb, mint a 30-as: nem csak pump.fun tokenekre, hanem bármilyen újonnan létrehozott pool-ra figyel. A szűrő a tokenomics (freeze authority, mint authority, holder eloszlás) és a pool paraméterei (kezdő likviditás) alapján dönt. Fix kis tét, szigorú TP/SL, time-stop.
- **30 (pump.fun / token-launch momentum grinder):** a 27-es specifikus alváltozata, amely kifejezetten a pump.fun bonding curve → Raydium migration folyamatra épít. A pump.fun egyedülálló adatokat ad: a bonding curve feltöltési sebessége, az egyedi buyerek száma, a social jelenléte — ezek mind szűrőként használhatók. A migration pillanata a trigger, és a Raydium pool creation utáni első másodpercek a kritikusak.

**A „profi póker" keretrendszer formalizálva:**
- **Bankroll = a teljes elkülöníthető tőke** (pl. 10-50 SOL).
- **Bet size = a bankroll 1-2%-a** (pl. 0,1-0,5 SOL per trade).
- **Session limit = napi max drawdown** (pl. a bankroll 10%-a).
- **Win-rate (tipikusan) = 20-30%,** de a nyertesek 3-10×-öt hoznak.
- **Edge = a szűrő minősége × exit-fegyelem.** A szűrő emeli a win-rate-et, az exit-fegyelem csökkenti az avg loser méretét.
- **Variancia = magas,** de hosszú távon a nagy számok törvénye kiegyenlíti — pontosan úgy, ahogy 10 000 kéz pókerben a skill megjelenik.
- **Tilt protection:** ha a napi veszteséglimit elér, a bot leáll (nem az érzelmek döntenek).

**Jellemző felhasználó:** aki elfogadja, hogy az egyedi trade-ek többsége veszteséges, de az összesítés pozitív; aki érti a variancia-menedzsmentet; aki kis tőkével kísérletezik és hajlandó 500+ trade-et lefuttatni, mielőtt ítélkezik a stratégia működéséről.

---

## Források / hivatalos dokumentációk

### Jupiter
- Metis Swap API: https://dev.jup.ag/docs/swap/get-quote
- Recurring (DCA) API: https://dev.jup.ag/docs/recurring
- Trigger API: https://dev.jup.ag/docs/trigger

### Drift
- Developers: https://docs.drift.trade/developers
- Orders: https://docs.drift.trade/developers/drift-sdk/orders
- Funding rates: https://docs.drift.trade/protocol/trading/perpetuals-trading/funding-rates
- Program structure / trading automation: https://docs.drift.trade/developers/concepts/program-structure

### Orca
- Developer overview: https://docs.orca.so/developers/overview
- AI agents / Whirlpools automation: https://docs.orca.so/reference/ai-agents

### Meteora
- DLMM overview: https://docs.meteora.ag/overview/products/dlmm/what-is-dlmm

### Kamino
- Build on Kamino: https://kamino.com/docs/build
- Borrow/Lend: https://kamino.com/docs/products/borrow-lend
- Earn Vaults: https://kamino.com/docs/build/earn
- Multiply: https://kamino.com/docs/products/multiply
- Multiply how it works: https://kamino.com/docs/products/multiply/how-it-works

### marginfi
- Introduction: https://docs.marginfi.com/introduction
- e-mode: https://docs.marginfi.com/emode
- Staked Collateral: https://docs.marginfi.com/staked-collateral
- mrgnloop: https://docs.marginfi.com/mrgnloop

### Phoenix
- Phoenix SDK: https://github.com/Ellipsis-Labs/phoenix-sdk
- Phoenix V1 program: https://github.com/Ellipsis-Labs/phoenix-v1

### Pyth
- Pyth Solana Price Feeds: https://docs.pyth.network/price-feeds
- Pyth best practices: https://docs.pyth.network/price-feeds/best-practices

### Raydium
- Raydium CLMM: https://docs.raydium.io/raydium/for-liquidity-providers/pool-types/clmm-concentrated

### Helius (on-chain data / geyser)
- Helius overview: https://docs.helius.dev/
- Geyser (Enhanced WebSockets): https://docs.helius.dev/solana-data/geyser-enhanced-websockets
- DAS API (Digital Asset Standard): https://docs.helius.dev/solana-data/das-api
- Transaction parsing: https://docs.helius.dev/solana-data/transaction-types

### pump.fun
- pump.fun API / docs: https://docs.pump.fun/
- Raydium migration tracking: pool creation events a Raydium programon keresztül

### Marinade / Jito / Sanctum
- Marinade protocol overview: https://docs.marinade.finance/marinade-protocol/protocol-overview
- mSOL token docs: https://docs.marinade.finance/marinade-protocol/protocol-overview/marinade-liquid/msol-token
- Jito introduction: https://www.jito.network/docs/jitosol/introduction-to-jito/
- Jito (Re)staking overview: https://www.jito.network/docs/jitosol/user-guides/restaking/restaking-overview/
- Sanctum Infinity: https://learn.sanctum.so/docs/technical-documentation/infinity

---

## Záró megjegyzés

Ha ebből tényleges botot építesz, a legjobb gyakorlat az, hogy:
1. először csak **paper-trade / dry-run** mód legyen,
2. utána **kis méretű canary capital**,
3. és csak később jöjjön a teljes automatizálás.

A Solana execution gyors, de ettől még a protokoll-, likviditási- és parametrizációs kockázat nagyon is valós.
