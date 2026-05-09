<script setup lang="ts">
import { useRouter } from 'vue-router'
import { ref } from 'vue'

const router = useRouter()
const hoveredId = ref<string | null>(null)
const starting = ref(false)

interface Character {
  id: string
  name: string
  cls: string
  desc: string
  icon: string
  color: string
  motto: string
}

const chars: Character[] = [
  { id: 'aera', name: '艾拉', cls: '游侠 / 队长', desc: '冷静负责的领导者，永远把队伍放在第一位', icon: '🏹', color: '#3a6b3a', motto: '弓在弦上，心如止水' },
  { id: 'kane', name: '凯恩', cls: '战士', desc: '暴躁忠诚的副手，用拳头解决问题', icon: '⚔️', color: '#8b3a3a', motto: '剑锋所指，义无反顾' },
  { id: 'lina', name: '莉娜', cls: '法师', desc: '聪明傲慢的知识权威，不屑于解释', icon: '📖', color: '#5a3a7a', motto: '知识即力量，无知即罪过' },
  { id: 'tom', name: '汤姆', cls: '盗贼', desc: '幽默机灵的信任变量，谁都猜不透他', icon: '🗡️', color: '#6b5a3a', motto: '最好的藏身处是聚光灯下' },
  { id: 'sera', name: '塞拉', cls: '牧师', desc: '善良优柔的调解者，总想让所有人满意', icon: '✨', color: '#3a5a7a', motto: '光明不弃暗影，慈悲不分敌友' },
  { id: 'gron', name: '格隆', cls: '野蛮人', desc: '单纯暴躁的武力担当，说到做到', icon: '🪓', color: '#6b3a2a', motto: '道理讲不通？那就打到通' },
  { id: 'vela', name: '薇拉', cls: '吟游诗人', desc: '浪漫八卦的信息中枢，知道所有秘密', icon: '🎵', color: '#7a3a5a', motto: '每首歌里都藏着一个真相' },
  { id: 'darl', name: '达尔', cls: '圣骑士', desc: '正直固执的道德标杆，绝不妥协', icon: '🛡️', color: '#3a4a6b', motto: '正义或许迟到，但从不缺席' },
]

async function select(id: string) {
  if (starting.value) return
  starting.value = true
  try {
    await fetch(`http://localhost:8000/api/simulation/start?character_id=${id}`, { method: 'POST' })
  } catch { /* ignore */ }
  router.push({ name: 'intro', params: { characterId: id } })
}
</script>

<template>
  <div class="select-page">
    <!-- Background glow -->
    <div class="bg-glow" aria-hidden="true" />

    <!-- Header -->
    <header class="select-header">
      <div class="ornament">&#x2726; &#x2726; &#x2726;</div>
      <h1 class="title">桌 游 小 镇</h1>
      <p class="subtitle">BOARD GAME TOWN</p>
      <div class="divider" />
      <p class="prompt">选择你的角色，踏入这片命运交织的土地</p>
    </header>

    <!-- Character grid -->
    <div class="character-grid">
      <button
        v-for="(c, idx) in chars"
        :key="c.id"
        class="character-card"
        :class="{ hovered: hoveredId === c.id }"
        :style="{ '--accent': c.color, '--delay': idx * 0.06 + 's' }"
        @mouseenter="hoveredId = c.id"
        @mouseleave="hoveredId = null"
        @click="select(c.id)"
      >
        <!-- Corner ornaments -->
        <span class="corner tl" /><span class="corner tr" />
        <span class="corner bl" /><span class="corner br" />

        <!-- Seal / icon -->
        <div class="card-seal">
          <span class="seal-icon">{{ c.icon }}</span>
        </div>

        <!-- Info -->
        <h3 class="card-name">{{ c.name }}</h3>
        <span class="card-class">{{ c.cls }}</span>
        <div class="card-divider" />
        <p class="card-desc">{{ c.desc }}</p>
        <p class="card-motto">&ldquo;{{ c.motto }}&rdquo;</p>
      </button>
    </div>

    <!-- Footer -->
    <footer class="select-footer">
      <div class="ornament" style="font-size: 0.9rem">&#x2726;</div>
      <p class="footer-text">每一次选择，都将改写小镇的命运</p>
    </footer>
  </div>
</template>

<style scoped>
.select-page {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 3rem 2rem 2rem;
  position: relative;
}

/* --- Background glow --- */
.bg-glow {
  position: fixed;
  top: -30%;
  left: 50%;
  transform: translateX(-50%);
  width: 800px;
  height: 600px;
  background: radial-gradient(
    ellipse,
    rgba(212, 168, 67, 0.06) 0%,
    transparent 70%
  );
  pointer-events: none;
}

/* --- Header --- */
.select-header {
  text-align: center;
  margin-bottom: 2.5rem;
  animation: fadeInUp 0.8s ease-out both;
}

.title {
  font-family: var(--font-display);
  font-size: 3rem;
  font-weight: 900;
  letter-spacing: 0.2em;
  color: var(--parchment);
  text-shadow:
    0 0 40px rgba(212, 168, 67, 0.3),
    0 2px 8px rgba(0, 0, 0, 0.5);
  margin-bottom: 0.25rem;
}

.subtitle {
  font-family: var(--font-display);
  font-size: 0.85rem;
  letter-spacing: 0.4em;
  color: var(--gold-dim);
  text-transform: uppercase;
}

.prompt {
  font-family: var(--font-body);
  font-size: 1.1rem;
  color: var(--text-secondary);
  font-style: italic;
  margin-top: 0.5rem;
}

/* --- Grid --- */
.character-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1.25rem;
  max-width: 960px;
  width: 100%;
}

/* --- Card --- */
.character-card {
  position: relative;
  background: var(--bg-card);
  border: 1px solid var(--border-dark);
  border-radius: var(--radius-lg);
  padding: 2rem 1.25rem 1.5rem;
  cursor: pointer;
  text-align: center;
  transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.4rem;
  animation: fadeInUp 0.6s ease-out both;
  animation-delay: var(--delay);
  font-family: inherit;
  color: inherit;
  outline: none;
  overflow: hidden;
}

.character-card::before {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: var(--radius-lg);
  background: radial-gradient(
    ellipse at center top,
    color-mix(in srgb, var(--accent) 12%, transparent),
    transparent 70%
  );
  opacity: 0;
  transition: opacity 0.35s;
}

.character-card:hover,
.character-card.hovered {
  border-color: color-mix(in srgb, var(--accent) 50%, var(--gold-dim));
  transform: translateY(-6px);
  box-shadow:
    0 12px 40px rgba(0, 0, 0, 0.4),
    0 0 30px color-mix(in srgb, var(--accent) 15%, transparent);
}

.character-card:hover::before,
.character-card.hovered::before {
  opacity: 1;
}

.character-card:active {
  transform: translateY(-2px) scale(0.98);
}

/* --- Corner ornaments --- */
.corner {
  position: absolute;
  width: 12px;
  height: 12px;
  border-color: var(--gold-dim);
  border-style: solid;
  opacity: 0.4;
  transition: opacity 0.35s;
}
.corner.tl { top: 6px; left: 6px; border-width: 1px 0 0 1px; }
.corner.tr { top: 6px; right: 6px; border-width: 1px 1px 0 0; }
.corner.bl { bottom: 6px; left: 6px; border-width: 0 0 1px 1px; }
.corner.br { bottom: 6px; right: 6px; border-width: 0 1px 1px 0; }

.character-card:hover .corner {
  opacity: 0.8;
  border-color: var(--gold);
}

/* --- Seal --- */
.card-seal {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: radial-gradient(
    circle,
    color-mix(in srgb, var(--accent) 20%, var(--bg-panel)),
    var(--bg-panel)
  );
  border: 2px solid color-mix(in srgb, var(--accent) 30%, var(--border-dark));
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 0.5rem;
  transition: all 0.35s;
  position: relative;
  z-index: 1;
}

.character-card:hover .card-seal {
  border-color: color-mix(in srgb, var(--accent) 60%, var(--gold));
  box-shadow: 0 0 20px color-mix(in srgb, var(--accent) 25%, transparent);
  animation: sealStamp 0.5s ease-out;
}

.seal-icon {
  font-size: 1.8rem;
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.4));
}

/* --- Card text --- */
.card-name {
  font-family: var(--font-display);
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--parchment);
  position: relative;
  z-index: 1;
}

.card-class {
  font-family: var(--font-accent);
  font-size: 0.8rem;
  color: var(--gold-dim);
  letter-spacing: 0.1em;
  position: relative;
  z-index: 1;
}

.card-divider {
  width: 40px;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--gold-dim), transparent);
  margin: 0.4rem 0;
  position: relative;
  z-index: 1;
}

.card-desc {
  font-size: 0.85rem;
  color: var(--text-secondary);
  line-height: 1.5;
  position: relative;
  z-index: 1;
}

.card-motto {
  font-family: var(--font-body);
  font-style: italic;
  font-size: 0.78rem;
  color: var(--text-muted);
  margin-top: 0.3rem;
  position: relative;
  z-index: 1;
}

/* --- Footer --- */
.select-footer {
  margin-top: 3rem;
  text-align: center;
  animation: fadeInUp 0.8s ease-out 0.6s both;
}

.footer-text {
  font-family: var(--font-body);
  font-style: italic;
  color: var(--text-muted);
  font-size: 0.9rem;
}

/* --- Responsive --- */
@media (max-width: 900px) {
  .character-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .title {
    font-size: 2rem;
    letter-spacing: 0.1em;
  }
}

@media (max-width: 500px) {
  .character-grid {
    grid-template-columns: 1fr;
    max-width: 320px;
  }
  .select-page {
    padding: 2rem 1rem;
  }
}
</style>
