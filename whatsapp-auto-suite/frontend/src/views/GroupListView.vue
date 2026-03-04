<template>
  <div class="page-container">
    <div class="page-header">
      <h2>群组库</h2>
    </div>

    <el-card class="search-area" shadow="never">
      <div class="search-content">
        <div class="search-item">
          <label>社群名称:</label>
          <el-input v-model="searchQuery" placeholder="请输入社群名称" style="width: 240px" clearable />
        </div>
        <div class="search-actions">
          <el-button @click="resetSearch">重置</el-button>
          <el-button type="primary" @click="fetchCommunities">查询</el-button>
        </div>
      </div>
    </el-card>

    <el-card class="main-content" shadow="never">
      <el-tabs v-model="activeTab" class="custom-tabs">
        <el-tab-pane label="管群列表" name="managed">
          <div class="tab-pane-content">
            <div class="toolbar">
              <div class="toolbar-left">
                <span>已选择 0 项</span>
              </div>
              <div class="toolbar-right">
                <el-button type="primary" @click="showAddModal = true">添加社群</el-button>
              </div>
            </div>
            <div class="empty-state">
              <el-empty description="暂无管群数据" />
            </div>
          </div>
        </el-tab-pane>
        
        <el-tab-pane label="社群大厅" name="community">
          <div class="tab-pane-content">
            <div class="toolbar">
              <div class="toolbar-left">
                <span>已选择 <span class="highlight">{{ selectedRows.length }}</span> 项</span>
                <el-button type="primary" link @click="clearSelection" v-if="selectedRows.length > 0">清空选择</el-button>
              </div>
              <div class="toolbar-right">
                <el-button plain size="small">发起社群审批</el-button>
                <el-button plain size="small">批量群管理</el-button>
                <el-button type="danger" plain size="small">删除群组</el-button>
                <el-button type="primary" circle @click="fetchCommunities"><el-icon><refresh /></el-icon></el-button>
                <el-button type="primary" @click="showAddModal = true">添加社群</el-button>
              </div>
            </div>

            <el-table 
              ref="tableRef"
              :data="communities" 
              style="width: 100%" 
              v-loading="loading"
              @selection-change="handleSelectionChange"
              header-row-class-name="custom-header"
            >
              <el-table-column type="selection" width="55" />
              <el-table-column label="群名称" min-width="280">
                <template #default="{ row }">
                  <div class="group-info">
                    <div class="avatar-placeholder">{{ (row.name || 'U').charAt(0).toUpperCase() }}</div>
                    <div class="info-text">
                      <div class="group-name">{{ row.name || '未命名社群' }}</div>
                      <div class="group-link">
                        <el-icon><link-icon /></el-icon>
                        <a :href="row.link" target="_blank" class="link-text">点击跳转群链接</a>
                      </div>
                    </div>
                  </div>
                </template>
              </el-table-column>
              <el-table-column prop="member_count" label="群人数" width="100" align="center">
                <template #default="{ row }">
                  <el-tag type="info" effect="plain">{{ row.member_count || 0 }}人</el-tag>
                </template>
              </el-table-column>
              <el-table-column label="群主号" width="160" prop="owner_phone" align="center" />
              <el-table-column label="所属社群" min-width="150" align="center">
                <template #default>
                  <span>默认分类</span>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="280" fixed="right" align="center">
                <template #default="{ row }">
                  <el-button type="primary" link @click="initiateAudit(row)">
                    审核列表
                    <el-badge :value="0" :max="99" class="item-badge" />
                  </el-button>
                  <el-button type="primary" link>设置管理</el-button>
                  <el-button type="primary" link>查人员</el-button>
                </template>
              </el-table-column>
            </el-table>
            
            <div class="pagination-container">
              <el-pagination
                v-model:current-page="currentPage"
                v-model:page-size="pageSize"
                :page-sizes="[10, 20, 50, 100]"
                layout="total, sizes, prev, pager, next, jumper"
                :total="communities.length"
                @size-change="handleSizeChange"
                @current-change="handleCurrentChange"
              />
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <el-dialog v-model="showAddModal" title="新增社群资源" width="520px">
      <el-form :model="form" label-position="top">
        <el-form-item label="社群邀请链接" required>
          <el-input 
            v-model="form.link" 
            type="textarea" 
            :rows="4" 
            placeholder="请输入完整的 WhatsApp 群链接..." 
          />
        </el-form-item>
        <el-form-item label="分配审核标签" required>
          <el-select v-model="form.audit_tag_id" placeholder="请选择负责审核的账号标签" style="width: 100%">
            <el-option-group label="审核号组">
              <el-option v-for="tag in tags" :key="tag.id" :label="tag.name" :value="tag.id" />
            </el-option-group>
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddModal = false">取消</el-button>
        <el-button type="primary" @click="addCommunity">确认添加</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import api from '@/plugins/axios'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh, Link as LinkIcon } from '@element-plus/icons-vue'

// --- 响应式状态 ---
const activeTab = ref('community')
const communities = ref([])
const loading = ref(false)
const showAddModal = ref(false)
const searchQuery = ref('')
const tags = ref([])
const selectedRows = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const tableRef = ref(null)

const form = reactive({
  link: '',
  audit_tag_id: null
})

// --- 方法 ---
onMounted(() => {
  fetchCommunities()
  fetchTags()
})

const fetchCommunities = async () => {
  loading.value = true
  try {
    const res = await api.get('/communities/')
    const data = res.data
    communities.value = data?.items ?? data ?? []
    if (!Array.isArray(communities.value)) communities.value = []
  } catch (err) {
    ElMessage.error('获取社群列表失败')
  } finally {
    loading.value = false
  }
}

const fetchTags = async () => {
  try {
    const res = await api.get('/tags/list')
    const data = res.data
    tags.value = data?.items ?? data ?? []
    if (!Array.isArray(tags.value)) tags.value = []
  } catch (err) {
    console.error('获取标签失败', err)
  }
}

const addCommunity = async () => {
  if (!form.link || !form.audit_tag_id) {
    return ElMessage.warning('请填写完整信息')
  }
  try {
    await api.post('/communities/', form)
    ElMessage.success('社群添加成功')
    showAddModal.value = false
    fetchCommunities()
  } catch (err) {
    ElMessage.error('添加失败')
  }
}

const initiateAudit = async (row) => {
  try {
    await api.post(`/communities/${row.id}/audit`)
    ElMessage.success('已发起社群审批')
    fetchCommunities()
  } catch (err) {
    ElMessage.error('发起失败')
  }
}

const handleSelectionChange = (val) => {
  selectedRows.value = val
}

const clearSelection = () => {
  tableRef.value?.clearSelection()
}

const resetSearch = () => {
  searchQuery.value = ''
  fetchCommunities()
}

const handleSizeChange = (val) => pageSize.value = val
const handleCurrentChange = (val) => currentPage.value = val
</script>

<style scoped>
.page-container {
  padding: 24px;
  background-color: #f5f7fa;
  min-height: calc(100vh - 60px);
}
.page-header {
  margin-bottom: 16px;
  background: #fff;
  padding: 16px 24px;
  border-radius: 8px;
  box-shadow: 0 1px 2px rgba(0,0,0,0.05);
}
.page-header h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #1f2937;
}
.search-area {
  margin-bottom: 16px;
  border-radius: 8px;
}
.search-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.search-item {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 14px;
}
.main-content {
  border-radius: 8px;
}
.toolbar {
  padding: 16px 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.highlight {
  color: #409eff;
  font-weight: bold;
}
.group-info {
  display: flex;
  align-items: center;
  gap: 12px;
}
.avatar-placeholder {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #E5E7EB;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  color: #6B7280;
}
.link-text {
  color: #409eff;
  text-decoration: none;
  font-size: 12px;
}
.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
.item-badge {
  margin-left: 4px;
}
:deep(.custom-header th) {
  background-color: #f9fafb !important;
  font-weight: 600;
}
</style>
