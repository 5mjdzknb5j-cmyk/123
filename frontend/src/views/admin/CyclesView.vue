<script setup lang="ts">
import { computed, ref, onMounted } from 'vue'
import { adminApi } from '@/api/admin'
import { ElMessage, ElMessageBox } from 'element-plus'

const cycles = ref<any[]>([])
const loading = ref(true)
const showForm = ref(false)
const form = ref({ name: '', plan_code: 'weekly', start_date: '', end_date: '', capacity: 50, is_open: 1 })
const editId = ref<number | null>(null)

function getWeekStart(date: Date): string {
  const d = new Date(date)
  const day = d.getDay() || 7
  d.setHours(0, 0, 0, 0)
  d.setDate(d.getDate() - day + 1)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

function addDays(date: Date, days: number) {
  const d = new Date(date)
  d.setDate(d.getDate() + days)
  return d
}

const thisWeekStart = computed(() => getWeekStart(new Date()))
const nextWeekStart = computed(() => getWeekStart(addDays(new Date(), 7)))

function isFrontendWindow(c: any) {
  return c.start_date === thisWeekStart.value || c.start_date === nextWeekStart.value
}

function cycleStatus(c: any) {
  if (!c.is_open) return { label: '已关闭', desc: '前台不可预约', tone: 'off' }
  if (isFrontendWindow(c)) return { label: '前台可预约', desc: '会显示给客户', tone: 'live' }
  return { label: '后台备用', desc: '不会在前台显示', tone: 'standby' }
}

async function fetch() {
  loading.value = true
  const res = await adminApi.getCycles()
  if (res.ok) cycles.value = res.data
  loading.value = false
}

function openAdd() {
  editId.value = null
  form.value = { name: '', plan_code: 'weekly', start_date: '', end_date: '', capacity: 50, is_open: 1 }
  showForm.value = true
}

function openEdit(c: any) {
  editId.value = c.id
  form.value = { ...c }
  showForm.value = true
}

async function save() {
  if (form.value.end_date && form.value.start_date && form.value.end_date < form.value.start_date) {
    ElMessage.error('结束日期不能早于开始日期')
    return
  }
  if (editId.value) {
    await adminApi.updateCycle(editId.value, form.value)
  } else {
    await adminApi.createCycle(form.value)
  }
  ElMessage.success('已保存')
  showForm.value = false
  fetch()
}

async function remove(id: number) {
  await ElMessageBox.confirm('确认删除？')
  await adminApi.deleteCycle(id)
  ElMessage.success('已删除')
  fetch()
}

async function toggleOpen(c: any) {
  const next = c.is_open ? 0 : 1
  await adminApi.updateCycle(c.id, { is_open: next })
  c.is_open = next
  ElMessage.success(next ? '已设为可预约' : '已关闭预约')
}

onMounted(fetch)
</script>

<template>
  <div>
    <div class="cycle-head">
      <div>
        <h2>周期管理</h2>
        <p>前台只显示本周和下周两个可预约周期。其他已开启周期只作为月卡连续周或后台排期备用。</p>
      </div>
      <button class="primary-pill" type="button" @click="openAdd">
        <i class="fas fa-plus"></i>
        新建周期
      </button>
    </div>

    <div class="cycle-rule">
      <div>
        <span>前台开放窗口</span>
        <strong>{{ thisWeekStart }} / {{ nextWeekStart }}</strong>
      </div>
      <p>“前台可预约”= 客户能在下单弹窗里看到；“后台备用”= 开着但不会显示给客户。</p>
    </div>

    <el-table :data="cycles" v-loading="loading" stripe size="small" class="cycle-table">
      <el-table-column prop="name" label="名称" />
      <el-table-column label="套餐" width="90">
        <template #default="{ row }">{{ row.plan_code === 'monthly' ? '月卡' : '周卡' }}</template>
      </el-table-column>
      <el-table-column prop="start_date" label="开始" width="110" />
      <el-table-column prop="end_date" label="结束" width="110" />
      <el-table-column label="已订/容量" width="100">
        <template #default="{ row }">{{ row.ordered_count }} / {{ row.capacity }}</template>
      </el-table-column>
      <el-table-column label="前台状态" width="156">
        <template #default="{ row }">
          <span class="status-pill" :class="`tone-${cycleStatus(row).tone}`">
            {{ cycleStatus(row).label }}
          </span>
          <small class="status-desc">{{ cycleStatus(row).desc }}</small>
        </template>
      </el-table-column>
      <el-table-column label="预约开关" width="118">
        <template #default="{ row }">
          <button
            type="button"
            class="ios-switch"
            :class="{ on: row.is_open }"
            :aria-label="row.is_open ? '关闭预约' : '开启预约'"
            @click="toggleOpen(row)"
          >
            <span></span>
          </button>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button size="small" @click="openEdit(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="remove(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showForm" :title="editId ? '编辑周期' : '新建周期'" width="520" :close-on-click-modal="false">
      <el-form label-width="100px">
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="套餐"><el-select v-model="form.plan_code"><el-option label="周卡" value="weekly" /><el-option label="月卡" value="monthly" /></el-select></el-form-item>
        <el-form-item label="开始"><el-date-picker v-model="form.start_date" type="date" value-format="YYYY-MM-DD" placeholder="选择开始日期" style="width:100%;" /></el-form-item>
        <el-form-item label="结束"><el-date-picker v-model="form.end_date" type="date" value-format="YYYY-MM-DD" placeholder="选择结束日期" style="width:100%;" /></el-form-item>
        <el-form-item label="容量"><el-input-number v-model="form.capacity" :min="1" /></el-form-item>
        <el-form-item label="前台可预约">
          <button
            type="button"
            class="ios-switch"
            :class="{ on: form.is_open }"
            @click="form.is_open = form.is_open ? 0 : 1"
          >
            <span></span>
          </button>
          <small class="form-hint">只有本周/下周的开启周期会显示在前台。</small>
        </el-form-item>
      </el-form>
      <template #footer><el-button type="primary" @click="save">保存</el-button></template>
    </el-dialog>
  </div>
</template>

<style scoped>
.cycle-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 16px;
  margin-bottom: 16px;
}
.cycle-head h2 {
  margin: 0 0 6px;
  font-size: 24px;
}
.cycle-head p {
  margin: 0;
  color: #64748b;
  font-size: 13px;
  line-height: 1.5;
}
.primary-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-height: 40px;
  padding: 0 16px;
  border: 0;
  border-radius: 999px;
  background: #2563eb;
  color: #fff;
  font-size: 14px;
  font-weight: 760;
  box-shadow: 0 10px 22px rgba(37, 99, 235, 0.16);
}
.cycle-rule {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
  padding: 14px 16px;
  border: 1px solid rgba(226, 232, 240, 0.95);
  border-radius: 16px;
  background: rgba(255,255,255,0.92);
}
.cycle-rule span,
.status-desc,
.form-hint {
  display: block;
  color: #64748b;
  font-size: 12px;
  font-weight: 750;
}
.cycle-rule strong {
  display: block;
  margin-top: 4px;
  color: #111827;
  font-size: 15px;
  font-weight: 900;
}
.cycle-rule p {
  margin: 0;
  color: #475569;
  font-size: 13px;
  line-height: 1.5;
  max-width: 430px;
  font-weight: 700;
}
.status-pill {
  display: inline-flex;
  align-items: center;
  min-height: 28px;
  padding: 0 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 900;
}
.tone-live { background: #eefdf8; color: #0f766e; border: 1px solid #ccfbf1; }
.tone-standby { background: #eff6ff; color: #2563eb; border: 1px solid #dbeafe; }
.tone-off { background: #f1f5f9; color: #64748b; border: 1px solid #e2e8f0; }
.status-desc { margin-top: 4px; }
.ios-switch {
  width: 52px;
  height: 32px;
  padding: 2px;
  border: 0;
  border-radius: 999px;
  background: #d1d5db;
  cursor: pointer;
  transition: background 220ms var(--ease-out), box-shadow 220ms var(--ease-out);
}
.ios-switch span {
  display: block;
  width: 28px;
  height: 28px;
  border-radius: 999px;
  background: #fff;
  box-shadow: 0 2px 7px rgba(15,23,42,0.22);
  transition: transform 260ms var(--ease-spring);
}
.ios-switch.on {
  background: #2563eb;
  box-shadow: 0 8px 18px rgba(37, 99, 235, 0.18);
}
.ios-switch.on span {
  transform: translateX(20px);
}
.form-hint {
  margin-left: 12px;
}
@media (max-width: 760px) {
  .cycle-head,
  .cycle-rule {
    flex-direction: column;
    align-items: stretch;
  }
  .primary-pill {
    justify-content: center;
  }
}
</style>
