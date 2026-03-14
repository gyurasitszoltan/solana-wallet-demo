<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api/client'
import InfoTip from '../components/InfoTip.vue'
import StatCard from '../components/StatCard.vue'
import WalletSearch from '../components/WalletSearch.vue'

const router = useRouter()

const stats = ref<any>(null)
const tokenList = ref<any[]>([])
const pools = ref<any[]>([])
let interval: ReturnType<typeof setInterval>

async function fetchData() {
  try {
    const [statsRes, tokRes, poolRes] = await Promise.all([
      api.get('/network/stats'),
      api.get('/tokens/list'),
      api.get('/defi/pools', { params: { limit: 3, sort: 'liquidity' } }),
    ])
    stats.value = statsRes.data
    tokenList.value = tokRes.data
    pools.value = poolRes.data
  } catch { /* silent */ }
}

onMounted(() => {
  fetchData()
  interval = setInterval(fetchData, 15000)
})

onUnmounted(() => clearInterval(interval))

function formatPrice(price: number | null): string {
  if (price === null || price === undefined) return '-'
  if (price < 0.01) return `$${price.toFixed(6)}`
  if (price < 1) return `$${price.toFixed(4)}`
  return `$${price.toFixed(2)}`
}

function formatUsd(value: number): string {
  if (value >= 1_000_000_000) return `$${(value / 1_000_000_000).toFixed(1)}B`
  if (value >= 1_000_000) return `$${(value / 1_000_000).toFixed(1)}M`
  if (value >= 1_000) return `$${(value / 1_000).toFixed(1)}K`
  return `$${value.toFixed(2)}`
}
</script>

<template>
  <div>
    <h1 class="text-2xl font-bold text-white mb-6">Dashboard</h1>

    <!-- Network summary -->
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
      <StatCard
        :value="stats?.sol_price_usd ? `$${stats.sol_price_usd.toFixed(2)}` : null"
      >
        <template #label>SOL Price <InfoTip term="solPrice" /></template>
      </StatCard>
      <StatCard :value="stats?.tps?.toFixed(0) ?? null">
        <template #label>TPS <InfoTip term="tps" /></template>
      </StatCard>
      <StatCard :value="stats?.epoch?.epoch ?? null">
        <template #label>Epoch <InfoTip term="epoch" /></template>
      </StatCard>
      <StatCard
        :value="stats?.active_validators?.toLocaleString() ?? null"
        color="text-purple-400"
      >
        <template #label>Validators <InfoTip term="validators" /></template>
      </StatCard>
    </div>

    <!-- Wallet search -->
    <div class="bg-gray-900 border border-gray-800 rounded-xl p-5 mb-8">
      <h2 class="text-sm font-semibold text-gray-300 mb-3">Wallet Explorer <InfoTip term="walletExplorer" /></h2>
      <WalletSearch />
    </div>

    <!-- Token prices -->
    <div class="mb-8">
      <h2 class="text-sm font-semibold text-gray-300 mb-3">Top Tokens <InfoTip term="splToken" /></h2>
      <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-3">
        <div
          v-for="token in tokenList"
          :key="token.mint"
          class="bg-gray-900 border border-gray-800 rounded-xl p-4 hover:border-gray-700 transition-colors cursor-pointer"
          @click="router.push(`/defi`)"
        >
          <div class="flex items-center gap-2 mb-2">
            <img
              v-if="token.logo_uri"
              :src="token.logo_uri"
              class="w-5 h-5 rounded-full"
              :alt="token.symbol"
              @error="($event.target as HTMLImageElement).style.display = 'none'"
            />
            <span class="font-medium text-white text-sm">{{ token.symbol }}</span>
            <span class="text-xs text-gray-500">{{ token.name }}</span>
          </div>
          <p class="text-lg font-mono text-white">{{ formatPrice(token.price_usd) }}</p>
        </div>
      </div>
    </div>

    <!-- Top pools -->
    <div v-if="pools.length">
      <h2 class="text-sm font-semibold text-gray-300 mb-3">Top Pools by TVL <InfoTip term="tvl" /></h2>
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
        <div
          v-for="pool in pools"
          :key="pool.pool_id"
          class="bg-gray-900 border border-gray-800 rounded-xl p-4"
        >
          <p class="font-medium text-white text-sm mb-1">
            {{ pool.token_a_symbol }}/{{ pool.token_b_symbol }}
          </p>
          <p class="text-xs text-gray-500">TVL <InfoTip term="tvl" /> {{ formatUsd(pool.tvl_usd) }}</p>
          <p v-if="pool.apr_24h" class="text-xs text-green-400">APR <InfoTip term="apr" /> {{ pool.apr_24h.toFixed(1) }}%</p>
        </div>
      </div>
    </div>
  </div>
</template>
