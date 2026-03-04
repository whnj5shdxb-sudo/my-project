<template>
  <div class="page-container">
    <!-- ==================== Header ==================== -->
    <div class="page-header">
      <div class="header-left">
        <h2>标签管理</h2>
      </div>
    </div>

    <!-- ==================== Search Area ==================== -->
    <div class="search-area">
      <div class="search-item">
        <label>标签名称:</label>
        <el-input
          v-model="searchQuery"
          placeholder="请输入"
          style="width: 200px"
          clearable
          @keyup.enter="fetchTags"
        />
      </div>

      <div class="search-actions">
        <el-button @click="resetSearch">重置</el-button>
        <el-button type="primary" @click="fetchTags">查询</el-button>
      </div>
    </div>

    <!-- ==================== Main Content ==================== -->
    <div class="main-content">
      <div class="content-header">
        <h3>标签管理</h3>
        <div class="header-actions">
          <el-button type="primary" class="icon-btn" @click="fetchTags">
            <el-icon><refresh /></el-icon>
          </el-button>

          <el-button type="primary" @click="openCreateModal">新增</el-button>

          <el-button type="danger" plain class="btn-delete-plain" @click="batchDelete">
            移除
          </el-button>
        </div>
      </div>

      <div class="table-container">
        <div class="table-toolbar">
          已选择 <span class="highlight">{{ selectedRows.length }}</span> 项
          <el-button link @click="clearSelection" v-if="selectedRows.length"
            >取消选择</el-button
          >
        </div>

        <el-table
          ref="tableRef"
          :data="tags"
          style="width: 100%"
          v-loading="loading"
          @selection-change="handleSelectionChange"
          header-row-class-name="custom-header"
        >
          <el-table-column type="selection" width="55" />
          <el-table-column prop="name" label="标签名称" min-width="150" align="center" />
          <el-table-column label="标签颜色" width="120" align="center">
            <template #default="{ row }">
              <div class="color-tag">
                <span class="color-block" :style="{ backgroundColor: row.color }"></span>
                <span class="color-text">{{ row.color }}</span>
              </div>
            </template>
          </el-table-column>

          <el-table-column prop="count" label="绑定人数" width="120" align="center">
            <template #default="{ row }">{{ row.count ?? 0 }}</template>
          </el-table-column>

          <el-table-column prop="created_at" label="创建时间" width="200" align="center" />

          <el-table-column label="操作" width="100" align="center" fixed="right">
            <template #default="{ row }">
              <el-button link class="btn-link" @click="startEdit(row)">编辑</el-button>
            </template>
          </el-table-column>
        </el-table>

        <div class="pagination-footer">
          <span class="total-text">共 {{ total }} 条</span>
          <el-pagination
            v-model:current-page="currentPage"
            v-model:page-size="pageSize"
            :page-sizes="[10, 20, 50, 100]"
            layout="sizes, prev, pager, next, jumper"
            :total="total"
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          />
        </div>
      </div>
    </div>

    <!-- ==================== Create / Edit Modal ==================== -->
    <el-dialog v-model="showModal" :title="isEdit ? '编辑标签' : '新增标签'" width="400px">
      <el-form :model="form" label-position="top">
        <el-form-item label="标签名称" required>
          <el-input v-model="form.name" placeholder="请输入标签名称" />
        </el-form-item>

        <el-form-item label="标签颜色">
          <div class="color-picker-container">
            <el-color-picker v-model="form.color" />
            <span class="color-value">{{ form.color }}</span>
          </div>
        </el-form-item>
      </el-form>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showModal = false">取消</el-button>
          <el-button type="primary" @click="submitForm">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { Refresh } from '@element-plus/icons-vue'
import api from '@/plugins/axios' 
import { ElMessage, ElMessageBox } from 'element-plus'

/* ------------------- 基础状态 ------------------- */
const tags = ref<any[]>([])          
const loading = ref(false)          
const total = ref(0)                
const currentPage = ref(1)          
const pageSize = ref(10)            

const searchQuery = ref('')         

const selectedRows = ref<any[]>([]) 
const tableRef = ref<any>(null)

/* ------------------- 表单（新增 / 编辑） ------------------- */
const showModal = ref(false)
const isEdit = ref(false) 

const form = reactive({
  id: null as number | null,
  name: '',
  color: '#888888',
})

/* ------------------- 初始化 ------------------- */
onMounted(() => {
  fetchTags()
})

/* ------------------- 请求 & 数据处理 ------------------- */
const fetchTags = async () => {
  loading.value = true
  try {
    const res = await api.get('/tags/list', {
      params: {
        page: currentPage.value,
        size: pageSize.value,
        search: searchQuery.value.trim(),
      },
    })
    tags.value = res.data.items ?? res.data
    total.value = res.data.total ?? tags.value.length
  } catch (e) {
    console.error(e)
    ElMessage.error('获取标签列表失败')
  } finally {
    loading.value = false
  }
}

/* ------------------- 搜索 & 重置 ------------------- */
const resetSearch = () => {
  searchQuery.value = ''
  currentPage.value = 1
  pageSize.value = 10
  fetchTags()
}

/* ------------------- 表格操作 ------------------- */
const handleSelectionChange = (val: any[]) => {
  selectedRows.value = val
}
const clearSelection = () => {
  if (tableRef.value) tableRef.value.clearSelection()
  selectedRows.value = []
}

/* ------------------- 分页 ------------------- */
const handleSizeChange = (size: number) => {
  pageSize.value = size
  currentPage.value = 1
  fetchTags()
}
const handleCurrentChange = (page: number) => {
  currentPage.value = page
  fetchTags()
}

/* ------------------- Modal (新增 / 编辑) ------------------- */
const openCreateModal = () => {
  isEdit.value = false
  form.id = null
  form.name = ''
  form.color = '#888888'
  showModal.value = true
}
const startEdit = (row: any) => {
  isEdit.value = true
  form.id = row.id
  form.name = row.name
  form.color = row.color
  showModal.value = true
}
const submitForm = async () => {
  if (!form.name.trim()) {
    return ElMessage.warning('请输入标签名称')
  }

  try {
    if (isEdit.value) {
      await api.put(`/tags/${form.id}`, {
        name: form.name,
        color: form.color,
      })
      ElMessage.success('更新成功')
    } else {
      await api.post('/tags/create', {
        name: form.name,
        color: form.color,
      })
      ElMessage.success('创建成功')
    }
    showModal.value = false
    fetchTags()
  } catch (e: any) {
    const msg = e?.response?.data?.error || '操作失败'
    ElMessage.error(msg)
  }
}

/* ------------------- 批量删除 ------------------- */
const batchDelete = () => {
  if (!selectedRows.value.length) {
    return ElMessage.warning('请先选择要删除的标签')
  }

  ElMessageBox.confirm(
    `确定删除选中个的 ${selectedRows.value.length} 条标签吗？`,
    '警告',
    { type: 'warning' }
  )
    .then(async () => {
      const ids = selectedRows.value.map((r) => r.id)
      await api.post('/tags/batch-delete', { ids })
      ElMessage.success('批量删除成功')
      fetchTags()
    })
    .catch(() => {})
}
</script>

<style scoped>
.page-container {
  padding: 24px;
  background-color: #f5f7fa;
  min-height: calc(100vh - 60px);
}
.page-header {
  margin-bottom: 16px;
}
.header-left {
  background: #fff;
  padding: 16px 24px;
  border-radius: 8px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}
.header-left h2 {
  margin: 0 0 6px 0;
  font-size: 20px;
  font-weight: 600;
  color: #1f2937;
}
.search-area {
  background: #fff;
  padding: 20px 24px;
  border-radius: 8px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
  margin-bottom: 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.search-item {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 14px;
  color: #374151;
}
.search-actions {
  display: flex;
  gap: 12px;
}
.main-content {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
  padding: 24px;
  min-height: 500px;
}
.content-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.content-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #111827;
}
.header-actions {
  display: flex;
  gap: 12px;
}
.btn-delete-plain {
  background: #fef2f2;
  border-color: #fecaca;
  color: #ef4444;
}
.btn-delete-plain:hover {
  background: #fee2e2;
  border-color: #fca5a5;
}
.table-toolbar {
  margin-bottom: 12px;
  font-size: 14px;
  color: #6b7280;
}
.highlight {
  color: var(--el-color-primary);
  font-weight: 600;
}
:deep(.custom-header th) {
  background-color: #f9fafb !important;
  color: #6b7280;
  font-weight: 500;
  height: 48px;
}
.color-tag {
  display: inline-flex;
  align-items: center;
  background: #f3f4f6;
  padding: 4px 8px;
  border-radius: 4px;
}
.color-block {
  width: 16px;
  height: 16px;
  border-radius: 2px;
  margin-right: 8px;
}
.color-text {
  font-size: 12px;
  color: #4b5563;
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
.color-picker-container {
  display: flex;
  align-items: center;
  gap: 12px;
}
.color-value {
  font-size: 14px;
  color: #6b7280;
}
</style>
