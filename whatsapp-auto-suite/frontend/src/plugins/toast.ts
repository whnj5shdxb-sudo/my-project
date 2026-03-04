import { ElMessage } from 'element-plus'

export const toast = {
  success(msg) {
    ElMessage({ message: msg, type: 'success' })
  },
  error(msg) {
    ElMessage({ message: msg, type: 'error' })
  },
  warning(msg) {
    ElMessage({ message: msg, type: 'warning' })
  },
  info(msg) {
    ElMessage({ message: msg, type: 'info' })
  }
}
