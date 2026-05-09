import { createRouter, createWebHistory } from 'vue-router'
import CharacterSelect from '../views/CharacterSelect.vue'
import GameView from '../views/GameView.vue'
export default createRouter({ history: createWebHistory(), routes: [
  { path: '/', name: 'select', component: CharacterSelect },
  { path: '/game/:characterId', name: 'game', component: GameView },
]})
