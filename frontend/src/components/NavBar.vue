<template>
  <nav class="navbar navbar-expand navbar-dark bg-dark">
    <div class="container">
      <router-link class="navbar-brand" to="/">Songs</router-link>
      <ul class="navbar-nav me-auto">
        <li v-for="link in links" :key="link.to" class="nav-item">
          <router-link class="nav-link" :to="link.to">{{ link.label }}</router-link>
        </li>
      </ul>
    </div>
  </nav>
</template>

<script setup>
const links = [
  { to: '/', label: 'Songs' },
  { to: '/playlists', label: 'Playlists' },
  { to: '/about', label: 'About' }
]
</script>
