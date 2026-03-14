<script setup lang="ts">
import InfoTip from './InfoTip.vue'

interface Token {
  mint: string
  symbol: string | null
  name: string | null
  ui_amount: number
  logo_uri: string | null
}

defineProps<{ tokens: Token[] }>()

function shortenMint(mint: string) {
  return mint.slice(0, 4) + '...' + mint.slice(-4)
}

function copyMint(mint: string) {
  navigator.clipboard.writeText(mint)
}
</script>

<template>
  <div class="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden">
    <div class="px-5 py-3 border-b border-gray-800">
      <h3 class="text-sm font-semibold text-gray-300">Token Balances <InfoTip term="tokenHoldings" /></h3>
    </div>
    <div v-if="tokens.length === 0" class="p-5 text-center text-gray-500 text-sm">
      No tokens found
    </div>
    <table v-else class="w-full text-sm">
      <thead>
        <tr class="text-xs text-gray-500 uppercase">
          <th class="px-5 py-2 text-left">Token <InfoTip term="splToken" /></th>
          <th class="px-5 py-2 text-right">Balance <InfoTip term="tokenBalance" /></th>
          <th class="px-5 py-2 text-right hidden sm:table-cell">Mint <InfoTip term="mintAddress" /></th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="token in tokens"
          :key="token.mint"
          class="border-t border-gray-800/50 hover:bg-gray-800/30"
        >
          <td class="px-5 py-3 flex items-center gap-3">
            <img
              v-if="token.logo_uri"
              :src="token.logo_uri"
              class="w-6 h-6 rounded-full"
              :alt="token.symbol || ''"
              @error="($event.target as HTMLImageElement).style.display = 'none'"
            />
            <div v-else class="w-6 h-6 rounded-full bg-gray-700" />
            <div>
              <span class="font-medium text-white">{{ token.symbol || 'Unknown' }}</span>
              <span v-if="token.name" class="text-gray-500 ml-1.5 text-xs hidden sm:inline">{{ token.name }}</span>
            </div>
          </td>
          <td class="px-5 py-3 text-right text-white font-mono">
            {{ token.ui_amount.toLocaleString(undefined, { maximumFractionDigits: 4 }) }}
          </td>
          <td class="px-5 py-3 text-right hidden sm:table-cell">
            <button
              class="text-gray-500 hover:text-purple-400 font-mono text-xs transition-colors"
              :title="token.mint"
              @click="copyMint(token.mint)"
            >
              {{ shortenMint(token.mint) }}
            </button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
