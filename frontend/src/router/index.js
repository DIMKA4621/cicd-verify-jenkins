import { createRouter, createWebHashHistory } from 'vue-router'

import AboutView from '@/views/AboutView.vue'
import NotFoundView from '@/views/NotFoundView.vue'
import PlaylistDetailView from '@/views/PlaylistDetailView.vue'
import PlaylistsView from '@/views/PlaylistsView.vue'
import SongDetailView from '@/views/SongDetailView.vue'
import SongsView from '@/views/SongsView.vue'

export default createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', name: 'songs', component: SongsView },
    { path: '/songs/:id(\\d+)', name: 'song', component: SongDetailView, props: true },
    { path: '/playlists', name: 'playlists', component: PlaylistsView },
    { path: '/playlists/:id(\\d+)', name: 'playlist', component: PlaylistDetailView, props: true },
    { path: '/about', name: 'about', component: AboutView },
    { path: '/:pathMatch(.*)*', name: 'not-found', component: NotFoundView }
  ]
})
