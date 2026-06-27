<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { adminApi } from '@/api/admin'
import { ElMessage, ElMessageBox } from 'element-plus'

const codes = ref<any[]>([])
const loading = ref(true)
const statusFilter = ref('')
const showCreate = ref(false)
const showBatch = ref(false)
const detail = ref<any>(null)
const showDetail = ref(false)
const selectedCodes = ref<any[]>([])

const createForm = ref({
  type: 'full',
  amount: 0,
  applies_to: 'all',
  expires_at: '',
  remark: '',
})

const batchForm = ref({
  count: 10,
  prefix: '',
  type: 'full',
  amount: 0,
  applies_to: 'all',
  expires_at: '',
})

const typeLabels: Record<string, string> = {
  discount: '折扣',
  full: '全免',
  cash_paid: '已付现金',
  cash_due: '兑换码已收款',
}

const planLabels: Record<string, string> = {
  all: '全部套餐',
  weekly: '基础周计划',
  monthly: '省心月卡',
}

const planMaxDiscount: Record<string, number> = {
  all: 140,
  weekly: 140,
  monthly: 530,
}

function getStatus(row: any): string {
  if (!row.is_active) return 'revoked'
  if (row.used_count >= row.max_use || row.used_at) return 'used'
  if (row.expires_at && new Date(row.expires_at) < new Date()) return 'expired'
  return 'unused'
}

const statusLabels: Record<string, string> = {
  unused: '未使用',
  used: '已使用',
  expired: '已过期',
  revoked: '已作废',
}

const statusTypes: Record<string, string> = {
  unused: 'success',
  used: 'info',
  expired: 'warning',
  revoked: 'danger',
}

const filteredCodes = computed(() => {
  if (!statusFilter.value) return codes.value
  return codes.value.filter((row) => getStatus(row) === statusFilter.value)
})

const selectedCodeText = computed(() => selectedCodes.value.map((row) => row.code).filter(Boolean).join('\n'))

function redeemValueLabel(row: any) {
  if (row.type === 'full') return '全额抵扣'
  if (row.type === 'cash_paid' || row.type === 'cash_due') return '现金已收'
  if (row.type === 'discount') return Number(row.amount || 0) > 0 ? `$${Number(row.amount)}` : '未设置'
  return row.amount ? `$${Number(row.amount)}` : '-'
}

function maxDiscountFor(appliesTo: string) {
  return planMaxDiscount[appliesTo] ?? planMaxDiscount.all ?? 0
}

function discountValidationError(type: string, amount: number, appliesTo: string) {
  if (type !== 'discount') return ''
  const value = Number(amount || 0)
  const max = maxDiscountFor(appliesTo)
  if (value <= 0) return '折扣券需要填写大于 0 的抵扣金额'
  if (value > max) return `抵扣金额不能超过 ${planLabels[appliesTo] || '该套餐'} 的价格 $${max}`
  return ''
}

function formatDateTime(value: string | null | undefined) {
  if (!value) return '-'
  return new Date(value).toLocaleString('zh-CN')
}

async function fetch() {
  loading.value = true
  const res = await adminApi.getRedeemCodes()
  if (res.ok) codes.value = res.data
  loading.value = false
}

async function create() {
  const error = discountValidationError(createForm.value.type, createForm.value.amount, createForm.value.applies_to)
  if (error) {
    ElMessage.error(error)
    return
  }
  const res = await adminApi.createRedeemCode({
    type: createForm.value.type,
    amount: createForm.value.type === 'discount' ? createForm.value.amount : 0,
    applies_to: createForm.value.applies_to,
    expires_at: createForm.value.expires_at || undefined,
    remark: createForm.value.remark || undefined,
  })
  if (res.ok) {
    ElMessage.success(`已创建: ${res.data.code}`)
    showCreate.value = false
    createForm.value = { type: 'full', amount: 0, applies_to: 'all', expires_at: '', remark: '' }
    fetch()
  } else {
    ElMessage.error(res.msg || '创建失败')
  }
}

async function batchCreate() {
  const error = discountValidationError(batchForm.value.type, batchForm.value.amount, batchForm.value.applies_to)
  if (error) {
    ElMessage.error(error)
    return
  }
  const res = await adminApi.batchCreateRedeem({
    count: batchForm.value.count,
    prefix: batchForm.value.prefix || undefined,
    type: batchForm.value.type,
    amount: batchForm.value.type === 'discount' ? batchForm.value.amount : 0,
    applies_to: batchForm.value.applies_to,
    expires_at: batchForm.value.expires_at || undefined,
  })
  if (res.ok) {
    ElMessage.success(`批量创建 ${res.data.length} 个兑换码`)
    showBatch.value = false
    fetch()
  } else {
    ElMessage.error(res.msg || '批量创建失败')
  }
}

async function revoke(row: any) {
  if (getStatus(row) === 'revoked') return
  await ElMessageBox.confirm(`确认作废兑换码 ${row.code}？`, '作废兑换码', { type: 'warning' })
  const res = await adminApi.revokeRedeemCode(row.id)
  if (res.ok) {
    ElMessage.success('已作废')
    fetch()
  } else {
    ElMessage.error(res.msg || '作废失败')
  }
}

async function exportCsv() {
  try {
    const blob = await adminApi.fetchRedeemCodesExportBlob()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `redeem_codes_${new Date().toISOString().slice(0, 10)}.csv`
    a.click()
    URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch {
    ElMessage.error('导出失败')
  }
}

async function copyText(text: string, successText: string) {
  try {
    await navigator.clipboard.writeText(text)
    ElMessage.success(successText)
  } catch {
    const textarea = document.createElement('textarea')
    textarea.value = text
    textarea.style.position = 'fixed'
    textarea.style.left = '-9999px'
    document.body.appendChild(textarea)
    textarea.select()
    document.execCommand('copy')
    document.body.removeChild(textarea)
    ElMessage.success(successText)
  }
}

function openDetail(row: any) {
  detail.value = row
  showDetail.value = true
}

async function copyCode(code: string) {
  await copyText(code, '兑换码已复制')
}

async function copySelectedCodes() {
  if (!selectedCodes.value.length || !selectedCodeText.value) {
    ElMessage.warning('请先勾选要复制的兑换码')
    return
  }
  await copyText(selectedCodeText.value, `已复制 ${selectedCodes.value.length} 个兑换码`)
}

function handleSelectionChange(rows: any[]) {
  selectedCodes.value = rows
}

onMounted(fetch)
</script>

<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
      <div>
        <h2 style="margin: 0 0 6px;">兑换码管理</h2>
        <p class="security-note">自动生成的兑换码使用 12 位安全随机码，格式如 FS-XXXX-XXXX-XXXX，避免被简单猜中。</p>
      </div>
      <div style="display: flex; gap: 8px;">
        <el-button :disabled="!selectedCodes.length" @click="copySelectedCodes">
          复制已选<span v-if="selectedCodes.length">（{{ selectedCodes.length }}）</span>
        </el-button>
        <el-button @click="exportCsv">导出 CSV</el-button>
        <el-button @click="showBatch = true">批量生成</el-button>
        <el-button type="primary" @click="showCreate = true">生成兑换码</el-button>
      </div>
    </div>

    <el-row :gutter="12" style="margin-bottom: 16px;">
      <el-col :span="6">
        <el-select v-model="statusFilter" placeholder="状态筛选" clearable style="width: 100%;">
          <el-option label="未使用" value="unused" />
          <el-option label="已使用" value="used" />
          <el-option label="已过期" value="expired" />
          <el-option label="已作废" value="revoked" />
        </el-select>
      </el-col>
      <el-col :span="4">
        <el-button @click="fetch">刷新</el-button>
      </el-col>
    </el-row>

    <el-table
      :data="filteredCodes"
      v-loading="loading"
      stripe
      size="small"
      max-height="calc(100vh - 220px)"
      @selection-change="handleSelectionChange"
    >
      <el-table-column type="selection" width="44" />
      <el-table-column label="兑换码" width="230">
        <template #default="{ row }">
          <div class="code-cell">
            <span>{{ row.code }}</span>
            <el-button link type="primary" size="small" @click.stop="copyCode(row.code)">复制</el-button>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="类型" width="90">
        <template #default="{ row }">{{ typeLabels[row.type] || row.type }}</template>
      </el-table-column>
      <el-table-column label="抵扣/收款" width="110">
        <template #default="{ row }">
          <el-tag
            size="small"
            :type="row.type === 'discount' && Number(row.amount || 0) <= 0 ? 'danger' : row.type === 'discount' ? 'primary' : 'info'"
          >
            {{ redeemValueLabel(row) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="适用套餐" width="110">
        <template #default="{ row }">{{ planLabels[row.applies_to] || row.applies_to }}</template>
      </el-table-column>
      <el-table-column label="使用" width="80">
        <template #default="{ row }">{{ row.used_count }}/{{ row.max_use }}</template>
      </el-table-column>
      <el-table-column label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="statusTypes[getStatus(row)]" size="small">
            {{ statusLabels[getStatus(row)] }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="有效期" width="160">
        <template #default="{ row }">{{ formatDateTime(row.expires_at) }}</template>
      </el-table-column>
      <el-table-column label="绑定客户" min-width="120" show-overflow-tooltip>
        <template #default="{ row }">{{ row.bound_customer || '-' }}</template>
      </el-table-column>
      <el-table-column label="绑定订单" width="140" show-overflow-tooltip>
        <template #default="{ row }">{{ row.bound_order_no || '-' }}</template>
      </el-table-column>
      <el-table-column label="备注" min-width="100" show-overflow-tooltip>
        <template #default="{ row }">{{ row.remark || row.note || '-' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="140" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" size="small" @click="openDetail(row)">详情</el-button>
          <el-button
            link
            type="danger"
            size="small"
            :disabled="getStatus(row) === 'revoked'"
            @click="revoke(row)"
          >
            作废
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showCreate" title="生成兑换码" width="500" :close-on-click-modal="false">
      <el-form label-width="100px">
        <el-form-item label="类型">
          <el-select v-model="createForm.type" style="width: 100%;">
            <el-option label="折扣" value="discount" />
            <el-option label="全免" value="full" />
            <el-option label="已付现金" value="cash_paid" />
            <el-option label="兑换码已收款" value="cash_due" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="createForm.type === 'discount'" label="抵扣金额">
          <el-input-number
            v-model="createForm.amount"
            :min="1"
            :max="maxDiscountFor(createForm.applies_to)"
            :step="5"
            :precision="0"
            style="width: 100%;"
          />
          <div class="field-hint">当前适用范围最多可抵扣 ${{ maxDiscountFor(createForm.applies_to) }}</div>
        </el-form-item>
        <el-form-item v-else label="金额说明">
          <el-input :model-value="createForm.type === 'full' ? '按客户所选套餐全额抵扣' : '客户使用后视为已收款，不作为折扣金额显示'" disabled />
        </el-form-item>
        <el-form-item label="适用套餐">
          <el-select v-model="createForm.applies_to" style="width: 100%;">
            <el-option label="全部套餐" value="all" />
            <el-option label="基础周计划" value="weekly" />
            <el-option label="省心月卡" value="monthly" />
          </el-select>
        </el-form-item>
        <el-form-item label="有效期">
          <el-date-picker
            v-model="createForm.expires_at"
            type="date"
            placeholder="留空表示永久有效"
            value-format="YYYY-MM-DD"
            style="width: 100%;"
            clearable
          />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="createForm.remark" type="textarea" :rows="2" placeholder="可选" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" @click="create">生成</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showBatch" title="批量生成兑换码" width="500" :close-on-click-modal="false">
      <el-form label-width="100px">
        <el-form-item label="数量">
          <el-input-number v-model="batchForm.count" :min="1" :max="500" style="width: 100%;" />
        </el-form-item>
        <el-form-item label="前缀">
          <el-input v-model="batchForm.prefix" placeholder="可选，如 VIP" />
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="batchForm.type" style="width: 100%;">
            <el-option label="折扣" value="discount" />
            <el-option label="全免" value="full" />
            <el-option label="已付现金" value="cash_paid" />
            <el-option label="兑换码已收款" value="cash_due" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="batchForm.type === 'discount'" label="抵扣金额">
          <el-input-number
            v-model="batchForm.amount"
            :min="1"
            :max="maxDiscountFor(batchForm.applies_to)"
            :step="5"
            :precision="0"
            style="width: 100%;"
          />
          <div class="field-hint">当前适用范围最多可抵扣 ${{ maxDiscountFor(batchForm.applies_to) }}</div>
        </el-form-item>
        <el-form-item v-else label="金额说明">
          <el-input :model-value="batchForm.type === 'full' ? '按客户所选套餐全额抵扣' : '客户使用后视为已收款，不作为折扣金额显示'" disabled />
        </el-form-item>
        <el-form-item label="适用套餐">
          <el-select v-model="batchForm.applies_to" style="width: 100%;">
            <el-option label="全部套餐" value="all" />
            <el-option label="基础周计划" value="weekly" />
            <el-option label="省心月卡" value="monthly" />
          </el-select>
        </el-form-item>
        <el-form-item label="有效期">
          <el-date-picker
            v-model="batchForm.expires_at"
            type="date"
            placeholder="留空表示永久有效"
            value-format="YYYY-MM-DD"
            style="width: 100%;"
            clearable
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showBatch = false">取消</el-button>
        <el-button type="primary" @click="batchCreate">批量生成</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showDetail" title="兑换码详情" width="540">
      <el-descriptions v-if="detail" :column="1" border size="small">
        <el-descriptions-item label="兑换码">
          <div class="code-cell">
            <span>{{ detail.code }}</span>
            <el-button link type="primary" size="small" @click="copyCode(detail.code)">复制</el-button>
          </div>
        </el-descriptions-item>
        <el-descriptions-item label="类型">{{ typeLabels[detail.type] || detail.type }}</el-descriptions-item>
        <el-descriptions-item label="抵扣/收款">{{ redeemValueLabel(detail) }}</el-descriptions-item>
        <el-descriptions-item label="适用套餐">{{ planLabels[detail.applies_to] || detail.applies_to }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="statusTypes[getStatus(detail)]" size="small">
            {{ statusLabels[getStatus(detail)] }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="使用次数">{{ detail.used_count }} / {{ detail.max_use }}</el-descriptions-item>
        <el-descriptions-item label="有效期">{{ formatDateTime(detail.expires_at) }}</el-descriptions-item>
        <el-descriptions-item label="使用时间">{{ formatDateTime(detail.used_at) }}</el-descriptions-item>
        <el-descriptions-item label="绑定客户">{{ detail.bound_customer || '-' }}</el-descriptions-item>
        <el-descriptions-item label="绑定订单">{{ detail.bound_order_no || '-' }}</el-descriptions-item>
        <el-descriptions-item label="批量前缀">{{ detail.batch_prefix || '-' }}</el-descriptions-item>
        <el-descriptions-item label="备注">{{ detail.remark || detail.note || '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ formatDateTime(detail.created_at) }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<style scoped>
.security-note {
  margin: 0;
  font-size: 13px;
  color: #6b7280;
}

.code-cell {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-weight: 700;
}
</style>
