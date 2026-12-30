<template>
  <div class="card song-card h-100 border-0 shadow-sm">
    <SongCover :name="song.name" />
    <div class="card-body" :class="{ 'p-2': compact }">
      <h2 class="card-title mb-1 text-truncate" :class="compact ? 'fs-6' : 'h6'" :title="song.name">
        {{ song.name }}
      </h2>
      <p class="card-text text-muted small mb-2 text-truncate" :title="song.artist">
        {{ song.artist }}
      </p>
      <span v-if="!compact" class="badge text-bg-light">#{{ song.id }}</span>
    </div>
  </div>
</template>

<script setup>
import SongCover from '@/components/SongCover.vue'

defineProps({
  song: { type: Object, required: true },
  compact: { type: Boolean, default: false }
})
</script>

<style scoped>
.song-card {
  overflow: hidden;
  transition:
    transform 0.15s ease,
    box-shadow 0.15s ease;
}

.song-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 0.5rem 1rem rgb(0 0 0 / 15%) !important;
}
</style>
