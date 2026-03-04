<template>
  <div class="page-container">
    <!-- Header -->
    <div class="page-header">
      <div class="header-left">
        <h2>代理配置</h2>
      </div>
    </div>

    <!-- Main Content -->
    <div class="main-content">
      <div class="toolbar">
        <div class="toolbar-left">
          <span>
            已选择 <span class="highlight">{{ selectedRows.length }}</span> 项
          </span>
          <el-button link @click="clearSelection" v-if="selectedRows.length > 0"
            >取消选择</el-button
          >
        </div>

        <div class="toolbar-right">
          <el-button type="primary" @click="showImportModal = true">导入IP</el-button>
          <el-button plain @click="checkAliveBatch">批量检测存活</el-button>
          <el-button plain @click="exportIps">导出IP</el-button>
          <el-button
            type="danger"
            plain
            :disabled="selectedRows.length === 0"
            @click="deleteBatch"
            >批量删除</el-button
          >
        </div>
      </div>

      <el-table
        ref="tableRef"
        :data="ipList"
        style="width: 100%"
        v-loading="loading"
        @selection-change="handleSelectionChange"
        header-cell-class-name="table-header"
      >
        <el-table-column type="selection" width="55" align="center" />

        <el-table-column prop="ip_address" label="IP地址" min-width="180">
          <template #default="{ row }">
            <div class="ip-cell">
              <span class="ip-text">{{ row.host }}:{{ row.port }}</span>
              <el-tag size="small" type="info" v-if="row.protocol">{{
                row.protocol.toUpperCase()
              }}</el-tag>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="认证信息" min-width="150" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row.username">{{ row.username }}:******</span>
            <span v-else class="text-gray">无认证</span>
          </template>
        </el-table-column>

        <el-table-column prop="country" label="地区" width="100" align="center">
          <template #default="{ row }">
            <el-tag effect="plain" size="small">{{ row.country || '未知' }}</el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag
              v-if="row.status === 'active'"
              type="success"
              effect="dark"
              size="small"
              >活跃</el-tag
            >
            <el-tag
              v-else-if="row.status === 'dead'"
              type="danger"
              effect="dark"
              size="small"
              >失效</el-tag
            >
            <el-tag v-else type="info" effect="plain" size="small">未知</el-tag>
          </template>
        </el-table-column>

        <el-table-column
          prop="usage_count"
          label="绑定账号数"
          width="120"
          align="center"
          sortable
        />

        <el-table-column
          prop="last_check"
          label="最后检测"
          width="180"
          align="center"
          sortable
        />

        <el-table-column label="操作" width="150" fixed="right" align="center">
          <template #default="{ row }">
            <div class="action-links">
              <el-button link @click="checkAlive(row)">检测</el-button>
              <el-button link @click="editIp(row)">编辑</el-button>
              <el-button link class="text-red" @click="deleteIp(row)">删除</el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-footer">
        <span class="total-text">共 {{ total }} 条</span>
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[20, 50, 100, 200]"
          layout="sizes, prev, pager, next, jumper"
          :total="total"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </div>

    <!-- Import Modal -->
    <el-dialog v-model="showImportModal" title="导入代理IP" width="600px">
      <div class="import-content">
        <div class="format-tip">
          <p>支持格式 (每行一条):</p>
          <p>1. ip:port</p>
          <p>2. ip:port:username:password</p>
          <p>3. protocol://username:password@ip:port</p>
        </div>

        <el-input
          v-model="importText"
          type="textarea"
          rows="10"
          placeholder="在此粘贴IP列表..."
        />

        <div class="upload-area mt-4">
          <el-upload
            class="upload-demo"
            drag
            :action="dummyUploadUrl"
            :auto-upload="false"
            :on-change="handleFileChange"
            :show-file-list="true"
          >
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">
              拖拽文件到此处或 <em>点击上传</em> (支持 .txt)
            </div>
          </el-upload>
        </div>
      </div>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showImportModal = false">取消</el-button>
          <el-button type="primary" @click="confirmImport" :loading="importing"
            >开始导入</el-button
          >
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { UploadFilled } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import http from '@/plugins/http'

/* ------------------- State ------------------- */
const loading = ref(false) 
const ipList = ref<any[]>([]) 
const total = ref(0) 
const currentPage = ref(1)
const pageSize = ref(20)

const selectedRows = ref<any[]>([]) 
const tableRef = ref<any>(null) 

const showImportModal = ref(false)
const importText = ref('')
const importing = ref(false)

const filters = reactive({
  ip: '',
  country: '',
  status: '',
})

/* ------------------- Lifecycle ------------------- */
onMounted(() => {
  fetchIps()
})

/* ------------------- API ------------------- */
const dummyUploadUrl = '#' 
const downloadBlob = (blob: Blob, filename: string) => {
  const url = window.URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  a.remove()
  window.URL.revokeObjectURL(url)
}

/** 取得列表 */
const fetchIps = async () => {
  loading.value = true
  try {
    const res = await http.get('/proxies/list', {
      params: {
        page: currentPage.value,
        size: pageSize.value,
        search: filters.ip || '',
      },
    })
    const data = res.data
    ipList.value = data?.items ?? data ?? []
    if (!Array.isArray(ipList.value)) ipList.value = []
    total.value = data?.total ?? ipList.value.length
  } finally {
    loading.value = false
  }
}

/* ------------------- UI Handlers ------------------- */
const resetFilters = () => {
  filters.ip = ''
  filters.country = ''
  filters.status = ''
  currentPage.value = 1
  fetchIps()
}

const handleSelectionChange = (val: any[]) => {
  selectedRows.value = val
}

/** 清空表格勾选 */
const clearSelection = () => {
  if (tableRef.value) {
    tableRef.value.clearSelection()
  }
  selectedRows.value = []
}

/** 换页大小 */
const handleSizeChange = (val: number) => {
  pageSize.value = val
  currentPage.value = 1
  fetchIps()
}

/** 换当前页 */
const handleCurrentChange = (val: number) => {
  currentPage.value = val
  fetchIps()
}

/* ------------------- Table Actions ------------------- */
const checkAlive = (row: any) => {
  ElMessage.info(`正在检测 ${row.host}:${row.port}...`)
  return http
    .post('/proxies/check', { id: row.id })
    .then((res) => {
      Object.assign(row, res.data || {})
      ElMessage.success('检测完成')
    })
}

const checkAliveBatch = () => {
  if (!selectedRows.value.length) {
    return ElMessage.warning('请先选择 IP')
  }
  ElMessage.info(`批量检测 ${selectedRows.value.length} 条 IP…`)
  const ids = selectedRows.value.map((r: any) => r.id)
  return http
    .post('/proxies/check-batch', { ids })
    .then(() => {
      ElMessage.success('批量检测完毕')
      fetchIps()
    })
}

const deleteIp = (row: any) => {
  ElMessageBox.confirm('确定删除该 IP 吗？', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  })
    .then(() => {
      return http.delete(`/proxies/${row.id}`).then(() => {
        ElMessage.success('删除成功')
        fetchIps()
      })
    })
    .catch(() => {
      /* user cancelled */
    })
}

const deleteBatch = () => {
  if (!selectedRows.value.length) return ElMessage.warning('请选择要删除的 IP')
  ElMessageBox.confirm(
    `确定删除选中个的 ${selectedRows.value.length} 条 IP 吗？`,
    '警告',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    }
  )
    .then(() => {
      const ids = selectedRows.value.map((r) => r.id)
      return http.post('/proxies/batch-delete', { ids }).then(() => {
        ElMessage.success('批量删除成功')
        clearSelection()
        fetchIps()
      })
    })
    .catch(() => {
      /* cancel */
    })
}

/* ------------------- Import Modal ------------------- */
const handleFileChange = (file: any) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    importText.value = (e.target?.result as string) ?? ''
  }
  reader.readAsText(file.raw)
}

const confirmImport = async () => {
  if (!importText.value.trim()) {
    return ElMessage.warning('请输入或上传 IP 列表')
  }
  importing.value = true
  try {
    const res = await http.post('/proxies/import', { text_data: importText.value })
    const imported = res?.data?.imported ?? 0
    const skipped = res?.data?.skipped ?? 0
    ElMessage.success(`导入完成：新增 ${imported} 条，跳过 ${skipped} 条`)
    showImportModal.value = false
    importText.value = ''
    fetchIps()
  } finally {
    importing.value = false
  }
}

/* ------------------- Export & Edit ------------------- */
const exportIps = () => {
  http
    .get('/proxies/export', { responseType: 'blob' })
    .then((res) => {
      const dispo = (res.headers && res.headers['content-disposition']) || ''
      const m = dispo.match(/filename=([^;]+)/i)
      const filename = (m && m[1] ? m[1].replace(/(^\"|\"$)/g, '') : 'proxies.csv')
      downloadBlob(res.data, filename)
      ElMessage.success('已下载导出文件')
    })
}

const editIp = (row: any) => {
  ElMessage.info('编辑功能尚未实现')
}
</script>

<style scoped>
.page-container {
  padding: 24px;
  background-color: #f5f7fa;
  min-height: calc(100vh - 60px);
}
.page-header {
  background: #fff;
  padding: 20px 24px;
  border-radius: 8px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
  margin-bottom: 16px;
}
.header-left h2 {
  margin: 0;
  font-size: 18px;
  color: #374151;
}
.main-content {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
  padding: 24px;
  min-height: 500px;
}
.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}
.toolbar-left {
  font-size: 14px;
  color: #6b7280;
}
.highlight {
  color: var(--el-color-primary);
  font-weight: 600;
}
.toolbar-right {
  display: flex;
  gap: 12px;
}
:deep(.table-header th) {
  background-color: #f9fafb !important;
  color: #6b7280;
  font-weight: 500;
  height: 48px;
}
.ip-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}
.ip-text {
  font-family: monospace;
  font-size: 14px;
}
.text-gray {
  color: #9ca3af;
  font-size: 12px;
}
.action-links {
  display: flex;
  justify-content: center;
  gap: 12px;
}
.text-red {
  color: #ef4444;
}
.pagination-footer {
  margin-top: 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.total-text {
  font-size: 14px;
  color: #6b7280;
}
.format-tip {
  background: #f3f4f6;
  padding: 12px;
  border-radius: 6px;
  margin-bottom: 12px;
  font-size: 12px;
  color: #6b7280;
  line-height: 1.6;
}
.mt-4 {
  margin-top: 16px;
}
.upload-demo .el-upload__text em {
  color: var(--el-color-primary);
}
</style>
