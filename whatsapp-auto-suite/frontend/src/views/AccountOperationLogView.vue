<template>
  <div class="page-container">
    <div class="page-header">
      <div class="header-left">
        <h2>账户操作记录</h2>
      </div>
      <div class="header-right">
        <el-button @click="fetchLogs" :loading="loading">刷新列表</el-button>
      </div>
    </div>

    <el-card shadow="never" class="table-card">
      <el-table :data="logs" v-loading="loading" style="width: 100%" height="calc(100vh - 200px)">
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column prop="created_at" label="操作时间" width="180" align="center">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="content" label="操作内容" min-width="300" />
        <el-table-column prop="level" label="等级" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.level === 'error' ? 'danger' : 'success'" size="small">
              {{ row.level || 'info' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import http from '@/plugins/http'
import { ElMessage } from 'element-plus'

const logs = ref([])
const loading = ref(false)

const formatTime = (isoStr) => {
  if (!isoStr) return '-'
  return new Date(isoStr).toLocaleString('zh-CN')
}

const fetchLogs = async () => {
  loading.value = true
  try {
    const res = await http.get('/accounts/op-logs')
    logs.value = res.data?.items || []
  } catch (err) {
    ElMessage.error('无法加载操作日志')
  } finally {
    loading.value = false
  }
}

onMounted(fetchLogs)
</script>

<style scoped>
.page-container {
  padding: 24px;
}
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}
.page-header h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #1f2937;
}
.table-card {
  border-radius: 8px;
}
</style>
