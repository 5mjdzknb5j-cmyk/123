<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { adminApi } from '@/api/admin'
import { ElMessage, ElMessageBox } from 'element-plus'

const plans = ref<any[]>([])
const loading = ref(true)
const showEdit = ref(false)
const editForm = ref<any>({})
const showFeatureForm = ref(false)
const featureForm = ref({ icon: '', title: '', note: '' })
const editingFeatureId = ref<number | null>(null)
const iconOptions = [
  { label: '时间', value: 'far fa-clock' },
  { label: '餐食', value: 'fas fa-utensils' },
  { label: '汤/饮品', value: 'fas fa-mug-hot' },
  { label: '配送', value: 'fas fa-truck-fast' },
  { label: '暂停', value: 'fas fa-pause' },
  { label: '省钱', value: 'fas fa-dollar-sign' },
  { label: '安全', value: 'fas fa-shield-halved' },
]

async function fetchPlans() {
  loading.value = true
  const res = await adminApi.getPlans()
  if (res.ok) plans.value = res.data
  loading.value = false
}

async function toggleActive(p: any) {
  await adminApi.updatePlan(p.id, { is_active: p.is_active ? 0 : 1 })
  ElMessage.success('已更新')
  fetchPlans()
}

function openEdit(p: any) {
  editForm.value = {
    id: p.id, name: p.name, code: p.code, subtitle: p.subtitle || '',
    price: p.price, original_price: p.original_price, per_meal_price: p.per_meal_price,
    description: p.description || '',
    weeks: p.weeks, days_per_week: p.days_per_week,
    dishes_per_day: p.dishes_per_day, rice_per_day: p.rice_per_day,
    features: [...(p.features || [])],
  }
  showEdit.value = true
}

async function savePlan() {
  const { id, features, code, ...fields } = editForm.value
  const res = await adminApi.updatePlan(id, fields)
  if (res.ok) {
    ElMessage.success('套餐已更新')
    showEdit.value = false
    fetchPlans()
  } else {
    ElMessage.error(res.msg || '保存失败')
  }
}

function openAddFeature() {
  editingFeatureId.value = null
  featureForm.value = { icon: 'far fa-clock', title: '', note: '' }
  showFeatureForm.value = true
}

function openEditFeature(f: any) {
  editingFeatureId.value = f.id
  const parsed = splitFeatureContent(f.content)
  featureForm.value = { icon: f.icon, title: parsed.title, note: parsed.note }
  showFeatureForm.value = true
}

async function saveFeature() {
  if (!featureForm.value.title.trim()) { ElMessage.warning('请填写特色标题'); return }
  const body = {
    icon: featureForm.value.icon,
    content: composeFeatureContent(featureForm.value.title, featureForm.value.note),
  }
  if (editingFeatureId.value) {
    await adminApi.updatePlanFeature(editingFeatureId.value, body)
  } else {
    await adminApi.addPlanFeature({ plan_id: editForm.value.id, ...body })
  }
  showFeatureForm.value = false
  const res = await adminApi.getPlans()
  if (res.ok) {
    plans.value = res.data
    const updated = res.data.find((p: any) => p.id === editForm.value.id)
    if (updated) editForm.value.features = [...updated.features]
  }
  ElMessage.success('已保存')
}

function splitFeatureContent(content: string) {
  const raw = String(content || '').trim()
  const parts = raw.split(/[｜|\n]/).map((part) => part.trim()).filter(Boolean)
  return { title: parts[0] || raw, note: parts[1] || '' }
}

function composeFeatureContent(title: string, note: string) {
  return note.trim() ? `${title.trim()}｜${note.trim()}` : title.trim()
}

async function deleteFeature(fid: number) {
  await ElMessageBox.confirm('确认删除此特色？', '删除')
  await adminApi.deletePlanFeature(fid)
  editForm.value.features = editForm.value.features.filter((f: any) => f.id !== fid)
  fetchPlans()
  ElMessage.success('已删除')
}

onMounted(fetchPlans)
</script>

<template>
  <div>
    <h2>套餐管理</h2>
    <el-row :gutter="16">
      <el-col :span="12" v-for="p in plans" :key="p.id">
        <el-card shadow="hover" style="margin-bottom: 16px;">
          <template #header>
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <b>{{ p.name }} ({{ p.code }})</b>
              <div style="display:flex;gap:8px;align-items:center;">
                <el-button size="small" @click="openEdit(p)">编辑</el-button>
                <el-switch :model-value="!!p.is_active" @change="toggleActive(p)" active-text="上架" inactive-text="下架" />
              </div>
            </div>
          </template>
          <p>价格: ${{ p.price }} | 原价: ${{ p.original_price }} | 每餐: ${{ p.per_meal_price }}</p>
          <p>{{ p.weeks }}周 × {{ p.days_per_week }}天 × {{ p.dishes_per_day }}菜 + {{ p.rice_per_day }}饭</p>
          <p v-if="p.description" style="font-size:13px;color:#666;margin-top:8px;">{{ p.description }}</p>
          <el-divider />
          <h4>前台卡片内容 ({{ p.features?.length || 0 }})</h4>
          <div v-for="f in p.features" :key="f.id" style="font-size: 13px; padding: 4px 0;">
            <el-tag size="small" style="margin-right: 8px;">{{ f.icon }}</el-tag>
            <b>{{ splitFeatureContent(f.content).title }}</b>
            <span v-if="splitFeatureContent(f.content).note" style="color:#777;"> - {{ splitFeatureContent(f.content).note }}</span>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Edit plan dialog -->
    <el-dialog v-model="showEdit" title="编辑套餐" width="600" :close-on-click-modal="false">
      <el-form label-width="100px" class="plan-edit-form">
        <el-form-item label="套餐名称"><el-input v-model="editForm.name" /></el-form-item>
        <el-form-item label="顶部标签"><el-input v-model="editForm.subtitle" placeholder="例如 Basic / Premium" /></el-form-item>
        <el-row :gutter="16">
          <el-col :span="8"><el-form-item label="价格"><el-input-number v-model="editForm.price" :precision="2" :min="0" style="width:100%;" controls-position="right" /></el-form-item></el-col>
          <el-col :span="8"><el-form-item label="原价"><el-input-number v-model="editForm.original_price" :precision="2" :min="0" style="width:100%;" controls-position="right" /></el-form-item></el-col>
          <el-col :span="8"><el-form-item label="每餐价"><el-input-number v-model="editForm.per_meal_price" :precision="2" :min="0" style="width:100%;" controls-position="right" /></el-form-item></el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="6"><el-form-item label="周数"><el-input-number v-model="editForm.weeks" :min="1" :max="8" style="width:100%;" controls-position="right" /></el-form-item></el-col>
          <el-col :span="6"><el-form-item label="天/周"><el-input-number v-model="editForm.days_per_week" :min="1" :max="7" style="width:100%;" controls-position="right" /></el-form-item></el-col>
          <el-col :span="6"><el-form-item label="菜/天"><el-input-number v-model="editForm.dishes_per_day" :min="1" :max="5" style="width:100%;" controls-position="right" /></el-form-item></el-col>
          <el-col :span="6"><el-form-item label="饭/天"><el-input-number v-model="editForm.rice_per_day" :min="0" :max="3" style="width:100%;" controls-position="right" /></el-form-item></el-col>
        </el-row>
        <el-form-item label="描述"><el-input v-model="editForm.description" type="textarea" :rows="2" /></el-form-item>
      </el-form>

      <el-divider />
      <div class="feature-header">
        <div>
          <h4>前台卡片内容</h4>
          <p>这里会直接显示在首页套餐卡里，支持标题和说明两行。</p>
        </div>
        <el-button size="small" type="primary" @click="openAddFeature">添加特色</el-button>
      </div>
      <div v-for="f in editForm.features" :key="f.id" class="feature-row">
        <el-tag size="small">{{ f.icon }}</el-tag>
        <span class="feature-text">
          <b>{{ splitFeatureContent(f.content).title }}</b>
          <small v-if="splitFeatureContent(f.content).note">{{ splitFeatureContent(f.content).note }}</small>
        </span>
        <el-button size="small" link @click="openEditFeature(f)">编辑</el-button>
        <el-button size="small" link type="danger" @click="deleteFeature(f.id)">删除</el-button>
      </div>

      <template #footer>
        <el-button @click="showEdit = false">取消</el-button>
        <el-button type="primary" @click="savePlan">保存</el-button>
      </template>
    </el-dialog>

    <!-- Feature form dialog -->
    <el-dialog v-model="showFeatureForm" :title="editingFeatureId ? '编辑特色' : '添加特色'" width="400">
      <el-form label-width="60px">
        <el-form-item label="图标">
          <el-select v-model="featureForm.icon" filterable allow-create style="width:100%;" placeholder="选择或输入 FontAwesome class">
            <el-option v-for="item in iconOptions" :key="item.value" :label="`${item.label} · ${item.value}`" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="标题"><el-input v-model="featureForm.title" placeholder="例如 每天 2 道菜 + 2 盒米饭" /></el-form-item>
        <el-form-item label="说明"><el-input v-model="featureForm.note" placeholder="例如 覆盖当日晚餐和次日午餐" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showFeatureForm = false">取消</el-button>
        <el-button type="primary" @click="saveFeature">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.plan-edit-form .el-form-item {
  margin-bottom: 20px;
}

.feature-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  gap: 12px;
}

.feature-header h4 {
  margin: 0;
  font-size: 15px;
  font-weight: 600;
}

.feature-header p {
  margin: 4px 0 0;
  color: #6b7280;
  font-size: 12px;
}

.feature-row {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 0;
  border-bottom: 1px solid #f5f5f5;
}

.feature-text {
  flex: 1;
  font-size: 13px;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  display: grid;
  gap: 2px;
}

.feature-text small {
  color: #6b7280;
}
</style>
