<template>
  <div class="page-container">
    <!-- Header -->
    <div class="page-header">
      <h2>批量私信</h2>
    </div>

    <!-- Stats & Main Actions -->
    <div class="stats-action-bar">
      <div class="stats-info">
        <span>待发送: <b>{{ stats.pending }}</b></span>
        <span class="text-success">已发送: <b>{{ stats.sent }}</b></span>
        <span class="text-warning">失败: <b>{{ stats.failed }}</b></span>
        <span class="text-info">暂停: <b>{{ stats.paused }}</b></span>
      </div>
      <div class="main-actions">
        <el-button type="primary" @click="sendMessages">开始发送</el-button>
        <el-button @click="pauseSending">暂停发送</el-button>
        <el-button @click="stopSending">停止发送</el-button>
        <el-button plain @click="openDialog"><el-icon style="margin-right:4px"><upload /></el-icon>导入联系人</el-button>
        <el-button plain @click="openTemplateDialog"><el-icon style="margin-right:4px"><document /></el-icon>消息模板</el-button>
      </div>
    </div>

    <!-- Batch Actions -->
    <el-card class="batch-bar" shadow="never" :body-style="{ padding: '12px 16px' }">
      <div class="batch-content">
        <div class="selection-info">
          已选择 <span class="highlight">{{ selectedRows.length }}</span> 项
          <el-button link type="primary" @click="clearSelection" v-if="selectedRows.length">清空</el-button>
        </div>
        <div class="batch-btns">
          <el-button size="small" plain @click="batchEdit">批量编辑</el-button>
          <el-button size="small" plain @click="batchDelete">批量删除</el-button>
          <el-button size="small" plain @click="exportResults">导出结果</el-button>
          <el-button size="small" plain @click="batchResend">重新发送</el-button>
        </div>
      </div>
    </el-card>

    <!-- Table -->
    <el-card shadow="never" class="table-card">
      <el-table
        ref="multipleTable"
        :data="messages"
        @selection-change="handleSelectionChange"
        class="data-table"
        header-cell-class-name="table-header"
      >
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column prop="contact" label="联系人" width="150" />
        <el-table-column prop="phone" label="手机号" width="150" />
        <el-table-column prop="message" label="消息内容" show-overflow-tooltip />
        <el-table-column label="发送状态" align="center" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.status === 'sent'" type="success" effect="dark" size="small">已发送</el-tag>
            <el-tag v-else-if="row.status === 'failed'" type="danger" effect="dark" size="small">失败</el-tag>
            <el-tag v-else-if="row.status === 'pending'" type="info" effect="plain" size="small">待发送</el-tag>
            <el-tag v-else-if="row.status === 'paused'" type="warning" effect="plain" size="small">暂停</el-tag>
            <el-tag v-else type="info" effect="plain" size="small">未知</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="sendTime" label="发送时间" width="170" align="center">
          <template #default="{ row }">{{ formatDate(row.sendTime) }}</template>
        </el-table-column>
        <el-table-column prop="retryCount" label="重试次数" width="100" align="center" />
        <el-table-column label="操作" width="150" fixed="right" align="center">
          <template #default="{ row }">
            <el-button size="small" link @click="editMessage(row)">编辑</el-button>
            <el-button size="small" link @click="resendMessage(row)">重发</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- Pagination -->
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

    <!-- Import Dialog -->
    <el-dialog v-model="showDialog" title="导入联系人" width="600px" destroy-on-close>
      <div class="dialog-body">
        <el-form label-position="top">
          <el-form-item label="消息模板">
            <div class="flex-row">
              <el-select v-model="selectedTemplate" placeholder="请选择消息模板" style="flex:1">
                <el-option v-for="template in templates" :key="template.id" :label="template.name" :value="template.id" />
              </el-select>
              <el-button type="primary" link @click="openTemplateDialog">管理模板</el-button>
            </div>
          </el-form-item>

          <el-form-item label="导入方式">
            <el-radio-group v-model="importMethod" style="margin-bottom: 16px;">
              <el-radio label="file">文件导入</el-radio>
              <el-radio label="manual">手动输入</el-radio>
            </el-radio-group>

            <div v-if="importMethod === 'file'">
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
                  将 .csv 或 .xlsx 文件拖到此处，或 <em>点击上传</em>
                </div>
                <template #tip v-if="selectedFile">
                  <div class="file-tip">
                    已选择文件: <b>{{ selectedFile.name }}</b>
                  </div>
                </template>
              </el-upload>
            </div>

            <div v-else>
              <el-input
                v-model="pastedContacts"
                type="textarea"
                :rows="8"
                placeholder="一行一个：姓名,手机号 或 姓名,手机号,自定义变量1,自定义变量2&#10;例如：张三,13800138000,张先生,你好&#10;李四,13900139000,李先生,您好"
              />
            </div>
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

    <!-- Template Dialog -->
    <el-dialog v-model="showTemplateDialog" title="消息模板管理" width="700px" destroy-on-close>
      <div class="dialog-body">
        <div class="template-actions">
          <el-button type="primary" @click="addNewTemplate">新增模板</el-button>
        </div>
        
        <el-table :data="templates" style="margin-top: 16px;">
          <el-table-column prop="name" label="模板名称" />
          <el-table-column prop="content" label="模板内容" show-overflow-tooltip />
          <el-table-column label="操作" width="150" align="center">
            <template #default="{ row, $index }">
              <el-button size="small" link @click="editTemplate(row, $index)">编辑</el-button>
              <el-button size="small" link @click="deleteTemplate(row, $index)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showTemplateDialog = false">关闭</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- Template Edit Dialog -->
    <el-dialog v-model="showTemplateEditDialog" :title="editingTemplate.id ? '编辑模板' : '新增模板'" width="600px">
      <el-form :model="editingTemplate" label-width="80px">
        <el-form-item label="模板名称">
          <el-input v-model="editingTemplate.name" placeholder="请输入模板名称" />
        </el-form-item>
        <el-form-item label="模板内容">
          <el-input
            v-model="editingTemplate.content"
            type="textarea"
            :rows="6"
            placeholder="请输入消息模板内容，可使用变量如：{{name}}, {{custom1}}, {{custom2}}"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showTemplateEditDialog = false">取消</el-button>
        <el-button type="primary" @click="saveTemplate">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Upload, Document, UploadFilled } from '@element-plus/icons-vue'
import http from '@/plugins/http'
import { ElMessage, ElMessageBox } from 'element-plus'

// State
const showDialog = ref(false)
const showTemplateDialog = ref(false)
const showTemplateEditDialog = ref(false)
const uploading = ref(false)
const messages = ref([])
const selectedRows = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const templates = ref([
  { id: 1, name: '通用问候', content: '您好 {{name}}，这是我们公司的最新产品信息，希望能对您有帮助。' },
  { id: 2, name: '促销活动', content: '{{name}} 先生/女士，我们有一个特别优惠活动想告知您，详情请看...' },
])
const selectedTemplate = ref('')
const importMethod = ref('file')
const selectedFile = ref(null)
const pastedContacts = ref('')
const dummyUploadUrl = ref('#')
const editingTemplate = ref({ id: null, name: '', content: '' })

const stats = reactive({
  pending: 0,
  sent: 0,
  failed: 0,
  paused: 0
})

// Table Ref
const multipleTable = ref(null)

// Methods
const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const d = new Date(dateStr)
  return d.toLocaleString('zh-CN')
}

const fetchMessages = async () => {
  try {
    const params = {
      page: currentPage.value,
      per_page: pageSize.value
    }
    const res = await http.get('/messages/', { params })
    if (res.data) {
      messages.value = res.data.messages || res.data.items || []
      total.value = res.data.total || 0
      
      // Update stats
      stats.pending = messages.value.filter(m => m.status === 'pending').length
      stats.sent = messages.value.filter(m => m.status === 'sent').length
      stats.failed = messages.value.filter(m => m.status === 'failed').length
      stats.paused = messages.value.filter(m => m.status === 'paused').length
    }
  } catch (err) {
    console.error('获取消息列表失败:', err)
    ElMessage.error('获取消息列表失败')
  }
}

const handleSelectionChange = (selection) => {
  selectedRows.value = selection
}

const clearSelection = () => {
  multipleTable.value?.clearSelection()
}

const handleSizeChange = (val) => {
  pageSize.value = val
  fetchMessages()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  fetchMessages()
}

const openDialog = () => {
  showDialog.value = true
  selectedFile.value = null
  pastedContacts.value = ''
  selectedTemplate.value = ''
  importMethod.value = 'file'
}

const openTemplateDialog = () => {
  showTemplateDialog.value = true
}

const handleFileChange = (file) => {
  selectedFile.value = file.raw
}

const confirmImport = async () => {
  if (!selectedFile.value && !pastedContacts.value.trim()) {
    ElMessage.warning('请上传文件或手动输入联系人信息')
    return
  }
  if (!selectedTemplate.value) {
    ElMessage.warning('请选择消息模板')
    return
  }
  
  uploading.value = true
  try {
    const formData = new FormData()
    if (selectedFile.value) {
      formData.append('file', selectedFile.value)
    }
    if (pastedContacts.value.trim()) {
      formData.append('contacts_data', pastedContacts.value.trim())
    }
    if (selectedTemplate.value) {
      formData.append('template_id', selectedTemplate.value.toString())
    }
    
    await http.post('/messages/import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    ElMessage.success('导入成功')
    showDialog.value = false
    fetchMessages()
  } catch (err) {
    console.error('导入失败:', err)
    ElMessage.error(err.response?.data?.message || '导入失败')
  } finally {
    uploading.value = false
  }
}

const sendMessages = () => {
  ElMessage.success('开始发送消息')
}

const pauseSending = () => {
  ElMessage.info('已暂停发送')
}

const stopSending = () => {
  ElMessage.info('已停止发送')
}

const batchEdit = () => {
  if (selectedRows.value.length === 0) {
    ElMessage.warning('请先选择要编辑的记录')
    return
  }
  ElMessage.info('批量编辑功能')
}

const batchDelete = async () => {
  if (selectedRows.value.length === 0) {
    ElMessage.warning('请先选择要删除的记录')
    return
  }
  try {
    await ElMessageBox.confirm(`确定删除选中个 ${selectedRows.value.length} 条记录吗？`, '提示', { type: 'warning' })
    const ids = selectedRows.value.map(r => r.id)
    await http.post('/messages/batch-delete', { ids })
    ElMessage.success('删除成功')
    fetchMessages()
  } catch (err) {
    if (err !== 'cancel') ElMessage.error('删除失败')
  }
}

const exportResults = () => {
  ElMessage.info('导出结果功能')
}

const batchResend = () => {
  if (selectedRows.value.length === 0) {
    ElMessage.warning('请先选择要重发的记录')
    return
  }
  ElMessage.success(`已重新发送 ${selectedRows.value.length} 条消息`)
}

const editMessage = (row) => {
  ElMessage.info('编辑消息功能')
}

const resendMessage = (row) => {
  ElMessage.success(`已重新发送消息给 ${row.contact}`)
}

const addNewTemplate = () => {
  editingTemplate.value = { id: null, name: '', content: '' }
  showTemplateEditDialog.value = true
}

const editTemplate = (row, index) => {
  editingTemplate.value = { ...row }
  showTemplateEditDialog.value = true
}

const deleteTemplate = async (row, index) => {
  try {
    await ElMessageBox.confirm('确定删除该模板吗？', '提示', { type: 'warning' })
    templates.value.splice(index, 1)
    ElMessage.success('模板已删除')
  } catch (err) {}
}

const saveTemplate = () => {
  if (!editingTemplate.value.name || !editingTemplate.value.content) {
    ElMessage.warning('请填写完整模板信息')
    return
  }
  
  if (editingTemplate.value.id) {
    const index = templates.value.findIndex(t => t.id === editingTemplate.value.id)
    if (index !== -1) {
      templates.value[index] = { ...editingTemplate.value }
    }
  } else {
    editingTemplate.value.id = Math.max(0, ...templates.value.map(t => t.id)) + 1
    templates.value.push({ ...editingTemplate.value })
  }
  
  ElMessage.success('模板保存成功')
  showTemplateEditDialog.value = false
}

// Lifecycle
onMounted(() => {
  fetchMessages()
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
.text-info { color: #909399; }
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
.template-actions {
  display: flex;
  justify-content: flex-end;
}
</style>
