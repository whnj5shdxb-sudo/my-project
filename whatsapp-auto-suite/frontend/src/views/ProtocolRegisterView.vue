<template>
  <div class="page-container">
    <div class="page-header">
      <h2>协议注册</h2>
    </div>

    <el-card shadow="never" class="panel-card protocol-card">
      <div class="protocol-row">
        <span class="protocol-label">协议类型</span>
        <el-radio-group v-model="protocolType">
          <el-radio-button value="whatsapp">WhatsApp</el-radio-button>
          <el-radio-button value="telegram">Telegram</el-radio-button>
          <el-radio-button value="facebook">Facebook</el-radio-button>
          <el-radio-button value="textnow">TextNow</el-radio-button>
        </el-radio-group>
      </div>
    </el-card>

    <el-row :gutter="12">
      <el-col :xs="24" :lg="10">
        <el-card shadow="never" class="panel-card">
          <template #header>
            <div class="card-header">
              <span>已注册数据</span>
              <div class="header-actions">
                <el-button size="small" @click="fetchRecords" :loading="loadingRecords">刷新</el-button>
                <el-dropdown trigger="click">
                  <el-button size="small" type="primary" plain>导出</el-button>
                  <template #dropdown>
                    <el-dropdown-menu>
                      <el-dropdown-item @click="exportRecords('all')">导出注册数据</el-dropdown-item>
                      <el-dropdown-item @click="clearRecords" divided>删除全部数据</el-dropdown-item>
                    </el-dropdown-menu>
                  </template>
                </el-dropdown>
              </div>
            </div>
          </template>

          <el-table :data="records" size="small" style="width: 100%" v-loading="loadingRecords" height="320">
            <el-table-column prop="id" label="序号" width="70" align="center" />
            <el-table-column prop="protocol" label="协议" width="100" align="center" />
            <el-table-column prop="channel" label="频道号" min-width="150" show-overflow-tooltip />
            <el-table-column prop="status" label="状态" width="90" align="center" />
            <el-table-column prop="task" label="任务" width="90" align="center" />
            <el-table-column prop="created_at" label="注册时间" width="160" />
            <el-table-column prop="bound_ip" label="绑定IP" min-width="120" show-overflow-tooltip />
          </el-table>
        </el-card>

        <el-card shadow="never" class="panel-card">
          <template #header>
            <div class="card-header">
              <span>运行日志</span>
              <div class="header-actions">
                <el-button size="small" @click="fetchLogs" :loading="loadingLogs">刷新</el-button>
                <el-button size="small" plain @click="clearLogs">清空</el-button>
              </div>
            </div>
          </template>

          <div class="log-box" v-loading="loadingLogs">
            <div v-for="l in logs" :key="l.id" class="log-line">
              <span class="log-ts">{{ l.created_at }}</span>
              <span class="log-msg">{{ l.message }}</span>
            </div>
            <div v-if="!logs.length" class="log-empty">暂无日志</div>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="14">
        <el-card shadow="never" class="panel-card">
          <template #header>
            <div class="card-header">
              <span>选择注册 {{ activeProtocolLabel }} 时使用的 IP 方式</span>
            </div>
          </template>

          <el-radio-group v-model="ipMode">
            <el-radio value="local_vpn">使用本地VPN</el-radio>
            <el-radio value="socks5_platform">使用 Socks5 代理 IP 平台 (Rola)</el-radio>
            <el-radio value="imported_socks5">使用导入的 Socks5 代理 IP</el-radio>
          </el-radio-group>

          <div class="hint-box" v-if="ipMode === 'local_vpn'">
            <div class="hint-title">使用本地VPN</div>
            <div class="hint-text">注册前请先在对应接码平台完成注册和充值。</div>
          </div>

          <div v-if="ipMode === 'socks5_platform'" class="block">
            <el-form label-width="110px" class="form-compact">
              <el-form-item label="代理平台">
                <el-select v-model="rola.platform" style="width: 240px">
                  <el-option label="Rola-ip 代理" value="rola" />
                </el-select>
              </el-form-item>
              <el-form-item label="用户名">
                <el-input v-model="rola.username" style="width: 240px" />
              </el-form-item>
              <el-form-item label="密码">
                <el-input v-model="rola.password" style="width: 240px" show-password />
              </el-form-item>
              <el-form-item label="国家">
                <el-select v-model="rola.country" style="width: 160px">
                  <el-option label="随机" value="random" />
                  <el-option label="US" value="US" />
                  <el-option label="HK" value="HK" />
                </el-select>
                <el-button style="margin-left: 10px" plain @click="fetchRolaBalance">获取流量</el-button>
                <span class="muted" style="margin-left: 10px">可用余额: {{ rola.balance }}</span>
              </el-form-item>
            </el-form>
          </div>

          <div v-if="ipMode === 'imported_socks5'" class="block">
            <div class="muted" style="margin-bottom: 8px">
              导入格式: 服务器:地址:端口:用户名:密码，或 地址:端口:用户名:密码
            </div>
            <el-row :gutter="10">
              <el-col :span="14">
                <el-input v-model="proxyText" type="textarea" :rows="4" placeholder="从剪贴板粘贴代理列表..." />
              </el-col>
              <el-col :span="10">
                <div class="proxy-actions">
                  <el-button type="primary" plain @click="pasteFromClipboard">从剪贴板粘贴</el-button>
                  <el-upload :action="dummyUploadUrl" :auto-upload="false" :show-file-list="false" :on-change="handleProxyFile">
                    <el-button type="primary">导入文件</el-button>
                  </el-upload>
                  <el-button type="primary" plain @click="importProxies" :loading="importingProxies">导入到软件</el-button>
                </div>
              </el-col>
            </el-row>

            <el-table :data="proxyList" size="small" style="width: 100%; margin-top: 10px" height="180">
              <el-table-column prop="host" label="服务器地址" min-width="140" />
              <el-table-column prop="port" label="端口" width="90" align="center" />
              <el-table-column prop="username" label="用户名" min-width="120" />
              <el-table-column label="密码" width="90" align="center">
                <template #default>******</template>
              </el-table-column>
              <el-table-column prop="status" label="状态" width="90" align="center" />
            </el-table>
          </div>
        </el-card>

        <el-card shadow="never" class="panel-card">
          <template #header>
            <div class="card-header">
              <span>选择接码平台</span>
            </div>
          </template>
          <el-radio-group v-model="smsMode">
            <el-radio value="platform">使用接码平台注册</el-radio>
            <el-radio value="api">使用 API 数据注册 (预留)</el-radio>
          </el-radio-group>
          <el-table 
            :data="smsPlatforms" 
            size="small" 
            style="width: 100%; margin-top: 10px" 
            height="220"
            highlight-current-row
            @current-change="handleSmsPlatformSelect"
          >
            <el-table-column label="选择" width="55" align="center">
              <template #default="{ row }">
                <el-radio v-model="selectedSmsPlatformName" :value="row.name">&nbsp;</el-radio>
              </template>
            </el-table-column>
            <el-table-column prop="name" label="接码平台" min-width="140" />
            <el-table-column label="Api密钥" min-width="200">
              <template #default="{ row }">
                <el-input v-model="row.api_key" size="small" placeholder="请输入API密钥" />
              </template>
            </el-table-column>
            <el-table-column prop="balance" label="可用余额" width="100" align="center" />
            <el-table-column label="国家ID" width="100" align="center">
              <template #default="{ row }">
                <el-input v-model="row.country_id" size="small" placeholder="如: 0" />
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="80" align="center" />
          </el-table>
        </el-card>

        <el-card shadow="never" class="panel-card">
          <template #header>
            <div class="card-header">
              <span>基本设置</span>
            </div>
          </template>

          <el-form label-width="130px" class="form-compact">
            <el-form-item label="同时运行线程数">
              <el-input-number v-model="basic.concurrency" :min="1" :max="200" />
            </el-form-item>
            <el-form-item label="注册成功后停止">
              <el-input-number v-model="basic.stopAfterSuccess" :min="1" :max="100000" />
              <span class="muted" style="margin-left: 8px">个</span>
            </el-form-item>
            <el-form-item label="注册最高价格">
              <el-input-number v-model="basic.maxPrice" :min="0" :max="9999" />
              <span class="muted" style="margin-left: 8px">卢布</span>
            </el-form-item>
            <el-form-item label="WhatsApp版本" v-if="protocolType === 'whatsapp'">
              <el-radio-group v-model="basic.waVersion">
                <el-radio value="business">WhatsApp商业版</el-radio>
                <el-radio value="personal">WhatsApp个人版</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-form>

          <div class="task-actions">
            <el-button type="primary" @click="startTask" :loading="starting">开始任务</el-button>
            <el-button type="danger" plain @click="stopTask">停止任务</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import http from '@/plugins/http'

type ProtocolType = 'whatsapp' | 'telegram' | 'facebook' | 'textnow'

const dummyUploadUrl = '#'

const records = ref<any[]>([])
const logs = ref<any[]>([])
const loadingRecords = ref(false)
const loadingLogs = ref(false)

const protocolType = ref<ProtocolType>('whatsapp')
const protocolLabelMap: Record<ProtocolType, string> = {
  whatsapp: 'WhatsApp',
  telegram: 'Telegram',
  facebook: 'Facebook',
  textnow: 'TextNow',
}
const activeProtocolLabel = computed(() => protocolLabelMap[protocolType.value])

const ipMode = ref<'local_vpn' | 'socks5_platform' | 'imported_socks5'>('local_vpn')
const smsMode = ref<'platform' | 'api'>('platform')

const rola = reactive({
  platform: 'rola',
  username: '',
  password: '',
  country: 'random',
  balance: '0.00',
})

const proxyText = ref('')
const importingProxies = ref(false)
const proxyList = ref<any[]>([])

const smsPlatforms = ref<any[]>([
  { name: 'sms-activate.org', api_key: '', balance: '0.00', country_id: '0', status: '可用' },
  { name: 'sms-man.com', api_key: '', balance: '0.00', country_id: '1', status: '可用' },
])
const selectedSmsPlatformName = ref('sms-activate.org')

const basic = reactive({
  concurrency: 5,
  stopAfterSuccess: 40,
  maxPrice: 70,
  waVersion: 'business',
})

const starting = ref(false)

const handleSmsPlatformSelect = (row: any) => {
  if (row) selectedSmsPlatformName.value = row.name
}

const fetchRecords = async () => {
  loadingRecords.value = true
  try {
    const res = await http.get('/protocol-register/records', { params: { protocol: protocolType.value } })
    records.value = res.data?.items ?? []
  } catch {
    records.value = []
  } finally {
    loadingRecords.value = false
  }
}

const fetchLogs = async () => {
  loadingLogs.value = true
  try {
    const res = await http.get('/protocol-register/logs')
    logs.value = res.data?.items ?? []
  } catch {
    logs.value = []
  } finally {
    loadingLogs.value = false
  }
}

const clearRecords = async () => {
  await http.post('/protocol-register/records/clear')
  ElMessage.success('已清空')
  fetchRecords()
}

const clearLogs = async () => {
  await http.post('/protocol-register/logs/clear')
  ElMessage.success('已清空')
  fetchLogs()
}

const exportRecords = async (scope: string) => {
  try {
    const res = await http.get('/protocol-register/records/export', {
      responseType: 'blob',
      params: { scope, protocol: protocolType.value },
    })
    const url = window.URL.createObjectURL(res.data)
    const a = document.createElement('a')
    a.href = url
    a.download = `${protocolType.value}_protocol_register_records.csv`
    document.body.appendChild(a)
    a.click()
    a.remove()
    window.URL.revokeObjectURL(url)
  } catch {
    ElMessage.error('导出失败')
  }
}

const fetchRolaBalance = async () => {
  const res = await http.post('/protocol-register/rola/balance', { username: rola.username })
  rola.balance = res.data?.balance ?? '0.00'
}

const pasteFromClipboard = async () => {
  try {
    const t = await navigator.clipboard.readText()
    if (!t) return ElMessage.warning('剪贴板为空')
    proxyText.value = t
    ElMessage.success('已粘贴')
  } catch {
    ElMessage.error('无法读取剪贴板 (请手动粘贴)')
  }
}

const handleProxyFile = (file: any) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    proxyText.value = (e.target?.result as string) || ''
    ElMessage.success('已读取文件')
  }
  reader.readAsText(file.raw)
}

const importProxies = async () => {
  if (!proxyText.value.trim()) return ElMessage.warning('请先粘贴或导入代理文本')
  importingProxies.value = true
  try {
    await http.post('/proxies/import', { text_data: proxyText.value })
    ElMessage.success('导入成功')
    const res = await http.get('/proxies/list', { params: { page: 1, size: 50 } })
    proxyList.value = res.data?.items ?? []
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.error || '导入失败')
  } finally {
    importingProxies.value = false
  }
}

const startTask = async () => {
  const platform = smsPlatforms.value.find(p => p.name === selectedSmsPlatformName.value)
  if (smsMode.value === 'platform' && (!platform || !platform.api_key)) {
    return ElMessage.warning('请先设置所选接码平台的 API 密钥')
  }

  starting.value = true
  try {
    await http.post('/protocol-register/task/start', {
      protocol: protocolType.value,
      ip_mode: ipMode.value,
      sms_mode: smsMode.value,
      sms_platform: {
        name: platform?.name,
        api_key: platform?.api_key,
        country_id: platform?.country_id
      },
      basic,
    })
    ElMessage.success(`任务已启动 (${activeProtocolLabel.value})`)
    fetchLogs()
    fetchRecords()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.error || '启动失败')
  } finally {
    starting.value = false
  }
}

const stopTask = async () => {
  await http.post('/protocol-register/task/stop', { protocol: protocolType.value })
  ElMessage.success(`已停止 (${activeProtocolLabel.value})`)
  fetchLogs()
}

watch(protocolType, () => {
  fetchRecords()
})

onMounted(() => {
  fetchRecords()
  fetchLogs()
  http.get('/proxies/list', { params: { page: 1, size: 50 } }).then((res) => {
    proxyList.value = res.data?.items ?? []
  })
})
</script>

<style scoped>
.page-container {
  padding: 24px;
  background-color: #f5f7fa;
  min-height: calc(100vh - 64px);
}
.page-header {
  margin-bottom: 12px;
}
.page-header h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #1f2937;
}
.panel-card {
  border-radius: 8px;
  border: 1px solid #e5e7eb;
  margin-bottom: 12px;
}
.protocol-card {
  margin-bottom: 16px;
}
.protocol-row {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.protocol-label {
  color: #374151;
  font-weight: 600;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
}
.header-actions {
  display: flex;
  gap: 8px;
  align-items: center;
}
.log-box {
  height: 220px;
  overflow: auto;
  background: #0b1020;
  border-radius: 6px;
  padding: 10px;
}
.log-line {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace;
  color: #cbd5e1;
  font-size: 12px;
  line-height: 1.5;
  margin-bottom: 6px;
}
.log-ts {
  color: #93c5fd;
  margin-right: 8px;
}
.log-empty {
  color: #94a3b8;
  font-size: 12px;
}
.hint-box {
  margin-top: 10px;
  padding: 10px 12px;
  border: 1px dashed #c7d2fe;
  background: #eef2ff;
  border-radius: 6px;
}
.hint-title {
  font-weight: 600;
  margin-bottom: 4px;
}
.hint-text {
  color: #4b5563;
  font-size: 13px;
}
.block {
  margin-top: 10px;
}
.form-compact :deep(.el-form-item) {
  margin-bottom: 10px;
}
.muted {
  color: #6b7280;
  font-size: 12px;
}
.proxy-actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.task-actions {
  margin-top: 12px;
  display: flex;
  gap: 10px;
  justify-content: flex-end;
}
</style>
