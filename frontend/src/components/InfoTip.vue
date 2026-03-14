<script setup lang="ts">
import { ref } from 'vue'
import { glossary } from '../glossary'

const props = defineProps<{ term: string }>()

const text = glossary[props.term] || props.term

const tipRef = ref<HTMLElement | null>(null)
const showAbove = ref(false)
const alignRight = ref(false)
const alignLeft = ref(false)

function onEnter() {
  if (!tipRef.value) return
  const rect = tipRef.value.getBoundingClientRect()
  const viewportH = window.innerHeight
  const viewportW = window.innerWidth

  // Show above only if there's not enough space below (< 120px) AND enough above
  const spaceBelow = viewportH - rect.bottom
  const spaceAbove = rect.top
  showAbove.value = spaceBelow < 120 && spaceAbove > 120

  // Horizontal alignment: prevent overflow
  alignRight.value = rect.left < 140
  alignLeft.value = viewportW - rect.right < 140
}
</script>

<template>
  <span ref="tipRef" class="info-tip" @mouseenter="onEnter">
    <span class="info-tip__icon">i</span>
    <span
      class="info-tip__tooltip"
      :class="{
        'info-tip__tooltip--above': showAbove,
        'info-tip__tooltip--below': !showAbove,
        'info-tip__tooltip--align-right': alignRight,
        'info-tip__tooltip--align-left': alignLeft,
      }"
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
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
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

/* Below (default) */
.info-tip__tooltip--below {
  top: calc(100% + 8px);
}

.info-tip__tooltip--below::after {
  content: '';
  position: absolute;
  bottom: 100%;
  left: 50%;
  transform: translateX(-50%);
  border: 5px solid transparent;
  border-bottom-color: rgb(55, 55, 70);
}

/* Above */
.info-tip__tooltip--above {
  bottom: calc(100% + 8px);
  top: auto;
}

.info-tip__tooltip--above::after {
  content: '';
  position: absolute;
  top: 100%;
  left: 50%;
  transform: translateX(-50%);
  border: 5px solid transparent;
  border-top-color: rgb(55, 55, 70);
}

/* Align to the right when too close to left edge */
.info-tip__tooltip--align-right {
  left: -8px;
  transform: none;
}

.info-tip__tooltip--align-right::after {
  left: 16px;
  transform: none;
}

/* Align to the left when too close to right edge */
.info-tip__tooltip--align-left {
  left: auto;
  right: -8px;
  transform: none;
}

.info-tip__tooltip--align-left::after {
  left: auto;
  right: 16px;
  transform: none;
}

.info-tip:hover .info-tip__tooltip {
  display: block;
}
</style>
