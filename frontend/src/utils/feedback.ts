import { ElMessage } from 'element-plus'

type FeedbackType = 'success' | 'warning' | 'error' | 'info'

export function showCenteredToast(message: string, type: FeedbackType = 'info') {
  return ElMessage({
    message,
    type,
    grouping: true,
    customClass: 'centered-toast',
    duration: type === 'error' ? 2600 : 1900,
    offset: 18,
    showClose: false,
  })
}

export const logoutConfirmOptions = {
  confirmButtonText: '确定退出',
  cancelButtonText: '取消',
  type: 'warning' as const,
  customClass: 'centered-confirm',
  closeOnClickModal: true,
  closeOnPressEscape: true,
}
