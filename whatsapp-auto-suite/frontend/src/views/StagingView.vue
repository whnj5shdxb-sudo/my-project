<template>
  <div class="page-container">
    <div class="page-header">
      <div class="header-left">
        <h2>暂存库管理</h2>
      </div>
    </div>

    <!-- Filter Section -->
    <el-card class="filter-card" shadow="never">
      <el-form :model="filters" class="filter-form">
        <el-row :gutter="20">
          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="账号:">
              <el-input v-model="filters.account" placeholder="请输入账号" clearable style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="12" :md="8">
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
          <el-button type="primary" :disabled="selectedRows.length === 0" @click="moveToMain">转入账号管理</el-button>
          <el-button type="danger" plain :disabled="selectedRows.length === 0" @click="deleteBatch">批量删除</el-button>
        </div>
      </div>

      <el-table
        ref="tableRef"
        :data="tableData"
        style="width: 100%"
        v-loading="loading"
        @selection-change="handleSelectionChange"
        header-cell-class-name="table-header"
      >
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column prop="phone" label="账号" min-width="200" />
        <el-table-column prop="status" label="状态" width="120" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.status === 'active'" type="success" size="small">有效</el-tag>
            <el-tag v-else-if="row.status === 'banned'" type="danger" size="small">封禁</el-tag>
            <el-tag v-else type="info" size="small">离线</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="导入时间" width="200" align="center">
           <template #default="{ row }"> {{ formatTime(row.created_at) }} </template>
        </el-table-column>
        <el-table-column label="操作" width="120" align="center" fixed="right">
          <template #default="{ row }">
            <el-button link class="text-red" @click="deleteRow(row)">删除</el-button>
          </template>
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

<script setup>
import { ref, reactive, onMounted } from 'vue'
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
  account: '',
})

const formatTime = (iso) => iso ? new Date(iso).toLocaleString('zh-CN') : '-'

const fetchData = async () => {
  loading.value = true
  try {
    const res = await http.get('/accounts/', {
      params: {
        page: currentPage.value,
        per_page: pageSize.value,
        account: filters.account,
        is_hold: true
      }
    })
    tableData.value = res.data?.items || []
    total.value = res.data?.total || 0
  } catch (err) {
    ElMessage.error('无法获取暂存库数据')
  } finally {
    loading.value = false
  }
}

const handleSelectionChange = (val) => {
  selectedRows.value = val
}

const clearSelection = () => {
  tableRef.value?.clearSelection()
}

const moveToMain = async () => {
  const ids = selectedRows.value.map(r => r.id)
  try {
    await ElMessageBox.confirm(`确定将 ${ids.length} 个账号转入正式账号管理吗？`, '提示')
    await http.post('/accounts/batch-hold', { ids, is_hold: false })
    ElMessage.success('划转成功')
    fetchData()
  } catch {}
}

const deleteRow = async (row) => {
  try {
    await ElMessageBox.confirm('确定永久删除该账号吗？', '警告', { type: 'warning' })
    await http.post('/accounts/batch-delete', { ids: [row.id] })
    ElMessage.success('删除成功')
    fetchData()
  } catch {}
}

const deleteBatch = async () => {
  const ids = selectedRows.value.map(r => r.id)
  try {
    await ElMessageBox.confirm(`确定永久删除选中的 ${ids.length} 个账号吗？`, '警告', { type: 'warning' })
    await http.post('/accounts/batch-delete', { ids })
    ElMessage.success('批量删除成功')
    fetchData()
  } catch {}
}

const resetFilters = () => {
  filters.account = ''
  currentPage.value = 1
  fetchData()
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
  color: #1f2937;
}
.filter-card { margin-bottom: 16px; border-radius: 8px; }
.filter-actions { display: flex; justify-content: flex-end; }
.toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.toolbar-left { font-size: 14px; color: #6b7280; }
.highlight { color: var(--el-color-primary); font-weight: 600; }
.toolbar-right { display: flex; gap: 12px; }
.table-card { border-radius: 8px; }
:deep(.table-header th) { background-color: #f9fafb !important; color: #6b7280; font-weight: 500; height: 48px; }
.text-red { color: #ef4444; }
.pagination-footer { margin-top: 24px; display: flex; justify-content: space-between; align-items: center; }
.total-text { font-size: 14px; color: #6b7280; }
</style>
