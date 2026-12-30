<template>
  <section>
    <div class="d-flex flex-wrap align-items-center justify-content-between gap-2">
      <h1 class="mb-0">Playlists</h1>
      <span class="text-muted">
        {{ playlists.length }} {{ playlists.length === 1 ? 'playlist' : 'playlists' }}
      </span>
    </div>

    <form class="card card-body my-4" @submit.prevent="create">
      <div class="row g-3">
        <div class="col-12 col-md-4">
          <label for="playlist-name" class="form-label">Name</label>
          <input id="playlist-name" v-model="form.name" class="form-control" required />
        </div>
        <div class="col-12 col-md-8">
          <label for="playlist-description" class="form-label">Description</label>
          <input id="playlist-description" v-model="form.description" class="form-control" />
        </div>
        <div class="col-12">
          <button type="submit" class="btn btn-success">Create playlist</button>
        </div>
      </div>
      <div v-if="formError" class="alert alert-danger mt-3 mb-0">{{ formError }}</div>
    </form>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <p v-else-if="!loaded" class="text-muted">Loading...</p>
    <p v-else-if="!playlists.length" class="text-muted">No playlists yet.</p>
    <div v-else class="row row-cols-1 row-cols-sm-2 row-cols-lg-3 g-3">
      <div v-for="playlist in playlists" :key="playlist.id" class="col">
        <router-link
          class="d-block h-100 text-decoration-none text-reset"
          :to="{ name: 'playlist', params: { id: playlist.id } }"
        >
          <div class="card playlist-card h-100 border-0 shadow-sm">
            <div class="card-body">
              <h2 class="card-title h5 text-truncate">{{ playlist.name }}</h2>
              <p class="card-text text-muted small">
                {{ playlist.description || 'No description.' }}
              </p>
              <span class="badge text-bg-light">
                {{ playlist.songs_count }} {{ playlist.songs_count === 1 ? 'song' : 'songs' }}
              </span>
            </div>
          </div>
        </router-link>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useStore } from 'vuex'

import { errorMessage } from '@/api'

const store = useStore()
const playlists = computed(() => store.state.playlists.items)
const form = reactive({ name: '', description: '' })
const loaded = ref(false)
const error = ref('')
const formError = ref('')

async function load() {
  try {
    await store.dispatch('playlists/fetch')
    loaded.value = true
  } catch (e) {
    error.value = errorMessage(e)
  }
}

async function create() {
  formError.value = ''
  try {
    await store.dispatch('playlists/create', { ...form })
    form.name = form.description = ''
    await load()
  } catch (e) {
    formError.value = errorMessage(e)
  }
}

onMounted(load)
</script>

<style scoped>
.playlist-card {
  transition:
    transform 0.15s ease,
    box-shadow 0.15s ease;
}

.playlist-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 0.5rem 1rem rgb(0 0 0 / 15%) !important;
}
</style>
