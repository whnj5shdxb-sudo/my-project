<template>
  <div id="app">
    <LoadingSpinner :loading="isLoading" :loading-text="loadingText" />
    <MainLayout />
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'

import LoadingSpinner from '@/components/LoadingSpinner.vue'
import MainLayout from '@/layouts/MainLayout.vue'

const isLoading = ref(false)
const loadingText = ref('加载中...')

const onHttpStart = () => (isLoading.value = true)
const onHttpEnd = () => (isLoading.value = false)

onMounted(() => {
  window.addEventListener('http:start', onHttpStart)
  window.addEventListener('http:end', onHttpEnd)
})

onBeforeUnmount(() => {
  window.removeEventListener('http:start', onHttpStart)
  window.removeEventListener('http:end', onHttpEnd)
})
</script>

<style scoped>
#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}
</style>
