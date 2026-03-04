<template>
  <div class="layout">
    <div class="container" style="padding: 16px;">
      <BreadcrumbNav />
      <div style="margin-top: 12px;">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script>
import BreadcrumbNav from '@/components/BreadcrumbNav.vue'
export default {
  name: 'Layout',
  components: { BreadcrumbNav }
}
</script>
