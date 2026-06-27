<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { adminApi } from '@/api/admin'
import { ElMessage } from 'element-plus'

interface ContentItem {
  key: string
  value: string
  group?: string
  category?: string
  sort_order?: number
}

const GROUPS = [
  { id: 'hero', label: '前台首屏' },
  { id: 'about', label: '品牌介绍' },
  { id: 'values', label: '优势模块' },
  { id: 'menu', label: '每周菜单' },
  { id: 'delivery', label: '配送范围' },
  { id: 'faq', label: 'FAQ 问答' },
  { id: 'contact', label: '联系方式' },
  { id: 'footer', label: '页脚文案' },
] as const

const KEY_LABELS: Record<string, string> = {
  hero_title: '主标题',
  hero_subtitle: '副标题',
  hero_delivery_note: '配送说明',
  hero_btn_primary: '主按钮文字',
  hero_btn_secondary: '副按钮文字',
  about_us_title: '标题',
  about_us_text: '正文',
  about_us_image: '关于我们图片',
  values_title: '优势区域标题',
  values_subtitle: '优势区域副标题',
  values_kitchen: '商业厨房卡片',
  values_fss: 'FSS 食品安全卡片',
  values_healthy: '低油低盐卡片',
  values_soup: '每天送汤卡片',
  why_us_title: '标题（旧）',
  why_us_text: '说明段落（旧）',
  why_us_kitchen: '商业厨房（旧）',
  why_us_fss: 'FSS 安全（旧）',
  why_us_healthy: '低油低盐（旧）',
  menu_title: '菜单区域标题',
  menu_subtitle: '菜单区域副标题',
  menu_note: '菜单底部说明',
  delivery_title: '配送标题前半句',
  delivery_title_accent: '配送标题强调字',
  delivery_subtitle: '配送说明',
  faq_title: 'FAQ 标题',
  faq_subtitle: 'FAQ 副标题',
  contact_wechat: '微信号',
  contact_whatsapp: 'WhatsApp',
  contact_email: '邮箱',
  contact_address: '地址',
  footer_text: 'Footer 文案',
  footer_copyright: '版权声明',
}

const LONG_KEYS = new Set([
  'hero_subtitle',
  'about_us_text',
  'why_us_text',
  'why_us_kitchen',
  'why_us_fss',
  'why_us_healthy',
  'values_kitchen',
  'values_fss',
  'values_healthy',
  'values_soup',
  'menu_note',
  'delivery_subtitle',
  'footer_text',
])

const items = ref<ContentItem[]>([])
const loading = ref(true)
const savingGroup = ref<string | null>(null)
const activeGroup = ref<string>('hero')

const GROUP_ALIASES: Record<string, string> = { why_us: 'values' }

const groupedItems = computed(() => {
  const map: Record<string, ContentItem[]> = {}
  for (const g of GROUPS) map[g.id] = []
  for (const item of items.value) {
    let group = item.group || item.category || 'general'
    if (GROUP_ALIASES[group]) group = GROUP_ALIASES[group]!
    if (!map[group]) map[group] = []
    map[group]!.push(item)
  }
  for (const g of Object.keys(map)) {
    map[g]!.sort((a: any, b: any) => (a.sort_order ?? 0) - (b.sort_order ?? 0) || a.key.localeCompare(b.key))
  }
  return map
})

async function fetch() {
  loading.value = true
  const res = await adminApi.getContent()
  if (res.ok) items.value = res.data
  loading.value = false
}

async function saveGroup(groupId: string) {
  const rows = groupedItems.value[groupId] || []
  if (!rows.length) {
    ElMessage.warning('该分组暂无内容')
    return
  }
  savingGroup.value = groupId
  try {
    await Promise.all(rows.map((row) => adminApi.upsertContent(row.key, row.value, {
      group: row.group || groupId,
      sort_order: row.sort_order,
      category: row.category || groupId,
    })))
    ElMessage.success('已保存')
  } finally {
    savingGroup.value = null
  }
}

onMounted(fetch)
</script>

<template>
  <div class="content-admin">
    <div class="content-head">
      <div>
        <span class="eyebrow">Frontend Copy</span>
        <h2>内容管理</h2>
        <p class="hint">这里对应前台每个区域的文案，保存后前台即时生效。</p>
      </div>
    </div>

    <el-tabs v-model="activeGroup" v-loading="loading" class="content-tabs">
      <el-tab-pane v-for="g in GROUPS" :key="g.id" :label="g.label" :name="g.id">
        <div v-if="(groupedItems[g.id] || []).length" class="group-form">
          <div v-for="row in groupedItems[g.id]" :key="row.key" class="field">
            <div class="field-head">
              <label>{{ KEY_LABELS[row.key] || row.key }}</label>
              <span class="key-hint">{{ row.key }}</span>
            </div>
            <el-input
              v-if="LONG_KEYS.has(row.key)"
              v-model="row.value"
              type="textarea"
              :rows="3"
            />
            <el-input v-else v-model="row.value" />
          </div>
          <el-button
            class="save-btn"
            type="primary"
            :loading="savingGroup === g.id"
            @click="saveGroup(g.id)"
          >
            保存 {{ g.label }}
          </el-button>
        </div>
        <el-empty v-else description="该分组暂无内容，请先运行数据库 migration" />
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<style scoped>
.content-admin {
  max-width: 920px;
}
.content-head {
  margin-bottom: 18px;
}
.eyebrow {
  display: inline-flex;
  margin-bottom: 8px;
  color: var(--brand);
  font-size: 12px;
  font-weight: 850;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
.content-admin h2 {
  margin: 0 0 8px;
  font-size: 28px;
  font-weight: 880;
  letter-spacing: 0;
}
.hint {
  color: var(--gray-500);
  font-size: 14px;
  margin: 0;
  line-height: 1.6;
}
.content-tabs {
  border-radius: 24px;
  padding: 8px 18px 22px;
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid var(--line);
  box-shadow: 0 18px 46px rgba(15, 23, 42, 0.05);
}
.group-form {
  display: flex;
  flex-direction: column;
  gap: 14px;
  max-width: 760px;
  padding-top: 10px;
}
.field {
  padding: 16px;
  border: 1px solid rgba(228, 231, 238, 0.86);
  border-radius: 18px;
  background: linear-gradient(180deg, #fff, #fbfcff);
}
.field-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 8px;
}
.field label {
  display: block;
  font-size: 14px;
  font-weight: 820;
  color: var(--text);
}
.key-hint {
  display: block;
  font-family: "Avenir Next", "SF Pro Text", Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: 11px;
  color: var(--gray-400);
  white-space: nowrap;
}
.save-btn {
  align-self: flex-start;
  min-width: 156px;
  height: 42px;
  border-radius: 14px;
  font-weight: 820;
}
:deep(.el-tabs__nav-wrap::after) {
  height: 1px;
  background: var(--line);
}
:deep(.el-tabs__item) {
  font-weight: 760;
}
:deep(.el-tabs__item.is-active) {
  font-weight: 880;
}

@media (max-width: 760px) {
  .content-admin {
    max-width: none;
  }
  .content-admin h2 {
    font-size: 24px;
  }
  .content-tabs {
    margin: 0 -2px;
    padding: 4px 10px 16px;
    border-radius: 20px;
  }
  :deep(.el-tabs__nav-scroll) {
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
  }
  :deep(.el-tabs__nav) {
    white-space: nowrap;
  }
  .group-form {
    gap: 12px;
  }
  .field {
    padding: 13px;
    border-radius: 16px;
  }
  .field-head {
    align-items: flex-start;
    flex-direction: column;
    gap: 3px;
  }
  .key-hint {
    white-space: normal;
    word-break: break-word;
  }
  .save-btn {
    width: 100%;
  }
}
</style>
