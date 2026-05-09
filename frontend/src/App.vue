<script setup lang="ts">
import { ref, onMounted } from 'vue'

interface Particle {
  id: number
  x: number
  delay: number
  duration: number
  size: number
}

const particles = ref<Particle[]>([])

onMounted(() => {
  particles.value = Array.from({ length: 20 }, (_, i) => ({
    id: i,
    x: Math.random() * 100,
    delay: Math.random() * 15,
    duration: 12 + Math.random() * 18,
    size: 1 + Math.random() * 2.5,
  }))
})
</script>

<template>
  <div class="app-root">
    <!-- Ambient dust particles -->
    <div class="dust-field" aria-hidden="true">
      <span
        v-for="p in particles"
        :key="p.id"
        class="dust"
        :style="{
          left: p.x + '%',
          animationDelay: p.delay + 's',
          animationDuration: p.duration + 's',
          width: p.size + 'px',
          height: p.size + 'px',
        }"
      />
    </div>

    <!-- Vignette overlay -->
    <div class="vignette" aria-hidden="true" />

    <router-view v-slot="{ Component }">
      <transition name="page" mode="out-in">
        <component :is="Component" />
      </transition>
    </router-view>
  </div>
</template>

<style scoped>
.app-root {
  min-height: 100vh;
  position: relative;
}

/* --- Dust particles --- */
.dust-field {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 100;
  overflow: hidden;
}

.dust {
  position: absolute;
  bottom: -10px;
  background: radial-gradient(circle, rgba(212, 168, 67, 0.6), transparent);
  border-radius: 50%;
  animation: dustFloat linear infinite;
}

/* --- Vignette --- */
.vignette {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 99;
  background: radial-gradient(
    ellipse at center,
    transparent 50%,
    rgba(10, 8, 14, 0.5) 100%
  );
}

/* --- Page transition --- */
.page-enter-active {
  animation: fadeInUp 0.5s ease-out;
}
.page-leave-active {
  animation: fadeIn 0.25s ease-in reverse;
}
</style>
