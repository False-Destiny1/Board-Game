<script setup lang="ts">
import { useRouter } from 'vue-router'
const router = useRouter()
const chars = [
  {id:'aera',name:'艾拉',cls:'游侠/队长',desc:'冷静负责的领导者',icon:'🏹'},
  {id:'kane',name:'凯恩',cls:'战士',desc:'暴躁忠诚的副手',icon:'⚔️'},
  {id:'lina',name:'莉娜',cls:'法师',desc:'聪明傲慢的知识权威',icon:'📖'},
  {id:'tom',name:'汤姆',cls:'盗贼',desc:'幽默机灵的信任变量',icon:'🗡️'},
  {id:'sera',name:'塞拉',cls:'牧师',desc:'善良优柔的调解者',icon:'✨'},
  {id:'gron',name:'格隆',cls:'野蛮人',desc:'单纯暴躁的武力担当',icon:'🪓'},
  {id:'vela',name:'薇拉',cls:'吟游诗人',desc:'浪漫八卦的信息中枢',icon:'🎵'},
  {id:'darl',name:'达尔',cls:'圣骑士',desc:'正直固执的道德标杆',icon:'🛡️'},
]
async function select(id: string) {
  await fetch('http://localhost:8000/api/simulation/start', {method:'POST'})
  router.push({name:'game',params:{characterId:id}})
}
</script>
<template>
  <div class="select-container">
    <h1>桌游小镇 - 选择你的角色</h1>
    <div class="character-grid">
      <div v-for="c in chars" :key="c.id" class="character-card" @click="select(c.id)">
        <span class="icon">{{c.icon}}</span>
        <h3>{{c.name}}</h3>
        <p class="cls">{{c.cls}}</p>
        <p class="desc">{{c.desc}}</p>
      </div>
    </div>
  </div>
</template>
<style scoped>
.select-container{max-width:900px;margin:0 auto;padding:40px 20px;text-align:center}
.character-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:20px;margin-top:30px}
.character-card{border:2px solid #333;border-radius:12px;padding:20px;cursor:pointer;transition:all .2s}
.character-card:hover{border-color:#409eff;transform:translateY(-4px)}
.icon{font-size:48px}
</style>
