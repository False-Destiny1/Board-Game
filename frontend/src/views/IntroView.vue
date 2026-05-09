<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
const characterId = route.params.characterId as string
const ready = ref(false)

const worldLore = `在大陆的边缘，有一座被遗忘的小镇——"桌游小镇"。
这里曾是贸易商路的枢纽，如今却因战乱与魔物侵袭而日渐衰落。
八位命运交织的旅人在此相遇，他们的选择将决定小镇的未来。`

const characterData: Record<string, {
  name: string; icon: string; cls: string; color: string;
  personality: string; backstory: string; goal: string; quote: string
}> = {
  aera: { name: '艾拉', icon: '🏹', cls: '游侠 / 队长', color: '#3a6b3a', personality: '冷静、有责任感、偶尔独断', backstory: '曾是王国卫队的队长，因一次任务失败而离开军队。那场任务中，她被迫在救队友和完成使命之间做出选择——她选择了队友，却因此背负了叛徒的罪名。', goal: '带领小队完成冒险，洗刷冤屈', quote: '每一支箭都承载着我的誓言' },
  kane: { name: '凯恩', icon: '⚔️', cls: '战士', color: '#8b3a3a', personality: '暴躁、忠诚、直言不讳', backstory: '出身铁匠世家，却天生有一副暴脾气。曾因打伤领主的儿子而被逐出家乡，从此浪迹天涯。他从不后悔，因为他打的那个人确实欠揍。', goal: '找到一个值得为之战斗的理由', quote: '拳头不会说谎' },
  lina: { name: '莉娜', icon: '📖', cls: '法师', color: '#5a3a7a', personality: '聪明、傲慢、求知若渴', backstory: '天才法师，十二岁便掌握了三环法术。但她的骄傲让她在学院树敌无数，最终被陷害逐出。她坚信真相隐藏在被禁止的知识之中。', goal: '寻找失落的古代魔法典籍', quote: '无知才是最大的罪过' },
  tom: { name: '汤姆', icon: '🗡️', cls: '盗贼', color: '#6b5a3a', personality: '幽默、机灵、难以捉摸', backstory: '孤儿出身，在街头摸爬滚打长大。他偷过贵族的珠宝，也偷过乞丐的最后一块面包。但没有人知道，他偷东西从来不是为了钱。', goal: '偷到一样真正有价值的东西', quote: '最好的藏身处是聚光灯下' },
  sera: { name: '塞拉', icon: '✨', cls: '牧师', color: '#3a5a7a', personality: '善良、优柔、总想让所有人满意', backstory: '神殿长大的孤儿，将神明的教诲视为人生信条。但当她第一次面对真正的邪恶时，她发现慈悲有时需要比刀剑更大的勇气。', goal: '用信仰治愈这个破碎的世界', quote: '光明不弃暗影，慈悲不分敌友' },
  gron: { name: '格隆', icon: '🪓', cls: '野蛮人', color: '#6b3a2a', personality: '单纯、暴躁、说到做到', backstory: '来自北方蛮族部落，从小在冰天雪地中磨砺。他的部落被南方势力灭亡，他带着族人的战斧踏上复仇之路。简单直接，但绝非愚蠢。', goal: '为部落复仇', quote: '道理讲不通？那就打到通' },
  vela: { name: '薇拉', icon: '🎵', cls: '吟游诗人', color: '#7a3a5a', personality: '浪漫、八卦、知道所有人的秘密', backstory: '流浪诗人，在无数酒馆和城堡中弹唱。她用歌声交换故事，用故事编织人脉。在她的琴弦之下，没有秘密能隐藏太久。', goal: '创作一首传唱百年的史诗', quote: '每首歌里都藏着一个真相' },
  darl: { name: '达尔', icon: '🛡️', cls: '圣骑士', color: '#3a4a6b', personality: '正直、固执、绝不妥协', backstory: '曾是圣殿骑士团的精英，因拒绝执行屠村命令而被除名。他相信正义不应有例外，哪怕这意味着与全世界为敌。', goal: '重建圣骑士的荣光', quote: '正义或许迟到，但从不缺席' },
}

const char = characterData[characterId] ?? { name: characterId, icon: '?', cls: '未知', color: '#555', personality: '', backstory: '', goal: '', quote: '' }

onMounted(() => {
  setTimeout(() => { ready.value = true }, 100)
})

function enterGame() {
  router.push({ name: 'game', params: { characterId } })
}

function goBack() {
  router.push({ name: 'select' })
}
</script>

<template>
  <div class="intro-page">
    <!-- Background glow -->
    <div class="bg-glow" :style="{ background: `radial-gradient(ellipse at center, ${char.color}22, transparent 70%)` }" />

    <!-- Back button -->
    <button class="back-btn" @click="goBack">
      <span>&#x2190;</span>
      <span>重新选择</span>
    </button>

    <div :class="['intro-content', { ready }]">
      <!-- World lore -->
      <section class="lore-section">
        <div class="ornament">&#x2726; &#x2726; &#x2726;</div>
        <h1 class="lore-title">序 章</h1>
        <div class="lore-divider" />
        <p class="lore-text" v-for="(line, i) in worldLore.split('\n')" :key="i">{{ line }}</p>
      </section>

      <!-- Character intro -->
      <section class="char-section">
        <div class="char-card">
          <div class="char-icon-wrap" :style="{ borderColor: char.color + '60' }">
            <span class="char-icon">{{ char.icon }}</span>
          </div>
          <h2 class="char-name">{{ char.name }}</h2>
          <span class="char-cls">{{ char.cls }}</span>
          <div class="char-divider" />
          <p class="char-quote">&ldquo;{{ char.quote }}&rdquo;</p>

          <div class="char-details">
            <div class="detail-block">
              <span class="detail-label">性格</span>
              <p class="detail-text">{{ char.personality }}</p>
            </div>
            <div class="detail-block">
              <span class="detail-label">过往</span>
              <p class="detail-text">{{ char.backstory }}</p>
            </div>
            <div class="detail-block">
              <span class="detail-label">目标</span>
              <p class="detail-text">{{ char.goal }}</p>
            </div>
          </div>
        </div>
      </section>

      <!-- Enter button -->
      <section class="enter-section">
        <button class="enter-btn" @click="enterGame">
          <span class="enter-text">踏入小镇</span>
          <span class="enter-arrow">&#x2192;</span>
        </button>
      </section>
    </div>
  </div>
</template>

<style scoped>
.intro-page {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 3rem 2rem;
  position: relative;
}

/* --- Back button --- */
.back-btn {
  position: fixed;
  top: 1.25rem;
  left: 1.25rem;
  display: flex;
  align-items: center;
  gap: 0.4rem;
  background: var(--bg-card);
  border: 1px solid var(--border-dark);
  border-radius: var(--radius-md);
  padding: 0.5rem 1rem;
  font-family: var(--font-display);
  font-size: 0.75rem;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.2s;
  z-index: 10;
}

.back-btn:hover {
  border-color: var(--border-gold);
  color: var(--gold);
  background: var(--bg-card-hover);
}

.back-btn span:first-child {
  font-size: 1rem;
  transition: transform 0.2s;
}

.back-btn:hover span:first-child {
  transform: translateX(-2px);
}

.bg-glow {
  position: fixed;
  inset: 0;
  pointer-events: none;
  opacity: 0.6;
}

.intro-content {
  max-width: 640px;
  width: 100%;
  opacity: 0;
  transform: translateY(20px);
  transition: all 1s ease-out;
}

.intro-content.ready {
  opacity: 1;
  transform: translateY(0);
}

/* --- Lore section --- */
.lore-section {
  text-align: center;
  margin-bottom: 3rem;
}

.lore-title {
  font-family: var(--font-display);
  font-size: 2.5rem;
  font-weight: 900;
  letter-spacing: 0.2em;
  color: var(--parchment);
  text-shadow: 0 0 40px rgba(212, 168, 67, 0.2);
  margin: 0.75rem 0;
}

.lore-divider {
  width: 60px;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--gold-dim), transparent);
  margin: 1rem auto;
}

.lore-text {
  font-family: var(--font-body);
  font-size: 1.05rem;
  line-height: 1.8;
  color: var(--text-secondary);
  font-style: italic;
  margin: 0.25rem 0;
}

/* --- Character card --- */
.char-section {
  margin-bottom: 2.5rem;
}

.char-card {
  background: var(--bg-card);
  border: 1px solid var(--border-dark);
  border-radius: var(--radius-lg);
  padding: 2.5rem 2rem;
  text-align: center;
  position: relative;
}

.char-card::before,
.char-card::after {
  content: '';
  position: absolute;
  width: 20px;
  height: 20px;
  border-color: var(--gold-dim);
  border-style: solid;
  opacity: 0.4;
}
.char-card::before {
  top: 8px; left: 8px;
  border-width: 1px 0 0 1px;
}
.char-card::after {
  bottom: 8px; right: 8px;
  border-width: 0 1px 1px 0;
}

.char-icon-wrap {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  border: 2px solid;
  background: var(--bg-panel);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 1rem;
  animation: sealStamp 0.6s ease-out;
}

.char-icon {
  font-size: 2.2rem;
  filter: drop-shadow(0 2px 6px rgba(0, 0, 0, 0.4));
}

.char-name {
  font-family: var(--font-display);
  font-size: 1.8rem;
  font-weight: 700;
  color: var(--parchment);
  margin-bottom: 0.2rem;
}

.char-cls {
  font-family: var(--font-accent);
  font-size: 0.9rem;
  color: var(--gold-dim);
  letter-spacing: 0.1em;
}

.char-divider {
  width: 40px;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--gold-dim), transparent);
  margin: 1rem auto;
}

.char-quote {
  font-family: var(--font-body);
  font-style: italic;
  font-size: 1rem;
  color: var(--text-muted);
  margin-bottom: 1.5rem;
}

.char-details {
  text-align: left;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.detail-block {
  padding-left: 1rem;
  border-left: 2px solid var(--border-dark);
}

.detail-label {
  font-family: var(--font-display);
  font-size: 0.7rem;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  color: var(--gold-dim);
  display: block;
  margin-bottom: 0.2rem;
}

.detail-text {
  font-size: 0.9rem;
  line-height: 1.6;
  color: var(--text-primary);
}

/* --- Enter button --- */
.enter-section {
  text-align: center;
}

.enter-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.6rem;
  background: linear-gradient(135deg, var(--gold-dim), var(--gold));
  color: var(--ink);
  border: none;
  border-radius: var(--radius-md);
  padding: 0.85rem 2.5rem;
  font-family: var(--font-display);
  font-size: 1rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  cursor: pointer;
  transition: all 0.3s;
}

.enter-btn:hover {
  background: linear-gradient(135deg, var(--gold), var(--gold-bright));
  box-shadow: 0 8px 30px rgba(212, 168, 67, 0.3);
  transform: translateY(-2px);
}

.enter-btn:active {
  transform: translateY(0) scale(0.97);
}

.enter-arrow {
  font-size: 1.2rem;
  transition: transform 0.3s;
}

.enter-btn:hover .enter-arrow {
  transform: translateX(4px);
}

/* --- Responsive --- */
@media (max-width: 600px) {
  .intro-page {
    padding: 2rem 1.25rem;
  }
  .lore-title {
    font-size: 1.8rem;
  }
  .char-card {
    padding: 2rem 1.25rem;
  }
}
</style>
