<template>
  <div class="page-container">
    <!-- ===== Header ===== -->
    <div class="page-header">
      <h2>账号管理</h2>
    </div>

    <!-- ===== 1. Filter Section ===== -->
    <el-card class="filter-card" shadow="hover">
      <el-form :model="filters" label-width="90px" class="filter-form" size="default">
        <el-row :gutter="20">
          <el-col :span="6"><el-form-item label="账号:"><el-input v-model="filters.account" placeholder="请输入账号" clearable /></el-form-item></el-col>
          <el-col :span="6"><el-form-item label="风控状态"><el-select v-model="filters.windControl" placeholder="请选择风控状态" clearable style="width:100%"><el-option label="正常" value="normal" /><el-option label="风控中" value="risk" /></el-select></el-form-item></el-col>
          <el-col :span="6"><el-form-item label="账号状态"><el-select v-model="filters.status" placeholder="请选择账号状态" clearable style="width:100%"><el-option label="在线" value="online" /><el-option label="离线" value="offline" /><el-option label="封禁" value="banned" /></el-select></el-form-item></el-col>
          <el-col :span="6"><el-form-item label="IP分组:"><el-select v-model="filters.ipGroup" placeholder="请选择IP分组" clearable style="width:100%"><el-option label="分组A" value="A" /><el-option label="分组B" value="B" /></el-select></el-form-item></el-col>

          <el-col :span="6"><el-form-item label="账号版本:"><el-select v-model="filters.version" placeholder="请选择账号版本" clearable style="width:100%"><el-option label="商业版" value="business" /><el-option label="个人版" value="personal" /></el-select></el-form-item></el-col>
          <el-col :span="6"><el-form-item label="绑定标签:"><el-select v-model="filters.tag" placeholder="选择绑定标签" clearable style="width:100%"><el-option v-for="tag in tags" :key="tag.id" :label="tag.name" :value="tag.id" /></el-select></el-form-item></el-col>
          <el-col :span="6"><el-form-item label="设置头像:"><el-select v-model="filters.hasAvatar" placeholder="是否设置头像" clearable style="width:100%"><el-option label="是" :value="true" /><el-option label="否" :value="false" /></el-select></el-form-item></el-col>
          <el-col :span="6"><el-form-item label="绑定客服:"><el-select v-model="filters.bindCS" placeholder="请选择绑定客服" clearable style="width:100%"><el-option label="客服1" value="cs1" /></el-select></el-form-item></el-col>

          <el-col :span="6"><el-form-item label="重新注册:"><el-select v-model="filters.reRegister" placeholder="是否重新注册" clearable style="width:100%"><el-option label="是" :value="true" /><el-option label="否" :value="false" /></el-select></el-form-item></el-col>
          <el-col :span="6"><el-form-item label="是否抢登:"><el-select v-model="filters.forceLogin" placeholder="是否抢登" clearable style="width:100%"><el-option label="是" :value="true" /><el-option label="否" :value="false" /></el-select></el-form-item></el-col>

          <el-col :span="12" class="filter-actions">
            <el-button @click="resetFilters">重置</el-button>
            <el-button type="primary" @click="fetchAccounts">查询</el-button>
            <el-button link style="margin-left:8px" @click="showFilter = !showFilter">
              {{ showFilter ? '收起' : '展开' }}
              <el-icon :class="showFilter ? 'rotate-180' : ''"><arrow-up /></el-icon>
            </el-button>
          </el-col>
        </el-row>
      </el-form>
    </el-card>

    <!-- ===== 2. Stats & Main Actions ===== -->
    <div class="stats-action-bar">
      <div class="stats-info">
        <span>账号总数: <b>{{ stats.total }}</b></span>
        <span>在线: <b class="text-success">{{ stats.online }}</b></span>
        <span>离线: <b class="text-warning">{{ stats.offline }}</b></span>
        <span>封禁: <b class="text-danger">{{ stats.banned }}</b></span>
        <span>密钥错误: <b class="text-danger">{{ stats.keyError }}</b></span>
        <span>登录失败: <b class="text-danger">{{ stats.loginFail }}</b></span>
      </div>
      <div class="main-actions">
        <el-button type="primary" plain @click="batchUnban">一键移除封禁账号</el-button>
        <el-button type="primary" @click="batchOnline">全部上线</el-button>
        <el-button type="primary" @click="batchOffline">全部下线</el-button>
        <el-button plain @click="openDialog"><el-icon style="margin-right:4px"><upload /></el-icon>导入账号</el-button>
        <el-button plain @click="scanLogin"><el-icon style="margin-right:4px"><full-screen /></el-icon>扫码登录</el-button>
      </div>
    </div>

    <!-- ===== 3. Batch Actions ===== -->
    <el-card class="batch-bar" shadow="never" :body-style="{ padding: '12px 16px' }">
      <div class="batch-content">
        <div class="selection-info">
          已选择 <span class="highlight">{{ selectedRows.length }}</span> 项
          <el-button link type="primary" @click="clearSelection" v-if="selectedRows.length">清空</el-button>
        </div>
        <div class="batch-btns">
          <el-button size="small" plain @click="batchSetInfo">批量设置账户信息</el-button>
          <el-button size="small" plain @click="batchAdd2FA">增加二次验证</el-button>
          <el-button size="small" plain @click="batchReRegister">重新注册</el-button>
          <el-button size="small" plain @click="batchHold">加入暂存库</el-button>
          <el-button size="small" plain @click="batchTag">绑定标签</el-button>
          <el-button size="small" plain @click="exportAccounts">导出账号</el-button>
          <el-button size="small" plain @click="batchChangeIP">更换IP</el-button>
          <el-button size="small" plain @click="batchOnline">上线</el-button>
          <el-button size="small" plain @click="batchOffline">下线</el-button>
          <el-button size="small" type="danger" plain @click="batchDelete">移除</el-button>
        </div>
      </div>
    </el-card>

    <!-- ===== 4. Table ===== -->
    <el-card shadow="never" class="table-card">
      <el-table
        ref="multipleTable"
        :data="accounts"
        @selection-change="handleSelectionChange"
        class="data-table"
        header-cell-class-name="table-header"
      >
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column prop="protocol" label="账号" width="180" />
        <el-table-column label="头像" width="80" align="center">
          <template #default="{ row }">
            <el-avatar :size="32" :src="row.avatar || defaultAvatar" />
          </template>
        </el-table-column>
        <el-table-column prop="tag" label="标签" align="center">
          <template #default="{ row }">
            <el-tag effect="dark" type="info" size="small">{{ row.tag || '未分类' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="风控状态" align="center">
          <template #default="{ row }">
            <el-tag type="info" effect="plain" size="small">{{ row.windControl || '-' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="账号状态" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.status === 'active'" type="primary" effect="dark" size="small">在线</el-tag>
            <el-tag v-else-if="row.status === 'banned'" type="danger" effect="dark" size="small">封禁</el-tag>
            <el-tag v-else type="info" effect="plain" size="small">离线</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="IP分组" align="center">
          <template #default="{ row }">{{ row.ipGroup || '-' }}</template>
        </el-table-column>
        <el-table-column label="账号版本" align="center">
          <template #default="{ row }">{{ row.version || '-' }}</template>
        </el-table-column>
        <el-table-column label="绑定客服" align="center">
          <template #default="{ row }">{{ row.bindCS || '-' }}</template>
        </el-table-column>
        <el-table-column prop="created_at" label="注册时间" width="170" align="center">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
        <el-table-column prop="last_login" label="上号时间" width="170" align="center">
          <template #default="{ row }">{{ formatDate(row.last_login) }}</template>
        </el-table-column>
      </el-table>

      <!-- ===== 5. Pagination ===== -->
      <div class="pagination-footer">
        <span class="total-text">共 {{ total }} 条</span>
        <el-pagination
          background
          layout="sizes, prev, pager, next, jumper"
          :total="total"
          :page-sizes="[10, 20, 50, 100]"
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- ===== Import Dialog ===== -->
    <el-dialog v-model="showDialog" title="账号导入" width="600px" destroy-on-close>
      <div class="dialog-body">
        <el-form label-position="top">
          <el-form-item label="绑定标签">
            <div class="flex-row">
              <el-select v-model="importTag" placeholder="请选择标签" style="flex:1">
                <el-option v-for="t in tags" :key="t.id" :label="t.name" :value="t.name" />
              </el-select>
              <el-button type="primary" link @click="$router.push('/tags')">管理标签</el-button>
            </div>
          </el-form-item>

          <el-form-item label="参数类型">
            <el-select disabled model-value="六分段" style="width:100%" />
          </el-form-item>

          <el-form-item label="拖拽上传">
            <el-upload
              class="upload-demo"
              drag
              :action="dummyUploadUrl"
              :auto-upload="false"
              :show-file-list="false"
              :on-change="handleFileChange"
            >
              <el-icon class="el-icon--upload"><upload-filled /></el-icon>
              <div class="el-upload__text">
                将 .txt 文件拖到此处，或 <em>点击上传</em>
              </div>
              <template #tip v-if="selectedFile">
                <div class="file-tip">
                  已选择文件: <b>{{ selectedFile.name }}</b>
                </div>
              </template>
            </el-upload>
          </el-form-item>

          <el-form-item label="或手动填写">
            <el-input
              v-model="pastedText"
              type="textarea"
              :rows="5"
              placeholder="一行一个：手机号（或——）账号公钥、账号私钥、消息公钥、消息私钥"
            />
          </el-form-item>
        </el-form>
      </div>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showDialog = false">取消</el-button>
          <el-button type="primary" :loading="uploading" @click="confirmImport">
            {{ uploading ? '导入中...' : '确认导入' }}
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Upload, FullScreen, ArrowUp, UploadFilled } from '@element-plus/icons-vue'
import http from '@/plugins/http'
import { ElMessage, ElMessageBox } from 'element-plus'

const downloadBlob = (blob, filename) => {
  const url = window.URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename || 'download'
  document.body.appendChild(a)
  a.click()
  a.remove()
  window.URL.revokeObjectURL(url)
}

// ===== State =====
const showFilter = ref(true)
const filters = reactive({
  account: '',
  windControl: '',
  status: '',
  ipGroup: '',
  version: '',
  tag: '',
  hasAvatar: '',
  bindCS: '',
  reRegister: '',
  forceLogin: ''
})
const showDialog = ref(false)
const uploading = ref(false)
const accounts = ref([])
const selectedRows = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const tags = ref([])
const importTag = ref('')
const selectedFile = ref(null)
const pastedText = ref('')
const dummyUploadUrl = ref('#')
const defaultAvatar = 'https://cube.elemecdn.com/3/7c/3ea6beec64369c2642b92c6726f1epng.png'

const stats = reactive({
  total: 0,
  online: 0,
  offline: 0,
  banned: 0,
  keyError: 0,
  loginFail: 0
})

// ===== Table Ref =====
const multipleTable = ref(null)

// ===== Methods =====
const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const d = new Date(dateStr)
  return d.toLocaleString('zh-CN')
}

const fetchAccounts = async () => {
  try {
    const params = {
      page: currentPage.value,
      per_page: pageSize.value,
      ...filters
    }
    const res = await http.get('/accounts/', { params })
    if (res.data) {
      accounts.value = Array.isArray(res.data) ? res.data : (res.data.accounts || res.data.items || [])
      total.value = Array.isArray(res.data) ? accounts.value.length : (res.data.total || 0)
      if (res.data.stats) {
        Object.assign(stats, res.data.stats)
      } else {
        stats.total = total.value
        stats.online = accounts.value.filter(a => a.status === 'active').length
        stats.offline = accounts.value.filter(a => a.status === 'offline').length
        stats.banned = accounts.value.filter(a => a.status === 'banned').length
      }
    }
  } catch (err) {
    console.error('获取账号列表失败:', err)
    ElMessage.error('获取账号列表失败')
  }
}

const fetchTags = async () => {
  try {
    const res = await http.get('/tags/list')
    tags.value = res.data?.tags || res.data?.items || res.data || []
  } catch (err) {
    console.error('获取标签失败:', err)
  }
}

const resetFilters = () => {
  Object.keys(filters).forEach(key => {
    filters[key] = ''
  })
  fetchAccounts()
}

const handleSelectionChange = (selection) => {
  selectedRows.value = selection
}

const clearSelection = () => {
  multipleTable.value?.clearSelection()
}

const handleSizeChange = (val) => {
  pageSize.value = val
  fetchAccounts()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  fetchAccounts()
}

const openDialog = () => {
  showDialog.value = true
  selectedFile.value = null
  pastedText.value = ''
  importTag.value = ''
}

const handleFileChange = (file) => {
  selectedFile.value = file.raw
}

const confirmImport = async () => {
  if (!selectedFile.value && !pastedText.value.trim()) {
    ElMessage.warning('请上传文件或手动输入账号信息')
    return
  }
  uploading.value = true
  try {
    const formData = new FormData()
    if (selectedFile.value) {
      formData.append('file', selectedFile.value)
    }
    if (pastedText.value.trim()) {
      formData.append('text_data', pastedText.value.trim())
    }
    if (importTag.value) {
      formData.append('tag', importTag.value)
    }
    await http.post('/accounts/import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    ElMessage.success('导入成功')
    showDialog.value = false
    fetchAccounts()
  } catch (err) {
    console.error('导入失败:', err)
    ElMessage.error(err.response?.data?.message || '导入失败')
  } finally {
    uploading.value = false
  }
}

// ===== Batch Actions =====
const batchUnban = async () => {
  try {
    await ElMessageBox.confirm('确定移除所有封禁账号吗？', '提示', { type: 'warning' })
    await http.post('/accounts/batch-unban')
    ElMessage.success('操作成功')
    fetchAccounts()
  } catch (err) {
    if (err !== 'cancel') ElMessage.error('操作失败')
  }
}

const batchOnline = async () => {
  const ids = selectedRows.value.map(r => r.id)
  if (!ids.length) {
    ElMessage.warning('请先选择账号')
    return
  }
  try {
    await http.post('/accounts/batch-online', { ids })
    ElMessage.success('上线成功')
    fetchAccounts()
  } catch (err) {
    ElMessage.error('操作失败')
  }
}

const batchOffline = async () => {
  const ids = selectedRows.value.map(r => r.id)
  if (!ids.length) {
    ElMessage.warning('请先选择账号')
    return
  }
  try {
    await http.post('/accounts/batch-offline', { ids })
    ElMessage.success('下线成功')
    fetchAccounts()
  } catch (err) {
    ElMessage.error('操作失败')
  }
}

const batchSetInfo = async () => {
  const ids = selectedRows.value.map(r => r.id)
  if (!ids.length) return ElMessage.warning('请先选择账号')
  
  try {
    const { value: avatar } = await ElMessageBox.prompt('请输入头像 URL (留空不修改)', '批量设置', {
      inputPlaceholder: 'https://example.com/avatar.png'
    })
    await http.post('/accounts/batch-set-info', { ids, avatar })
    ElMessage.success('设置成功')
    fetchAccounts()
  } catch {}
}

const batchAdd2FA = async () => {
  const ids = selectedRows.value.map(r => r.id)
  if (!ids.length) return ElMessage.warning('请先选择账号')
  try {
    const { value: two_fa } = await ElMessageBox.prompt('请输入二次验证码', '增加 2FA', {
      inputPattern: /^\d{6}$/,
      inputErrorMessage: '请输入 6 位数字密钥'
    })
    await http.post('/accounts/batch-add-2fa', { ids, two_fa })
    ElMessage.success('2FA 设置成功')
  } catch {}
}

const batchReRegister = async () => {
  ElMessage.info('正在将选中账号跳回协议注册流程...')
  // Mock: in real world, this would send these IDs to a task queue
  setTimeout(() => ElMessage.success('已重新加入注册队列'), 1500)
}

const batchHold = async () => {
  const ids = selectedRows.value.map(r => r.id)
  if (!ids.length) return ElMessage.warning('请先选择账号')
  await http.post('/accounts/batch-hold', { ids, is_hold: true })
  ElMessage.success('已加入暂存库')
  fetchAccounts()
}

const batchTag = async () => {
  const ids = selectedRows.value.map(r => r.id)
  if (!ids.length) return ElMessage.warning('请先选择账号')
  try {
    const { value: tag_name } = await ElMessageBox.prompt('请输入或选择新标签', '绑定标签', {
      inputPlaceholder: '例如: 营销A组'
    })
    if (!tag_name) return
    await http.post('/accounts/batch-tag', { ids, tag_name })
    ElMessage.success('标签绑定成功')
    fetchAccounts()
    fetchTags()
  } catch {}
}

const exportAccounts = async () => {
  try {
    ElMessage.info('正在准备导出数据...')
    const res = await http.get('/accounts/export', { responseType: 'blob' })
    downloadBlob(res.data, `accounts_export_${Date.now()}.csv`)
    ElMessage.success('导出成功')
  } catch (err) {
    ElMessage.error('导出账号失败')
  }
}

const batchChangeIP = async () => {
  const ids = selectedRows.value.map(r => r.id)
  if (!ids.length) return ElMessage.warning('请先选择账号')
  try {
    const { value: ip_group } = await ElMessageBox.prompt('请输入目标 IP 分组名称', '更换 IP', {
      inputPlaceholder: '例如: US-Socks5-01'
    })
    await http.post('/accounts/batch-change-ip', { ids, ip_group })
    ElMessage.success('IP 更换成功')
    fetchAccounts()
  } catch {}
}

const scanLogin = () => {
  ElMessageBox.alert('请使用手机 WhatsApp 扫描屏幕二维码 (模拟请求中...)', '扫码登录', {
    confirmButtonText: '确定',
    callback: () => ElMessage.success('登录成功')
  })
}

const batchDelete = async () => {
  const ids = selectedRows.value.map(r => r.id)
  if (!ids.length) {
    ElMessage.warning('请先选择要移除的账号')
    return
  }
  try {
    await ElMessageBox.confirm(`确定永久移除选中个 ${ids.length} 账号吗？此操作不可逆。`, '警告', { 
      type: 'error',
      confirmButtonClass: 'el-button--danger'
    })
    await http.post('/accounts/batch-delete', { ids })
    ElMessage.success('移除成功')
    fetchAccounts()
  } catch (err) {
    if (err !== 'cancel') ElMessage.error('操作失败')
  }
}

// ===== Lifecycle =====
onMounted(() => {
  fetchAccounts()
  fetchTags()
})
</script>

<style scoped>
.page-container {
  padding: 20px;
}
.page-header {
  margin-bottom: 20px;
}
.page-header h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}
.filter-card {
  margin-bottom: 16px;
}
.filter-form :deep(.el-form-item) {
  margin-bottom: 12px;
}
.filter-actions {
  display: flex;
  align-items: flex-end;
  justify-content: flex-end;
  padding-bottom: 12px;
}
.rotate-180 {
  transform: rotate(180deg);
  transition: transform 0.3s;
}
.stats-action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding: 12px 16px;
  background: #f5f7fa;
  border-radius: 4px;
}
.stats-info span {
  margin-right: 20px;
  font-size: 14px;
  color: #606266;
}
.stats-info b {
  font-weight: 600;
}
.text-success { color: #67c23a; }
.text-warning { color: #e6a23c; }
.text-danger { color: #f56c6c; }
.main-actions {
  display: flex;
  gap: 8px;
}
.batch-bar {
  margin-bottom: 16px;
}
.batch-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.selection-info {
  font-size: 14px;
  color: #606266;
}
.selection-info .highlight {
  color: #409eff;
  font-weight: 600;
  margin: 0 4px;
}
.batch-btns {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.table-card {
  margin-bottom: 20px;
}
.data-table {
  width: 100%;
}
:deep(.table-header) {
  background: #f5f7fa !important;
  color: #303133;
  font-weight: 600;
}
.pagination-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 16px;
  border-top: 1px solid #ebeef5;
  margin-top: 16px;
}
.total-text {
  font-size: 14px;
  color: #606266;
}
.dialog-body {
  padding: 0 20px;
}
.flex-row {
  display: flex;
  align-items: center;
  gap: 12px;
}
.file-tip {
  margin-top: 8px;
  font-size: 13px;
  color: #67c23a;
}
:deep(.el-upload-dragger) {
  width: 100%;
}
</style>
