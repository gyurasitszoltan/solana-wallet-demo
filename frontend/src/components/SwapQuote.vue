<script setup lang="ts">
import { ref, watch } from 'vue'
import api from '../api/client'
import InfoTip from './InfoTip.vue'

interface Token {
  mint: string
  symbol: string
  name: string
  logo_uri: string | null
}

interface QuoteResult {
  input_symbol: string | null
  output_symbol: string | null
  input_amount: number
  output_amount: number
  price_impact_pct: number
  slippage_bps: number
  route_labels: string[]
  exchange_rate: number
}

const props = defineProps<{ tokens: Token[] }>()

const inputToken = ref('SOL')
const outputToken = ref('USDC')
const amount = ref<number>(1)
const slippage = ref(100)
const quote = ref<QuoteResult | null>(null)
const loading = ref(false)
const error = ref('')

let debounceTimer: ReturnType<typeof setTimeout>

async function fetchQuote() {
  if (!amount.value || amount.value <= 0) return
  loading.value = true
  error.value = ''
  quote.value = null

  try {
    const res = await api.get('/defi/jupiter/quote', {
      params: {
        input_mint: inputToken.value,
        output_mint: outputToken.value,
        amount: amount.value,
        slippage_bps: slippage.value,
      },
    })
    quote.value = res.data
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } }; message?: string }
    error.value = err.response?.data?.detail || err.message || 'Quote failed'
  } finally {
    loading.value = false
  }
}

function swapTokens() {
  const tmp = inputToken.value
  inputToken.value = outputToken.value
  outputToken.value = tmp
  quote.value = null
}

watch([inputToken, outputToken, amount, slippage], () => {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(fetchQuote, 500)
})

const tokenSymbols = ['SOL', 'USDC', 'USDT', 'BONK', 'JUP', 'RAY', 'mSOL']
</script>

<template>
  <div class="bg-gray-900 border border-gray-800 rounded-xl p-5">
    <h3 class="text-sm font-semibold text-gray-300 mb-4">Swap Calculator <InfoTip term="swapCalculator" /></h3>

    <div class="space-y-3">
      <!-- From -->
      <div class="bg-gray-800 rounded-lg p-4">
        <label class="text-xs text-gray-500 block mb-2">From</label>
        <div class="flex gap-3">
          <select
            v-model="inputToken"
            class="bg-gray-700 text-white rounded-lg px-3 py-2 text-sm border-none focus:outline-none focus:ring-1 focus:ring-purple-500"
          >
            <option v-for="sym in tokenSymbols" :key="sym" :value="sym">{{ sym }}</option>
          </select>
          <input
            v-model.number="amount"
            type="number"
            min="0"
            step="any"
            class="flex-1 bg-transparent text-white text-right text-xl font-mono focus:outline-none"
            placeholder="0.0"
          />
        </div>
      </div>

      <!-- Swap button -->
      <div class="flex justify-center">
        <button
          class="bg-gray-800 hover:bg-gray-700 border border-gray-700 rounded-full w-8 h-8 flex items-center justify-center text-gray-400 hover:text-white transition-colors"
          @click="swapTokens"
        >
          &#8645;
        </button>
      </div>

      <!-- To -->
      <div class="bg-gray-800 rounded-lg p-4">
        <label class="text-xs text-gray-500 block mb-2">To</label>
        <div class="flex gap-3">
          <select
            v-model="outputToken"
            class="bg-gray-700 text-white rounded-lg px-3 py-2 text-sm border-none focus:outline-none focus:ring-1 focus:ring-purple-500"
          >
            <option v-for="sym in tokenSymbols" :key="sym" :value="sym">{{ sym }}</option>
          </select>
          <div class="flex-1 text-right text-xl font-mono text-white">
            <span v-if="loading" class="inline-block w-24 h-7 bg-gray-700 rounded animate-pulse" />
            <span v-else-if="quote">{{ quote.output_amount.toLocaleString(undefined, { maximumFractionDigits: 6 }) }}</span>
            <span v-else class="text-gray-600">0.0</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Quote details -->
    <div v-if="quote" class="mt-4 space-y-2 text-xs text-gray-400 border-t border-gray-800 pt-4">
      <div class="flex justify-between">
        <span>Rate <InfoTip term="rate" /></span>
        <span class="text-white">1 {{ quote.input_symbol }} = {{ quote.exchange_rate.toLocaleString(undefined, { maximumFractionDigits: 6 }) }} {{ quote.output_symbol }}</span>
      </div>
      <div class="flex justify-between">
        <span>Price Impact <InfoTip term="priceImpact" /></span>
        <span :class="quote.price_impact_pct > 1 ? 'text-red-400' : 'text-green-400'">
          {{ quote.price_impact_pct }}%
        </span>
      </div>
      <div class="flex justify-between">
        <span>Route <InfoTip term="route" /></span>
        <span class="text-white">{{ quote.route_labels.join(' → ') }}</span>
      </div>
      <div class="flex justify-between">
        <span>Slippage <InfoTip term="slippage" /></span>
        <span class="text-white">{{ slippage / 100 }}%</span>
      </div>
    </div>

    <p v-if="error" class="text-red-400 text-xs mt-3">{{ error }}</p>

    <p class="text-xs text-gray-600 mt-4 text-center">
      Read-only calculator &mdash; no transactions are sent
    </p>
  </div>
</template>
