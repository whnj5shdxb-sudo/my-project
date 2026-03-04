import { createRouter, createWebHistory } from 'vue-router'

// Public pages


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
  { path: '/', redirect: '/accounts/import' },



  { path: '/accounts/import', name: 'AccountImport', component: AccountImportView },
  { path: '/groups/task', name: 'GroupTask', component: GroupTaskView },
  { path: '/groups/list', name: 'GroupList', component: GroupListView },
  { path: '/tags', name: 'TagManage', component: TagManageView },
  { path: '/logs', name: 'TaskLog', component: TaskLogView },
  { path: '/staging', name: 'Staging', component: StagingView },
  { path: '/ip-manage', name: 'IpManage', component: IpManageView },
  { path: '/data-filter', name: 'DataFilter', component: DataFilterView },
  { path: '/protocol-register', name: 'ProtocolRegister', component: ProtocolRegisterView },
  { path: '/messages/private', name: 'MessagePrivate', component: MessageSendView },
  { path: '/messages/forward', name: 'MessageForward', component: MessageForwardView },
  { path: '/account-operation-logs', name: 'AccountOperationLog', component: AccountOperationLogView },
  { path: '/fingerprints', name: 'Fingerprints', component: FingerprintView },

  {
    path: '/:catchAll(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior(_to, _from, savedPosition) {
    if (savedPosition) return savedPosition
    return { top: 0 }
  },
})

router.beforeEach((_to, _from, next) => {
  // No authentication required in simplified UI
  next()
})

export default router
