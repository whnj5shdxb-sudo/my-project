<template>
  <div class="page-container">
    <div class="page-header">
      <div class="header-left">
        <h2>指纹机型库管理</h2>
      </div>
    </div>

    <!-- Filter Section -->
    <el-card class="filter-card" shadow="never">
      <el-form :model="filters" class="filter-form" label-position="left">
        <el-row :gutter="20">
          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="机型名称:">
              <el-input v-model="filters.device_model" placeholder="如 iPhone 14" clearable />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="设备状态:">
              <el-select v-model="filters.status" placeholder="全部状态" clearable style="width: 100%">
                <el-option label="正常 (Active)" value="active" />
                <el-option label="封禁 (Banned)" value="banned" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="24" :md="8">
            <div class="filter-actions">
              <el-button @click="resetFilters">重置</el-button>
              <el-button type="primary" @click="fetchData">查询</el-button>
            </div>
          </el-col>
        </el-row>
      </el-form>
    </el-card>

    <!-- Main Content -->
    <el-card class="table-card" shadow="never">
      <div class="toolbar">
        <div class="toolbar-left">
          <span>已选择 <span class="highlight">{{ selectedRows.length }}</span> 项</span>
          <el-button link @click="clearSelection" v-if="selectedRows.length > 0">取消选择</el-button>
        </div>
        <div class="toolbar-right">
          <el-button type="primary" @click="generateFingerprints">
            <el-icon style="margin-right: 6px;"><plus /></el-icon>一键生成环境机型
          </el-button>
          <el-button type="warning" plain :disabled="selectedRows.length === 0" @click="batchBan">批量拉黑</el-button>
          <el-button type="danger" plain :disabled="selectedRows.length === 0" @click="deleteBatch">移除机型</el-button>
        </div>
      </div>

      <el-table
        ref="tableRef"
        :data="tableData"
        style="width: 100%"
        v-loading="loading"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column prop="device_model" label="设备型号" min-width="150" />
        <el-table-column prop="os_version" label="系统版本" width="120" align="center" />
        <el-table-column prop="app_version" label="WA/应用版本" width="140" align="center" />
        <el-table-column prop="device_id" label="设备唯一识别码 (Device ID)" min-width="250">
          <template #default="{ row }">
            <span style="font-family: monospace; color: #666">{{ row.device_id }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'danger'" size="small">
              {{ row.status === 'active' ? '正常' : '已拉黑' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="生成时间" width="180" align="center">
           <template #default="{ row }"> {{ formatTime(row.created_at) }} </template>
        </el-table-column>
      </el-table>

      <div class="pagination-footer">
        <span class="total-text">共 {{ total }} 条</span>
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[20, 50, 100]"
          layout="sizes, prev, pager, next, jumper"
          :total="total"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import http from '@/plugins/http'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)
const selectedRows = ref([])
const tableRef = ref(null)

const filters = reactive({
  device_model: '',
  status: ''
})

const formatTime = (iso: string) => iso ? new Date(iso).toLocaleString('zh-CN') : '-'

const fetchData = async () => {
  loading.value = true
  try {
    const res = await http.get('/fingerprints/list', {
      params: {
        page: currentPage.value,
        size: pageSize.value,
        device_model: filters.device_model,
        status: filters.status
      }
    })
    tableData.value = res.data?.items || []
    total.value = res.data?.total || 0
  } catch (err) {
    ElMessage.error('无法获取机型数据')
  } finally {
    loading.value = false
  }
}

const handleSelectionChange = (val: any[]) => {
  selectedRows.value = val
}

const clearSelection = () => {
  tableRef.value?.clearSelection()
}

const resetFilters = () => {
  filters.device_model = ''
  filters.status = ''
  currentPage.value = 1
  fetchData()
}

const generateFingerprints = async () => {
  try {
    await ElMessageBox.confirm('确定要随机生成 10 组全新的指纹机型环境吗？', '提示')
    await http.post('/fingerprints/generate', { count: 10 })
    ElMessage.success('成功生成环境')
    fetchData()
  } catch {}
}

const batchBan = async () => {
  const ids = selectedRows.value.map(r => r.id)
  try {
    await ElMessageBox.confirm(`确定将选中的 ${ids.length} 个环境设备拉黑吗？`, '警告', { type: 'warning' })
    await http.post('/fingerprints/batch-ban', { ids })
    ElMessage.success('批量拉黑成功')
    fetchData()
  } catch {}
}

const deleteBatch = async () => {
  const ids = selectedRows.value.map(r => r.id)
  try {
    await ElMessageBox.confirm(`确定永久删除选中的 ${ids.length} 个机型数据吗？`, '危险操作', { type: 'warning' })
    await http.post('/fingerprints/batch-delete', { ids })
    ElMessage.success('彻底移除成功')
    fetchData()
  } catch {}
}

onMounted(fetchData)
</script>

<style scoped>
.page-container {
  padding: 24px;
}
.page-header {
  margin-bottom: 16px;
}
.page-header h2 {
  font-size: 20px;
  font-weight: 600;
  margin: 0;
}
.filter-card { margin-bottom: 16px; border-radius: 12px; }
.filter-actions { display: flex; justify-content: flex-end; }
.toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.toolbar-left { font-size: 14px; color: var(--el-text-color-secondary); }
.highlight { color: var(--el-text-color-primary); font-weight: 600; }
.toolbar-right { display: flex; gap: 12px; }
.table-card { border-radius: 12px; padding: 4px; }
.pagination-footer { margin-top: 24px; display: flex; justify-content: space-between; align-items: center; }
.total-text { font-size: 14px; color: var(--el-text-color-secondary); }
</style>
