<template>
  <div class="page-container">
    <!-- ==================== Header ==================== -->
    <div class="page-header">
      <div class="header-left">
        <h2>拉群任务</h2>
      </div>

      <div class="actions">
        <!-- Filter Bar -->
        <div class="filter-bar">
          <div class="filter-item">
            <span class="label">ID:</span>
            <el-input v-model="filters.id" placeholder="ID" style="width: 100px" />
          </div>

          <div class="filter-item">
            <span class="label">任务名:</span>
            <el-input v-model="filters.title" placeholder="任务名" style="width: 150px" />
          </div>

          <div class="filter-item">
            <span class="label">任务进度:</span>
            <el-select
              v-model="filters.status"
              placeholder="选择任务进度"
              style="width: 150px"
            >
              <el-option label="全部" value="" />
              <el-option label="进行中" value="running" />
              <el-option label="已完成" value="completed" />
              <el-option label="失败" value="failed" />
            </el-select>
          </div>

          <div class="filter-btns">
            <el-button @click="resetFilters">重置</el-button>
            <el-button type="primary" @click="fetchTasks">查询</el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- ==================== Toolbar ==================== -->
    <div class="toolbar">
      <div class="toolbar-left">
        <span>
          已选择 <span class="highlight">{{ selectedRows.length }}</span> 项
        </span>
        <el-button
          link
          @click="clearSelection"
          v-if="selectedRows.length > 0"
          >取消选择</el-button
        >
      </div>

      <div class="toolbar-right">
        <el-button type="primary" @click="showCreateModal = true">拉群任务</el-button>
        <el-button plain>刷新拉手标签</el-button>
        <el-button plain>自动分包</el-button>
      </div>
    </div>

    <!-- ==================== Batch Actions ==================== -->
    <div class="batch-actions">
      <el-button type="primary" plain @click="exportTasks">导出报表</el-button>
      <el-button type="primary" plain>导出群链接</el-button>
      <el-button type="primary" plain>取消交单标记</el-button>
      <el-button type="primary" plain>批量发起社群申请</el-button>
      <el-button type="primary" plain>批量同意社群申请</el-button>

      <el-dropdown>
        <el-button type="primary" plain>
          导出未使用资源
          <el-icon class="el-icon--right"><arrow-down /></el-icon>
        </el-button>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item>导出未使用账号</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>

      <el-dropdown>
        <el-button type="primary" plain>
          批量群信息操作
          <el-icon class="el-icon--right"><arrow-down /></el-icon>
        </el-button>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item>修改群信息</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>

      <el-button type="danger" plain>删除任务</el-button>
    </div>

    <!-- ==================== Table ==================== -->
    <el-card shadow="never" class="table-card">
      <div class="table-header-title">拉群任务</div>

      <el-table
        ref="tableRef"
        :data="tasks"
        style="width: 100%"
        v-loading="loading"
        @selection-change="handleSelectionChange"
        header-cell-class-name="table-header"
      >
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column prop="id" label="ID" width="100" align="center" />
        <el-table-column prop="title" label="任务名" min-width="150" align="center" />
        <el-table-column label="任务备注" min-width="150" align="center">
          <template #default="{ row }">
            <el-tag
              v-if="row.status === 'completed'"
              type="success"
              effect="dark"
              size="small"
              >完成</el-tag
            >
            <el-tag
              v-else-if="row.status === 'failed'"
              type="danger"
              effect="dark"
              size="small"
              >失败</el-tag
            >
            <el-tag v-else type="primary" effect="plain" size="small">{{
              row.status
            }}</el-tag>
          </template>
        </el-table-column>

        <el-table-column label="群链接" min-width="200" align="center">
          <template #default="{ row }">
            <div class="group-link-cell">
              <el-tag size="small" type="info" effect="plain" class="link-tag"
                >普群</el-tag
              >
              <span class="link-text">{{ row.group_link || '-' }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="进群/封禁/抢登/风控" width="200" align="center">
          <template #default>
            <span class="stat-text text-gray">- / - / - / -</span>
          </template>
        </el-table-column>

        <el-table-column label="异常/进人" width="120" align="center">
          <template #default>
            <span class="stat-text">15 / 35</span>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="250" fixed="right" align="center">
          <template #default="{ row }">
            <div class="action-links">
              <el-button link @click="replenish(row)">补充拉手</el-button>
              <el-button link @click="complete(row)">完成任务</el-button>

              <el-dropdown trigger="click">
                <span class="el-dropdown-link">
                  更多
                  <el-icon class="el-icon--right"><arrow-down /></el-icon>
                </span>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item @click="viewDetails(row)">详情</el-dropdown-item>
                    <el-dropdown-item>日志</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <!-- Pagination -->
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
    </el-card>

    <!-- ==================== Create Task Dialog ==================== -->
    <el-dialog
      v-model="showCreateModal"
      title="新建拉群任务"
      width="1000px"
      custom-class="task-dialog"
      top="5vh"
    >
      <div class="dialog-content">
        <!-- Mode tabs (only one mode now) -->
        <div class="mode-tabs">
          <span class="active-tab">速拉模式</span>
        </div>

        <!-- Info banner -->
        <div class="info-banner blue-light">
          <el-icon><info-filled /></el-icon>
          <span>公告群不支持审核模式，将自动关闭该模式</span>
        </div>

        <!-- Form -->
        <el-form :model="form" label-position="top" class="task-form">
          <h3 class="section-title">基本设置</h3>

          <el-row :gutter="20">
            <el-col :span="6">
              <el-form-item label="任务名">
                <el-input v-model="form.title" placeholder="请输入任务名" />
              </el-form-item>
            </el-col>

            <el-col :span="4">
              <el-form-item label="拉手风控1小时">
                <el-switch
                  v-model="form.wind_control_1h"
                  inline-prompt
                  active-text="开启"
                  inactive-text="关闭"
                />
              </el-form-item>
            </el-col>

            <el-col :span="4">
              <el-form-item label="拉手风控24小时">
                <el-switch
                  v-model="form.wind_control_24h"
                  inline-prompt
                  active-text="开启"
                  inactive-text="关闭"
                />
              </el-form-item>
            </el-col>

            <el-col :span="5">
              <el-form-item label="* 管理标签" required>
                <el-select
                  v-model="form.management_tag_id"
                  placeholder="选择管理标签"
                  class="w-full"
                >
                  <el-option
                    v-for="tag in tags"
                    :key="tag.id"
                    :label="tag.name"
                    :value="tag.id"
                  />
                </el-select>
              </el-form-item>
            </el-col>

            <el-col :span="5">
              <el-form-item label="向指定社群合并">
                <el-input v-model="form.merge_group_link" placeholder="请输入社群链接" />
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="20">
            <el-col :span="6">
              <el-form-item label="间隔时间（秒）">
                <el-input-number
                  v-model="form.interval_seconds"
                  :min="1"
                  controls-position="right"
                  style="width: 100%"
                />
              </el-form-item>
            </el-col>

            <el-col :span="4">
              <el-form-item label="每个账号线程数">
                <el-input-number
                  v-model="form.thread_count"
                  :min="1"
                  controls-position="right"
                  style="width: 100%"
                />
              </el-form-item>
            </el-col>

            <el-col :span="4">
              <el-form-item label="执行账号数量">
                <el-input-number
                  v-model="form.account_count"
                  :min="1"
                  controls-position="right"
                  style="width: 100%"
                />
              </el-form-item>
            </el-col>

            <el-col :span="4">
              <el-form-item label="个人号模式">
                <el-switch
                  v-model="form.mode_personal"
                  inline-prompt
                  active-text="开启"
                  inactive-text="关闭"
                />
              </el-form-item>
            </el-col>

            <el-col :span="4">
              <el-form-item label="社群模式">
                <el-switch
                  v-model="form.mode_community"
                  inline-prompt
                  active-text="开启"
                  inactive-text="关闭"
                />
              </el-form-item>
            </el-col>
          </el-row>

          <!-- ==================== Group Info Collapse ==================== -->
          <div class="collapse-section">
            <div class="collapse-header" @click="expandInfo = !expandInfo">
              <el-icon>
                <arrow-right v-if="!expandInfo" />
                <arrow-down v-else />
              </el-icon>
              <span>群信息设置</span>
            </div>

            <div v-show="expandInfo" class="collapse-content">
              <el-row :gutter="24">
                <el-col :span="6">
                  <el-form-item label="群名称">
                    <el-input v-model="form.group_name" placeholder="请输入群名" />
                  </el-form-item>
                </el-col>

                <el-col :span="4">
                  <el-form-item label="是否群禁言">
                    <el-switch
                      v-model="form.mute_group"
                      active-text="启动"
                      inactive-text="关闭"
                      inline-prompt
                    />
                  </el-form-item>
                </el-col>

                <el-col :span="5">
                  <el-form-item label="完成后是否设置群信息">
                    <el-switch
                      v-model="form.set_info_after_create"
                      active-text="启动"
                      inactive-text="关闭"
                      inline-prompt
                    />
                  </el-form-item>
                </el-col>

                <el-col :span="4">
                  <el-form-item label="文件名为群名">
                    <el-switch
                      v-model="form.filename_as_name"
                      active-text="启动"
                      inactive-text="关闭"
                      inline-prompt
                    />
                  </el-form-item>
                </el-col>

                <el-col :span="4">
                  <el-form-item label="是否开启审核">
                    <el-switch
                      v-model="form.enable_audit"
                      active-text="启动"
                      inactive-text="关闭"
                      inline-prompt
                    />
                  </el-form-item>
                </el-col>
              </el-row>

              <el-form-item label="群描述">
                <el-input
                  v-model="form.group_desc"
                  type="textarea"
                  rows="2"
                  placeholder="请输入群描述"
                />
              </el-form-item>
            </div>
          </div>

          <!-- ==================== Material ==================== -->
          <div class="material-section">
            <div class="material-left">
              <div class="section-header-row">
                <h3 class="section-title no-border">料子资源</h3>
                <div class="resource-btns">
                  <el-button size="small" type="primary" plain>txt资源</el-button>
                  <el-button size="small">xlsx资源</el-button>
                  <el-button size="small" type="danger" plain>清除</el-button>
                </div>
              </div>

              <div class="upload-area">
                <div class="upload-tip-box">
                  <p class="tip-title">提示</p>
                  <p>1、拖动文件名改变料子执行顺序</p>
                  <p>
                    2、料子中需要自动设置为群管理的账号可在对应账号后面加
                    <strong>A</strong> 标识即可
                  </p>
                </div>

                <el-upload
                  class="upload-box"
                  drag
                  :action="dummyUploadUrl"
                  :auto-upload="false"
                  :show-file-list="false"
                  @change="handleFileChange"
                >
                  <el-icon class="el-icon--upload"><upload-filled /></el-icon>
                  <div class="el-upload__text">
                    拖拽 or 点击上传 .txt 文件
                  </div>
                </el-upload>
              </div>
            </div>

            <div class="material-right">
              <h3 class="section-title no-border">进群顺序展示</h3>
              <div class="order-list-container">
                <div class="info-banner blue-light small">
                  <el-icon><info-filled /></el-icon>
                  <span>
                    下方存在一个或多个可执行任务时，依次点击底部“开始执行”按钮即可依次执行
                  </span>
                </div>

                <el-table
                  :data="materialPreview"
                  style="width: 100%"
                  height="200"
                  class="preview-table"
                >
                  <el-table-column type="index" label="序号" width="60" align="center" />
                  <el-table-column prop="content" label="进群料子" />
                  <el-table-column prop="status" label="状态" width="80" align="center" />
                  <el-table-column label="操作" width="80" align="center">
                    <template #default="{ $index }">
                      <el-button link class="text-red" @click="removeMaterial($index)"
                        >删除</el-button
                      >
                    </template>
                  </el-table-column>

                  <template #empty>
                    <div class="empty-data">暂无数据</div>
                  </template>
                </el-table>
              </div>
            </div>
          </div>
        </el-form>
      </div>

      <!-- Dialog Footer -->
      <template #footer>
        <div class="dialog-footer">
          <el-button type="primary" class="btn-auto-exec">自动执行</el-button>
          <el-button
            type="primary"
            plain
            :loading="creating"
            @click="createTask"
            class="btn-start-exec"
            >开始执行</el-button
          >
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import {
  ArrowDown,
  ArrowRight,
  UploadFilled,
  InfoFilled,
} from '@element-plus/icons-vue'
import api from '@/plugins/axios'
import { ElMessage } from 'element-plus'

/* ===================== State ===================== */
const tasks = ref<any[]>([])
const loading = ref(false)
const total = ref(0) 

const currentPage = ref(1)
const pageSize = ref(10)

const selectedRows = ref<any[]>([])
const tableRef = ref<any>(null)

const showCreateModal = ref(false)
const expandInfo = ref(false)
const creating = ref(false)
const tags = ref<any[]>([])
const materialPreview = ref<any[]>([])
const dummyUploadUrl = '#' 

// filter 表单
const filters = reactive({
  id: '',
  title: '',
  status: '',
})

// 新建任务表单
const form = reactive({
  title: '',
  wind_control_1h: false,
  wind_control_24h: false,
  management_tag_id: null as number | null,
  merge_group_link: '',
  mode_personal: false,
  mode_community: false,
  interval_seconds: 60,
  thread_count: 1,
  account_count: 1,
  group_name: '',
  mute_group: false,
  set_info_after_create: false,
  filename_as_name: true,
  enable_audit: false,
  group_desc: '',
  auto_execute: true,
})

/* ===================== Lifecycle ===================== */
onMounted(() => {
  fetchTasks()
  fetchTags()
})

/* ===================== API ===================== */
const fetchTasks = async () => {
  loading.value = true
  try {
    const res = await api.get('/groups/', {
      params: {
        page: currentPage.value,
        size: pageSize.value,
        id: filters.id,
        title: filters.title,
        status: filters.status,
      },
    })
    const raw = res.data
    const items = raw?.items ?? raw ?? []
    tasks.value = (Array.isArray(items) ? items : []).map((t: any) => ({
      ...t,
      title: t?.title ?? t?.name ?? '',
    }))
    total.value = raw?.total ?? tasks.value.length
  } catch (err) {
    console.error(err)
    ElMessage.error('获取任务列表失败')
  } finally {
    loading.value = false
  }
}

const fetchTags = async () => {
  try {
    const res = await api.get('/tags/list', { params: { page: 1, size: 200 } })
    tags.value = res.data?.items ?? res.data ?? []
    if (!Array.isArray(tags.value)) tags.value = []
  } catch (e) {
    console.error(e)
    ElMessage.error('标签获取失败')
  }
}

/* ===================== Handlers ===================== */
const resetFilters = () => {
  filters.id = ''
  filters.title = ''
  filters.status = ''
  currentPage.value = 1
  fetchTasks()
}

const handleSelectionChange = (val: any[]) => {
  selectedRows.value = val
}

const clearSelection = () => {
  if (tableRef.value) {
    tableRef.value.clearSelection()
  }
  selectedRows.value = []
}

const handleSizeChange = (size: number) => {
  pageSize.value = size
  currentPage.value = 1
  fetchTasks()
}

const handleCurrentChange = (page: number) => {
  currentPage.value = page
  fetchTasks()
}

/* ---------- Upload & Material ---------- */
const handleFileChange = (file: any) => {
  materialPreview.value = [
    { content: '13800138000', status: '等待执行' },
    { content: '13900139000', status: '等待执行' },
  ]
}

const removeMaterial = (index: number) => {
  materialPreview.value.splice(index, 1)
}

/* ---------- Task Operations ---------- */
const createTask = async () => {
  if (!form.title) {
    return ElMessage.warning('请输入任务名')
  }
  creating.value = true
  try {
    await api.post('/groups/create', { ...form })
    ElMessage.success('任务创建成功')
    showCreateModal.value = false
    fetchTasks()
  } catch (err) {
    console.error(err)
    ElMessage.error('创建任务失败')
  } finally {
    creating.value = false
  }
}

const replenish = (row: any) => {
  ElMessage.info('补充拉手功能待开发')
}

const complete = (row: any) => {
  row.status = 'completed'
  ElMessage.success('已标记为完成')
}

const viewDetails = (row: any) => {
  ElMessage.info(`查看 ${row.title} 的详细信息`)
}

/* ---------- Export ---------- */
const exportTasks = async () => {
  api
    .get('/groups/export', { responseType: 'blob' })
    .then((res) => {
      const dispo = (res.headers && res.headers['content-disposition']) || ''
      const m = dispo.match(/filename=([^;]+)/i)
      const filename = (m && m[1] ? m[1].replace(/(^\"|\"$)/g, '') : 'group_tasks.csv')
      const url = window.URL.createObjectURL(res.data)
      const a = document.createElement('a')
      a.href = url
      a.download = filename
      document.body.appendChild(a)
      a.click()
      a.remove()
      window.URL.revokeObjectURL(url)
    })
    .catch(() => {
      ElMessage.error('导出失败')
    })
}
</script>

<style scoped>
.page-container {
  padding: 24px;
  background-color: #f9fafb;
  min-height: calc(100vh - 64px);
}
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  background: #fff;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}
.page-header h2 {
  font-size: 20px;
  font-weight: 600;
  margin: 0;
  color: #1f2937;
}
.filter-bar {
  display: flex;
  align-items: center;
  gap: 24px;
}
.filter-item {
  display: flex;
  align-items: center;
  gap: 8px;
}
.filter-item .label {
  font-size: 14px;
  color: #4b5563;
}
.filter-btns {
  display: flex;
  gap: 12px;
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
.toolbar-left .highlight {
  color: #4f46e5;
  font-weight: 600;
}
.toolbar-right {
  display: flex;
  gap: 12px;
}
.batch-actions {
  background: #f3f4f6;
  padding: 12px 16px;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
  margin-bottom: 16px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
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
.group-link-cell {
  display: flex;
  align-items: center;
  gap: 8px;
  justify-content: center;
}
.link-tag {
  background-color: #e0e7ff;
  color: #4f46e5;
  border-color: #e0e7ff;
}
.link-text {
  color: #4f46e5;
  font-weight: 500;
}
.stat-text {
  font-size: 13px;
  color: #6b7280;
}
.text-gray {
  color: #9ca3af;
}
.action-links {
  display: flex;
  align-items: center;
  gap: 12px;
  justify-content: center;
}
.el-dropdown-link {
  cursor: pointer;
  color: #7b61ff;
  display: flex;
  align-items: center;
  font-size: 14px;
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
.mode-tabs {
  margin-bottom: 16px;
  border-bottom: 2px solid #e5e7eb;
  display: flex;
}
.active-tab {
  color: var(--el-color-primary);
  border-bottom: 2px solid var(--el-color-primary);
  padding-bottom: 8px;
  font-weight: 600;
  margin-bottom: -2px;
}
.info-banner {
  background: var(--el-color-warning-light-9);
  color: var(--el-color-warning);
  padding: 10px 16px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 20px;
  font-size: 13px;
  border: 1px solid var(--el-color-warning-light-5);
}
.info-banner.blue-light {
  background: var(--el-color-primary-light-9);
  color: var(--el-color-primary);
  border: 1px solid var(--el-color-primary-light-5);
}
.section-title {
  font-size: 14px;
  font-weight: 600;
  margin: 0 0 16px 0;
  color: #374151;
}
.section-header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}
.resource-btns {
  display: flex;
  gap: 8px;
}
.collapse-section {
  margin-top: 24px;
}
.collapse-header {
  display: flex;
  align-items: center;
  cursor: pointer;
  font-weight: 500;
  color: #374151;
}
.collapse-content {
  margin-top: 12px;
}
.upload-tip-box {
  background: #f3f4f6;
  padding: 12px;
  border-radius: 6px;
  margin-bottom: 12px;
  font-size: 12px;
  color: #6b7280;
  border: 1px solid #e5e7eb;
}
.tip-title {
  font-weight: 600;
  margin-bottom: 4px;
  color: #4b5563;
}
.upload-box {
  width: 100%;
}
:deep(.el-upload-dragger) {
  padding: 20px;
}
.upload-box .el-icon--upload {
  font-size: 28px;
  color: #4f46e5;
}
.material-section {
  display: flex;
  gap: 24px;
  margin-top: 24px;
}
.material-left,
.material-right {
  flex: 1;
}
.order-list-container {
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  height: 300px;
  display: flex;
  flex-direction: column;
  background: #fff;
  padding: 12px;
}
.empty-data {
  text-align: center;
  color: #9ca3af;
  padding: 30px 0;
}
.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}
.text-red {
  color: #ef4444;
}
</style>
