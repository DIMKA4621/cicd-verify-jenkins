<template>
  <div class="row row-cols-1 row-cols-sm-2 row-cols-lg-4 g-3">
    <div v-for="song in songs" :key="song.id" class="col">
      <router-link
        class="d-block h-100 text-decoration-none text-reset"
        :to="{ name: 'song', params: { id: song.id } }"
      >
        <SongCard :song="song" />
      </router-link>
    </div>
  </div>
</template>

<script setup>
import SongCard from '@/components/SongCard.vue'

defineProps({
  songs: { type: Array, required: true }
})
</script>
