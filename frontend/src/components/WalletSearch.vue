<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const address = ref('')
const error = ref('')

function search() {
  const val = address.value.trim()
  if (!val || val.length < 32 || val.length > 44) {
    error.value = 'Invalid Solana address (32-44 characters)'
    return
  }
  error.value = ''
  router.push({ name: 'wallet-detail', params: { address: val } })
}
</script>

<template>
  <div class="flex gap-2">
    <input
      v-model="address"
      type="text"
      placeholder="Solana wallet address..."
      class="flex-1 bg-gray-800 border border-gray-700 rounded-lg px-4 py-2.5 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-purple-500 transition-colors"
      @keyup.enter="search"
    />
    <button
      class="bg-purple-600 hover:bg-purple-700 text-white px-5 py-2.5 rounded-lg text-sm font-medium transition-colors"
      @click="search"
    >
      Search
    </button>
  </div>
  <p v-if="error" class="text-red-400 text-xs mt-1">{{ error }}</p>
</template>
