<script setup lang="ts">
import { onMounted, ref, nextTick, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useSimulationStore } from '../stores/simulation'
import { useWebSocket } from '../composables/useWebSocket'

const route = useRoute()
const store = useSimulationStore()
const { messages, connected, send } = useWebSocket('ws://localhost:8000/ws')
const playerInput = ref('')
const streamEl = ref<HTMLElement | null>(null)
const characterId = route.params.characterId as string
const inputFocused = ref(false)

const characterNames: Record<string, string> = {
  aera: '艾拉', kane: '凯恩', lina: '莉娜', tom: '汤姆',
  sera: '塞拉', gron: '格隆', vela: '薇拉', darl: '达尔',
}
const characterIcons: Record<string, string> = {
  aera: '🏹', kane: '⚔️', lina: '📖', tom: '🗡️',
  sera: '✨', gron: '🪓', vela: '🎵', darl: '🛡️',
}

const currentCharName = computed(() => characterNames[characterId] ?? characterId)
const currentCharIcon = computed(() => characterIcons[characterId] ?? '?')

onMounted(async () => {
  await store.fetchAgents()
  await store.fetchStatus()
})

watch(messages, async () => {
  await nextTick()
  if (streamEl.value) {
    streamEl.value.scrollTop = streamEl.value.scrollHeight
  }
}, { deep: true })

function sendAction() {
  const text = playerInput.value.trim()
  if (!text) return
  messages.value.push({ type: 'player_action', content: text, sender: 'player' })
  send({ type: 'player_action', action: { type: 'dialogue', content: text } })
  playerInput.value = ''
  nextTick(() => {
    if (streamEl.value) streamEl.value.scrollTop = streamEl.value.scrollHeight
  })
}
</script>

<template>
  <div class="game-page">
    <!-- Top bar -->
    <header class="top-bar">
      <div class="bar-left">
        <span class="bar-icon">{{ currentCharIcon }}</span>
        <div class="bar-title">
          <h1>桌游小镇</h1>
          <span class="bar-role">扮演: {{ currentCharName }}</span>
        </div>
      </div>
      <div class="bar-right">
        <div class="bar-stat">
          <span class="stat-label">回合</span>
          <span class="stat-value">{{ store.turn }}</span>
        </div>
        <div class="bar-stat">
          <span class="stat-label">状态</span>
          <span class="stat-value">{{ store.state === 'running' ? '进行中' : store.state }}</span>
        </div>
        <span :class="['conn-badge', connected ? 'online' : 'offline']">
          <span class="conn-dot" />
          {{ connected ? '已连接' : '断开' }}
        </span>
      </div>
    </header>

    <div class="game-body">
      <!-- Agent sidebar -->
      <aside class="sidebar">
        <div class="sidebar-header">
          <h2>角色</h2>
          <span class="agent-count">{{ store.agents.length }}</span>
        </div>
        <div class="divider" />
        <div class="agent-list">
          <div
            v-for="a in store.agents"
            :key="a.id"
            class="agent-row"
          >
            <div class="agent-avatar">
              {{ characterIcons[a.id] ?? '?' }}
            </div>
            <div class="agent-info">
              <span class="agent-name">{{ a.name }}</span>
              <span class="agent-class">{{ a.class || a.character_class || '未知' }}</span>
            </div>
          </div>
        </div>
      </aside>

      <!-- Event stream -->
      <main class="stream-area">
        <div class="stream-header">
          <h2>事件记录</h2>
          <span class="msg-count">{{ messages.length }} 条</span>
        </div>
        <div class="divider" />

        <div ref="streamEl" class="stream-scroll">
          <div v-if="messages.length === 0" class="stream-empty">
            <span class="empty-icon">&#x2726;</span>
            <p>等待事件发生&hellip;</p>
            <p class="empty-hint">小镇正在醒来，故事即将开始</p>
          </div>

          <div
            v-for="(m, i) in messages"
            :key="i"
            :class="['event-card', { 'player-msg': m.sender === 'player' }]"
            :style="{ animationDelay: Math.min(i * 0.03, 0.3) + 's' }"
          >
            <div class="event-marker" />
            <div class="event-body">
              <span v-if="typeof m === 'object' && m.type && m.sender !== 'player'" class="event-type">{{ m.type }}</span>
              <span v-if="m.sender === 'player'" class="player-label">{{ currentCharIcon }} {{ currentCharName }}</span>
              <p class="event-text">{{ typeof m === 'string' ? m : (m.content || m.message || JSON.stringify(m)) }}</p>
            </div>
          </div>
        </div>

        <!-- Input area -->
        <div :class="['input-bar', { focused: inputFocused }]">
          <div class="input-ornament">&#x270E;</div>
          <input
            v-model="playerInput"
            placeholder="写下你的行动..."
            @keyup.enter="sendAction"
            @focus="inputFocused = true"
            @blur="inputFocused = false"
          />
          <button class="send-btn" @click="sendAction">
            <span>发送</span>
            <span class="btn-arrow">&#x2192;</span>
          </button>
        </div>
      </main>
    </div>
  </div>
</template>

<style scoped>
.game-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--bg-deep);
}

/* ===== TOP BAR ===== */
.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 1.5rem;
  height: 56px;
  background: var(--bg-panel);
  border-bottom: 1px solid var(--border-dark);
  flex-shrink: 0;
  animation: fadeIn 0.4s ease-out;
}

.bar-left {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.bar-icon {
  font-size: 1.5rem;
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.4));
}

.bar-title h1 {
  font-size: 1.1rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  line-height: 1.2;
}

.bar-role {
  font-family: var(--font-accent);
  font-size: 0.72rem;
  color: var(--gold-dim);
  letter-spacing: 0.05em;
}

.bar-right {
  display: flex;
  align-items: center;
  gap: 1.25rem;
}

.bar-stat {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.1rem;
}

.stat-label {
  font-size: 0.65rem;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.1em;
  font-family: var(--font-display);
}

.stat-value {
  font-family: var(--font-display);
  font-size: 0.95rem;
  font-weight: 700;
  color: var(--gold);
}

.conn-badge {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.75rem;
  padding: 0.25rem 0.75rem;
  border-radius: 999px;
  border: 1px solid var(--border-dark);
}

.conn-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.conn-badge.online {
  border-color: rgba(58, 107, 58, 0.4);
  color: #6abd6a;
}
.conn-badge.online .conn-dot {
  background: #4caf50;
  box-shadow: 0 0 6px rgba(76, 175, 80, 0.5);
}

.conn-badge.offline {
  border-color: rgba(139, 58, 58, 0.4);
  color: #c55a5a;
}
.conn-badge.offline .conn-dot {
  background: #f44336;
}

/* ===== GAME BODY ===== */
.game-body {
  display: flex;
  flex: 1;
  overflow: hidden;
}

/* ===== SIDEBAR ===== */
.sidebar {
  width: 220px;
  background: var(--bg-panel);
  border-right: 1px solid var(--border-dark);
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  animation: slideInLeft 0.5s ease-out;
}

.sidebar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 1.25rem 0;
}

.sidebar-header h2 {
  font-size: 0.85rem;
  letter-spacing: 0.15em;
  text-transform: uppercase;
}

.agent-count {
  font-family: var(--font-display);
  font-size: 0.75rem;
  color: var(--gold-dim);
  background: var(--bg-card);
  padding: 0.15rem 0.5rem;
  border-radius: 999px;
  border: 1px solid var(--border-dark);
}

.sidebar .divider {
  margin: 0.75rem 1.25rem;
}

.agent-list {
  flex: 1;
  overflow-y: auto;
  padding: 0 0.75rem;
}

.agent-row {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  padding: 0.6rem 0.5rem;
  border-radius: var(--radius-md);
  transition: background 0.2s;
  cursor: default;
}

.agent-row:hover {
  background: var(--bg-card);
}

.agent-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--bg-card);
  border: 1px solid var(--border-dark);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1rem;
  flex-shrink: 0;
}

.agent-info {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.agent-name {
  font-family: var(--font-display);
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--parchment);
}

.agent-class {
  font-size: 0.7rem;
  color: var(--text-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* ===== STREAM AREA ===== */
.stream-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.stream-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 1.5rem 0;
}

.stream-header h2 {
  font-size: 0.85rem;
  letter-spacing: 0.15em;
  text-transform: uppercase;
}

.msg-count {
  font-size: 0.72rem;
  color: var(--text-muted);
  font-family: var(--font-display);
}

.stream-area .divider {
  margin: 0.75rem 1.5rem;
}

/* --- Scroll container --- */
.stream-scroll {
  flex: 1;
  overflow-y: auto;
  padding: 0 1.5rem 1rem;
}

/* --- Empty state --- */
.stream-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  gap: 0.5rem;
  animation: fadeIn 1s ease-out;
}

.empty-icon {
  font-size: 2rem;
  color: var(--gold-dim);
  animation: candleFlicker 3s ease-in-out infinite;
}

.stream-empty p {
  font-family: var(--font-display);
  color: var(--text-muted);
  font-size: 0.9rem;
}

.empty-hint {
  font-family: var(--font-body) !important;
  font-style: italic;
  font-size: 0.8rem !important;
  color: var(--text-muted) !important;
  opacity: 0.6;
}

/* --- Event cards --- */
.event-card {
  display: flex;
  gap: 0.75rem;
  padding: 0.75rem 0;
  border-bottom: 1px solid rgba(42, 37, 48, 0.5);
  animation: fadeInUp 0.4s ease-out both;
}

.event-card:last-child {
  border-bottom: none;
}

.event-marker {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--gold-dim);
  margin-top: 0.45rem;
  flex-shrink: 0;
  opacity: 0.6;
}

.event-body {
  flex: 1;
  min-width: 0;
}

.event-type {
  display: inline-block;
  font-family: var(--font-display);
  font-size: 0.65rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--gold);
  background: rgba(212, 168, 67, 0.08);
  border: 1px solid rgba(212, 168, 67, 0.15);
  padding: 0.1rem 0.5rem;
  border-radius: 999px;
  margin-bottom: 0.3rem;
}

.event-text {
  font-size: 0.9rem;
  line-height: 1.65;
  color: var(--text-primary);
}

/* --- Player message --- */
.event-card.player-msg {
  background: rgba(212, 168, 67, 0.04);
  border-left: 2px solid var(--gold-dim);
  padding-left: 1rem;
  border-radius: 0 var(--radius-md) var(--radius-md) 0;
}

.event-card.player-msg .event-marker {
  background: var(--gold);
  opacity: 0.8;
  box-shadow: 0 0 6px rgba(212, 168, 67, 0.3);
}

.player-label {
  display: inline-block;
  font-family: var(--font-display);
  font-size: 0.7rem;
  font-weight: 600;
  letter-spacing: 0.06em;
  color: var(--gold);
  margin-bottom: 0.2rem;
}

/* ===== INPUT BAR ===== */
.input-bar {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1.5rem;
  background: var(--bg-panel);
  border-top: 1px solid var(--border-dark);
  transition: border-color 0.3s;
  flex-shrink: 0;
}

.input-bar.focused {
  border-top-color: var(--border-gold);
}

.input-ornament {
  font-size: 1.1rem;
  color: var(--gold-dim);
  opacity: 0.5;
}

.input-bar input {
  flex: 1;
  background: var(--bg-input);
  border: 1px solid var(--border-dark);
  border-radius: var(--radius-md);
  padding: 0.6rem 1rem;
  font-family: var(--font-body);
  font-size: 0.95rem;
  color: var(--parchment);
  outline: none;
  transition: border-color 0.3s, box-shadow 0.3s;
}

.input-bar input::placeholder {
  color: var(--text-muted);
  font-style: italic;
}

.input-bar input:focus {
  border-color: var(--border-gold-bright);
  box-shadow: 0 0 12px rgba(212, 168, 67, 0.08);
}

.send-btn {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  background: linear-gradient(135deg, var(--gold-dim), var(--gold));
  color: var(--ink);
  border: none;
  border-radius: var(--radius-md);
  padding: 0.6rem 1.25rem;
  font-family: var(--font-display);
  font-size: 0.8rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  cursor: pointer;
  transition: all 0.25s;
}

.send-btn:hover {
  background: linear-gradient(135deg, var(--gold), var(--gold-bright));
  box-shadow: 0 4px 16px rgba(212, 168, 67, 0.25);
  transform: translateY(-1px);
}

.send-btn:active {
  transform: translateY(0) scale(0.97);
}

.btn-arrow {
  font-size: 1rem;
  transition: transform 0.2s;
}

.send-btn:hover .btn-arrow {
  transform: translateX(2px);
}

/* ===== RESPONSIVE ===== */
@media (max-width: 700px) {
  .sidebar {
    display: none;
  }
  .top-bar {
    padding: 0 1rem;
  }
  .stream-header,
  .stream-scroll,
  .input-bar {
    padding-left: 1rem;
    padding-right: 1rem;
  }
}
</style>
