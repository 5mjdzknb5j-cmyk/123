<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { adminApi } from '@/api/admin'
import { ElMessage } from 'element-plus'

interface SmsConfigRow {
  id: number
  provider: string
  credentials: Record<string, string>
  sign_name: string
  template_id: string
  is_active: boolean
  updated_at: string
  updated_by: string
}

const configs = ref<SmsConfigRow[]>([])
const loading = ref(false)

const showForm = ref(false)
const formProvider = ref('twilio')
const formSignName = ref('')
const formTemplateId = ref('')
const formCredentials = ref<Record<string, string>>({})

const testPhone = ref('')
const testing = ref(false)

const credentialFields: Record<string, { key: string; label: string }[]> = {
  twilio: [
    { key: 'account_sid', label: 'Account SID' },
    { key: 'auth_token', label: 'Auth Token' },
    { key: 'phone_from', label: 'From Number' },
  ],
  aliyun: [
    { key: 'access_key_id', label: 'Access Key ID' },
    { key: 'access_key_secret', label: 'Access Key Secret' },
  ],
  tencent: [
    { key: 'secret_id', label: 'Secret ID' },
    { key: 'secret_key', label: 'Secret Key' },
    { key: 'app_id', label: 'App ID' },
  ],
  email: [
    { key: 'smtp_host', label: 'SMTP 服务器' },
    { key: 'smtp_port', label: 'SMTP 端口' },
    { key: 'smtp_user', label: 'SMTP 用户名' },
    { key: 'smtp_pass', label: 'SMTP 密码' },
    { key: 'from_addr', label: '发件人地址' },
  ],
  dry_run: [],
}

const providerLabels: Record<string, string> = {
  twilio: 'Twilio',
  aliyun: '阿里云短信',
  tencent: '腾讯云短信',
  email: '邮箱 (SMTP)',
  dry_run: '开发模式 (DryRun)',
}

async function fetchConfigs() {
  loading.value = true
  try {
    const res = await adminApi.listSmsConfig()
    if (res.ok) configs.value = res.data
  } finally {
    loading.value = false
  }
}

function openForm(provider?: string) {
  formProvider.value = provider || 'twilio'
  formSignName.value = ''
  formTemplateId.value = ''
  formCredentials.value = {}
  if (provider) {
    const existing = configs.value.find(c => c.provider === provider)
    if (existing) {
      formSignName.value = existing.sign_name || ''
      formTemplateId.value = existing.template_id || ''
    }
  }
  showForm.value = true
}

async function saveConfig() {
  const body: any = {
    provider: formProvider.value,
    sign_name: formSignName.value,
    template_id: formTemplateId.value,
  }
  const creds: Record<string, string> = {}
  let hasCred = false
  for (const f of (credentialFields[formProvider.value] || [])) {
    if (formCredentials.value[f.key]) {
      creds[f.key] = formCredentials.value[f.key]!
      hasCred = true
    }
  }
  if (hasCred) body.credentials = creds
  const res = await adminApi.upsertSmsConfig(body)
  if (res.ok) {
    ElMessage.success('保存成功')
    showForm.value = false
    await fetchConfigs()
  } else {
    ElMessage.error(res.msg || '保存失败')
  }
}

async function activate(id: number) {
  const res = await adminApi.activateSmsConfig(id)
  if (res.ok) {
    ElMessage.success('已启用')
    await fetchConfigs()
  } else {
    ElMessage.error(res.msg || '操作失败')
  }
}

async function testSend() {
  if (!testPhone.value) return ElMessage.warning('请输入测试手机号')
  testing.value = true
  try {
    const res = await adminApi.testSmsSend(testPhone.value)
    if (res.ok) ElMessage.success(res.msg)
    else ElMessage.error(res.msg)
  } finally {
    testing.value = false
  }
}

onMounted(fetchConfigs)
</script>

<template>
  <div class="page-header">
    <h2>短信配置</h2>
    <el-button type="primary" @click="openForm()">添加 / 编辑平台</el-button>
  </div>

  <el-table :data="configs" v-loading="loading" style="margin-bottom: 24px">
    <el-table-column label="平台" prop="provider" width="160">
      <template #default="{ row }">{{ providerLabels[row.provider] || row.provider }}</template>
    </el-table-column>
    <el-table-column label="签名" prop="sign_name" width="140" />
    <el-table-column label="模板" prop="template_id" width="160" />
    <el-table-column label="状态" width="100">
      <template #default="{ row }">
        <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
          {{ row.is_active ? '已启用' : '未启用' }}
        </el-tag>
      </template>
    </el-table-column>
    <el-table-column label="更新时间" prop="updated_at" width="180" />
    <el-table-column label="操作">
      <template #default="{ row }">
        <el-button size="small" @click="openForm(row.provider)">编辑</el-button>
        <el-button size="small" type="success" :disabled="row.is_active" @click="activate(row.id)">启用</el-button>
      </template>
    </el-table-column>
  </el-table>

  <el-card shadow="never" style="max-width: 480px">
    <template #header>测试发送</template>
    <el-input v-model="testPhone" placeholder="输入手机号" style="margin-bottom: 12px" />
    <el-button type="primary" :loading="testing" @click="testSend">发送测试短信</el-button>
  </el-card>

  <el-dialog v-model="showForm" title="SMS 平台配置" width="540" :close-on-click-modal="false">
    <el-form label-width="120px">
      <el-form-item label="平台">
        <el-select v-model="formProvider">
          <el-option v-for="(label, key) in providerLabels" :key="key" :label="label" :value="key" />
        </el-select>
      </el-form-item>
      <el-form-item label="签名" v-if="formProvider !== 'dry_run' && formProvider !== 'twilio'">
        <el-input v-model="formSignName" placeholder="如：饭师傅" />
      </el-form-item>
      <el-form-item label="模板 ID" v-if="formProvider !== 'dry_run' && formProvider !== 'twilio'">
        <el-input v-model="formTemplateId" />
      </el-form-item>
      <el-form-item v-for="f in credentialFields[formProvider] || []" :key="f.key" :label="f.label">
        <el-input v-model="formCredentials[f.key]" :placeholder="`输入 ${f.label}（留空保留旧值）`" show-password />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="showForm = false">取消</el-button>
      <el-button type="primary" @click="saveConfig">保存</el-button>
    </template>
  </el-dialog>
</template>

<style scoped>
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h2 { margin: 0; }
</style>
