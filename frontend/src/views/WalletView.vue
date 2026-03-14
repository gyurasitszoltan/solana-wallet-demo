<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import api from '../api/client'
import InfoTip from '../components/InfoTip.vue'
import TokenList from '../components/TokenList.vue'
import TransactionList from '../components/TransactionList.vue'
import WalletSearch from '../components/WalletSearch.vue'

const route = useRoute()

const address = ref<string | null>(null)
const balance = ref<{ balance_sol: number; balance_lamports: number } | null>(null)
const tokens = ref<any[]>([])
const transactions = ref<any[]>([])
const loading = ref(false)
const error = ref('')

async function loadWallet(addr: string) {
  address.value = addr
  loading.value = true
  error.value = ''

  try {
    const [balRes, tokRes, txRes] = await Promise.all([
      api.get(`/wallet/${addr}/balance`),
      api.get(`/wallet/${addr}/tokens`),
      api.get(`/wallet/${addr}/transactions`, { params: { limit: 20 } }),
    ])
    balance.value = balRes.data
    tokens.value = tokRes.data
    transactions.value = txRes.data
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } }; message?: string }
    error.value = err.response?.data?.detail || err.message || 'Failed to load wallet'
  } finally {
    loading.value = false
  }
}

watch(
  () => route.params.address,
  (newAddr) => {
    if (newAddr && typeof newAddr === 'string') {
      loadWallet(newAddr)
    }
  },
)

onMounted(() => {
  const addr = route.params.address
  if (addr && typeof addr === 'string') {
    loadWallet(addr)
  }
})

function shortenAddress(addr: string) {
  return addr.slice(0, 6) + '...' + addr.slice(-4)
}
</script>

<template>
  <div>
    <h1 class="text-2xl font-bold text-white mb-6">Wallet Explorer <InfoTip term="walletExplorer" /></h1>

    <div class="mb-6">
      <WalletSearch />
    </div>

    <!-- Loading state -->
    <div v-if="loading" class="space-y-4">
      <div class="bg-gray-900 border border-gray-800 rounded-xl p-6">
        <div class="h-8 w-48 bg-gray-800 rounded animate-pulse mb-2" />
        <div class="h-5 w-32 bg-gray-800 rounded animate-pulse" />
      </div>
    </div>

    <!-- Error state -->
    <div v-else-if="error" class="bg-red-900/20 border border-red-800 rounded-xl p-5">
      <p class="text-red-400 text-sm">{{ error }}</p>
    </div>

    <!-- Wallet data -->
    <div v-else-if="address">
      <!-- SOL Balance -->
      <div class="bg-gray-900 border border-gray-800 rounded-xl p-5 mb-6">
        <p class="text-xs text-gray-500 mb-1 font-mono">{{ shortenAddress(address) }}</p>
        <p class="text-3xl font-bold text-white">
          {{ balance?.balance_sol?.toFixed(4) ?? '...' }}
          <span class="text-lg text-gray-400">SOL <InfoTip term="solBalance" /></span>
        </p>
      </div>

      <!-- Tokens + Transactions -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <TokenList :tokens="tokens" />
        <TransactionList :transactions="transactions" />
      </div>
    </div>

    <!-- Empty state -->
    <div v-else class="text-center text-gray-500 py-20">
      <p class="text-lg">Enter a Solana wallet address to explore</p>
      <p class="text-sm mt-2">View SOL balance, token holdings and transaction history</p>
    </div>
  </div>
</template>
