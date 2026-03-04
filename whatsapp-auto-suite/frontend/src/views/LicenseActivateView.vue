<template>
  <div class="license-container">
    <div class="license-box">
      <h2>许可证激活</h2>
      <p class="hint">商业版首次使用前，需要先激活许可证。</p>

      <div v-if="statusLoaded && licenseStatus.activated" class="status ok">
        已激活：{{ licenseStatus.plan }}
        <br />
        到期时间：{{ licenseStatus.expires_at || '长期有效' }}
      </div>
      <div v-else class="status warn">当前未激活</div>

      <div class="form-group">
        <input v-model="form.email" type="email" placeholder="授权邮箱" />
      </div>
      <div class="form-group">
        <input v-model="form.license_key" placeholder="许可证密钥" />
      </div>

      <button class="submit-btn" :disabled="loading" @click="activate">{{ loading ? '激活中...' : '立即激活' }}</button>
      <button class="back-btn" @click="$router.push('/login')">返回登录</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { activateLicense, getLicenseStatus } from '@/api/auth'
import { useRouter } from 'vue-router'

const router = useRouter()
const loading = ref(false)
const statusLoaded = ref(false)
const licenseStatus = ref<any>({ activated: false, plan: '', expires_at: null })

const form = ref({
  email: localStorage.getItem('user_email') || '',
  license_key: '',
})

const loadStatus = async () => {
  try {
    const res = await getLicenseStatus()
    licenseStatus.value = res
  } finally {
    statusLoaded.value = true
  }
}

const activate = async () => {
  if (!form.value.email || !form.value.license_key) return alert('请填写邮箱和许可证密钥')
  loading.value = true
  try {
    await activateLicense({
      email: form.value.email,
      license_key: form.value.license_key,
      device_id: navigator.userAgent,
    })
    alert('激活成功')
    await loadStatus()
    router.push('/login')
  } catch (err: any) {
    alert(err?.response?.data?.error || '激活失败')
  } finally {
    loading.value = false
  }
}

onMounted(loadStatus)
</script>

<style scoped>
.license-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f7f7f7;
}
.license-box {
  width: 100%;
  max-width: 460px;
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 5px 20px rgba(0, 0, 0, 0.05);
}
h2 {
  margin: 0;
}
.hint {
  color: #666;
  margin: 8px 0 16px;
}
.status {
  margin-bottom: 14px;
  padding: 10px;
  border-radius: 8px;
  font-size: 14px;
}
.status.ok {
  background: #ecfdf3;
  color: #065f46;
}
.status.warn {
  background: #fff7ed;
  color: #9a3412;
}
.form-group {
  margin-bottom: 10px;
}
input {
  width: 100%;
  box-sizing: border-box;
  padding: 12px;
  border: 1px solid #e5e5e5;
  border-radius: 8px;
}
.submit-btn,
.back-btn {
  width: 100%;
  border: none;
  border-radius: 8px;
  padding: 12px;
  cursor: pointer;
}
.submit-btn {
  background: #000;
  color: #fff;
  margin-top: 6px;
}
.back-btn {
  margin-top: 8px;
  background: #f2f2f2;
  color: #111;
}
</style>
