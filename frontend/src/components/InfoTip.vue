<script setup lang="ts">
import { ref } from 'vue'
import { glossary } from '../glossary'

const props = defineProps<{ term: string }>()

const text = glossary[props.term] || props.term

const tipRef = ref<HTMLElement | null>(null)
const showAbove = ref(false)
const alignLeft = ref(false)
const tipStyle = ref<Record<string, string>>({})

function onEnter() {
  if (!tipRef.value) return
  const rect = tipRef.value.getBoundingClientRect()
  const viewportH = window.innerHeight
  const viewportW = window.innerWidth

  const spaceBelow = viewportH - rect.bottom
  const spaceAbove = rect.top
  showAbove.value = spaceBelow < 120 && spaceAbove > 120

  const centerX = rect.left + rect.width / 2
  const closeToRight = viewportW - rect.right < 140
  alignLeft.value = closeToRight

  const style: Record<string, string> = {}

  if (showAbove.value) {
    style.bottom = (viewportH - rect.top + 8) + 'px'
    style.top = 'auto'
  } else {
    style.top = (rect.bottom + 8) + 'px'
    style.bottom = 'auto'
  }

  if (closeToRight) {
    style.right = (viewportW - rect.right - 8) + 'px'
    style.left = 'auto'
    style.transform = 'none'
  } else if (rect.left < 140) {
    style.left = (rect.left - 8) + 'px'
    style.right = 'auto'
    style.transform = 'none'
  } else {
    style.left = centerX + 'px'
    style.right = 'auto'
    style.transform = 'translateX(-50%)'
  }

  tipStyle.value = style
}
</script>

<template>
  <span ref="tipRef" class="info-tip" @mouseenter="onEnter">
    <span class="info-tip__icon">i</span>
    <span
      class="info-tip__tooltip"
      :style="tipStyle"
    >{{ text }}</span>
  </span>
</template>

<style scoped>
.info-tip {
  position: relative;
  display: inline-flex;
  align-items: center;
  margin-left: 4px;
  vertical-align: middle;
}

.info-tip__icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: rgba(139, 92, 246, 0.2);
  color: rgb(167, 139, 250);
  font-size: 9px;
  font-weight: 700;
  font-style: italic;
  cursor: help;
  flex-shrink: 0;
  line-height: 1;
  user-select: none;
  transition: background 0.15s;
}

.info-tip:hover .info-tip__icon {
  background: rgba(139, 92, 246, 0.4);
}

.info-tip__tooltip {
  display: none;
  position: fixed;
  width: max-content;
  max-width: 280px;
  padding: 8px 12px;
  background: rgb(30, 30, 40);
  border: 1px solid rgb(55, 55, 70);
  border-radius: 8px;
  color: rgb(209, 213, 219);
  font-size: 12px;
  font-weight: 400;
  font-style: normal;
  line-height: 1.5;
  text-align: left;
  white-space: normal;
  z-index: 9999;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.5);
  pointer-events: none;
}

.info-tip:hover .info-tip__tooltip {
  display: block;
}
</style>
