<template>
  <div class="loading-overlay" v-if="loading">
    <div class="spinner"></div>
    <p>{{ loadingText }}</p>
  </div>
  </template>

<script>
export default {
  name: 'LoadingSpinner',
  props: {
    loading: Boolean,
    loadingText: { type: String, default: '加载中...' }
  }
}
</script>

<style scoped>
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  flex-direction: column;
  z-index: 9999;
}
.spinner {
  border: 4px solid #f3f3f3;
  border-top: 4px solid var(--primary-color);
  border-radius: 50%;
  width: 40px;
  height: 40px;
  animation: spin 1s linear infinite;
}
@keyframes spin {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}
</style>
