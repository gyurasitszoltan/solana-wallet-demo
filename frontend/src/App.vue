<script setup lang="ts">
import { RouterLink, RouterView } from 'vue-router'

const navLinks = [
  { to: '/', label: 'Dashboard' },
  { to: '/wallet', label: 'Wallet' },
  { to: '/transactions', label: 'Transactions' },
  { to: '/new-tokens', label: 'New Tokens' },
  { to: '/defi', label: 'DeFi' },
  { to: '/network', label: 'Network' },
]
</script>

<template>
  <div class="min-h-screen bg-gray-950 text-gray-100">
    <nav class="bg-gray-900 border-b border-gray-800 sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6">
        <div class="flex items-center justify-between h-14">
          <RouterLink to="/" class="text-lg font-semibold text-purple-400 flex items-center gap-2">
            <span class="text-xl">&#9670;</span> Solana DeFi Demo
          </RouterLink>
          <div class="flex gap-1">
            <RouterLink
              v-for="link in navLinks"
              :key="link.to"
              :to="link.to"
              class="px-3 py-2 rounded-md text-sm font-medium text-gray-300 hover:text-white hover:bg-gray-800 transition-colors"
              active-class="!text-purple-400 bg-gray-800"
            >
              {{ link.label }}
            </RouterLink>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 py-6">
      <RouterView />
    </main>
  </div>
</template>
