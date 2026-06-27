<script setup lang="ts">
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { adminApi } from '@/api/admin'
import { ElMessage, ElMessageBox } from 'element-plus'

const areas = ref<any[]>([])
const loading = ref(true)
const savingOrder = ref(false)
const orderDirty = ref(false)
const showForm = ref(false)
const form = ref({ suburb: '', postcode: '', status: 'open', sort_order: 99 })
const editId = ref<number | null>(null)
const areaListRef = ref<HTMLElement | null>(null)
const draggingAreaId = ref<number | null>(null)
let activePointerId: number | null = null
const hasAreas = computed(() => areas.value.length > 0)
const nextSortOrder = computed(() => {
  const maxSort = Math.max(0, ...areas.value.map((a) => Number(a.sort_order || 0)))
  return maxSort + 10
})

async function fetch() {
  loading.value = true
  const res = await adminApi.getAreas()
  if (res.ok) {
    areas.value = res.data || []
    orderDirty.value = false
  }
  loading.value = false
}

function openAdd() {
  editId.value = null
  form.value = { suburb: '', postcode: '', status: 'open', sort_order: nextSortOrder.value }
  showForm.value = true
}

function openEdit(a: any) {
  editId.value = a.id
  form.value = { suburb: a.suburb, postcode: a.postcode || '', status: a.status, sort_order: a.sort_order }
  showForm.value = true
}

async function save() {
  if (editId.value) {
    await adminApi.updateArea(editId.value, form.value)
  } else {
    await adminApi.createArea(form.value)
  }
  ElMessage.success('已保存')
  showForm.value = false
  fetch()
}

function normalizeLocalSort() {
  areas.value = areas.value.map((area, index) => ({
    ...area,
    sort_order: (index + 1) * 10,
  }))
}

function moveAreaToIndex(index: number, target: number) {
  if (index < 0 || target < 0 || index >= areas.value.length || target >= areas.value.length || index === target) return
  const next = [...areas.value]
  const [item] = next.splice(index, 1)
  next.splice(target, 0, item)
  areas.value = next
  normalizeLocalSort()
  orderDirty.value = true
}

function moveAreaRelative(draggedId: number, targetId: number, after = false) {
  const fromIndex = areas.value.findIndex((area) => Number(area.id) === draggedId)
  const targetIndex = areas.value.findIndex((area) => Number(area.id) === targetId)
  if (fromIndex < 0 || targetIndex < 0 || draggedId === targetId) return
  let insertIndex = targetIndex + (after ? 1 : 0)
  if (fromIndex < insertIndex) insertIndex -= 1
  insertIndex = Math.max(0, Math.min(insertIndex, areas.value.length - 1))
  moveAreaToIndex(fromIndex, insertIndex)
}

function pinAreaToTop(row: any) {
  const index = areas.value.findIndex((area) => Number(area.id) === Number(row.id))
  if (index <= 0) return
  moveAreaToIndex(index, 0)
}

function startAreaDrag(event: PointerEvent, row: any) {
  if (savingOrder.value) return
  draggingAreaId.value = Number(row.id)
  activePointerId = event.pointerId
  ;(event.currentTarget as HTMLElement | null)?.setPointerCapture?.(event.pointerId)
  window.addEventListener('pointermove', handleAreaDragMove, { passive: false })
  window.addEventListener('pointerup', stopAreaDrag)
  window.addEventListener('pointercancel', stopAreaDrag)
}

function handleAreaDragMove(event: PointerEvent) {
  if (activePointerId !== null && event.pointerId !== activePointerId) return
  const draggedId = draggingAreaId.value
  if (!draggedId || !areaListRef.value) return
  event.preventDefault()
  const cards = Array.from(areaListRef.value.querySelectorAll<HTMLElement>('.area-row-card'))
  if (!cards.length) return

  const firstCard = cards[0]
  const lastCard = cards[cards.length - 1]
  if (!firstCard || !lastCard) return
  const first = firstCard.getBoundingClientRect()
  const last = lastCard.getBoundingClientRect()
  if (event.clientY < first.top) {
    const firstId = Number(firstCard.dataset.areaId)
    if (firstId !== draggedId) moveAreaRelative(draggedId, firstId, false)
    return
  }
  if (event.clientY > last.bottom) {
    const lastId = Number(lastCard.dataset.areaId)
    if (lastId !== draggedId) moveAreaRelative(draggedId, lastId, true)
    return
  }

  for (const card of cards) {
    const id = Number(card.dataset.areaId)
    if (!id || id === draggedId) continue
    const rect = card.getBoundingClientRect()
    if (event.clientY >= rect.top && event.clientY <= rect.bottom) {
      moveAreaRelative(draggedId, id, event.clientY > rect.top + rect.height / 2)
      break
    }
  }
}

function stopAreaDrag() {
  draggingAreaId.value = null
  activePointerId = null
  window.removeEventListener('pointermove', handleAreaDragMove)
  window.removeEventListener('pointerup', stopAreaDrag)
  window.removeEventListener('pointercancel', stopAreaDrag)
}

async function saveAreaOrder() {
  if (!orderDirty.value || savingOrder.value) return
  savingOrder.value = true
  const items = areas.value.map((area, index) => ({
    id: Number(area.id),
    sort_order: (index + 1) * 10,
  }))
  const res = await adminApi.reorderAreas(items)
  savingOrder.value = false
  if (!res.ok) {
    ElMessage.error(res.msg || '排序保存失败，请刷新后重试')
    return
  }
  ElMessage.success('前台配送区域顺序已同步')
  fetch()
}

async function remove(id: number) {
  await ElMessageBox.confirm('确认删除？')
  await adminApi.deleteArea(id)
  ElMessage.success('已删除')
  fetch()
}

onMounted(fetch)
onUnmounted(stopAreaDrag)
</script>

<template>
  <div>
    <div class="page-head">
      <div>
        <h2>配送区域管理</h2>
        <p>这里的顺序会同步到前台“配送范围”列表。</p>
      </div>
      <div class="head-actions">
        <el-button :disabled="!orderDirty || savingOrder || !hasAreas" :loading="savingOrder" @click="saveAreaOrder">
          保存排序
        </el-button>
        <el-button v-if="orderDirty" @click="fetch">取消调整</el-button>
        <el-button type="primary" @click="openAdd">添加区域</el-button>
      </div>
    </div>
    <div ref="areaListRef" v-loading="loading" class="area-sort-list" :class="{ 'is-dirty': orderDirty }">
      <TransitionGroup name="area-reorder" tag="div" class="area-sort-stack">
        <article
          v-for="(row, index) in areas"
          :key="row.id"
          class="area-row-card"
          :class="{ 'is-dragging': draggingAreaId === Number(row.id) }"
          :data-area-id="row.id"
        >
          <button
            class="drag-handle"
            type="button"
            aria-label="拖动排序"
            @pointerdown.prevent="startAreaDrag($event, row)"
          >
            <span></span>
            <span></span>
            <span></span>
          </button>
          <div class="area-rank">{{ String(index + 1).padStart(2, '0') }}</div>
          <div class="area-main">
            <strong>{{ row.suburb }}</strong>
            <span>{{ [row.postcode, row.status === 'open' ? '已开通' : '即将开通'].filter(Boolean).join(' · ') }}</span>
          </div>
          <el-tag :type="row.status === 'open' ? 'success' : 'info'" size="small" effect="light">
            {{ row.status === 'open' ? '已开通' : '即将开通' }}
          </el-tag>
          <div class="area-actions">
            <button class="soft-action" type="button" :disabled="index === 0" @click="pinAreaToTop(row)">置顶</button>
            <el-button size="small" @click="openEdit(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="remove(row.id)">删除</el-button>
          </div>
        </article>
      </TransitionGroup>
      <div v-if="!loading && !areas.length" class="area-empty">暂无配送区域，可以先添加一个区域。</div>
    </div>

    <el-dialog v-model="showForm" :title="editId ? '编辑区域' : '添加区域'" width="440" :close-on-click-modal="false">
      <el-form label-width="100px">
        <el-form-item label="名称"><el-input v-model="form.suburb" /></el-form-item>
        <el-form-item label="Postcode"><el-input v-model="form.postcode" maxlength="4" /></el-form-item>
        <el-form-item label="状态"><el-select v-model="form.status"><el-option label="已开通" value="open" /><el-option label="即将开通" value="soon" /></el-select></el-form-item>
      </el-form>
      <template #footer><el-button type="primary" @click="save">保存</el-button></template>
    </el-dialog>
  </div>
</template>

<style scoped>
.page-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  margin-bottom: 24px;
}
.page-head h2 {
  margin: 0;
  color: #111827;
  font-size: 22px;
  letter-spacing: -0.02em;
}
.page-head p {
  margin: 6px 0 0;
  color: #6b7280;
  font-size: 13px;
}
.head-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 10px;
  flex-wrap: wrap;
}
.area-sort-list {
  min-height: 180px;
}

.area-sort-stack {
  display: grid;
  gap: 10px;
}

.area-row-card {
  display: grid;
  grid-template-columns: 42px 48px minmax(140px, 1fr) auto auto;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.94);
  border: 1px solid rgba(148, 163, 184, 0.22);
  box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
  transition:
    transform 0.28s cubic-bezier(0.22, 1, 0.36, 1),
    box-shadow 0.28s cubic-bezier(0.22, 1, 0.36, 1),
    border-color 0.28s ease,
    opacity 0.2s ease;
}

.area-row-card:hover {
  border-color: rgba(37, 99, 235, 0.18);
  box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
}

.area-row-card.is-dragging {
  opacity: 0.76;
  transform: scale(0.992);
  border-color: rgba(37, 99, 235, 0.35);
  box-shadow: 0 16px 42px rgba(37, 99, 235, 0.12);
}

.drag-handle {
  width: 34px;
  height: 34px;
  border: 0;
  border-radius: 12px;
  background: #f3f4f6;
  display: grid;
  place-content: center;
  gap: 3px;
  cursor: grab;
  touch-action: none;
  transition: background 0.2s ease, transform 0.2s cubic-bezier(0.22, 1, 0.36, 1);
}

.drag-handle:active {
  cursor: grabbing;
  transform: scale(0.96);
}

.drag-handle span {
  width: 14px;
  height: 2px;
  border-radius: 999px;
  background: #9ca3af;
}

.area-rank {
  color: #94a3b8;
  font-size: 13px;
  font-weight: 800;
  font-variant-numeric: tabular-nums;
}

.area-main {
  display: flex;
  flex-direction: column;
  gap: 3px;
  min-width: 0;
}

.area-main strong {
  color: #111827;
  font-size: 15px;
  font-weight: 800;
}

.area-main span {
  color: #64748b;
  font-size: 12px;
}

.area-actions {
  display: inline-flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
}

.soft-action {
  border: 1px solid rgba(148, 163, 184, 0.28);
  background: #fff;
  color: #334155;
  min-height: 28px;
  padding: 0 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  transition: transform 0.18s ease, border-color 0.18s ease, color 0.18s ease;
}

.soft-action:hover:not(:disabled) {
  transform: translateY(-1px);
  border-color: rgba(37, 99, 235, 0.3);
  color: #2563eb;
}

.soft-action:disabled {
  cursor: not-allowed;
  opacity: 0.42;
}

.area-empty {
  padding: 42px 16px;
  border-radius: 16px;
  text-align: center;
  color: #94a3b8;
  background: #f8fafc;
  border: 1px dashed rgba(148, 163, 184, 0.36);
}

.area-reorder-move,
.area-reorder-enter-active,
.area-reorder-leave-active {
  transition: all 0.32s cubic-bezier(0.22, 1, 0.36, 1);
}

.area-reorder-enter-from,
.area-reorder-leave-to {
  opacity: 0;
  transform: translateY(8px) scale(0.98);
}

.area-reorder-leave-active {
  position: absolute;
  width: 100%;
}
@media (max-width: 720px) {
  .page-head {
    flex-direction: column;
  }
  .head-actions {
    width: 100%;
    justify-content: flex-start;
  }

  .area-row-card {
    grid-template-columns: 38px 42px minmax(0, 1fr);
    align-items: flex-start;
  }

  .area-row-card :deep(.el-tag),
  .area-actions {
    grid-column: 3;
  }

  .area-actions {
    justify-content: flex-start;
    flex-wrap: wrap;
  }
}
</style>
