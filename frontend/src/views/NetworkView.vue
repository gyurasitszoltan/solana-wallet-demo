<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import api from '../api/client'
import InfoTip from '../components/InfoTip.vue'
import StatCard from '../components/StatCard.vue'

interface EpochInfo {
  epoch: number
  slot_index: number
  slots_in_epoch: number
  absolute_slot: number
  epoch_progress_percent: number
}

interface NetworkStats {
  current_slot: number
  tps: number
  non_vote_tps: number
  epoch: EpochInfo
  sol_price_usd: number | null
  sol_price_change_24h: number | null
  active_validators: number
}

interface ValidatorInfo {
  vote_pubkey: string
  node_pubkey: string
  activated_stake: number
  commission: number
  last_vote: number
}

interface ValidatorSummary {
  active_count: number
  delinquent_count: number
  total_stake_sol: number
  top_validators: ValidatorInfo[]
}

const stats = ref<NetworkStats | null>(null)
const validators = ref<ValidatorSummary | null>(null)
const loading = ref(true)
let interval: ReturnType<typeof setInterval>

async function fetchData() {
  try {
    const [statsRes, valRes] = await Promise.all([
      api.get('/network/stats'),
      api.get('/network/validators'),
    ])
    stats.value = statsRes.data
    validators.value = valRes.data
  } catch { /* handled by null state */ } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchData()
  interval = setInterval(fetchData, 10000)
})

onUnmounted(() => clearInterval(interval))

function shortenKey(key: string) {
  return key.slice(0, 6) + '...' + key.slice(-4)
}
</script>

<template>
  <div>
    <h1 class="text-2xl font-bold text-white mb-6">Network Stats</h1>

    <div class="grid grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
      <StatCard
        :value="stats?.sol_price_usd ? `$${stats.sol_price_usd.toFixed(2)}` : null"
        :subtitle="stats?.sol_price_change_24h != null ? `${stats.sol_price_change_24h >= 0 ? '+' : ''}${stats.sol_price_change_24h.toFixed(2)}% (24h)` : undefined"
        :color="stats?.sol_price_change_24h != null ? (stats.sol_price_change_24h >= 0 ? 'text-green-400' : 'text-red-400') : 'text-white'"
      >
        <template #label>SOL Price <InfoTip term="solPrice" /></template>
      </StatCard>
      <StatCard
        :value="stats?.tps?.toFixed(0) ?? null"
        :subtitle="stats ? `Non-vote: ${stats.non_vote_tps.toFixed(0)}` : undefined"
      >
        <template #label>TPS <InfoTip term="tps" /></template>
      </StatCard>
      <StatCard :value="stats?.current_slot?.toLocaleString() ?? null">
        <template #label>Current Slot <InfoTip term="currentSlot" /></template>
      </StatCard>
      <StatCard
        :value="stats?.epoch?.epoch ?? null"
        :subtitle="stats ? `Progress: ${stats.epoch.epoch_progress_percent}%` : undefined"
      >
        <template #label>Epoch <InfoTip term="epoch" /></template>
      </StatCard>
      <StatCard
        :value="stats?.active_validators?.toLocaleString() ?? null"
        color="text-purple-400"
      >
        <template #label>Active Validators <InfoTip term="activeValidators" /></template>
      </StatCard>
      <StatCard :value="validators ? `${(validators.total_stake_sol / 1_000_000).toFixed(1)}M SOL` : null">
        <template #label>Total Stake <InfoTip term="totalStake" /></template>
      </StatCard>
    </div>

    <!-- Epoch progress bar -->
    <div v-if="stats" class="bg-gray-900 border border-gray-800 rounded-xl p-5 mb-8">
      <div class="flex justify-between text-xs text-gray-500 mb-2">
        <span>Epoch {{ stats.epoch.epoch }} Progress <InfoTip term="epochProgress" /></span>
        <span>{{ stats.epoch.epoch_progress_percent }}%</span>
      </div>
      <div class="w-full bg-gray-800 rounded-full h-2">
        <div
          class="bg-purple-500 h-2 rounded-full transition-all duration-500"
          :style="{ width: stats.epoch.epoch_progress_percent + '%' }"
        />
      </div>
      <p class="text-xs text-gray-600 mt-2">
        Slot {{ stats.epoch.slot_index.toLocaleString() }} / {{ stats.epoch.slots_in_epoch.toLocaleString() }}
      </p>
    </div>

    <!-- Top validators -->
    <div v-if="validators" class="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden">
      <div class="px-5 py-3 border-b border-gray-800">
        <h3 class="text-sm font-semibold text-gray-300">
          Top 10 Validators <InfoTip term="validator" /> ({{ validators.active_count }} active, {{ validators.delinquent_count }} delinquent <InfoTip term="delinquent" />)
        </h3>
      </div>
      <div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead>
            <tr class="text-xs text-gray-500 uppercase">
              <th class="px-5 py-2 text-left">#</th>
              <th class="px-5 py-2 text-left">Vote Key <InfoTip term="voteKey" /></th>
              <th class="px-5 py-2 text-right">Stake (SOL) <InfoTip term="stake" /></th>
              <th class="px-5 py-2 text-right">Commission <InfoTip term="commission" /></th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(v, i) in validators.top_validators"
              :key="v.vote_pubkey"
              class="border-t border-gray-800/50"
            >
              <td class="px-5 py-3 text-gray-500">{{ i + 1 }}</td>
              <td class="px-5 py-3 font-mono text-xs text-purple-400">{{ shortenKey(v.vote_pubkey) }}</td>
              <td class="px-5 py-3 text-right text-white font-mono">{{ v.activated_stake.toLocaleString() }}</td>
              <td class="px-5 py-3 text-right text-gray-400">{{ v.commission }}%</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
