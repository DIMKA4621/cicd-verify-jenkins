import { http } from '@/api'

export default {
  namespaced: true,
  state: () => ({ items: [], current: null }),
  actions: {
    async fetch({ commit }) {
      const { data } = await http.get('/playlists')
      commit('setItems', data)
    },
    async fetchOne({ commit }, id) {
      const { data } = await http.get(`/playlists/${id}`)
      commit('setCurrent', data)
    },
    async create(_, payload) {
      const { data } = await http.post('/playlists', payload)
      return data
    },
    async update({ commit }, { id, payload }) {
      const { data } = await http.patch(`/playlists/${id}`, payload)
      commit('setCurrent', data)
    },
    async remove(_, id) {
      await http.delete(`/playlists/${id}`)
    },
    async addSong(_, { playlistId, songId }) {
      await http.put(`/playlists/${playlistId}/songs/${songId}`)
    },
    async removeSong(_, { playlistId, songId }) {
      await http.delete(`/playlists/${playlistId}/songs/${songId}`)
    }
  },
  mutations: {
    setItems(state, items) {
      state.items = items
    },
    setCurrent(state, playlist) {
      state.current = playlist
    }
  }
}
