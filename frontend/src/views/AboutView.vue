<template>
  <section>
    <h1>About</h1>
    <p>
      Songs is a training application for the CI/CD course. It consists of a static Vue frontend, a
      FastAPI backend and a PostgreSQL database. It lets you browse songs, edit them and group them
      into playlists.
    </p>

    <h2 class="h5 mt-4">Versions</h2>
    <ul class="list-unstyled">
      <li>Frontend: {{ frontendVersion }}</li>
      <li v-if="backendVersion">Backend: {{ backendVersion }}</li>
    </ul>
    <div v-if="error" class="alert alert-danger">Backend is unavailable: {{ error }}</div>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'

import { errorMessage, http } from '@/api'

const frontendVersion = import.meta.env.VITE_APP_VERSION || 'dev'
const backendVersion = ref('')
const error = ref('')

onMounted(async () => {
  try {
    backendVersion.value = (await http.get('/version')).data.version
  } catch (e) {
    error.value = errorMessage(e)
  }
})
</script>
