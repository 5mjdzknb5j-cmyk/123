<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { adminApi } from '@/api/admin'
import { ElMessage } from 'element-plus'

const drivers = ref<any[]>([])
const loading = ref(true)
const showAdd = ref(false)
const form = ref({ name: '', phone: '', password: '' })

async function fetch() {
  loading.value = true
  const res = await adminApi.request('GET', '/api/admin/drivers')
  if (res.ok) drivers.value = res.data
  loading.value = false
}

async function addDriver() {
  if (!form.value.name || !form.value.phone || !form.value.password) {
    ElMessage.warning('请填写完整信息')
    return
  }
  const res = await adminApi.request('POST', '/api/admin/drivers', form.value)
  if (res.ok) {
    ElMessage.success('已添加')
    showAdd.value = false
    form.value = { name: '', phone: '', password: '' }
    fetch()
  } else {
    ElMessage.error(res.msg || '添加失败')
  }
}

async function toggleStatus(id: number, status: string) {
  await adminApi.request(
    'PATCH',
    `/api/admin/drivers/${id}`,
    { status: status === 'active' ? 'inactive' : 'active' },
  )
  ElMessage.success('已更新')
  fetch()
}

onMounted(fetch)
</script>

<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
      <h2 style="margin:0;">配送员管理</h2>
      <el-button type="primary" @click="showAdd = true">添加配送员</el-button>
    </div>
    <el-table :data="drivers" v-loading="loading" stripe size="small">
      <el-table-column prop="name" label="姓名" width="120" />
      <el-table-column prop="phone" label="手机" width="140" />
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="row.status === 'active' ? 'success' : 'danger'" size="small">{{ row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="160" />
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button size="small" @click="toggleStatus(row.id, row.status)">
            {{ row.status === 'active' ? '停用' : '启用' }}
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showAdd" title="添加配送员" width="440" :close-on-click-modal="false">
      <el-form label-width="100px">
        <el-form-item label="姓名"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="手机号"><el-input v-model="form.phone" /></el-form-item>
        <el-form-item label="密码"><el-input v-model="form.password" type="password" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAdd = false">取消</el-button>
        <el-button type="primary" @click="addDriver">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>
