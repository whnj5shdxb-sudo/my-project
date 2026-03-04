<template>
  <el-breadcrumb separator="/">
    <el-breadcrumb-item v-for="(item, index) in items" :key="index">{{ item }}</el-breadcrumb-item>
  </el-breadcrumb>
</template>

<script>
export default {
  name: 'BreadcrumbNav',
  computed: {
    items() {
      const matched = this.$route.matched.filter(r => r.name)
      return matched.map(r => (r.meta && r.meta.title) || r.name)
    }
  }
}
</script>
