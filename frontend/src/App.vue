<template>
  <div style="display: flex; flex-direction: column; min-height: 100vh; background-color: #f3f4f6; position: relative;">
    <!-- Header -->
    <header style="background-color: white; box-shadow: 0 1px 3px rgba(0,0,0,0.1); padding: 1rem 2rem; display: flex; justify-content: space-between; align-items: center;">
      <div style="display: flex; align-items: center; gap: 1rem;">
        <h1 style="font-size: 1.5rem; font-weight: bold; color: #111827;">📚 RAG Knowledge Base</h1>
      </div>
      <span style="color: #6b7280; font-size: 0.875rem;">{{ ragStore.documentCount }} documents</span>
    </header>

    <!-- Floating Settings Button (when minimized) -->
    <button
      v-if="!showSettings"
      @click="showSettings = true"
      style="
        position: fixed;
        left: 1rem;
        top: 50%;
        transform: translateY(-50%);
        padding: 0.75rem;
        background-color: #3b82f6;
        color: white;
        border: none;
        border-radius: 8px;
        cursor: pointer;
        font-size: 1.5rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        z-index: 1000;
        display: flex;
        align-items: center;
        justify-content: center;
        width: 50px;
        height: 50px;
        transition: all 0.2s;
      "
      @mouseover="$event.target.style.backgroundColor='#2563eb'; $event.target.style.transform='translateY(-50%) scale(1.1)'"
      @mouseout="$event.target.style.backgroundColor='#3b82f6'; $event.target.style.transform='translateY(-50%) scale(1)'"
      title="Ouvrir les paramètres"
    >
      ⚙️
    </button>

    <!-- Floating Settings Panel -->
    <transition name="slide-fade">
      <div
        v-if="showSettings"
        style="
          position: fixed;
          left: 0;
          top: 80px;
          bottom: 0;
          width: 350px;
          background-color: white;
          box-shadow: 4px 0 12px rgba(0,0,0,0.15);
          z-index: 999;
          overflow-y: auto;
          display: flex;
          flex-direction: column;
        "
      >
        <SettingsPanel @toggle="showSettings = false" />
      </div>
    </transition>

    <!-- Overlay (when settings open) -->
    <transition name="fade">
      <div
        v-if="showSettings"
        @click="showSettings = false"
        style="
          position: fixed;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          background-color: rgba(0, 0, 0, 0.3);
          z-index: 998;
        "
      ></div>
    </transition>

    <!-- Main Content -->
    <main style="flex: 1; padding: 2rem; overflow: auto;">
      <div style="
        max-width: 1600px;
        margin: 0 auto;
        display: grid;
        grid-template-columns: 350px 1fr;
        gap: 1.5rem;
        height: calc(100vh - 120px);
      ">
        <!-- Documents Panel -->
        <div style="background-color: white; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); overflow: hidden; display: flex; flex-direction: column;">
          <DocumentPanel />
        </div>

        <!-- Query Panel -->
        <div style="background-color: white; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); overflow: hidden; display: flex; flex-direction: column;">
          <QueryPanel />
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRAGStore } from './stores/rag'
import DocumentPanel from './components/DocumentPanel.vue'
import QueryPanel from './components/QueryPanel.vue'
import SettingsPanel from './components/SettingsPanel.vue'

const ragStore = useRAGStore()
const showSettings = ref(false)

onMounted(async () => {
  await ragStore.loadDocuments()
  await ragStore.loadStats()
})
</script>

<style scoped>
/* Slide fade animation for settings panel */
.slide-fade-enter-active {
  transition: all 0.3s ease-out;
}

.slide-fade-leave-active {
  transition: all 0.2s ease-in;
}

.slide-fade-enter-from {
  transform: translateX(-100%);
  opacity: 0;
}

.slide-fade-leave-to {
  transform: translateX(-100%);
  opacity: 0;
}

/* Fade animation for overlay */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
