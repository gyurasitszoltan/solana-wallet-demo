<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api/client'
import InfoTip from '../components/InfoTip.vue'

interface RecentTx {
  signature: string
  slot: number
  block_time: number | null
  success: boolean
  fee: number
  tx_type: string
  source: string | null
  destination: string | null
  amount_sol: number | null
  token_mint: string | null
  token_symbol: string | null
  token_amount: number | null
  program: string | null
  input_token_mint: string | null
  input_token_symbol: string | null
  input_token_amount: number | null
  output_token_mint: string | null
  output_token_symbol: string | null
  output_token_amount: number | null
}

const router = useRouter()
const transactions = ref<RecentTx[]>([])
const loading = ref(true)
const error = ref('')
const filter = ref<string>('all')
let interval: ReturnType<typeof setInterval>

const filterOptions = [
  { value: 'all', label: 'All' },
  { value: 'transfer', label: 'SOL Transfers' },
  { value: 'token_transfer', label: 'Token Transfers' },
  { value: 'swap', label: 'Swaps' },
  { value: 'other', label: 'Other' },
]

async function fetchTransactions() {
  loading.value = true
  error.value = ''
  try {
    const params: Record<string, unknown> = { limit: 30 }
    if (filter.value !== 'all') {
      params.tx_type = filter.value
    }
    const res = await api.get('/transactions/recent', { params })
    transactions.value = res.data
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } }; message?: string }
    error.value = err.response?.data?.detail || err.message || 'Failed to load'
  } finally {
    loading.value = false
  }
}

watch(filter, () => fetchTransactions())

onMounted(() => {
  fetchTransactions()
  interval = setInterval(fetchTransactions, 10000)
})

onUnmounted(() => clearInterval(interval))

function shortenAddr(addr: string | null): string {
  if (!addr) return '-'
  return addr.slice(0, 4) + '...' + addr.slice(-4)
}

function shortenSig(sig: string): string {
  return sig.slice(0, 8) + '...' + sig.slice(-8)
}

function timeAgo(timestamp: number | null): string {
  if (!timestamp) return '-'
  const seconds = Math.floor(Date.now() / 1000 - timestamp)
  if (seconds < 0) return 'just now'
  if (seconds < 60) return `${seconds}s ago`
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`
  if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`
  return `${Math.floor(seconds / 86400)}d ago`
}

function typeColor(txType: string): string {
  switch (txType) {
    case 'transfer': return 'text-blue-400 bg-blue-400/10'
    case 'token_transfer': return 'text-cyan-400 bg-cyan-400/10'
    case 'swap': return 'text-yellow-400 bg-yellow-400/10'
    default: return 'text-gray-400 bg-gray-400/10'
  }
}

function typeLabel(txType: string): string {
  switch (txType) {
    case 'transfer': return 'SOL Transfer'
    case 'token_transfer': return 'Token Transfer'
    case 'swap': return 'Swap'
    default: return 'Other'
  }
}

function formatAmount(tx: RecentTx): string {
  if (tx.tx_type === 'transfer' && tx.amount_sol !== null) {
    return `${tx.amount_sol.toFixed(4)} SOL`
  }
  if (tx.tx_type === 'token_transfer' && tx.token_amount !== null) {
    const sym = tx.token_symbol || 'token'
    return `${tx.token_amount.toLocaleString(undefined, { maximumFractionDigits: 4 })} ${sym}`
  }
  if (tx.tx_type === 'swap') {
    const inSym = tx.input_token_symbol || '?'
    const outSym = tx.output_token_symbol || '?'
    const inAmt = tx.input_token_amount !== null
      ? tx.input_token_amount.toLocaleString(undefined, { maximumFractionDigits: 4 })
      : '?'
    const outAmt = tx.output_token_amount !== null
      ? tx.output_token_amount.toLocaleString(undefined, { maximumFractionDigits: 4 })
      : '?'
    if (inSym !== '?' || outSym !== '?') {
      return `${inAmt} ${inSym} → ${outAmt} ${outSym}`
    }
    return tx.program || 'Swap'
  }
  return '-'
}

function goToWallet(addr: string | null) {
  if (addr) {
    router.push({ name: 'wallet-detail', params: { address: addr } })
  }
}
</script>

<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-2xl font-bold text-white">Transactions <InfoTip term="transaction" /></h1>
      <div class="flex gap-1.5">
        <button
          v-for="opt in filterOptions"
          :key="opt.value"
          class="px-3 py-1.5 rounded-lg text-xs font-medium transition-colors"
          :class="filter === opt.value
            ? 'bg-purple-600 text-white'
            : 'bg-gray-800 text-gray-400 hover:text-white'"
          @click="filter = opt.value"
        >
          {{ opt.label }}
        </button>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="loading && transactions.length === 0" class="space-y-2">
      <div v-for="i in 8" :key="i" class="bg-gray-900 border border-gray-800 rounded-xl p-4">
        <div class="h-4 w-full bg-gray-800 rounded animate-pulse" />
      </div>
    </div>

    <!-- Error -->
    <div v-else-if="error" class="bg-red-900/20 border border-red-800 rounded-xl p-5">
      <p class="text-red-400 text-sm">{{ error }}</p>
      <button class="text-red-300 text-xs mt-2 underline" @click="fetchTransactions">Retry</button>
    </div>

    <!-- Transaction list -->
    <div v-else class="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead>
            <tr class="text-xs text-gray-500 uppercase border-b border-gray-800">
              <th class="px-4 py-3 text-left">Signature <InfoTip term="signature" /></th>
              <th class="px-4 py-3 text-left">Type <InfoTip term="txType" /></th>
              <th class="px-4 py-3 text-left hidden md:table-cell">From <InfoTip term="from" /></th>
              <th class="px-4 py-3 text-left hidden md:table-cell">To <InfoTip term="to" /></th>
              <th class="px-4 py-3 text-right">Amount <InfoTip term="amount" /></th>
              <th class="px-4 py-3 text-center">Status <InfoTip term="status" /></th>
              <th class="px-4 py-3 text-right">Time <InfoTip term="time" /></th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="tx in transactions"
              :key="tx.signature"
              class="border-t border-gray-800/50 hover:bg-gray-800/30"
            >
              <td class="px-4 py-3">
                <a
                  :href="`https://solscan.io/tx/${tx.signature}`"
                  target="_blank"
                  rel="noopener"
                  class="font-mono text-xs text-purple-400 hover:text-purple-300 transition-colors"
                >
                  {{ shortenSig(tx.signature) }}
                </a>
              </td>
              <td class="px-4 py-3">
                <span
                  class="inline-block px-2 py-0.5 rounded text-xs font-medium"
                  :class="typeColor(tx.tx_type)"
                >
                  {{ typeLabel(tx.tx_type) }}
                </span>
                <span
                  v-if="tx.tx_type === 'swap' && tx.program"
                  class="ml-1 text-[10px] text-gray-500"
                >
                  {{ tx.program }}
                </span>
              </td>
              <td class="px-4 py-3 hidden md:table-cell">
                <button
                  v-if="tx.source"
                  class="font-mono text-xs text-gray-400 hover:text-purple-400 transition-colors"
                  @click="goToWallet(tx.source)"
                >
                  {{ shortenAddr(tx.source) }}
                </button>
                <span v-else class="text-gray-600">-</span>
              </td>
              <td class="px-4 py-3 hidden md:table-cell">
                <button
                  v-if="tx.destination"
                  class="font-mono text-xs text-gray-400 hover:text-purple-400 transition-colors"
                  @click="goToWallet(tx.destination)"
                >
                  {{ shortenAddr(tx.destination) }}
                </button>
                <span v-else class="text-gray-600">-</span>
              </td>
              <td class="px-4 py-3 text-right font-mono text-white text-xs">
                {{ formatAmount(tx) }}
              </td>
              <td class="px-4 py-3 text-center">
                <span
                  class="inline-block w-2 h-2 rounded-full"
                  :class="tx.success ? 'bg-green-500' : 'bg-red-500'"
                />
              </td>
              <td class="px-4 py-3 text-right text-gray-500 text-xs">
                {{ timeAgo(tx.block_time) }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="transactions.length === 0" class="p-8 text-center text-gray-500 text-sm">
        No transactions found for this filter
      </div>

      <!-- Auto-refresh indicator -->
      <div class="px-4 py-2 border-t border-gray-800 text-xs text-gray-600 flex items-center gap-2">
        <span class="inline-block w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse" />
        Live - auto-refreshing every 10s
      </div>
    </div>
  </div>
</template>
