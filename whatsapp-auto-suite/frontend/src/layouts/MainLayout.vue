<template>
  <el-container class="layout-container">
    <el-aside width="200px" v-show="showAside">
      <el-menu :default-active="$route.path" mode="vertical" router :default-openeds="['1', '2', '3']">
        <!-- Resource Hall -->
        <el-sub-menu index="1">
          <template #title>
            <Icon icon="mdi:folder-account" style="margin-right:6px" />
            <span>资源大厅</span>
          </template>
          <el-menu-item index="/accounts/import">
            <Icon icon="mdi:account-box-multiple" style="margin-right:6px" />账号库
          </el-menu-item>
          <el-menu-item index="/staging">
            <Icon icon="mdi:database" style="margin-right:6px" />暂存池
          </el-menu-item>
          <el-menu-item index="/tags">
            <Icon icon="mdi:tag-multiple" style="margin-right:6px" />标签库
          </el-menu-item>
          <el-menu-item index="/ip-manage">
            <Icon icon="mdi:ip-network" style="margin-right:6px" />代理配置
          </el-menu-item>
          <el-menu-item index="/fingerprints">
            <Icon icon="mdi:cellphone-information" style="margin-right:6px" />机型/指纹库
          </el-menu-item>
          <el-menu-item index="/groups/list">
            <Icon icon="mdi:account-group" style="margin-right:6px" />群组库
          </el-menu-item>
        </el-sub-menu>

        <!-- Task Center -->
        <el-sub-menu index="2">
          <template #title>
            <Icon icon="mdi:checkbox-multiple-marked-outline" style="margin-right:6px" />
            <span>任务中心</span>
          </template>
          <el-menu-item index="/groups/task">
            <Icon icon="mdi:account-plus" style="margin-right:6px" />自动拉群
          </el-menu-item>
          <el-menu-item index="/protocol-register">
            <Icon icon="mdi:cellphone-key" style="margin-right:6px" />协议注册
          </el-menu-item>
          <el-menu-item index="/data-filter">
            <Icon icon="mdi:filter" style="margin-right:6px" />数据清洗
          </el-menu-item>
        </el-sub-menu>

        <!-- Message Management -->
        <el-sub-menu index="3">
          <template #title>
            <Icon icon="mdi:message-processing-outline" style="margin-right:6px" />
            <span>消息管理</span>
          </template>
          <el-menu-item index="/messages/private">
            <Icon icon="mdi:message-text-outline" style="margin-right:6px" />批量私信
          </el-menu-item>
          <el-menu-item index="/messages/forward">
            <Icon icon="mdi:message-arrow-right" style="margin-right:6px" />批量转发
          </el-menu-item>
        </el-sub-menu>

        <!-- Log Monitor -->
        <el-sub-menu index="4">
          <template #title>
            <Icon icon="mdi:file-document-outline" style="margin-right:6px" />
            <span>日志监控</span>
          </template>
          <el-menu-item index="/logs">
            <Icon icon="mdi:history" style="margin-right:6px" />运行日志
          </el-menu-item>
          <el-menu-item index="/account-operation-logs">
            <Icon icon="mdi:history" style="margin-right:6px" />账户操作记录
          </el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="main-header">
        <div class="header-left">
          <el-button link class="toggle-btn" @click="toggleAside">
            <Icon :icon="showAside ? 'mdi:menu-open' : 'mdi:menu'" width="24" />
          </el-button>
        </div>
        <div class="header-right">
          <el-dropdown trigger="click">
            <div class="user-profile">
              <el-avatar :size="32" class="user-avatar">A</el-avatar>
              <span class="username">{{ currentUser }}</span>
              <Icon icon="mdi:chevron-down" width="16" />
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item>
                  <Icon icon="mdi:account" style="margin-right: 8px" />个人中心
                </el-dropdown-item>
                <el-dropdown-item @click="checkUpdate">
                  <Icon icon="mdi:update" style="margin-right: 8px" />检查更新
                </el-dropdown-item>
                <el-dropdown-item v-if="hasDownloadedUpdate" @click="installUpdate">
                  <Icon icon="mdi:download" style="margin-right: 8px" />安装更新并重启
                </el-dropdown-item>
                <el-dropdown-item divided @click="logout">
                  <Icon icon="mdi:logout" style="margin-right: 8px" />退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <!-- Nav Tabs -->
      <div class="nav-tabs-bar" v-if="visitedViews.length">
        <el-tabs v-model="activeTab" type="card" @tab-click="handleTabClick" @tab-remove="handleTabRemove">
          <el-tab-pane
            v-for="item in visitedViews"
            :key="item.path"
            :label="item.title"
            :name="item.path"
            :closable="visitedViews.length > 1"
          />
        </el-tabs>
      </div>

      <el-main>
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <keep-alive :include="cachedViews">
              <component :is="Component" :key="$route.fullPath" />
            </keep-alive>
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script>
import { Icon } from '@iconify/vue'
export default {
  name: 'MainLayout',
  components: { Icon },
  data() {
    return {
      currentUser: 'admin',
      showAside: true,
      activeTab: '',
      visitedViews: [],
      cachedViews: [],
      hasDownloadedUpdate: false,
      menuTitles: {
        '/accounts/import': '账号库',
        '/staging': '暂存池',
        '/tags': '标签库',
        '/ip-manage': '代理配置',
        '/fingerprints': '机型/指纹库',
        '/groups/list': '群组库',
        '/groups/task': '自动拉群',
        '/protocol-register': '协议注册',
        '/data-filter': '数据清洗',
        '/messages/private': '批量私信',
        '/messages/forward': '批量转发',
        '/logs': '运行日志',
        '/account-operation-logs': '账户操作'
      }
    }
  },
  watch: {
    $route: {
      handler(route) {
        this.addView(route)
      },
      immediate: true
    }
  },
  mounted() {
    const username = localStorage.getItem('username')
    const email = localStorage.getItem('user_email')
    this.currentUser = email || username || 'admin'
    if (window.cm?.onUpdaterStatus) {
      window.cm.onUpdaterStatus((payload) => {
        if (!payload || !payload.type) return
        if (payload.type === 'update-downloaded') {
          this.hasDownloadedUpdate = true
          this.$message.success('发现新版本，已下载完成')
        } else if (payload.type === 'update-available') {
          this.$message.info('发现新版本，开始下载')
        } else if (payload.type === 'error') {
          this.$message.error(payload.message || '更新检查失败')
        }
      })
    }
  },
  methods: {
    addView(route) {
      const { path, name } = route
      if (!name || name === 'Login' || name === 'NotFound') return
      
      this.activeTab = path
      const exists = this.visitedViews.find(v => v.path === path)
      if (!exists) {
        this.visitedViews.push({
          path,
          name,
          title: this.menuTitles[path] || name
        })
        if (!this.cachedViews.includes(name)) {
          this.cachedViews.push(name)
        }
      }
    },
    handleTabClick(tab) {
      this.$router.push(tab.props.name)
    },
    handleTabRemove(targetPath) {
      let activePath = this.activeTab
      if (activePath === targetPath) {
        this.visitedViews.forEach((v, index) => {
          if (v.path === targetPath) {
            const nextTab = this.visitedViews[index + 1] || this.visitedViews[index - 1]
            if (nextTab) {
              activePath = nextTab.path
            }
          }
        })
      }
      this.activeTab = activePath
      this.visitedViews = this.visitedViews.filter(v => v.path !== targetPath)
      this.$router.push(activePath)
    },
    toggleAside() {
      this.showAside = !this.showAside
    },
    async checkUpdate() {
      if (!window.cm?.checkForUpdates) {
        this.$message.warning('当前环境不支持自动更新')
        return
      }
      const res = await window.cm.checkForUpdates()
      if (res && res.ok) {
        this.$message.info('已开始检查更新')
      } else {
        this.$message.warning((res && res.message) || '更新检查不可用')
      }
    },
    async installUpdate() {
      if (window.cm?.quitAndInstallUpdate) {
        await window.cm.quitAndInstallUpdate()
      }
    },
    logout() {
      localStorage.removeItem('token')
      localStorage.removeItem('username')
      localStorage.removeItem('user_email')
      this.$router.push('/login')
    }
  }
}
</script>

<style scoped>
.layout-container {
  min-height: 100vh;
}
.el-aside {
  background-color: var(--el-bg-color);
  color: var(--el-text-color-primary);
  transition: width 0.3s;
}

.main-header {
  background: var(--el-bg-color);
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  height: 60px;
  border-bottom: 1px solid var(--el-border-color);
}

.header-left {
  display: flex;
  align-items: center;
}

.toggle-btn {
  color: var(--el-text-color-primary);
  font-size: 20px;
  padding: 8px;
}

.toggle-btn:hover {
  color: var(--el-color-primary);
  background: rgba(0, 0, 0, 0.03);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.icon-btn {
  color: var(--el-text-color-primary);
  padding: 8px;
}

.icon-btn:hover {
  color: var(--el-color-primary);
}

.user-profile {
  display: flex;
  align-items: center;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
  transition: background 0.3s;
}

.user-profile:hover {
  background: rgba(0, 0, 0, 0.03);
}

.user-avatar {
  background: var(--el-color-primary);
  margin-right: 8px;
}

.username {
  font-size: 14px;
  color: var(--el-text-color-primary);
  margin-right: 4px;
}

.nav-tabs-bar {
  background: var(--el-bg-color);
  padding: 6px 16px 0;
  border-bottom: 1px solid var(--el-border-color);
}
:deep(.el-tabs--card > .el-tabs__header) {
  border-bottom: none;
  margin-bottom: 0;
}
:deep(.el-tabs--card > .el-tabs__header .el-tabs__nav) {
  border-bottom: none;
}
:deep(.el-tabs--card > .el-tabs__header .el-tab) {
  border-bottom: none;
  height: 32px;
  line-height: 32px;
  font-size: 13px;
  transition: all 0.3s;
}
:deep(.el-tabs__item.is-active) {
  background: #f9fafb !important;
  color: var(--el-color-primary) !important;
  border-bottom-color: transparent !important;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
