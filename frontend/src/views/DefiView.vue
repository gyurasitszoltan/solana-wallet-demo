<script setup lang="ts">
import { onMounted, ref } from 'vue'
import api from '../api/client'
import InfoTip from '../components/InfoTip.vue'
import PoolTable from '../components/PoolTable.vue'
import SwapQuote from '../components/SwapQuote.vue'

const tokens = ref<any[]>([])
const pools = ref<any[]>([])

onMounted(async () => {
  try {
    const [tokRes, poolRes] = await Promise.all([
      api.get('/defi/jupiter/tokens'),
      api.get('/defi/pools', { params: { limit: 10, sort: 'liquidity' } }),
    ])
    tokens.value = tokRes.data
    pools.value = poolRes.data
  } catch { /* handled by empty state */ }
})
</script>

<template>
  <div>
    <h1 class="text-2xl font-bold text-white mb-6">DeFi <InfoTip term="defi" /></h1>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
      <SwapQuote :tokens="tokens" />
      <div class="bg-gray-900 border border-gray-800 rounded-xl p-5">
        <h3 class="text-sm font-semibold text-gray-300 mb-4">About</h3>
        <div class="space-y-3 text-sm text-gray-400">
          <p>
            The <span class="text-purple-400">Swap Calculator</span> <InfoTip term="swapCalculator" /> uses Jupiter's <InfoTip term="jupiter" /> DEX aggregator <InfoTip term="dex" />
            to find the best swap route across Solana DEXes (Raydium <InfoTip term="raydium" />, Orca <InfoTip term="orca" />, etc.).
          </p>
          <p>
            <span class="text-white">Price Impact</span> <InfoTip term="priceImpact" /> shows how much your trade
            would move the market price. Lower is better.
          </p>
          <p>
            <span class="text-white">Route</span> <InfoTip term="route" /> shows which DEX(es) would be
            used for the swap <InfoTip term="swap" />.
          </p>
          <p class="text-xs text-gray-600">
            Data from Jupiter API &middot; Prices update in real-time
          </p>
        </div>
      </div>
    </div>

    <PoolTable :pools="pools" />
  </div>
</template>
