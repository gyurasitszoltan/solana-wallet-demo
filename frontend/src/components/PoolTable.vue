<script setup lang="ts">
import InfoTip from './InfoTip.vue'

interface Pool {
  pool_id: string
  token_a_symbol: string
  token_b_symbol: string
  tvl_usd: number
  volume_24h_usd: number
  apr_24h: number | null
  fee_rate: number
}

defineProps<{ pools: Pool[] }>()

function openPool(poolId: string) {
  window.open(`https://raydium.io/liquidity/?pool=${poolId}`, '_blank')
}

function formatUsd(value: number): string {
  if (value >= 1_000_000_000) return `$${(value / 1_000_000_000).toFixed(1)}B`
  if (value >= 1_000_000) return `$${(value / 1_000_000).toFixed(1)}M`
  if (value >= 1_000) return `$${(value / 1_000).toFixed(1)}K`
  return `$${value.toFixed(2)}`
}
</script>

<template>
  <div class="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden">
    <div class="px-5 py-3 border-b border-gray-800">
      <h3 class="text-sm font-semibold text-gray-300">Top Liquidity Pools <InfoTip term="pool" /></h3>
    </div>
    <div v-if="pools.length === 0" class="p-5 text-center text-gray-500 text-sm">
      Loading pools...
    </div>
    <div v-else class="overflow-x-auto">
      <table class="w-full text-sm">
        <thead>
          <tr class="text-xs text-gray-500 uppercase">
            <th class="px-5 py-2 text-left">Pair <InfoTip term="pair" /></th>
            <th class="px-5 py-2 text-right">TVL <InfoTip term="tvl" /></th>
            <th class="px-5 py-2 text-right hidden sm:table-cell">24h Volume <InfoTip term="volume24h" /></th>
            <th class="px-5 py-2 text-right">APR <InfoTip term="apr" /></th>
            <th class="px-5 py-2 text-right hidden sm:table-cell">Fee <InfoTip term="poolFee" /></th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="pool in pools"
            :key="pool.pool_id"
            class="border-t border-gray-800/50 hover:bg-gray-800/30 cursor-pointer"
            @click="openPool(pool.pool_id)"
          >
            <td class="px-5 py-3 font-medium text-white">
              {{ pool.token_a_symbol }}/{{ pool.token_b_symbol }}
            </td>
            <td class="px-5 py-3 text-right text-white font-mono">
              {{ formatUsd(pool.tvl_usd) }}
            </td>
            <td class="px-5 py-3 text-right text-gray-400 font-mono hidden sm:table-cell">
              {{ formatUsd(pool.volume_24h_usd) }}
            </td>
            <td class="px-5 py-3 text-right font-mono text-green-400">
              {{ pool.apr_24h !== null ? pool.apr_24h.toFixed(1) + '%' : '-' }}
            </td>
            <td class="px-5 py-3 text-right text-gray-400 font-mono hidden sm:table-cell">
              {{ (pool.fee_rate * 100).toFixed(2) }}%
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
