<template>
  <section>
    <p><router-link to="/">&larr; All songs</router-link></p>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <p v-else-if="!song" class="text-muted">Loading...</p>
    <div v-else class="row g-4">
      <div class="col-12 col-md-4">
        <SongCover :name="song.name" class="rounded shadow-sm" />
      </div>
      <div class="col-12 col-md-8">
        <h1 class="mb-1">{{ song.name }}</h1>
        <p class="lead text-muted">{{ song.artist }}</p>
        <p v-if="song.description">{{ song.description }}</p>
        <p v-else class="text-muted">No description.</p>
        <span class="badge text-bg-light">#{{ song.id }}</span>
      </div>

      <div class="col-12 col-lg-7">
        <h2 class="h5">Edit</h2>
        <form @submit.prevent="save">
          <div class="mb-3">
            <label for="name" class="form-label">Song name</label>
            <input id="name" v-model="form.name" class="form-control" required />
          </div>
          <div class="mb-3">
            <label for="artist" class="form-label">Artist</label>
            <input id="artist" v-model="form.artist" class="form-control" required />
          </div>
          <div class="mb-3">
            <label for="description" class="form-label">Description</label>
            <textarea id="description" v-model="form.description" class="form-control" rows="3" />
          </div>
          <button type="submit" class="btn btn-primary me-2">Save</button>
          <button type="button" class="btn btn-outline-danger" @click="remove">Delete</button>
        </form>
      </div>

      <div class="col-12 col-lg-5">
        <h2 class="h5">Add to playlist</h2>
        <p v-if="!playlists.length" class="text-muted">
          No playlists yet. <router-link to="/playlists">Create one.</router-link>
        </p>
        <div v-else class="input-group">
          <select v-model="playlistId" class="form-select" aria-label="Playlist">
            <option v-for="playlist in playlists" :key="playlist.id" :value="playlist.id">
              {{ playlist.name }}
            </option>
          </select>
          <button class="btn btn-primary" :disabled="!playlistId" @click="addToPlaylist">
            Add
          </button>
        </div>
      </div>

      <div class="col-12">
        <div v-if="message" class="alert alert-success mb-0">{{ message }}</div>
        <div v-if="actionError" class="alert alert-danger mb-0">{{ actionError }}</div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useStore } from 'vuex'

import { errorMessage } from '@/api'
import SongCover from '@/components/SongCover.vue'

const props = defineProps({
  id: { type: String, required: true }
})

const store = useStore()
const router = useRouter()
const song = computed(() => {
  const current = store.state.songs.current
  return current?.id === Number(props.id) ? current : null
})
const playlists = computed(() => store.state.playlists.items)
const form = reactive({ name: '', artist: '', description: '' })
const playlistId = ref(null)
const error = ref('')
const message = ref('')
const actionError = ref('')

function fillForm(value) {
  if (!value) return
  form.name = value.name
  form.artist = value.artist
  form.description = value.description ?? ''
}

async function load() {
  error.value = ''
  try {
    await Promise.all([
      store.dispatch('songs/fetchOne', props.id),
      store.dispatch('playlists/fetch')
    ])
    playlistId.value = playlists.value[0]?.id ?? null
  } catch (e) {
    error.value = errorMessage(e)
  }
}

async function save() {
  message.value = actionError.value = ''
  try {
    await store.dispatch('songs/update', { id: props.id, payload: { ...form } })
    message.value = 'Song saved'
  } catch (e) {
    actionError.value = errorMessage(e)
  }
}

async function remove() {
  message.value = actionError.value = ''
  if (!window.confirm(`Delete "${song.value.name}"?`)) return
  try {
    await store.dispatch('songs/remove', props.id)
    router.push('/')
  } catch (e) {
    actionError.value = errorMessage(e)
  }
}

async function addToPlaylist() {
  message.value = actionError.value = ''
  try {
    await store.dispatch('playlists/addSong', { playlistId: playlistId.value, songId: props.id })
    const playlist = playlists.value.find((item) => item.id === playlistId.value)
    message.value = `Added to "${playlist.name}"`
  } catch (e) {
    actionError.value = errorMessage(e)
  }
}

watch(song, fillForm)
watch(() => props.id, load, { immediate: true })
</script>
