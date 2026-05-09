import { createRouter, createWebHistory } from 'vue-router'
import CharacterSelect from '../views/CharacterSelect.vue'
import IntroView from '../views/IntroView.vue'
import GameView from '../views/GameView.vue'
export default createRouter({ history: createWebHistory(), routes: [
  { path: '/', name: 'select', component: CharacterSelect },
  { path: '/intro/:characterId', name: 'intro', component: IntroView },
  { path: '/game/:characterId', name: 'game', component: GameView },
]})
