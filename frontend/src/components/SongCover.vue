<template>
  <div class="cover" :style="{ background }" aria-hidden="true">
    <span class="initials">{{ initials }}</span>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  name: { type: String, required: true }
})

const hue = computed(() => {
  let hash = 0
  for (const char of props.name) {
    hash = (hash * 31 + char.codePointAt(0)) % 360
  }
  return hash
})

const background = computed(
  () => `linear-gradient(135deg, hsl(${hue.value} 55% 34%), hsl(${(hue.value + 40) % 360} 60% 22%))`
)

const initials = computed(() => {
  const words = props.name
    .split(/\s+/)
    .map((word) => Array.from(word.replace(/[^\p{L}\p{N}]/gu, '')))
    .filter((letters) => letters.length > 0)
  if (words.length === 0) {
    return ''
  }
  const letters =
    words.length === 1 ? words[0].slice(0, 2) : [words[0][0], words[words.length - 1][0]]
  return letters.join('').toUpperCase()
})
</script>

<style scoped>
.cover {
  aspect-ratio: 16 / 9;
  container-type: inline-size;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.initials {
  font-size: 22cqw;
  font-weight: 700;
  letter-spacing: 0.05em;
}
</style>
