<script setup lang="ts">
import { reactive, ref, onMounted } from 'vue'
import { adminApi } from '@/api/admin'
import { ElMessage } from 'element-plus'
import ImageUploader from '@/components/ImageUploader.vue'

const SOCIAL_KEYS = [
  'social_wechat_id',
  'social_wechat_qr',
  'social_whatsapp_name',
  'social_whatsapp_qr',
  'social_xhs_id',
  'social_xhs_name',
  'social_xhs_qr',
  'social_service_hint',
] as const

type SocialKey = (typeof SOCIAL_KEYS)[number]

interface ContentRow {
  key: string
  value: string
  category?: string
}

const loading = ref(true)
const saving = ref(false)
const form = reactive<Record<SocialKey, string>>({
  social_wechat_id: '',
  social_wechat_qr: '',
  social_whatsapp_name: '',
  social_whatsapp_qr: '',
  social_xhs_id: '',
  social_xhs_name: '',
  social_xhs_qr: '',
  social_service_hint: '',
})
const initial = reactive<Record<SocialKey, string>>({ ...form })

function applyRows(rows: ContentRow[]) {
  for (const k of SOCIAL_KEYS) {
    const row = rows.find((r) => r.key === k)
    form[k] = row?.value ?? ''
    initial[k] = form[k]
  }
}

onMounted(async () => {
  loading.value = true
  const res = await adminApi.getContent()
  if (res.ok && Array.isArray(res.data)) {
    applyRows(res.data as ContentRow[])
  }
  loading.value = false
})

async function save() {
  saving.value = true
  try {
    for (const k of SOCIAL_KEYS) {
      if (form[k] !== initial[k]) {
        const res = await adminApi.upsertContent(k, form[k])
        if (!res.ok) {
          ElMessage.error(res.msg || '保存失败')
          return
        }
        initial[k] = form[k]
      }
    }
    ElMessage.success('已保存')
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <div v-loading="loading">
    <h2>社交媒体</h2>
    <el-form label-width="140px" style="max-width: 640px">
      <el-form-item label="微信号">
        <el-input v-model="form.social_wechat_id" placeholder="social_wechat_id" />
      </el-form-item>
      <el-form-item label="微信二维码">
        <ImageUploader v-model="form.social_wechat_qr" placeholder="上传微信二维码" />
      </el-form-item>
      <el-form-item label="WhatsApp 名称">
        <el-input v-model="form.social_whatsapp_name" placeholder="显示名称" />
      </el-form-item>
      <el-form-item label="WhatsApp 二维码">
        <ImageUploader v-model="form.social_whatsapp_qr" placeholder="上传 WhatsApp 二维码" />
      </el-form-item>
      <el-form-item label="小红书 ID">
        <el-input v-model="form.social_xhs_id" placeholder="账号 ID" />
      </el-form-item>
      <el-form-item label="小红书名称">
        <el-input v-model="form.social_xhs_name" placeholder="显示名称" />
      </el-form-item>
      <el-form-item label="小红书二维码">
        <ImageUploader v-model="form.social_xhs_qr" placeholder="上传小红书二维码" />
      </el-form-item>
      <el-form-item label="客服提示语">
        <el-input v-model="form.social_service_hint" type="textarea" :rows="3" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" :loading="saving" @click="save">保存</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>
