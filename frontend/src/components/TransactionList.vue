<script setup lang="ts">
import InfoTip from './InfoTip.vue'

interface Transaction {
  signature: string
  slot: number
  block_time: number | null
  success: boolean
  memo: string | null
}

defineProps<{ transactions: Transaction[] }>()

function shortenSig(sig: string) {
  return sig.slice(0, 8) + '...' + sig.slice(-8)
}

function timeAgo(timestamp: number | null): string {
  if (!timestamp) return '-'
  const seconds = Math.floor(Date.now() / 1000 - timestamp)
  if (seconds < 60) return `${seconds}s ago`
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`
  if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`
  return `${Math.floor(seconds / 86400)}d ago`
}
</script>

<template>
  <div class="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden">
    <div class="px-5 py-3 border-b border-gray-800">
      <h3 class="text-sm font-semibold text-gray-300">Recent Transactions <InfoTip term="transaction" /></h3>
    </div>
    <div v-if="transactions.length === 0" class="p-5 text-center text-gray-500 text-sm">
      No transactions found
    </div>
    <table v-else class="w-full text-sm">
      <thead>
        <tr class="text-xs text-gray-500 uppercase">
          <th class="px-5 py-2 text-left">Signature <InfoTip term="signature" /></th>
          <th class="px-5 py-2 text-center">Status <InfoTip term="status" /></th>
          <th class="px-5 py-2 text-right">Time</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="tx in transactions"
          :key="tx.signature"
          class="border-t border-gray-800/50 hover:bg-gray-800/30"
        >
          <td class="px-5 py-3">
            <a
              :href="`https://solscan.io/tx/${tx.signature}`"
              target="_blank"
              rel="noopener"
              class="font-mono text-xs text-purple-400 hover:text-purple-300 transition-colors"
            >
              {{ shortenSig(tx.signature) }}
            </a>
          </td>
          <td class="px-5 py-3 text-center">
            <span
              class="inline-block w-2 h-2 rounded-full"
              :class="tx.success ? 'bg-green-500' : 'bg-red-500'"
            />
          </td>
          <td class="px-5 py-3 text-right text-gray-400 text-xs">
            {{ timeAgo(tx.block_time) }}
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
