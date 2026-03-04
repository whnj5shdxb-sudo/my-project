<template>
  <div class="layout" :class="{ 'auth-page': isAuthPage }">
    <header v-if="!isAuthPage" class="header">
      <div class="brand">
        <span class="logo">CM</span>
        <span class="brand-text">Cartier&amp;Miller · WS Commercial Suite</span>
      </div>
      <div class="right">
        <div class="lang">
          <button class="lang-btn" :class="{ active: lang === 'zh' }" @click="setLang('zh')">中文</button>
          <span class="sep">/</span>
          <button class="lang-btn" :class="{ active: lang === 'en' }" @click="setLang('en')">EN</button>
        </div>
        <nav v-if="authed" class="nav">
          <router-link to="/">首页</router-link>
          <router-link to="/accounts/import">账号导入</router-link>
          <router-link to="/tags">标签管理</router-link>
          <router-link to="/logs">任务日志</router-link>
          <router-link to="/groups/task">拉群任务</router-link>
          <router-link to="/groups/list">群组列表</router-link>
        </nav>
      </div>
    </header>
    <!-- login page: no top brand -->
    <main class="content">
      <slot />
    </main>
    <footer class="footer">
      <div>© Cartier&amp;Miller · v1.0.0</div>
    </footer>
  </div>
  </template>

<script>
export default {
  data() {
    return { authed: !!localStorage.getItem('token'), lang: localStorage.getItem('lang') || 'zh' }
  },
  computed: {
    isAuthPage() {
      return this.$route.path === '/login'
    }
  },
  mounted() {
    this._onStorage = () => {
      this.authed = !!localStorage.getItem('token')
      this.lang = localStorage.getItem('lang') || 'zh'
    }
    window.addEventListener('storage', this._onStorage)
  },
  unmounted() {
    window.removeEventListener('storage', this._onStorage)
  },
  methods: {
    setLang(l) {
      localStorage.setItem('lang', l)
      this.lang = l
      window.dispatchEvent(new Event('langchange'))
    }
  }
}
</script>

<style scoped>
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.75rem 1rem;
  background: #409eff;
  color: #fff;
  box-shadow: 0 1px 6px rgba(0,0,0,0.06);
}
.brand {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-weight: 600;
}
.logo {
  font-size: 0.95rem;
  background: rgba(255,255,255,0.18);
  border-radius: 6px;
  padding: 2px 6px;
}
.right {
  display: flex;
  align-items: center;
  gap: 1rem;
}
.lang-btn {
  background: transparent;
  border: none;
  color: #fff;
  cursor: pointer;
  padding: 2px 6px;
  border-radius: 6px;
}
.lang-btn.active {
  background: rgba(255,255,255,0.16);
}
.sep {
  opacity: 0.8;
  margin: 0 0.25rem;
}
.nav a {
  margin-left: 1rem;
  padding: 4px 8px;
  border-radius: 6px;
  opacity: 0.96;
}
nav a {
  color: #fff;
  margin-left: 1rem;
  text-decoration: none;
}
.content {
  padding: 2.5rem 1.5rem 3rem;
}
.auth-page .content {
  padding-top: 1rem;
}
.footer {
  text-align: center;
  color: #6b7280;
  font-size: 12px;
  padding: 1rem 0 1.25rem;
}
</style>
