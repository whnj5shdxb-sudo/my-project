<template>
  <div class="setup-container">
    <div class="setup-box">
      <h2>{{ t.title }}</h2>
      <p class="hint">{{ t.hint }}</p>

      <form @submit.prevent="handleSetup">
        <div class="form-group">
          <input v-model="form.username" :placeholder="t.usernamePh" required />
        </div>

        <div class="form-group">
          <input v-model="form.email" type="email" :placeholder="t.emailPh" required />
        </div>

        <div class="form-group">
          <input v-model="form.password" type="password" :placeholder="t.passwordPh" required />
        </div>

        <button type="submit" :disabled="loading">
          {{ loading ? t.creating : t.create }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import http from '@/plugins/http'

const router = useRouter()
const lang = ref<string>(localStorage.getItem('lang') || 'zh')

const zh = {
  title: '初始化管理员账号',
  hint: '首次使用需要创建一个管理员账号，用于后续登录。',
  usernamePh: '管理员用户名',
  emailPh: '管理员邮箱',
  passwordPh: '管理员密码',
  create: '创建并登录',
  creating: '创建中...',
}
const en = {
  title: 'Create Admin Account',
  hint: 'First run requires creating an admin account for future logins.',
  usernamePh: 'Admin username',
  emailPh: 'Admin email',
  passwordPh: 'Admin password',
  create: 'Create and sign in',
  creating: 'Creating...',
}
const t = computed(() => (lang.value === 'en' ? en : zh))

const form = ref({ username: '', email: '', password: '' })
const loading = ref(false)

const handleSetup = async () => {
  loading.value = true
  try {
    const res = await http.post('/auth/setup', form.value)
    localStorage.setItem('token', res.data.token)
    if (res.data.user?.username) localStorage.setItem('username', res.data.user.username)
    if (res.data.user?.email) localStorage.setItem('user_email', res.data.user.email)
    router.replace('/accounts/import')
  } catch (_e) {
    alert(lang.value === 'en' ? 'Setup failed.' : '初始化失败，请重试。')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.setup-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: #fafafa;
}
.setup-box {
  background: #ffffff;
  padding: 2.5rem 2rem;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  width: 100%;
  max-width: 420px;
}
.setup-box h2 {
  text-align: center;
  margin-bottom: 0.75rem;
  font-weight: 700;
  color: #111111;
}
.hint {
  margin: 0 0 1.5rem;
  text-align: center;
  color: #666666;
  font-size: 13px;
  line-height: 1.4;
}
.form-group {
  margin-bottom: 1.25rem;
}
.form-group input {
  width: 100%;
  padding: 1rem;
  border: 1px solid #e5e5e5;
  border-radius: 10px;
  box-sizing: border-box;
  font-size: 15px;
  background: #fafafa;
  color: #111111;
  transition: border-color 0.2s;
}
.form-group input:focus {
  outline: none;
  border-color: #000000;
  background: #ffffff;
}
button {
  width: 100%;
  padding: 1rem;
  background: #000000;
  color: #ffffff;
  border: none;
  border-radius: 10px;
  cursor: pointer;
  font-size: 15px;
  font-weight: 700;
  margin-top: 0.5rem;
}
button:disabled {
  background: #e5e5e5;
  color: #999999;
  cursor: not-allowed;
}
</style>
