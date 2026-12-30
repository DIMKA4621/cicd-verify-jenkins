<template>
  <section>
    <p><router-link to="/playlists">&larr; All playlists</router-link></p>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <p v-else-if="!playlist" class="text-muted">Loading...</p>
    <div v-else>
      <h1 class="mb-1">{{ playlist.name }}</h1>
      <p class="text-muted">{{ playlist.description || 'No description.' }}</p>

      <div v-if="message" class="alert alert-success">{{ message }}</div>
      <div v-if="actionError" class="alert alert-danger">{{ actionError }}</div>

      <h2 class="h5 mt-4">
        {{ playlist.songs.length }} {{ playlist.songs.length === 1 ? 'song' : 'songs' }}
      </h2>
      <p v-if="!playlist.songs.length" class="text-muted">This playlist is empty.</p>
      <div v-else class="row row-cols-2 row-cols-md-3 row-cols-lg-5 g-3">
        <div v-for="song in playlist.songs" :key="song.id" class="col">
          <router-link
            class="d-block text-decoration-none text-reset"
            :to="{ name: 'song', params: { id: song.id } }"
          >
            <SongCard :song="song" compact />
          </router-link>
          <button class="btn btn-sm btn-outline-secondary w-100 mt-2" @click="removeSong(song)">
            Remove
          </button>
        </div>
      </div>

      <h2 class="h5 mt-4">Add a song</h2>
      <p v-if="!candidates.length" class="text-muted">Every song is already in this playlist.</p>
      <div v-else class="input-group add-song">
        <select v-model="songId" class="form-select" aria-label="Song">
          <option v-for="song in candidates" :key="song.id" :value="song.id">
            {{ song.name }} - {{ song.artist }}
          </option>
        </select>
        <button class="btn btn-primary" :disabled="!songId" @click="addSong">Add</button>
      </div>

      <h2 class="h5 mt-4">Edit playlist</h2>
      <form @submit.prevent="save">
        <div class="mb-3">
          <label for="name" class="form-label">Name</label>
          <input id="name" v-model="form.name" class="form-control" required />
        </div>
        <div class="mb-3">
          <label for="description" class="form-label">Description</label>
          <textarea id="description" v-model="form.description" class="form-control" rows="2" />
        </div>
        <button type="submit" class="btn btn-primary me-2">Save</button>
        <button type="button" class="btn btn-outline-danger" @click="remove">
          Delete playlist
        </button>
      </form>
    </div>
  </section>
</template>

<script setup>
import { computed, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useStore } from 'vuex'

import { errorMessage } from '@/api'
import SongCard from '@/components/SongCard.vue'

const props = defineProps({
  id: { type: String, required: true }
})

const store = useStore()
const router = useRouter()
const playlist = computed(() => {
  const current = store.state.playlists.current
  return current?.id === Number(props.id) ? current : null
})
const candidates = computed(() => {
  const present = new Set(playlist.value?.songs.map((song) => song.id))
  return store.state.songs.items.filter((song) => !present.has(song.id))
})
const form = reactive({ name: '', description: '' })
const songId = ref(null)
const error = ref('')
const message = ref('')
const actionError = ref('')

function fillForm(value) {
  if (!value) return
  form.name = value.name
  form.description = value.description ?? ''
}

function pickFirstCandidate() {
  if (!candidates.value.some((song) => song.id === songId.value)) {
    songId.value = candidates.value[0]?.id ?? null
  }
}

async function refresh() {
  await store.dispatch('playlists/fetchOne', props.id)
  pickFirstCandidate()
}

async function load() {
  error.value = ''
  try {
    await Promise.all([
      store.dispatch('songs/fetch', { sort: 'name', order: 'asc' }),
      store.dispatch('playlists/fetchOne', props.id)
    ])
    pickFirstCandidate()
  } catch (e) {
    error.value = errorMessage(e)
  }
}

async function act(action) {
  message.value = actionError.value = ''
  try {
    await action()
  } catch (e) {
    actionError.value = errorMessage(e)
  }
}

const save = () =>
  act(async () => {
    await store.dispatch('playlists/update', { id: props.id, payload: { ...form } })
    message.value = 'Playlist saved'
  })

const addSong = () =>
  act(async () => {
    await store.dispatch('playlists/addSong', { playlistId: props.id, songId: songId.value })
    await refresh()
  })

const removeSong = (song) =>
  act(async () => {
    await store.dispatch('playlists/removeSong', { playlistId: props.id, songId: song.id })
    await refresh()
  })

const remove = () => {
  if (!window.confirm(`Delete playlist "${playlist.value.name}"?`)) return
  return act(async () => {
    await store.dispatch('playlists/remove', props.id)
    router.push('/playlists')
  })
}

watch(playlist, fillForm)
watch(() => props.id, load, { immediate: true })
</script>

<style scoped>
.add-song {
  max-width: 32rem;
}
</style>
