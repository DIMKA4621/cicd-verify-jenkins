import { http } from '@/api'

let lastListRequest = 0

export default {
  namespaced: true,
  state: () => ({ items: [], current: null }),
  actions: {
    async fetch({ commit }, params = {}) {
      const request = ++lastListRequest
      const { data } = await http.get('/songs', { params })
      if (request === lastListRequest) commit('setItems', data)
    },
    async fetchOne({ commit }, id) {
      const { data } = await http.get(`/songs/${id}`)
      commit('setCurrent', data)
    },
    async create(_, payload) {
      const { data } = await http.post('/songs', payload)
      return data
    },
    async update({ commit }, { id, payload }) {
      const { data } = await http.patch(`/songs/${id}`, payload)
      commit('setCurrent', data)
    },
    async remove(_, id) {
      await http.delete(`/songs/${id}`)
    }
  },
  mutations: {
    setItems(state, items) {
      state.items = items
    },
    setCurrent(state, song) {
      state.current = song
    }
  }
}
