<template>
  <div class="login-container">
    <div class="login-box">
      <h2>{{ t.title }}</h2>

      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <input
            v-model="form.username"
            :placeholder="t.usernamePh"
            required
          />
        </div>

        <div class="form-group">
          <input
            v-model="form.password"
            type="password"
            :placeholder="t.passwordPh"
            required
          />
        </div>

        <button type="submit" :disabled="loading">
          {{ loading ? t.signingIn : t.signIn }}
        </button>
      </form>

    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { login } from '@/api/auth'

const lang = ref<string>(localStorage.getItem('lang') || 'zh')

const onLangChange = () => (lang.value = localStorage.getItem('lang') || 'zh')
window.addEventListener('langchange', onLangChange)
window.addEventListener('storage', onLangChange)

onMounted(() => {
  lang.value = localStorage.getItem('lang') || 'zh'
})
onBeforeUnmount(() => {
  window.removeEventListener('langchange', onLangChange)
  window.removeEventListener('storage', onLangChange)
})

const zh = {
  title: '用户登录',
  usernamePh: '用户名',
  passwordPh: '密码',
  signIn: '登录',
  signingIn: '登录中...',
  register: '注册账号',
  forgot: '忘记密码',
}
const en = {
  title: 'Sign In',
  usernamePh: 'Username',
  passwordPh: 'Password',
  signIn: 'Sign In',
  signingIn: 'Signing in...',
  register: 'Create Account',
  forgot: 'Forgot Password',
}
const t = computed(() => (lang.value === 'en' ? en : zh))

const form = ref({
  username: '',
  password: '',
})

const loading = ref(false)
const router = useRouter()

const handleLogin = async () => {
  if (!form.value.username || !form.value.password) return

  loading.value = true
  try {
    const res = await login(form.value)
    localStorage.setItem('token', res.token)
    const url = new URL(window.location.href)
    const redirect = url.searchParams.get('redirect') || '/accounts/import'
    router.push(redirect)
  } catch (err: any) {
    const msg =
      lang.value === 'en'
        ? 'Login failed, please check your credentials.'
        : '登录失败，请检查用户名和密码。'
    alert(msg)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: #fafafa;
}
.login-box {
  background: #ffffff;
  padding: 2.5rem 2rem;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  width: 100%;
  max-width: 360px;
}
.login-box h2 {
  text-align: center;
  margin-bottom: 2rem;
  font-weight: 600;
  color: #111111;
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
.form-group input::placeholder {
  color: #999999;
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
  font-weight: 600;
  margin-top: 1rem;
  transition: transform 0.1s, background-color 0.2s;
}
button:hover:not(:disabled) {
  background: #222222;
}
button:active:not(:disabled) {
  transform: scale(0.98);
}
button:disabled {
  background: #e5e5e5;
  color: #999999;
  cursor: not-allowed;
}
.links {
  text-align: center;
  margin-top: 1.5rem;
}
.links a {
  color: #000000;
  text-decoration: none;
  font-weight: 500;
}
.links a:hover {
  text-decoration: underline;
}
.divider {
  margin: 0 0.5rem;
  color: #e5e5e5;
}
</style>
