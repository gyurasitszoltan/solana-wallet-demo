<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch } from 'vue'
import api from '../api/client'
import InfoTip from '../components/InfoTip.vue'

interface TokenMeta {
  address: string | null
  name: string | null
  symbol: string | null
  image_url: string | null
}

interface TxCounts {
  buys: number | null
  sells: number | null
  buyers: number | null
  sellers: number | null
}

interface NewPool {
  pool_address: string | null
  pool_name: string | null
  pool_created_at: string | null
  dex_name: string | null
  base_token: TokenMeta
  quote_token: TokenMeta
  base_token_price_usd: string | null
  fdv_usd: string | null
  market_cap_usd: string | null
  reserve_in_usd: string | null
  price_change_h1: string | null
  price_change_h24: string | null
  volume_h1_usd: string | null
  volume_h24_usd: string | null
  transactions_h1: TxCounts | null
}

interface NewToken {
  mint: string | null
  symbol: string | null
  decimals: number | null
  creator: string | null
  mint_authority: string | null
  freeze_authority: string | null
  program: string | null
  created_at: string | null
}

interface TokenReport {
  mint: string | null
  creator: string | null
  score: number | null
  score_normalised: number | null
  rugged: boolean | null
  risks: Array<{ name?: string; description?: string; level?: string; score?: number }>
  total_market_liquidity: number | null
  total_holders: number | null
  price: number | null
  deploy_platform: string | null
  mint_authority: string | null
  freeze_authority: string | null
}

const activeTab = ref<'new-pools' | 'new-tokens' | 'trending'>('new-pools')
const newPools = ref<NewPool[]>([])
const newTokens = ref<NewToken[]>([])
const trendingPools = ref<NewPool[]>([])
const loading = ref(true)
const error = ref('')
let interval: ReturnType<typeof setInterval>

// Token report modal
const reportVisible = ref(false)
const reportLoading = ref(false)
const reportData = ref<TokenReport | null>(null)
const reportMint = ref('')

const tabs = [
  { value: 'new-pools' as const, label: 'New Pools' },
  { value: 'new-tokens' as const, label: 'New Tokens' },
  { value: 'trending' as const, label: 'Trending' },
]

async function fetchData() {
  loading.value = true
  error.value = ''
  try {
    if (activeTab.value === 'new-pools') {
      const res = await api.get('/new-tokens/new-pools')
      newPools.value = res.data
    } else if (activeTab.value === 'new-tokens') {
      const res = await api.get('/new-tokens/new-tokens')
      newTokens.value = res.data
    } else {
      const res = await api.get('/new-tokens/trending-pools')
      trendingPools.value = res.data
    }
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } }; message?: string }
    error.value = err.response?.data?.detail || err.message || 'Failed to load'
  } finally {
    loading.value = false
  }
}

async function openReport(mint: string) {
  reportMint.value = mint
  reportVisible.value = true
  reportLoading.value = true
  reportData.value = null
  try {
    const res = await api.get(`/new-tokens/token-report/${mint}`)
    reportData.value = res.data
  } catch {
    reportData.value = null
  } finally {
    reportLoading.value = false
  }
}

function closeReport() {
  reportVisible.value = false
  reportData.value = null
}

watch(activeTab, () => fetchData())

onMounted(() => {
  fetchData()
  interval = setInterval(fetchData, 30000)
})

onUnmounted(() => clearInterval(interval))

function shortenAddr(addr: string | null): string {
  if (!addr) return '-'
  return addr.slice(0, 4) + '...' + addr.slice(-4)
}

function timeAgo(timestamp: string | null): string {
  if (!timestamp) return '-'
  const date = new Date(timestamp)
  const seconds = Math.floor((Date.now() - date.getTime()) / 1000)
  if (seconds < 0) return 'just now'
  if (seconds < 60) return `${seconds}s ago`
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`
  if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`
  return `${Math.floor(seconds / 86400)}d ago`
}

function formatUsd(value: string | number | null): string {
  if (value === null || value === undefined) return '-'
  const num = typeof value === 'string' ? parseFloat(value) : value
  if (isNaN(num)) return '-'
  if (num >= 1_000_000) return `$${(num / 1_000_000).toFixed(2)}M`
  if (num >= 1_000) return `$${(num / 1_000).toFixed(2)}K`
  if (num >= 1) return `$${num.toFixed(2)}`
  if (num > 0) return `$${num.toFixed(6)}`
  return '$0'
}

function formatPriceChange(val: string | null): { text: string; class: string } {
  if (!val) return { text: '-', class: 'text-gray-500' }
  const num = parseFloat(val)
  if (isNaN(num)) return { text: '-', class: 'text-gray-500' }
  const sign = num >= 0 ? '+' : ''
  return {
    text: `${sign}${num.toFixed(2)}%`,
    class: num >= 0 ? 'text-green-400' : 'text-red-400',
  }
}

function scoreColor(score: number | null): string {
  if (score === null) return 'text-gray-400'
  if (score >= 700) return 'text-green-400'
  if (score >= 400) return 'text-yellow-400'
  return 'text-red-400'
}

function riskLevelColor(level: string | undefined): string {
  if (!level) return 'text-gray-400'
  switch (level.toLowerCase()) {
    case 'good': return 'text-green-400'
    case 'warn': return 'text-yellow-400'
    case 'danger': return 'text-red-400'
    default: return 'text-gray-400'
  }
}

function openSolscan(addr: string | null) {
  if (addr) window.open(`https://solscan.io/token/${addr}`, '_blank')
}

function openGecko(poolAddr: string | null) {
  if (poolAddr) window.open(`https://www.geckoterminal.com/solana/pools/${poolAddr}`, '_blank')
}
</script>

<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-2xl font-bold text-white">New Tokens <InfoTip term="newTokens" /></h1>
      <div class="flex gap-1.5">
        <button
          v-for="tab in tabs"
          :key="tab.value"
          class="px-3 py-1.5 rounded-lg text-xs font-medium transition-colors"
          :class="activeTab === tab.value
            ? 'bg-purple-600 text-white'
            : 'bg-gray-800 text-gray-400 hover:text-white'"
          @click="activeTab = tab.value"
        >
          {{ tab.label }}
        </button>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="loading && newPools.length === 0 && newTokens.length === 0 && trendingPools.length === 0" class="space-y-2">
      <div v-for="i in 6" :key="i" class="bg-gray-900 border border-gray-800 rounded-xl p-4">
        <div class="h-4 w-full bg-gray-800 rounded animate-pulse" />
      </div>
    </div>

    <!-- Error -->
    <div v-else-if="error" class="bg-red-900/20 border border-red-800 rounded-xl p-5">
      <p class="text-red-400 text-sm">{{ error }}</p>
      <button class="text-red-300 text-xs mt-2 underline" @click="fetchData">Retry</button>
    </div>

    <!-- New Pools / Trending Pools table -->
    <div v-else-if="activeTab === 'new-pools' || activeTab === 'trending'" class="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead>
            <tr class="text-xs text-gray-500 uppercase border-b border-gray-800">
              <th class="px-4 py-3 text-left">Token <InfoTip term="token" /></th>
              <th class="px-4 py-3 text-left hidden md:table-cell">Pair <InfoTip term="pair" /></th>
              <th class="px-4 py-3 text-left hidden lg:table-cell">DEX <InfoTip term="dex" /></th>
              <th class="px-4 py-3 text-right">Price</th>
              <th class="px-4 py-3 text-right hidden md:table-cell">1h % <InfoTip term="priceChangeH1" /></th>
              <th class="px-4 py-3 text-right">Liquidity <InfoTip term="liquidity" /></th>
              <th class="px-4 py-3 text-right hidden md:table-cell">Vol 1h <InfoTip term="volumeH1" /></th>
              <th class="px-4 py-3 text-right hidden lg:table-cell">FDV <InfoTip term="fdv" /></th>
              <th class="px-4 py-3 text-right hidden lg:table-cell">Txns 1h <InfoTip term="txnsH1" /></th>
              <th class="px-4 py-3 text-right">Age <InfoTip term="age" /></th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="pool in (activeTab === 'new-pools' ? newPools : trendingPools)"
              :key="pool.pool_address"
              class="border-t border-gray-800/50 hover:bg-gray-800/30 cursor-pointer"
              @click="openGecko(pool.pool_address)"
            >
              <td class="px-4 py-3">
                <div class="flex items-center gap-2">
                  <img
                    v-if="pool.base_token.image_url"
                    :src="pool.base_token.image_url"
                    class="w-6 h-6 rounded-full"
                    :alt="pool.base_token.symbol || ''"
                    @error="($event.target as HTMLImageElement).style.display = 'none'"
                  />
                  <div>
                    <span class="text-white font-medium text-xs">{{ pool.base_token.symbol || '?' }}</span>
                    <p class="text-gray-500 text-[10px] truncate max-w-[120px]">{{ pool.base_token.name || '' }}</p>
                  </div>
                </div>
              </td>
              <td class="px-4 py-3 hidden md:table-cell text-gray-400 text-xs">
                {{ pool.base_token.symbol || '?' }} / {{ pool.quote_token.symbol || '?' }}
              </td>
              <td class="px-4 py-3 hidden lg:table-cell">
                <span class="text-xs text-gray-400 bg-gray-800 px-1.5 py-0.5 rounded">{{ pool.dex_name || '-' }}</span>
              </td>
              <td class="px-4 py-3 text-right font-mono text-white text-xs">
                {{ formatUsd(pool.base_token_price_usd) }}
              </td>
              <td class="px-4 py-3 text-right hidden md:table-cell text-xs font-mono" :class="formatPriceChange(pool.price_change_h1).class">
                {{ formatPriceChange(pool.price_change_h1).text }}
              </td>
              <td class="px-4 py-3 text-right font-mono text-xs text-gray-300">
                {{ formatUsd(pool.reserve_in_usd) }}
              </td>
              <td class="px-4 py-3 text-right hidden md:table-cell font-mono text-xs text-gray-400">
                {{ formatUsd(pool.volume_h1_usd) }}
              </td>
              <td class="px-4 py-3 text-right hidden lg:table-cell font-mono text-xs text-gray-400">
                {{ formatUsd(pool.fdv_usd) }}
              </td>
              <td class="px-4 py-3 text-right hidden lg:table-cell text-xs text-gray-400">
                <span v-if="pool.transactions_h1">
                  <span class="text-green-400">{{ pool.transactions_h1.buys || 0 }}</span>
                  /
                  <span class="text-red-400">{{ pool.transactions_h1.sells || 0 }}</span>
                </span>
                <span v-else>-</span>
              </td>
              <td class="px-4 py-3 text-right text-gray-500 text-xs">
                {{ timeAgo(pool.pool_created_at) }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="(activeTab === 'new-pools' ? newPools : trendingPools).length === 0" class="p-8 text-center text-gray-500 text-sm">
        No pools found
      </div>

      <div class="px-4 py-2 border-t border-gray-800 text-xs text-gray-600 flex items-center gap-2">
        <span class="inline-block w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse" />
        Auto-refreshing every 30s &middot; Source: GeckoTerminal <InfoTip term="geckoTerminal" />
      </div>
    </div>

    <!-- New Tokens table (RugCheck) -->
    <div v-else-if="activeTab === 'new-tokens'" class="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead>
            <tr class="text-xs text-gray-500 uppercase border-b border-gray-800">
              <th class="px-4 py-3 text-left">Symbol <InfoTip term="symbol" /></th>
              <th class="px-4 py-3 text-left">Mint Address <InfoTip term="mintAddress" /></th>
              <th class="px-4 py-3 text-left hidden md:table-cell">Creator <InfoTip term="creator" /></th>
              <th class="px-4 py-3 text-center hidden md:table-cell">Decimals <InfoTip term="decimals" /></th>
              <th class="px-4 py-3 text-center hidden lg:table-cell">Mint Auth <InfoTip term="mintAuthority" /></th>
              <th class="px-4 py-3 text-center hidden lg:table-cell">Freeze Auth <InfoTip term="freezeAuthority" /></th>
              <th class="px-4 py-3 text-right">Created</th>
              <th class="px-4 py-3 text-center">Report <InfoTip term="tokenReport" /></th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="token in newTokens"
              :key="token.mint"
              class="border-t border-gray-800/50 hover:bg-gray-800/30"
            >
              <td class="px-4 py-3">
                <span class="text-white font-medium text-xs">{{ token.symbol || '?' }}</span>
              </td>
              <td class="px-4 py-3">
                <button
                  v-if="token.mint"
                  class="font-mono text-xs text-purple-400 hover:text-purple-300 transition-colors"
                  @click="openSolscan(token.mint)"
                >
                  {{ shortenAddr(token.mint) }}
                </button>
              </td>
              <td class="px-4 py-3 hidden md:table-cell">
                <button
                  v-if="token.creator"
                  class="font-mono text-xs text-gray-400 hover:text-purple-400 transition-colors"
                  @click="openSolscan(token.creator)"
                >
                  {{ shortenAddr(token.creator) }}
                </button>
                <span v-else class="text-gray-600">-</span>
              </td>
              <td class="px-4 py-3 text-center hidden md:table-cell text-gray-400 text-xs">
                {{ token.decimals ?? '-' }}
              </td>
              <td class="px-4 py-3 text-center hidden lg:table-cell">
                <span
                  class="inline-block w-2 h-2 rounded-full"
                  :class="token.mint_authority ? 'bg-yellow-500' : 'bg-green-500'"
                  :title="token.mint_authority ? 'Mint authority exists - can mint more' : 'No mint authority - supply fixed'"
                />
              </td>
              <td class="px-4 py-3 text-center hidden lg:table-cell">
                <span
                  class="inline-block w-2 h-2 rounded-full"
                  :class="token.freeze_authority ? 'bg-red-500' : 'bg-green-500'"
                  :title="token.freeze_authority ? 'Freeze authority exists - can freeze accounts' : 'No freeze authority'"
                />
              </td>
              <td class="px-4 py-3 text-right text-gray-500 text-xs">
                {{ timeAgo(token.created_at) }}
              </td>
              <td class="px-4 py-3 text-center">
                <button
                  v-if="token.mint"
                  class="px-2 py-1 text-[10px] bg-gray-800 text-gray-300 rounded hover:bg-gray-700 transition-colors"
                  @click="openReport(token.mint)"
                >
                  Check
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="newTokens.length === 0" class="p-8 text-center text-gray-500 text-sm">
        No new tokens found
      </div>

      <div class="px-4 py-2 border-t border-gray-800 text-xs text-gray-600 flex items-center gap-2">
        <span class="inline-block w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse" />
        Auto-refreshing every 30s &middot; Source: RugCheck <InfoTip term="rugCheck" />
      </div>
    </div>

    <!-- Token Report Modal -->
    <div v-if="reportVisible" class="fixed inset-0 z-50 flex items-center justify-center bg-black/60" @click.self="closeReport">
      <div class="bg-gray-900 border border-gray-800 rounded-2xl w-full max-w-lg mx-4 max-h-[80vh] overflow-y-auto">
        <div class="flex items-center justify-between p-4 border-b border-gray-800">
          <h2 class="text-white font-semibold text-sm">Token Report <InfoTip term="tokenReport" /></h2>
          <button class="text-gray-500 hover:text-white text-lg" @click="closeReport">&times;</button>
        </div>

        <div v-if="reportLoading" class="p-8 text-center">
          <div class="h-4 w-32 mx-auto bg-gray-800 rounded animate-pulse" />
        </div>

        <div v-else-if="!reportData" class="p-8 text-center text-gray-500 text-sm">
          Report not available for this token
        </div>

        <div v-else class="p-4 space-y-4">
          <!-- Score -->
          <div class="flex items-center gap-4">
            <div>
              <p class="text-xs text-gray-500">Risk Score <InfoTip term="riskScore" /></p>
              <p class="text-2xl font-bold" :class="scoreColor(reportData.score)">
                {{ reportData.score ?? '-' }}
              </p>
            </div>
            <div v-if="reportData.rugged" class="px-3 py-1 bg-red-900/40 border border-red-700 rounded-lg">
              <span class="text-red-400 text-xs font-bold uppercase">Rugged <InfoTip term="rugged" /></span>
            </div>
            <div v-if="reportData.deploy_platform" class="px-2 py-1 bg-gray-800 rounded text-xs text-gray-400">
              {{ reportData.deploy_platform }}
            </div>
          </div>

          <!-- Key Stats -->
          <div class="grid grid-cols-3 gap-3">
            <div class="bg-gray-800/50 rounded-lg p-3">
              <p class="text-[10px] text-gray-500 uppercase">Liquidity <InfoTip term="liquidity" /></p>
              <p class="text-white text-sm font-mono">{{ formatUsd(reportData.total_market_liquidity) }}</p>
            </div>
            <div class="bg-gray-800/50 rounded-lg p-3">
              <p class="text-[10px] text-gray-500 uppercase">Holders <InfoTip term="holders" /></p>
              <p class="text-white text-sm font-mono">{{ reportData.total_holders?.toLocaleString() ?? '-' }}</p>
            </div>
            <div class="bg-gray-800/50 rounded-lg p-3">
              <p class="text-[10px] text-gray-500 uppercase">Price</p>
              <p class="text-white text-sm font-mono">{{ formatUsd(reportData.price) }}</p>
            </div>
          </div>

          <!-- Authorities -->
          <div class="grid grid-cols-2 gap-3">
            <div class="bg-gray-800/50 rounded-lg p-3">
              <p class="text-[10px] text-gray-500 uppercase">Mint Authority <InfoTip term="mintAuthority" /></p>
              <p class="text-xs font-mono" :class="reportData.mint_authority ? 'text-yellow-400' : 'text-green-400'">
                {{ reportData.mint_authority ? shortenAddr(reportData.mint_authority) : 'Revoked' }}
              </p>
            </div>
            <div class="bg-gray-800/50 rounded-lg p-3">
              <p class="text-[10px] text-gray-500 uppercase">Freeze Authority <InfoTip term="freezeAuthority" /></p>
              <p class="text-xs font-mono" :class="reportData.freeze_authority ? 'text-red-400' : 'text-green-400'">
                {{ reportData.freeze_authority ? shortenAddr(reportData.freeze_authority) : 'None' }}
              </p>
            </div>
          </div>

          <!-- Risks -->
          <div v-if="reportData.risks.length > 0">
            <p class="text-xs text-gray-500 uppercase mb-2">Risks <InfoTip term="risks" /></p>
            <div class="space-y-1.5">
              <div
                v-for="(risk, i) in reportData.risks"
                :key="i"
                class="flex items-start gap-2 bg-gray-800/30 rounded-lg px-3 py-2"
              >
                <span class="text-xs font-medium mt-0.5" :class="riskLevelColor(risk.level)">
                  {{ risk.level || '?' }}
                </span>
                <div>
                  <p class="text-xs text-white">{{ risk.name }}</p>
                  <p v-if="risk.description" class="text-[10px] text-gray-500">{{ risk.description }}</p>
                </div>
              </div>
            </div>
          </div>

          <!-- Creator -->
          <div v-if="reportData.creator">
            <p class="text-[10px] text-gray-500 uppercase">Creator</p>
            <button
              class="font-mono text-xs text-purple-400 hover:text-purple-300"
              @click="openSolscan(reportData.creator)"
            >
              {{ reportData.creator }}
            </button>
          </div>

          <!-- Mint address -->
          <div>
            <button
              class="w-full mt-2 px-4 py-2 bg-purple-600 hover:bg-purple-500 text-white text-xs rounded-lg transition-colors"
              @click="openSolscan(reportData.mint)"
            >
              View on Solscan
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
