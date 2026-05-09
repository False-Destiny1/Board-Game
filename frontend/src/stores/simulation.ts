import { defineStore } from 'pinia'
import { ref } from 'vue'
export const useSimulationStore = defineStore('simulation', () => {
  const turn = ref(0)
  const state = ref('stopped')
  const agents = ref<any[]>([])
  async function fetchStatus() { const r = await fetch('http://localhost:8000/api/simulation/status'); const d = await r.json(); turn.value=d.turn; state.value=d.state }
  async function fetchAgents() { const r = await fetch('http://localhost:8000/api/agents'); agents.value = await r.json() }
  return { turn, state, agents, fetchStatus, fetchAgents }
})
