<template>
  <div class="create-task-page">
    <h2>{{ t('create_group_task') }}</h2>

    <el-form :model="form" label-width="120px" class="task-form">
      <el-form-item :label="t('task_name')">
        <el-input
          v-model="form.name"
          :placeholder="t('task_name_placeholder')"
          clearable
          @keyup.enter="onSubmit"
        />
      </el-form-item>

      <el-form-item>
        <el-button type="primary" :loading="loading" @click="onSubmit">
          {{ t('submit') }}
        </el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useI18n } from 'vue-i18n'               
import { ElMessage } from 'element-plus'
import http from '@/plugins/http'

/* ---------- i18n ---------- */
const { t } = useI18n() 

/* ---------- 表单状态 ---------- */
const loading = ref(false)

const form = reactive({
  name: '',
})

/* ---------- 提交逻辑 ---------- */
const onSubmit = async () => {
  if (!form.name.trim()) {
    ElMessage.error(t('please_enter_task_name')) 
    return
  }

  loading.value = true
  try {
    await http.post('/group-tasks/', { name: form.name })
    ElMessage.success(t('task_created')) 
    form.name = '' 
  } catch (err: any) {
    const msg = err?.response?.data?.message || t('create_task_failed')
    ElMessage.error(msg)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.create-task-page {
  max-width: 560px;
  margin: 0 auto;
  padding: 24px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 1px 6px rgba(0, 0, 0, 0.06);
}
h2 {
  margin: 0 0 16px;
  font-size: 20px;
  font-weight: 600;
  color: #1f2937;
}
.task-form {
  width: 100%;
}
</style>
