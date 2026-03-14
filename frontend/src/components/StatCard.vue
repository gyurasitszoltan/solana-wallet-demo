<script setup lang="ts">
defineProps<{
  label?: string
  value: string | number | null
  subtitle?: string
  color?: string
}>()
</script>

<template>
  <div class="bg-gray-900 border border-gray-800 rounded-xl p-5">
    <p class="text-xs text-gray-500 uppercase tracking-wider mb-1">
      <slot name="label">{{ label }}</slot>
    </p>
    <p class="text-2xl font-bold" :class="color || 'text-white'">
      <template v-if="value !== null && value !== undefined">{{ value }}</template>
      <span v-else class="inline-block w-20 h-7 bg-gray-800 rounded animate-pulse" />
    </p>
    <p v-if="subtitle" class="text-xs text-gray-500 mt-1">{{ subtitle }}</p>
  </div>
</template>
