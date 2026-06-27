<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { adminApi } from '@/api/admin'
import { ElMessage, ElMessageBox } from 'element-plus'

const dishes = ref<any[]>([])
const loading = ref(true)
const activeCategory = ref('chicken')
const search = ref('')
const showForm = ref(false)
const editingId = ref<number | null>(null)
const form = ref({ name: '', category: 'chicken', spice_level: 0, flavor_tags: '', description: '' })

const categories = [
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

function displayTags(row: any): string[] {
  const raw = row.flavor_tags
  if (Array.isArray(raw)) return raw
  if (typeof raw === 'string') {
    try {
      return JSON.parse(raw || '[]')
    } catch {
      return []
    }
  }
  return []
}

const filteredDishes = computed(() => {
  const keyword = search.value.trim().toLowerCase()
  return dishes.value.filter((d) => {
    if (d.category !== activeCategory.value) return false
    if (!keyword) return true
    const haystack = `${d.name} ${d.description || ''} ${displayTags(d).join(' ')}`.toLowerCase()
    return haystack.includes(keyword)
  })
})

function categoryCount(category: string) {
  return dishes.value.filter((d) => d.category === category).length
}

async function fetchDishes() {
  loading.value = true
  const res = await adminApi.request('GET', '/api/admin/dishes')
  if (res.ok) dishes.value = res.data
  loading.value = false
}

function openAdd() {
  editingId.value = null
  form.value = { name: '', category: activeCategory.value, spice_level: 0, flavor_tags: '', description: '' }
  showForm.value = true
}

function openEdit(d: any) {
  editingId.value = d.id
  let tags = d.flavor_tags
  try {
    tags = JSON.parse(tags).join(', ')
  } catch {
    /* keep as string */
  }
  form.value = { name: d.name, category: d.category, spice_level: d.spice_level, flavor_tags: tags, description: d.description || '' }
  showForm.value = true
}

async function saveDish() {
  if (!form.value.name) {
    ElMessage.warning('请输入菜名')
    return
  }
  const tags = form.value.flavor_tags.split(/[,，]/).map(s => s.trim()).filter(Boolean)
  const payload = { ...form.value, flavor_tags: tags }
  if (editingId.value) {
    await adminApi.request('PATCH', `/api/admin/dishes/${editingId.value}`, payload)
  } else {
    await adminApi.request('POST', '/api/admin/dishes', payload)
  }
  ElMessage.success('已保存')
  showForm.value = false
  fetchDishes()
}

async function archiveDish(id: number) {
  await ElMessageBox.confirm('确认归档此菜品？')
  await adminApi.request('DELETE', `/api/admin/dishes/${id}`)
  ElMessage.success('已归档')
  fetchDishes()
}

async function batchDeleteCategory() {
  const cat = categories.find(c => c.value === activeCategory.value)
  await ElMessageBox.confirm(`确认删除"${cat?.label || activeCategory.value}"分类下的全部菜品？此操作不可撤销。`, '删除全部')
  const res = await adminApi.request('DELETE', `/api/admin/dishes/batch/${activeCategory.value}`)
  if (res.ok) ElMessage.success(`已删除 ${res.data?.deleted || 0} 道菜`)
  else ElMessage.error(res.msg || '删除失败')
  fetchDishes()
}

const showImport = ref(false)
const importText = ref('')
const importing = ref(false)

async function doImport() {
  if (!importText.value.trim()) { ElMessage.warning('请粘贴数据'); return }
  importing.value = true
  try {
    let parsed: any[]
    const trimmed = importText.value.trim()
    if (trimmed.startsWith('[')) {
      parsed = JSON.parse(trimmed)
    } else {
      const lines = trimmed.split('\n').map(l => l.trim()).filter(Boolean)
      const headers = (lines[0] || '').split(',').map(h => h.trim())
      parsed = lines.slice(1).map(line => {
        const vals = line.split(',').map(v => v.trim())
        const obj: any = {}
        headers.forEach((h, i) => { obj[h] = vals[i] || '' })
        return obj
      })
    }
    const res = await adminApi.request('POST', '/api/admin/dishes/import', { dishes: parsed })
    if (res.ok) {
      ElMessage.success(`成功导入 ${res.data.created} 道菜${res.data.errors?.length ? `，${res.data.errors.length} 行失败` : ''}`)
      showImport.value = false
      importText.value = ''
      fetchDishes()
    } else {
      ElMessage.error(res.msg || '导入失败')
    }
  } catch (e: any) {
    ElMessage.error('数据格式错误: ' + (e.message || '请检查 JSON 或 CSV 格式'))
  } finally {
    importing.value = false
  }
}

onMounted(fetchDishes)
</script>

<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; flex-wrap: wrap; gap: 8px;">
      <h2 style="margin:0;">菜品库</h2>
      <div style="display:flex;gap:8px;">
        <el-button @click="showImport = true">一键导入</el-button>
        <el-button type="danger" plain @click="batchDeleteCategory">删除当前分类全部</el-button>
        <el-button type="primary" @click="openAdd">添加菜品</el-button>
      </div>
    </div>
    <div class="dish-toolbar">
      <el-input v-model="search" clearable placeholder="搜索菜名 / 标签" style="max-width: 280px;" />
      <span>当前显示 {{ filteredDishes.length }} 道，共 {{ dishes.length }} 道</span>
    </div>
    <el-tabs v-model="activeCategory">
      <el-tab-pane v-for="c in categories" :key="c.value" :label="`${c.label} ${categoryCount(c.value)}`" :name="c.value" />
    </el-tabs>
    <el-table :data="filteredDishes" v-loading="loading" stripe size="small">
      <el-table-column prop="name" label="菜名" width="150" />
      <el-table-column prop="spice_level" label="辣度" width="80">
        <template #default="{ row }">{{ '🌶️'.repeat(row.spice_level) || '不辣' }}</template>
      </el-table-column>
      <el-table-column prop="flavor_tags" label="标签" width="200">
        <template #default="{ row }">
          <span v-for="t in displayTags(row)" :key="t" style="margin-right: 4px;">
            <el-tag size="small">{{ t }}</el-tag>
          </span>
        </template>
      </el-table-column>
      <el-table-column prop="description" label="描述" />
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button size="small" @click="openEdit(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="archiveDish(row.id)">归档</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showForm" :title="editingId ? '编辑菜品' : '添加菜品'" width="500" :close-on-click-modal="false">
      <el-form label-width="100px">
        <el-form-item label="菜名"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="分类">
          <el-select v-model="form.category">
            <el-option v-for="c in categories" :key="c.value" :label="c.label" :value="c.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="辣度">
          <el-slider v-model="form.spice_level" :min="0" :max="3" :step="1" show-stops />
        </el-form-item>
        <el-form-item label="标签"><el-input v-model="form.flavor_tags" placeholder="逗号分隔，如：家常, 炖, 传统" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showForm = false">取消</el-button>
        <el-button type="primary" @click="saveDish">保存</el-button>
      </template>
    </el-dialog>

    <!-- Import dialog -->
    <el-dialog v-model="showImport" title="一键导入菜品" width="580" :close-on-click-modal="false">
      <p style="font-size:13px;color:#666;margin-bottom:12px;">
        粘贴 JSON 数组或 CSV（含表头 name,category,spice_level,flavor_tags,description）。分类建议：chicken / pork / beef_lamb / seafood / vegetable / egg / tofu / soup_stew / other。
      </p>
      <el-input v-model="importText" type="textarea" :rows="10" placeholder='[{"name":"红烧肉","category":"pork","spice_level":0,"flavor_tags":"家常,传统"}]' />
      <template #footer>
        <el-button @click="showImport = false">取消</el-button>
        <el-button type="primary" :loading="importing" @click="doImport">导入</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.dish-toolbar {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.dish-toolbar span {
  color: #6b7280;
  font-size: 13px;
  font-weight: 600;
}
</style>
