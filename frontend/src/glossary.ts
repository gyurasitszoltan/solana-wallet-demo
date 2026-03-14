/**
 * Solana ökoszisztéma fogalomtár - magyar nyelvű magyarázatok.
 * Az InfoTip komponens innen veszi a tooltip szövegeket.
 */
export const glossary: Record<string, string> = {
  // ── Blockchain alapok ──────────────────────────────────────
  sol: 'SOL a Solana blokklánc natív kriptovalutája. Tranzakciós díjak fizetésére, staking-re és a hálózat biztosítására szolgál.',
  solPrice: 'A SOL token aktuális piaci ára amerikai dollárban (USD), külső árfolyam API-ból lekérdezve.',
  tps: 'Transactions Per Second – a hálózat által másodpercenként feldolgozott tranzakciók száma. A Solana egyik legfontosabb teljesítménymutatója.',
  nonVoteTps: 'A vote (szavazási) tranzakciók nélküli TPS. A valós felhasználói aktivitást jobban tükrözi, mivel a validátor szavazatok nem számítanak bele.',
  slot: 'A Solana időegysége. Minden slot ~400ms, és egy validátor egy blokkot készíthet benne. A slot szám folyamatosan nő.',
  currentSlot: 'Az aktuálisan feldolgozás alatt álló slot száma a Solana hálózaton.',
  epoch: 'Egy nagyobb időszak a Solana-n, ~2-3 nap (~432,000 slot). Minden epoch végén újraosztják a stake jutalmakat és frissül a validátor készlet.',
  epochProgress: 'Az aktuális epoch-on belüli előrehaladás százalékban. 100%-nál új epoch kezdődik.',
  block: 'Tranzakciók egy csoportja, amit egy validátor állít össze és ad hozzá a blokklánchoz egy adott slot-ban.',
  signature: 'A tranzakció egyedi azonosítója (hash). Minden Solana tranzakciónak van egy 88 karakter hosszú, base58 kódolt aláírása.',
  fee: 'Tranzakciós díj lamport-ban (1 SOL = 1 milliárd lamport). A Solana díjai jellemzően nagyon alacsonyak (~0.000005 SOL).',
  lamport: 'A SOL legkisebb egysége, mint a bitcoin-nál a satoshi. 1 SOL = 1,000,000,000 lamport.',

  // ── Validátorok ────────────────────────────────────────────
  validator: 'Olyan szerver (node), amely tranzakciókat érvényesít és blokkokat állít elő a Solana hálózaton. A validátorok stake-elt SOL-lal biztosítják a hálózatot.',
  validators: 'A Solana hálózaton aktívan működő validátor csomópontok összesítése.',
  activeValidators: 'Jelenleg aktívan blokkoló és szavazó validátorok száma.',
  delinquent: 'Olyan validátor, amely nem szavaz vagy nem termel blokkokat. Ez hálózati problémát, karbantartást vagy rossz konfigurációt jelezhet.',
  stake: 'A validátorra delegált SOL mennyisége. Minél több stake-je van, annál gyakrabban kaphat lehetőséget blokk készítésre.',
  totalStake: 'Az összes validátorra delegált SOL teljes mennyisége a hálózaton.',
  commission: 'A validátor által felszámított jutalék százaléka. A staking jutalmakból ennyi részt tart meg a validátor, a maradékot a delegálók kapják.',
  voteKey: 'A validátor szavazási kulcsa (publikus cím), amivel a konszenzus szavazásokban részt vesz.',

  // ── Wallet / Account ───────────────────────────────────────
  wallet: 'Egy kriptovaluta tárca, ami publikus-privát kulcspárból áll. A publikus cím (32-44 karakter) használható egyenlegek és tranzakciók lekérdezésére.',
  walletExplorer: 'Bármely Solana wallet publikus címének keresése és adatainak megtekintése: egyenleg, tokenek, tranzakciók.',
  walletAddress: 'A wallet publikus kulcsa base58 formátumban. Ez az a cím, amire SOL-t vagy tokeneket lehet küldeni.',
  solBalance: 'A wallet-ben lévő SOL (natív token) egyenlege. Ez szolgál tranzakciós díjak fizetésére is.',
  tokenHoldings: 'A wallet-hez tartozó összes SPL token és azok egyenlegei.',
  tokenAccount: 'Solana-n minden token típushoz külön „token account" tartozik egy wallet-en belül. Ez tárolja az adott token egyenlegét.',

  // ── Tokenek ────────────────────────────────────────────────
  splToken: 'Solana Program Library (SPL) token – a Solana blokkláncon létrehozott egyedi token (hasonló az Ethereum ERC-20 szabványához).',
  token: 'Egy digitális eszköz a Solana blokkláncon. Lehet fizetőeszköz, governance token, meme coin, stb.',
  mintAddress: 'A token egyedi azonosítója a Solana-n (mint address). Ez a publikus cím azonosítja magát a token típust.',
  symbol: 'A token rövid azonosítója, pl. SOL, USDC, BONK. Általában 3-5 betű.',
  decimals: 'Hány tizedesjegyre osztható a token. Pl. SOL = 9 decimális, USDC = 6. Ez határozza meg a legkisebb egységet.',
  tokenBalance: 'Az adott token egyenlege a vizsgált wallet-ben.',
  tokenSupply: 'A token teljes kibocsátott mennyisége a blokkláncon.',
  creator: 'A token létrehozójának wallet címe. Hasznos a token eredetének ellenőrzéséhez.',
  mintAuthority: 'Annak a címnek a jogosultsága, amely új tokeneket hozhat létre (mint-elhet). Ha nincs ilyen, a token kínálata végleges.',
  freezeAuthority: 'Annak a címnek a jogosultsága, amely befagyaszthatja egy felhasználó token számláját. Kockázati tényező, ha létezik.',

  // ── Tranzakciók ────────────────────────────────────────────
  transaction: 'Egy művelet a blokkláncon: SOL küldés, token csere, smart contract hívás, stb. Minden tranzakciónak van aláírása, státusza és díja.',
  txType: 'A tranzakció típusa: SOL átutalás, token átutalás, swap (csere), vagy egyéb.',
  transfer: 'SOL átutalás egyik wallet-ből a másikba a System Program-on keresztül.',
  tokenTransfer: 'SPL token átutalás két wallet között a Token Program-on keresztül.',
  swap: 'Token csere (swap) – egy token típus cseréje egy másikra DEX-en (decentralizált tőzsdén) keresztül.',
  from: 'A tranzakció küldőjének wallet címe (feladó).',
  to: 'A tranzakció címzettjének wallet címe (kedvezményezett).',
  status: 'A tranzakció eredménye: sikeres (zöld) vagy sikertelen (piros). Sikertelen tranzakció is fizet díjat.',
  time: 'A tranzakció megerősítésének időpontja a blokkláncon.',
  amount: 'Az átutalt vagy cserélt mennyiség (SOL-ban vagy tokenben).',
  program: 'A tranzakciót végrehajtó Solana program (smart contract). Pl. System Program, Token Program, Jupiter v6.',

  // ── DeFi fogalmak ──────────────────────────────────────────
  defi: 'Decentralized Finance – decentralizált pénzügyi szolgáltatások a blokkláncon, közvetítők (bankok) nélkül. Ide tartoznak a DEX-ek, hitelezés, staking.',
  dex: 'Decentralized Exchange – decentralizált tőzsde, ahol közvetlenül cserélhetsz tokeneket más felhasználókkal, központi közvetítő nélkül.',
  amm: 'Automated Market Maker – automatikus árjegyző algoritmus, ami likviditási pool-ok segítségével határozza meg a tokenek árát.',
  liquidity: 'Likviditás – a pool-ban rendelkezésre álló tokenek értéke USD-ben. Magasabb likviditás = kisebb ár csúszás (slippage) a cserénél.',
  tvl: 'Total Value Locked – az adott protokollban vagy pool-ban zárolt összes eszköz értéke USD-ben. A DeFi protokollok méretének fő mérőszáma.',
  apr: 'Annual Percentage Rate – éves százalékos hozam. Megmutatja, mennyit kereshetsz évesítve, ha likviditást biztosítasz egy pool-ban.',
  pool: 'Likviditási pool – két token párból álló készlet, amiből a DEX a cseréket hajtja végre. A likviditás szolgáltatók (LP-k) töltik fel.',
  pair: 'Token pár – két token, amelyek egy likviditási pool-t alkotnak, pl. SOL/USDC.',
  volume: 'Kereskedési forgalom – az adott időszakban cserélt tokenek összértéke USD-ben.',
  volume24h: '24 órás kereskedési forgalom USD-ben. A pool vagy token népszerűségét és aktivitását mutatja.',
  volumeH1: 'Az elmúlt 1 órában lebonyolított kereskedési forgalom USD-ben.',
  priceImpact: 'Ár hatás – mennyivel változtatja meg a te cseréd a token árát a pool-ban. Nagy csere vagy alacsony likviditás esetén magasabb.',
  slippage: 'Csúszás – a várható és a tényleges csereár közötti különbség. A maximális elfogadható slippage-t előre beállíthatod.',
  route: 'A swap útvonala: mely DEX-eken és pool-okon keresztül történik a csere. A Jupiter aggregátor a legjobb árat keresi több DEX-en.',
  swapQuote: 'Csere árajánlat – mennyi tokent kapnál egy adott mennyiségű másik tokenért a jelenlegi piaci áron.',
  swapCalculator: 'Swap kalkulátor – szimulálja a token cserét a Jupiter DEX aggregátor árfolyamain. Csak olvasás, nem küld tranzakciót.',
  fdv: 'Fully Diluted Valuation – a token teljes hígított piaci értéke, ha az összes kibocsátható token forgalomban lenne.',
  marketCap: 'Piaci kapitalizáció – a forgalomban lévő tokenek összértéke (ár × cirkuláló mennyiség).',
  rate: 'Csereárfolyam – hány egység cél tokent kapsz egy egység forrás tokenért.',
  poolFee: 'A pool kereskedési díja minden csere után. Ez a díj a likviditás szolgáltatóknak (LP-knek) jut jutalmul.',

  // ── Biztonság / kockázat ───────────────────────────────────
  riskScore: 'RugCheck kockázati pontszám. Magasabb = biztonságosabb. Vizsgálja a token szerződést, tulajdonosi jogokat, likviditást és egyéb kockázati tényezőket.',
  rugged: 'Rug pull – a token készítője elmenekült a likviditással vagy a projekt megszűnt. Ez a jelzés azt jelenti, hogy a tokent „kihúzták" a befektetők alól.',
  risks: 'Azonosított kockázati tényezők a token smart contract-jában és piaci helyzetében. Pl. mint authority létezik, alacsony likviditás, kevés holder.',
  holders: 'A tokent birtokló egyedi wallet-ek száma. Több holder általában egészségesebb token eloszlást jelent.',
  topHolders: 'A legnagyobb token egyenleggel rendelkező wallet címek. Ha kevés cím tartja a tokenek nagy részét, az koncentrációs kockázat.',

  // ── Specifikus projektek ───────────────────────────────────
  jupiter: 'Jupiter – a Solana legnagyobb DEX aggregátora. Több DEX-en keresi a legjobb csere árat, így a felhasználó a legkedvezőbb árfolyamot kapja.',
  raydium: 'Raydium – népszerű AMM (automatikus árjegyző) és DEX a Solana-n. Likviditási pool-okat üzemeltet és farming lehetőségeket kínál.',
  orca: 'Orca – felhasználóbarát DEX a Solana-n. A Whirlpool funkciójával koncentrált likviditást biztosít.',
  solscan: 'Solscan – a Solana blokklánc böngészője (block explorer). Tranzakciók, wallet-ek, tokenek és programok részletes megtekintésére szolgál.',
  geckoTerminal: 'GeckoTerminal (CoinGecko) – ingyenes DeFi analitikai platform, ami valós idejű pool és token adatokat biztosít több blokkláncon.',
  rugCheck: 'RugCheck – ingyenes eszköz Solana tokenek biztonsági elemzésére. Ellenőrzi a smart contract kockázatokat, mint/freeze authority-t, holder eloszlást.',
  msol: 'mSOL (Marinade SOL) – a Marinade Finance liquid staking tokenje. SOL-t stake-elsz és mSOL-t kapsz cserébe, ami továbbra is használható DeFi-ben.',

  // ── New Tokens nézet specifikus ────────────────────────────
  newPools: 'Újonnan létrehozott likviditási pool-ok a Solana-n. Ezek frissen listázott token párok, ahol a kereskedés nemrég indult el.',
  newTokens: 'A Solana blokkláncon legutóbb létrehozott tokenek listája. Az új tokenek kockázatosabbak lehetnek.',
  trending: 'Népszerű, felkapott pool-ok a Solana-n, amelyeknél a kereskedési aktivitás kiemelkedő az utóbbi időben.',
  age: 'A pool vagy token létrehozása óta eltelt idő.',
  txnsH1: 'Tranzakciók száma az elmúlt 1 órában, vételi (buys) és eladási (sells) bontásban.',
  buySell: 'Vételi és eladási tranzakciók száma. Zöld = vásárlások, piros = eladások.',
  priceChangeH1: 'A token árának százalékos változása az elmúlt 1 órában.',
  deployPlatform: 'A platform, ahol a token létrehozásra került (pl. pump.fun, Raydium, stb.).',
  tokenReport: 'A token biztonsági és kockázati elemzése a RugCheck szolgáltatástól.',
}
