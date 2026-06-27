<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { adminApi } from '@/api/admin'
import { ElMessage } from 'element-plus'

const records = ref<any[]>([])
const loading = ref(true)

async function fetch() {
  loading.value = true
  const res = await adminApi.request('GET', '/api/admin/referrals')
  if (res.ok) records.value = res.data
  loading.value = false
}

async function markRewarded(id: number, amount: number) {
  await adminApi.request('PATCH', `/api/admin/referrals/${id}`, {
    status: 'rewarded',
    reward_amount: amount,
  })
  ElMessage.success('已标记')
  fetch()
}

onMounted(fetch)
</script>

<template>
  <div>
    <h2 style="margin-bottom: 16px">推荐管理</h2>
    <el-table v-loading="loading" :data="records" stripe size="small">
      <el-table-column prop="referrer_name" label="推荐人" width="100" />
      <el-table-column prop="referrer_phone" label="推荐人手机" width="130" />
      <el-table-column prop="referee_order_no" label="被推荐订单" width="140" />
      <el-table-column prop="referee_name" label="被推荐人" width="100" />
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="row.status === 'rewarded' ? 'success' : 'warning'" size="small">{{ row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="reward_amount" label="奖励" width="80">
        <template #default="{ row }">${{ row.reward_amount }}</template>
      </el-table-column>
      <el-table-column prop="created_at" label="时间" width="160" />
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button v-if="row.status === 'pending'" size="small" type="primary" @click="markRewarded(row.id, 10)"
            >发放 $10</el-button
          >
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>
