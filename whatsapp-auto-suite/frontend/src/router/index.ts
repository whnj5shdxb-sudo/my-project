import { createRouter, createWebHashHistory, createWebHistory } from 'vue-router'

import LoginView from '@/views/LoginView.vue'
import SetupView from '@/views/SetupView.vue'
import ForgotPassword from '@/views/ForgotPassword.vue'
import LicenseActivateView from '@/views/LicenseActivateView.vue'
import MainLayout from '@/layouts/MainLayout.vue'

// App pages (protected)
import AccountImportView from '@/views/AccountImportView.vue'
import GroupTaskView from '@/views/GroupTaskView.vue'
import GroupListView from '@/views/GroupListView.vue'
import TagManageView from '@/views/TagManageView.vue'
import TaskLogView from '@/views/TaskLogView.vue'
import StagingView from '@/views/StagingView.vue'
import IpManageView from '@/views/IpManageView.vue'
import DataFilterView from '@/views/DataFilterView.vue'
import ProtocolRegisterView from '@/views/ProtocolRegisterView.vue'
import MessageSendView from '@/views/MessageSendView.vue'
import MessageForwardView from '@/views/MessageForwardView.vue'
import AccountOperationLogView from '@/views/AccountOperationLogView.vue'
import FingerprintView from '@/views/FingerprintView.vue'

const routes = [
  { path: '/login', name: 'Login', component: LoginView },
  { path: '/setup', name: 'Setup', component: SetupView },
  { path: '/forgot-password', name: 'ForgotPassword', component: ForgotPassword },
  { path: '/license', name: 'LicenseActivate', component: LicenseActivateView },
  {
    path: '/',
    component: MainLayout,
    children: [
      { path: '', redirect: '/accounts/import' },
      { path: 'accounts/import', name: 'AccountImport', component: AccountImportView },
      { path: 'groups/task', name: 'GroupTask', component: GroupTaskView },
      { path: 'groups/list', name: 'GroupList', component: GroupListView },
      { path: 'tags', name: 'TagManage', component: TagManageView },
      { path: 'logs', name: 'TaskLog', component: TaskLogView },
      { path: 'staging', name: 'Staging', component: StagingView },
      { path: 'ip-manage', name: 'IpManage', component: IpManageView },
      { path: 'data-filter', name: 'DataFilter', component: DataFilterView },
      { path: 'protocol-register', name: 'ProtocolRegister', component: ProtocolRegisterView },
      { path: 'messages/private', name: 'MessagePrivate', component: MessageSendView },
      { path: 'messages/forward', name: 'MessageForward', component: MessageForwardView },
      { path: 'account-operation-logs', name: 'AccountOperationLog', component: AccountOperationLogView },
      { path: 'fingerprints', name: 'Fingerprints', component: FingerprintView },
    ],
  },
  {
    path: '/:catchAll(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
  },
]

const isFileProtocol = typeof window !== 'undefined' && window.location.protocol === 'file:'

const router = createRouter({
  // Electron production build loads via file://, so hash history avoids 404s on refresh/navigation.
  history: isFileProtocol ? createWebHashHistory() : createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior(_to, _from, savedPosition) {
    if (savedPosition) return savedPosition
    return { top: 0 }
  },
})

router.beforeEach(async (to, _from, next) => {
  const publicPaths = new Set(['/login', '/setup', '/forgot-password', '/license'])

  let initialized = true
  let licenseActivated = true
  try {
    const mod = await import('@/api/auth')
    const res = await mod.getAppStatus()
    initialized = !!res.initialized
    licenseActivated = !!res.license_activated
  } catch {
    initialized = true
    licenseActivated = true
  }

  if (!licenseActivated && to.path !== '/license') return next('/license')
  if (!initialized && to.path !== '/setup' && to.path !== '/license') return next('/setup')
  if (publicPaths.has(to.path)) return next()

  const token = localStorage.getItem('token')
  if (!token) {
    const redirect = encodeURIComponent(to.fullPath)
    return next(`/login?redirect=${redirect}`)
  }
  return next()
})

export default router
