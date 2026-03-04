<template>
  <div class="fp-container">
    <div class="fp-box">
      <h2>重置密码</h2>
      <p class="hint">通过邮箱验证码重置登录密码</p>

      <div class="form-group">
        <input v-model="form.email" type="email" placeholder="邮箱" />
      </div>

      <div class="form-row">
        <input v-model="form.code" placeholder="验证码" />
        <button type="button" class="code-btn" :disabled="sending || countdown > 0" @click="sendCode">
          {{ countdown > 0 ? `${countdown}s` : '发送验证码' }}
        </button>
      </div>

      <div class="form-group">
        <input v-model="form.new_password" type="password" placeholder="新密码（至少8位）" />
      </div>

      <button class="submit-btn" :disabled="loading" @click="submitReset">{{ loading ? '提交中...' : '确认重置' }}</button>
      <button class="back-btn" @click="$router.push('/login')">返回登录</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { requestPasswordReset, resetPassword } from '@/api/auth'
import { useRouter } from 'vue-router'

const router = useRouter()
const sending = ref(false)
const loading = ref(false)
const countdown = ref(0)
let timer: number | null = null

const form = ref({
  email: '',
  code: '',
  new_password: '',
})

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

const sendCode = async () => {
  if (!form.value.email) return alert('请输入邮箱')
  sending.value = true
  try {
    const res = await requestPasswordReset({ email: form.value.email })
    if (res.preview_code) {
      alert(`验证码已发送: ${res.preview_code}`)
    } else {
      alert('验证码已发送，请查收邮箱')
    }
    startCountdown()
  } catch (err: any) {
    alert(err?.response?.data?.error || '发送失败')
  } finally {
    sending.value = false
  }
}

const submitReset = async () => {
  if (!form.value.email || !form.value.code || !form.value.new_password) {
    return alert('请填写完整信息')
  }
  loading.value = true
  try {
    await resetPassword(form.value)
    alert('密码已重置，请重新登录')
    router.push('/login')
  } catch (err: any) {
    alert(err?.response?.data?.error || '重置失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.fp-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
}
.fp-box {
  width: 100%;
  max-width: 420px;
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 4px 18px rgba(0, 0, 0, 0.05);
}
h2 {
  margin: 0;
  color: #111;
}
.hint {
  margin: 8px 0 16px;
  color: #666;
}
.form-group,
.form-row {
  margin-bottom: 12px;
}
.form-group input,
.form-row input {
  width: 100%;
  padding: 12px;
  border: 1px solid #e5e5e5;
  border-radius: 8px;
  box-sizing: border-box;
}
.form-row {
  display: grid;
  grid-template-columns: 1fr 132px;
  gap: 8px;
}
.code-btn,
.submit-btn,
.back-btn {
  width: 100%;
  border: none;
  border-radius: 8px;
  padding: 12px;
  cursor: pointer;
}
.code-btn,
.back-btn {
  background: #f2f2f2;
  color: #111;
}
.submit-btn {
  background: #000;
  color: #fff;
  margin-bottom: 8px;
}
</style>
