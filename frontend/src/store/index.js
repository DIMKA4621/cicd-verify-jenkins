import { createStore } from 'vuex'

import playlists from './modules/playlists'
import songs from './modules/songs'

export default createStore({
  modules: { songs, playlists }
})
