<template>
  <div class="page-container">
    <!-- ==================== Header ==================== -->
    <div class="page-header">
      <h2>任务日志</h2>
    </div>

    <!-- ==================== Filter Section ==================== -->
    <el-card class="filter-card" shadow="hover">
      <el-form :model="filters" inline class="filter-form">
        <el-form-item label="任务类型:">
          <el-select
            v-model="filters.taskType"
            placeholder="选择任务类型"
            clearable
            style="width: 200px"
          >
            <el-option label="账号导入" value="账号导入" />
            <el-option label="群组任务" value="群组任务" />
          </el-select>
        </el-form-item>

        <el-form-item>
          <div class="filter-actions">
            <el-button @click="resetFilters">重置</el-button>
            <el-button type="primary" @click="fetchLogs">查询</el-button>
          </div>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- ==================== Logs Table ==================== -->
    <el-card class="table-card" shadow="never">
      <div class="table-header-title">任务日志</div>

      <el-table
        :data="logs"
        style="width: 100%"
        header-cell-class-name="table-header"
      >
        <el-table-column type="index" label="序号" width="80" align="center" />
        <el-table-column prop="task_type" label="任务类型" align="center" />
        <el-table-column prop="created_by" label="操作人" align="center" />
        <el-table-column label="任务进度" min-width="300" align="left">
          <template #default="{ row }">
            <span class="progress-text">
              总数: {{ row.total }}
              <span class="success-text">成功数: {{ row.success }}</span>
              <span class="fail-text">失败数: {{ row.failed }}</span>
            </span>
          </template>
        </el-table-column>

        <el-table-column prop="created_at" label="创建时间" align="center" width="180" />
        <el-table-column label="操作" align="center" width="250">
          <template #default="{ row }">
            <el-button link type="primary" @click="viewDetails(row)">任务详情</el-button>
            <el-button link type="primary" @click="exportAll(row)">导出所有</el-button>

            <el-dropdown trigger="click" @command="(cmd) => handleCommand(cmd, row)">
              <span class="el-dropdown-link">
                更多
                <el-icon class="el-icon--right"><arrow-down /></el-icon>
              </span>

              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item
                    command="exportSuccess"
                    :disabled="row.success === 0"
                    >导出成功</el-dropdown-item
                  >
                  <el-dropdown-item
                    command="exportFailed"
                    :disabled="row.failed === 0"
                    >导出失败</el-dropdown-item
                  >
                  <el-dropdown-item command="delete" divided class="text-danger"
                    >删除日志</el-dropdown-item
                  >
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
        </el-table-column>
      </el-table>

      <!-- ==================== Pagination ==================== -->
      <div class="pagination-footer">
        <span class="total-text">共 {{ total }} 条</span>
        <el-pagination
          background
          layout="sizes, prev, pager, next, jumper"
          :total="total"
          :page-sizes="[10, 20, 50]"
          v-model:page-size="pageSize"
          v-model:current-page="currentPage"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- ==================== Details Dialog ==================== -->
    <el-dialog
      v-model="showDialog"
      title="任务详情"
      width="800px"
      destroy-on-close
    >
      <div v-if="detail" class="detail-container">
        <div class="detail-summary">
          <div class="summary-item">ID: {{ detail.id }}</div>
          <div class="summary-item">类型: {{ detail.task_type }}</div>
          <div class="summary-item">时间: {{ detail.created_at }}</div>
        </div>

        <el-row :gutter="20" style="margin-top: 20px">
          <!-- 成功列表 -->
          <el-col :span="12">
            <el-card shadow="never" class="detail-list-card">
              <template #header>
                <div class="card-header">
                  <span>成功列表 ({{ detail.success?.length || 0 }})</span>
                </div>
              </template>

              <div class="scroll-list">
                <div
                  v-for="(item, idx) in detail.success"
                  :key="'s' + idx"
                  class="list-item success"
                >
                  {{ item.protocol || item }}
                </div>
                <div v-if="!detail.success?.length" class="empty-text">
                  无数据
                </div>
              </div>
            </el-card>
          </el-col>

          <!-- 失败列表 -->
          <el-col :span="12">
            <el-card shadow="never" class="detail-list-card">
              <template #header>
                <div class="card-header">
                  <span>失败列表 ({{ detail.failed?.length || 0 }})</span>
                </div>
              </template>

              <div class="scroll-list">
                <div
                  v-for="(item, idx) in detail.failed"
                  :key="'f' + idx"
                  class="list-item fail"
                >
                  <span class="reason" v-if="item.reason">[{{ item.reason }}]</span>
                  {{ item.protocol || item }}
                </div>
                <div v-if="!detail.failed?.length" class="empty-text">
                  无数据
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ArrowDown } from '@element-plus/icons-vue'
import api from '@/plugins/axios'
import { ElMessage, ElMessageBox } from 'element-plus'

/* ---------- 基础状态 ---------- */
const allLogs = ref<any[]>([]) 
const logs = ref<any[]>([])   
const loading = ref(false)

const total = ref(0)          
const currentPage = ref(1)    
const pageSize = ref(10)      

const showDialog = ref(false)
const detail = ref<any | null>(null)

const filters = reactive({
  taskType: '',
})

/* ---------- 载入数据 ---------- */
onMounted(() => {
  fetchLogs()
})

/* ---------- 请求与过滤 ---------- */
const fetchLogs = async () => {
  loading.value = true
  try {
    const res = await api.get('/import-logs/list')
    const raw = res.data
    let data = (raw && raw.items) ? raw.items : (raw || [])
    if (!Array.isArray(data)) data = []

    if (filters.taskType) {
      data = data.filter((log: any) => log.task_type === filters.taskType)
    }

    allLogs.value = data
    total.value = data.length

    paginate()
  } catch (e) {
    console.error('Failed to fetch logs', e)
    ElMessage.error('获取日志失败')
  } finally {
    loading.value = false
  }
}

/* ---------- 分页处理 ---------- */
const paginate = () => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  logs.value = allLogs.value.slice(start, end)
}

/* ---------- 筛选与重置 ---------- */
const resetFilters = () => {
  filters.taskType = ''
  currentPage.value = 1
  fetchLogs()
}

/* ---------- 表格操作 ---------- */
const viewDetails = async (row: any) => {
  try {
    const res = await api.get(`/import-logs/${row.id}/details`)
    detail.value = { ...row, ...res.data }
    showDialog.value = true
  } catch (e) {
    console.error(e)
    ElMessage.error('获取详情失败')
  }
}

/* ---------- 导出与删除 ---------- */
const downloadBlob = (blob: Blob, filename: string) => {
  const url = window.URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename || 'download.txt'
  document.body.appendChild(a)
  a.click()
  a.remove()
  window.URL.revokeObjectURL(url)
}

const exportAll = async (row: any) => {
  try {
    const res = await api.get(`/import-logs/${row.id}/export`, {
      params: { type: 'all' },
      responseType: 'blob',
    })
    const dispo = (res.headers && res.headers['content-disposition']) || ''
    const m = dispo.match(/filename=([^;]+)/i)
    const filename = (m && m[1] ? m[1].replace(/(^\"|\"$)/g, '') : `import_log_${row.id}_all.txt`)
    downloadBlob(res.data, filename)
  } catch (e) {
    ElMessage.error('导出失败')
  }
}

const handleCommand = async (cmd: string, row: any) => {
  if (cmd === 'exportSuccess') {
    try {
      const res = await api.get(`/import-logs/${row.id}/export`, {
        params: { type: 'success' },
        responseType: 'blob',
      })
      const dispo = (res.headers && res.headers['content-disposition']) || ''
      const m = dispo.match(/filename=([^;]+)/i)
      const filename = (m && m[1] ? m[1].replace(/(^\"|\"$)/g, '') : `import_log_${row.id}_success.txt`)
      downloadBlob(res.data, filename)
    } catch (e) {
      ElMessage.error('导出失败')
    }
  } else if (cmd === 'exportFailed') {
    try {
      const res = await api.get(`/import-logs/${row.id}/export`, {
        params: { type: 'failed' },
        responseType: 'blob',
      })
      const dispo = (res.headers && res.headers['content-disposition']) || ''
      const m = dispo.match(/filename=([^;]+)/i)
      const filename = (m && m[1] ? m[1].replace(/(^\"|\"$)/g, '') : `import_log_${row.id}_failed.txt`)
      downloadBlob(res.data, filename)
    } catch (e) {
      ElMessage.error('导出失败')
    }
  } else if (cmd === 'delete') {
    try {
      await ElMessageBox.confirm('确定删除该日志吗？', '提示', {
        type: 'warning',
      })
      await api.delete(`/import-logs/${row.id}`)
      ElMessage.success('删除成功')
      allLogs.value = allLogs.value.filter((l) => l.id !== row.id)
      total.value = allLogs.value.length
      paginate()
    } catch {
      
    }
  }
}

/* ---------- 分页变更 ---------- */
const handleSizeChange = (size: number) => {
  pageSize.value = size
  currentPage.value = 1 
  paginate()
}
const handleCurrentChange = (page: number) => {
  currentPage.value = page
  paginate()
}
</script>

<style scoped>
.page-container {
  padding: 24px;
  background-color: #f9fafb;
  min-height: calc(100vh - 64px);
}
.page-header h2 {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 20px;
  color: #1f2937;
}

.filter-card {
  margin-bottom: 16px;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}
.filter-actions {
  display: flex;
  gap: 10px;
}

.table-card {
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}
.table-header-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 16px;
  color: #111827;
}
:deep(.table-header th) {
  background-color: #f9fafb !important;
  color: #6b7280;
  font-weight: 500;
  height: 48px;
}
.progress-text {
  font-size: 13px;
  color: #6b7280;
}
.success-text {
  color: #10b981;
  margin-left: 8px;
}
.fail-text {
  color: #ef4444;
  margin-left: 8px;
}
.el-dropdown-link {
  cursor: pointer;
  color: var(--el-color-primary);
  display: flex;
  align-items: center;
  font-size: 12px;
}

.pagination-footer {
  margin-top: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.total-text {
  font-size: 14px;
  color: #6b7280;
}

.detail-summary {
  display: flex;
  gap: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #eee;
  margin-bottom: 16px;
  font-size: 14px;
  color: #606266;
}
.detail-list-card {
  height: 400px;
  display: flex;
  flex-direction: column;
}
.scroll-list {
  height: 320px;
  overflow-y: auto;
  padding: 8px;
}
.list-item {
  padding: 4px 0;
  font-size: 13px;
  border-bottom: 1px dashed #f0f0f0;
}
.list-item.success {
  color: #67c23a;
}
.list-item.fail {
  color: #f56c6c;
}
.reason {
  font-weight: bold;
  margin-right: 4px;
}
.empty-text {
  text-align: center;
  color: #909399;
  margin-top: 20px;
}

.text-danger {
  color: #f56c6c;
}
</style>
