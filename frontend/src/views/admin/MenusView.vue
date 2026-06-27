<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { adminApi } from '@/api/admin'
import { ElMessage } from 'element-plus'

const menus = ref<any[]>([])
const dishOptions = ref<any[]>([])
const loading = ref(true)
const useLibrary = ref(true)
const form = ref({
  week_start: '',
  day_index: 0,
  dish1: '',
  dish2: '',
  dish1_id: null as number | null,
  dish2_id: null as number | null,
  staple: '米饭 ×2',
  drink: '水 / 饮品 / 汤',
  side: '',
  note: '',
})
const showForm = ref(false)

const dishCategories = [
  { value: 'chicken', label: '鸡肉' },
  { value: 'pork', label: '猪肉' },
  { value: 'beef_lamb', label: '牛羊' },
  { value: 'seafood', label: '鱼类' },
  { value: 'vegetable', label: '素菜' },
  { value: 'egg', label: '蛋类' },
  { value: 'tofu', label: '豆腐' },
  { value: 'soup_stew', label: '汤炖' },
  { value: 'other', label: '其他' },
]

function dishesByCategory(category: string) {
  return dishOptions.value.filter((d) => d.category === category)
}

async function fetch() {
  loading.value = true
  const res = await adminApi.getMenus()
  if (res.ok) menus.value = res.data
  loading.value = false
}

async function fetchDishes() {
  const res = await adminApi.request('GET', '/api/admin/dishes')
  if (res.ok) dishOptions.value = res.data
}

function syncNamesFromLibrary() {
  if (!useLibrary.value) return
  const d1 = dishOptions.value.find(d => d.id === form.value.dish1_id)
  const d2 = dishOptions.value.find(d => d.id === form.value.dish2_id)
  form.value.dish1 = d1?.name ?? ''
  form.value.dish2 = d2?.name ?? ''
}

watch(
  () => [useLibrary.value, form.value.dish1_id, form.value.dish2_id] as const,
  () => syncNamesFromLibrary(),
)

watch(useLibrary, (lib) => {
  if (!lib) {
    form.value.dish1_id = null
    form.value.dish2_id = null
  } else {
    syncNamesFromLibrary()
  }
})

async function save() {
  if (!form.value.week_start) {
    ElMessage.warning('请选择周一日期')
    return
  }
  if (useLibrary.value && (!form.value.dish1_id || !form.value.dish2_id)) {
    ElMessage.warning('请从菜品库选择两道菜')
    return
  }
  syncNamesFromLibrary()
  const payload: Record<string, unknown> = { ...form.value }
  if (!useLibrary.value) {
    payload.dish1_id = null
    payload.dish2_id = null
  }
  await adminApi.upsertMenu(payload)
  ElMessage.success('已保存')
  showForm.value = false
  fetch()
}

async function remove(id: number) {
  await adminApi.deleteMenu(id)
  ElMessage.success('已删除')
  fetch()
}

function openAdd() {
  useLibrary.value = true
  form.value = {
    week_start: '',
    day_index: 0,
    dish1: '',
    dish2: '',
    dish1_id: null,
    dish2_id: null,
    staple: '米饭 ×2',
    drink: '水 / 饮品 / 汤',
    side: '',
    note: '',
  }
  showForm.value = true
}

function openEdit(row: any) {
  useLibrary.value = Boolean(row.dish1_id || row.dish2_id)
  form.value = {
    week_start: row.week_start,
    day_index: row.day_index,
    dish1: row.dish1 || '',
    dish2: row.dish2 || '',
    dish1_id: row.dish1_id || null,
    dish2_id: row.dish2_id || null,
    staple: row.staple || '米饭 ×2',
    drink: row.drink || '水 / 饮品 / 汤',
    side: row.side || '',
    note: row.note || '',
  }
  showForm.value = true
}

function categoryLabel(value: string) {
  return dishCategories.find((c) => c.value === value)?.label || value
}

const dayNames = ['周一', '周二', '周三', '周四', '周五']

function disableNonMonday(time: Date) {
  return time.getDay() !== 1
}

onMounted(async () => {
  await Promise.all([fetch(), fetchDishes()])
})
</script>

<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
      <h2 style="margin:0;">菜单管理</h2>
      <el-button type="primary" @click="openAdd">添加菜品</el-button>
    </div>
    <el-table :data="menus" v-loading="loading" stripe size="small">
      <el-table-column prop="week_start" label="周开始" width="110" />
      <el-table-column label="星期" width="80">
        <template #default="{ row }">{{ dayNames[row.day_index] || row.day_index }}</template>
      </el-table-column>
      <el-table-column prop="dish1" label="菜品 1" />
      <el-table-column prop="dish2" label="菜品 2" />
      <el-table-column prop="staple" label="主食" width="100" />
      <el-table-column prop="drink" label="饮品" width="120" />
      <el-table-column label="操作" width="130">
        <template #default="{ row }">
          <el-button size="small" @click="openEdit(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="remove(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showForm" title="添加/编辑菜品" width="540" :close-on-click-modal="false">
      <el-form label-width="100px">
        <el-form-item label="周开始">
          <el-date-picker
            v-model="form.week_start"
            type="date"
            value-format="YYYY-MM-DD"
            placeholder="选择周一日期"
            :disabled-date="disableNonMonday"
            style="width: 100%;"
          />
        </el-form-item>
        <el-form-item label="星期"><el-select v-model="form.day_index"><el-option v-for="(d, i) in dayNames" :key="i" :label="d" :value="i" /></el-select></el-form-item>
        <el-form-item label="录入方式">
          <el-radio-group v-model="useLibrary">
            <el-radio-button :value="true">从菜品库选择</el-radio-button>
            <el-radio-button :value="false">手动输入</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <template v-if="useLibrary">
          <el-form-item label="菜品 1">
            <el-select
              v-model="form.dish1_id"
              filterable
              clearable
              placeholder="搜索菜品"
              style="width: 100%;"
              :teleported="true"
            >
              <el-option-group
                v-for="cat in dishCategories"
                :key="cat.value"
                :label="`${cat.label} · ${dishesByCategory(cat.value).length}`"
              >
                <el-option
                  v-for="dish in dishesByCategory(cat.value)"
                  :key="dish.id"
                  :label="`${dish.name}（${categoryLabel(dish.category)}）`"
                  :value="dish.id"
                />
              </el-option-group>
            </el-select>
          </el-form-item>
          <el-form-item label="菜品 2">
            <el-select
              v-model="form.dish2_id"
              filterable
              clearable
              placeholder="搜索菜品"
              style="width: 100%;"
              :teleported="true"
            >
              <el-option-group
                v-for="cat in dishCategories"
                :key="cat.value"
                :label="`${cat.label} · ${dishesByCategory(cat.value).length}`"
              >
                <el-option
                  v-for="dish in dishesByCategory(cat.value)"
                  :key="dish.id"
                  :label="`${dish.name}（${categoryLabel(dish.category)}）`"
                  :value="dish.id"
                />
              </el-option-group>
            </el-select>
          </el-form-item>
        </template>
        <template v-else>
          <el-form-item label="菜品 1"><el-input v-model="form.dish1" /></el-form-item>
          <el-form-item label="菜品 2"><el-input v-model="form.dish2" /></el-form-item>
        </template>
        <el-form-item label="主食"><el-input v-model="form.staple" /></el-form-item>
        <el-form-item label="饮品"><el-input v-model="form.drink" /></el-form-item>
      </el-form>
      <template #footer><el-button type="primary" @click="save">保存</el-button></template>
    </el-dialog>
  </div>
</template>
