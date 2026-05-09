<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useSimulationStore } from '../stores/simulation'
import { useWebSocket } from '../composables/useWebSocket'
const route = useRoute()
const store = useSimulationStore()
const { messages, connected, send } = useWebSocket('ws://localhost:8000/ws')
const playerInput = ref('')
const characterId = route.params.characterId as string
onMounted(async () => { await store.fetchAgents(); await store.fetchStatus() })
function sendAction() { if(!playerInput.value.trim()) return; send({type:'player_action',action:{type:'dialogue',content:playerInput.value}}); playerInput.value='' }
</script>
<template>
  <div class="game-container">
    <header><h1>桌游小镇 - 扮演: {{characterId}}</h1><span :class="['status',connected?'online':'offline']">{{connected?'已连接':'断开'}}</span><span>回合: {{store.turn}}</span></header>
    <div class="main-area">
      <aside class="agent-panel"><div v-for="a in store.agents" :key="a.id" class="agent-card"><strong>{{a.name}}</strong><span class="agent-class">{{a.class}}</span></div></aside>
      <section class="event-stream"><div v-for="(m,i) in messages" :key="i" class="event-item">{{m}}</div></section>
    </div>
    <footer class="input-area"><input v-model="playerInput" @keyup.enter="sendAction" placeholder="输入你的回复..."/><button @click="sendAction">发送</button></footer>
  </div>
</template>
<style scoped>
.game-container{display:flex;flex-direction:column;height:100vh}
header{padding:10px 20px;background:#1a1a2e;color:white;display:flex;gap:20px;align-items:center}
.status{padding:2px 8px;border-radius:4px;font-size:12px}
.online{background:#4caf50}.offline{background:#f44336}
.main-area{display:flex;flex:1;overflow:hidden}
.agent-panel{width:200px;padding:10px;background:#f5f5f5;overflow-y:auto}
.agent-card{padding:8px;margin-bottom:8px;background:white;border-radius:6px}
.agent-class{display:block;font-size:12px;color:#666}
.event-stream{flex:1;padding:20px;overflow-y:auto}
.event-item{padding:8px 0;border-bottom:1px solid #eee}
.input-area{padding:10px 20px;background:#f0f0f0;display:flex;gap:10px}
.input-area input{flex:1;padding:8px 12px;border:1px solid #ccc;border-radius:4px}
.input-area button{padding:8px 20px;background:#409eff;color:white;border:none;border-radius:4px;cursor:pointer}
</style>
