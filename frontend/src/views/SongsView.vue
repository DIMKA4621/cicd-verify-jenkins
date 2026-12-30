<template>
  <section>
    <div class="d-flex flex-wrap align-items-center justify-content-between gap-2">
      <h1 class="mb-0">Songs</h1>
      <button class="btn btn-primary" @click="showForm = !showForm">
        {{ showForm ? 'Cancel' : 'Add song' }}
      </button>
    </div>

    <form v-if="showForm" class="card card-body mt-3" @submit.prevent="addSong">
      <div class="row g-3">
        <div class="col-12 col-md-6">
          <label for="new-name" class="form-label">Song name</label>
          <input id="new-name" v-model="form.name" class="form-control" required />
        </div>
        <div class="col-12 col-md-6">
          <label for="new-artist" class="form-label">Artist</label>
          <input id="new-artist" v-model="form.artist" class="form-control" required />
        </div>
        <div class="col-12">
          <label for="new-description" class="form-label">Description</label>
          <textarea id="new-description" v-model="form.description" class="form-control" rows="2" />
        </div>
        <div class="col-12">
          <button type="submit" class="btn btn-success">Save song</button>
        </div>
      </div>
      <div v-if="formError" class="alert alert-danger mt-3 mb-0">{{ formError }}</div>
    </form>
    <div v-if="message" class="alert alert-success mt-3">{{ message }}</div>

    <div class="d-flex flex-wrap align-items-center gap-3 my-4">
      <input
        v-model="query"
        type="search"
        class="form-control search"
        placeholder="Search by song or artist"
        aria-label="Search songs"
      />
      <select v-model="sortPreset" class="form-select sort" aria-label="Sort songs">
        <option v-for="option in sortOptions" :key="option.value" :value="option.value">
          {{ option.label }}
        </option>
      </select>
      <span class="text-muted">{{ songs.length }} {{ songs.length === 1 ? 'song' : 'songs' }}</span>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <p v-else-if="!loaded" class="text-muted">Loading...</p>
    <p v-else-if="!songs.length" class="text-muted">
      {{ query.trim() ? 'Nothing found.' : 'No songs yet. Add the first one.' }}
    </p>
    <SongGrid v-else :songs="songs" />
  </section>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useStore } from 'vuex'

import { errorMessage } from '@/api'
import SongGrid from '@/components/SongGrid.vue'

const SEARCH_DELAY_MS = 300

const sortOptions = [
  { value: 'id:desc', label: 'Newest' },
  { value: 'id:asc', label: 'Oldest' },
  { value: 'name:asc', label: 'Name A-Z' },
  { value: 'name:desc', label: 'Name Z-A' },
  { value: 'artist:asc', label: 'Artist A-Z' },
  { value: 'artist:desc', label: 'Artist Z-A' }
]

const store = useStore()
const songs = computed(() => store.state.songs.items)
const query = ref('')
const sortPreset = ref('id:desc')
const loaded = ref(false)
const error = ref('')
const showForm = ref(false)
const form = reactive({ name: '', artist: '', description: '' })
const formError = ref('')
const message = ref('')
let searchTimer = null

async function load() {
  const [sort, order] = sortPreset.value.split(':')
  try {
    await store.dispatch('songs/fetch', { q: query.value.trim() || undefined, sort, order })
    error.value = ''
    loaded.value = true
  } catch (e) {
    error.value = errorMessage(e)
  }
}

async function addSong() {
  formError.value = message.value = ''
  try {
    const created = await store.dispatch('songs/create', { ...form })
    message.value = `Song "${created.name}" added`
    form.name = form.artist = form.description = ''
    showForm.value = false
    await load()
  } catch (e) {
    formError.value = errorMessage(e)
  }
}

watch(query, () => {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(load, SEARCH_DELAY_MS)
})
watch(sortPreset, load)
onMounted(load)
onBeforeUnmount(() => clearTimeout(searchTimer))
</script>

<style scoped>
.search {
  max-width: 24rem;
}

.sort {
  max-width: 12rem;
}
</style>
