<template>
  <div class="login-container">
    <div class="login-box">
      <h2>{{ t.title }}</h2>

      <div class="mode-switch">
        <button :class="{ active: mode === 'password' }" @click="mode = 'password'">{{ t.passwordMode }}</button>
        <button :class="{ active: mode === 'email' }" @click="mode = 'email'">{{ t.emailMode }}</button>
      </div>

      <form v-if="mode === 'password'" @submit.prevent="handlePasswordLogin">
        <div class="form-group">
          <input v-model="passwordForm.username" :placeholder="t.usernamePh" required />
        </div>
        <div class="form-group">
          <input v-model="passwordForm.password" type="password" :placeholder="t.passwordPh" required />
        </div>
        <button type="submit" :disabled="loading">{{ loading ? t.signingIn : t.signIn }}</button>
      </form>

      <form v-else @submit.prevent="handleEmailLogin">
        <div class="form-group">
          <input v-model="emailForm.email" type="email" :placeholder="t.emailPh" required />
        </div>
        <div class="form-row">
          <input v-model="emailForm.code" :placeholder="t.codePh" required />
          <button class="code-btn" type="button" :disabled="codeLoading || countdown > 0" @click="sendLoginCode">
            {{ countdown > 0 ? `${countdown}s` : t.sendCode }}
          </button>
        </div>
        <button type="submit" :disabled="loading">{{ loading ? t.signingIn : t.signIn }}</button>
      </form>

      <div class="links">
        <a @click.prevent="router.push('/forgot-password')" href="#">{{ t.forgot }}</a>
        <span class="divider">|</span>
        <a @click.prevent="router.push('/license')" href="#">{{ t.activateLicense }}</a>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { login, emailLogin, requestEmailCode } from '@/api/auth'

const lang = ref<string>(localStorage.getItem('lang') || 'zh')
const router = useRouter()
const loading = ref(false)
const codeLoading = ref(false)
const countdown = ref(0)
const mode = ref<'password' | 'email'>('password')
let timer: number | null = null

const zh = {
  title: '登录',
  passwordMode: '密码登录',
  emailMode: '邮箱验证码',
  usernamePh: '用户名或邮箱',
  passwordPh: '密码',
  emailPh: '邮箱',
  codePh: '验证码',
  sendCode: '发送验证码',
  signIn: '登录',
  signingIn: '登录中...',
  forgot: '忘记密码',
  activateLicense: '激活许可证',
  loginFailed: '登录失败，请检查信息。',
  codeSent: '验证码已发送',
}

const en = {
  title: 'Sign In',
  passwordMode: 'Password',
  emailMode: 'Email Code',
  usernamePh: 'Username or email',
  passwordPh: 'Password',
  emailPh: 'Email',
  codePh: 'Verification code',
  sendCode: 'Send code',
  signIn: 'Sign In',
  signingIn: 'Signing in...',
  forgot: 'Forgot password',
  activateLicense: 'Activate license',
  loginFailed: 'Login failed. Please check your credentials.',
  codeSent: 'Code sent',
}

const t = computed(() => (lang.value === 'en' ? en : zh))

const passwordForm = ref({ username: '', password: '' })
const emailForm = ref({ email: '', code: '' })

const persistLogin = (res: any) => {
  localStorage.setItem('token', res.token)
  if (res.user?.username) localStorage.setItem('username', res.user.username)
  if (res.user?.email) localStorage.setItem('user_email', res.user.email)
}

const startCountdown = () => {
  countdown.value = 60
  if (timer) window.clearInterval(timer)
  timer = window.setInterval(() => {
    countdown.value -= 1
    if (countdown.value <= 0 && timer) {
      window.clearInterval(timer)
      timer = null
    }
  }, 1000)
}

const sendLoginCode = async () => {
  if (!emailForm.value.email) return
  codeLoading.value = true
  try {
    const res = await requestEmailCode({ email: emailForm.value.email, purpose: 'login' })
    if (res.preview_code) {
      alert(`${t.value.codeSent}: ${res.preview_code}`)
    } else {
      alert(t.value.codeSent)
    }
    startCountdown()
  } catch (err: any) {
    alert(err?.response?.data?.error || t.value.loginFailed)
  } finally {
    codeLoading.value = false
  }
}

const handlePasswordLogin = async () => {
  loading.value = true
  try {
    const res = await login(passwordForm.value)
    persistLogin(res)
    const url = new URL(window.location.href)
    const redirect = url.searchParams.get('redirect') || '/accounts/import'
    router.push(redirect)
  } catch (err: any) {
    alert(err?.response?.data?.error || t.value.loginFailed)
  } finally {
    loading.value = false
  }
}

const handleEmailLogin = async () => {
  loading.value = true
  try {
    const res = await emailLogin(emailForm.value)
    persistLogin(res)
    const url = new URL(window.location.href)
    const redirect = url.searchParams.get('redirect') || '/accounts/import'
    router.push(redirect)
  } catch (err: any) {
    alert(err?.response?.data?.error || t.value.loginFailed)
  } finally {
    loading.value = false
  }
}

const onLangChange = () => (lang.value = localStorage.getItem('lang') || 'zh')

onMounted(() => {
  window.addEventListener('langchange', onLangChange)
  window.addEventListener('storage', onLangChange)
})

onBeforeUnmount(() => {
  window.removeEventListener('langchange', onLangChange)
  window.removeEventListener('storage', onLangChange)
  if (timer) window.clearInterval(timer)
})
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
  max-width: 420px;
}
.login-box h2 {
  text-align: center;
  margin-bottom: 1.25rem;
  font-weight: 700;
  color: #111111;
}
.mode-switch {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  margin-bottom: 1rem;
}
.mode-switch button {
  padding: 0.7rem;
  background: #f2f2f2;
  border: 1px solid #e5e5e5;
  border-radius: 8px;
  color: #111111;
  cursor: pointer;
}
.mode-switch button.active {
  background: #111111;
  color: #ffffff;
}
.form-group {
  margin-bottom: 1rem;
}
.form-group input,
.form-row input {
  width: 100%;
  padding: 0.9rem;
  border: 1px solid #e5e5e5;
  border-radius: 10px;
  box-sizing: border-box;
  font-size: 14px;
  background: #fafafa;
}
.form-row {
  display: grid;
  grid-template-columns: 1fr 132px;
  gap: 8px;
  margin-bottom: 1rem;
}
.code-btn {
  margin: 0;
  padding: 0.9rem;
  border-radius: 10px;
  border: 1px solid #d0d0d0;
  background: #ffffff;
  color: #111111;
}
button[type='submit'] {
  width: 100%;
  padding: 1rem;
  background: #000000;
  color: #ffffff;
  border: none;
  border-radius: 10px;
  cursor: pointer;
  font-size: 15px;
  font-weight: 600;
  margin-top: 0.25rem;
}
button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.links {
  text-align: center;
  margin-top: 1rem;
}
.links a {
  color: #000;
}
.divider {
  margin: 0 0.5rem;
  color: #ddd;
}
</style>
