<template>
  <div class="page-container">
    <div class="page-header">
      <h2>批量转发监控</h2>
    </div>

    <el-row :gutter="20">
      <!-- Left: Configure -->
      <el-col :span="12">
        <el-card header="转发配置" shadow="never">
          <el-form label-position="top">
            <el-form-item label="选择转发账号 (从账号库选择)">
              <el-select
                v-model="config.source_ids"
                multiple
                placeholder="请选择账号"
                style="width: 100%"
              >
                <el-option
                  v-for="a in accounts"
                  :key="a.id"
                  :label="a.phone"
                  :value="a.id"
                />
              </el-select>
            </el-form-item>

            <el-form-item label="目标群链接 (一行一个)">
              <el-input
                v-model="config.target_links"
                type="textarea"
                :rows="6"
                placeholder="https://chat.whatsapp.com/..."
              />
            </el-form-item>

            <el-form-item label="转发话术/内容">
              <el-input
                v-model="config.content"
                type="textarea"
                :rows="4"
                placeholder="请输入要转发的文本内容"
              />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" :loading="sending" @click="startForward">开始批量转发</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>

      <!-- Right: Real-time Stats -->
      <el-col :span="12">
        <el-card header="转发动态" shadow="never">
          <div class="log-container">
            <div v-for="(log, idx) in logs" :key="idx" class="log-item">
              <span class="time">[{{ log.time }}]</span>
              <span class="msg">{{ log.msg }}</span>
            </div>
            <div v-if="logs.length === 0" class="empty">暂无转发动态</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import http from '@/plugins/http'
import { ElMessage } from 'element-plus'

const accounts = ref([])
const sending = ref(false)
const logs = ref([])

const config = reactive({
  source_ids: [],
  target_links: '',
  content: ''
})

const fetchAccounts = async () => {
  try {
    const res = await http.get('/accounts/', { params: { per_page: 100 } })
    accounts.value = res.data?.items || []
  } catch (err) {
    ElMessage.error('获取账号失败')
  }
}

const startForward = async () => {
  if (config.source_ids.length === 0 || !config.target_links.trim()) {
    return ElMessage.warning('请配置账号和目标群链接')
  }
  
  sending.value = true
  logs.value.unshift({ time: new Date().toLocaleTimeString(), msg: '🚀 正在初始化转发任务...' })
  
  try {
    const res = await http.post('/message/forward', {
      ids: config.source_ids,
      target_links: config.target_links,
      content: config.content
    })
    
    res.data.results.forEach(r => {
      logs.value.unshift({
        time: new Date().toLocaleTimeString(),
        msg: `✅ 账号 ${r.from} 成功转发到群 ${r.to}`
      })
    })
    
    ElMessage.success('批量转发任务提交成功')
  } catch (err) {
    ElMessage.error('转发任务执行失败')
    logs.value.unshift({ time: new Date().toLocaleTimeString(), msg: '❌ 任务执行出错' })
  } finally {
    sending.value = false
  }
}

onMounted(fetchAccounts)
</script>

<style scoped>
.page-container { padding: 24px; }
.page-header h2 { font-size: 20px; font-weight: 600; margin-bottom: 20px; }
.log-container {
  height: 400px;
  overflow-y: auto;
  background: #1e1e1e;
  color: #dcy;
  padding: 12px;
  border-radius: 4px;
  font-family: monospace;
}
.log-item { margin-bottom: 8px; font-size: 13px; color: #67c23a; }
.time { color: #909399; margin-right: 8px; }
.empty { color: #555; text-align: center; margin-top: 180px; }
</style>
